---
tipo: plan_implementacion
estado: en_curso
revision: 1
actualizado: 2026-11-20
---

# Pedidos automáticos por proveedor: plan en seis sesiones

## Objetivo y alcance

Proponer reposición por proveedor actual de cada variante; permitir editar,
confirmar y compartir el pedido con importe estimado. Al llegar la mercancía,
precargar la recepción desde lo pendiente del pedido, editar solo diferencias
y confirmar una entrada por las cantidades realmente recibidas.

Hay dos confirmaciones: **confirmar pedido no modifica existencias; confirmar
recepción sí**. Conservar lo pedido y lo recibido como documentos distintos.
La primera entrega incluye recepciones parciales, cierre de faltantes, historial,
edición de configuración por variante, edición masiva, CSV y ticket.

Este documento es planificación, no implementación. El reparto es un máximo
de seis sesiones de trabajo, no una garantía de duración. Cada sesión integra
sus pruebas y correcciones; la sexta no es el primer momento de validar.
Las decisiones técnicas siguientes son la base propuesta para implementar,
no requisitos adicionales atribuidos al usuario.

## Fuentes inspeccionadas y precauciones

- Flutter: `/Users/benjamin/Projects/POS/pos_flutter`, HEAD `4328a5f`;
  árbol sin cambios mostrado al planificar.
- NestJS: `/Users/benjamin/Library/CloudStorage/GoogleDrive-benjamin94833@gmail.com/My Drive/Projects/POS/pos-nest`,
  HEAD `a1e05f3`; árbol sin cambios mostrado al planificar.
- Vault: contiene cambios ajenos, incluidos mapa y ER; preservarlos.
- Releer AGENTS.md y Git al iniciar cada sesión. Consultar también
  `docs/architecture/offline_feature_flow.md` y
  `docs/templates/new_offline_feature_checklist.md` de Flutter.
- Se verificaron tablas Drift y entidades NestJS de variantes/proveedores,
  contratos de mínimos y proveedores, CSV, servicio de edición masiva,
  `TicketDocument`, ticket de cotizaciones y transacción por evento del servidor.
- No se consultó el catálogo PostgreSQL instalado ni se ejecutaron pruebas,
  migraciones o cambios funcionales durante esta planificación.

Referencias de implementación: `lib/data/local/drift/tables/product_variants.dart`,
`variant_suppliers.dart`, `lib/application/commands/edicion_masiva/`,
`lib/application/import/articulo_csv_contract.dart`,
`lib/application/tickets/ticket_document.dart` en Flutter;
`src/entities/`, `src/sync/sync.service.ts` e
`src/sync/inventory-event.handler.ts` en NestJS.

## Reglas funcionales propuestas

1. `current_supplier_id` nullable identifica a quién comprar futuras
   reposiciones, no la procedencia de todas las unidades del saldo actual.
   Debe pertenecer a `variant_suppliers`. No elegir automáticamente por precio,
   nombre u orden. Retirar su relación exige sustituirlo o quitar la selección.
2. `target_stock_atomic` nullable es la existencia objetivo; null excluye de
   sugerencias, cero es válido. Conservar `minimum_stock_atomic` independiente:
   alerta por mínimo y reposición hasta objetivo son funciones diferentes.
   No exigir que ambos estén configurados ni corregir uno al cambiar el otro;
   advertir si el objetivo es menor que el mínimo.
3. Incluir productos, variantes, proveedores y recursos activos, con seguimiento
   directo, proveedor actual y objetivo. Recetas/sin seguimiento quedan fuera
   del cálculo; mostrar configuración incompleta con acceso a corregirla.
4. Sugerencia = `max(0, objetivo - saldo vigente - pendiente de recibir)`.
   Restar pendientes abiertos de la variante en **todos** sus proveedores,
   incluso si cambió el actual. Borradores no reservan cantidades. Un saldo
   negativo aumenta el faltante; no tratarlo silenciosamente como cero.
5. Agrupar por proveedor actual; permitir cambiar cantidades, quitar partidas
   o agregar variantes activas con seguimiento directo y relación con ese
   proveedor, aunque no tengan objetivo. No reasignar otros pedidos ni cambiar
   proveedor actual por recibir mercancía de un proveedor alternativo.
6. Guardar borradores recuperables. Un pedido corresponde a un proveedor;
   confirmarlo congela sus partidas y precios. Si cambia el proveedor actual,
   nombre o cotización, el documento confirmado conserva su contenido.
7. Precio inicial desde la relación variante/proveedor; mantener importes en
   unidad monetaria menor y cantidades en átomos. En medidos, usar cantidad de
   referencia y redondeo monetario compartido del POS, definido y probado en S1.
   Precio cero es válido; no sustituir un precio desconocido por cero.
8. Recepción precarga cantidades pendientes y precios del pedido. Cantidad
   cero significa no recibido; nunca crear movimientos cero. Permitir corregir
   cantidades y precios, incluso exceso sobre pedido con advertencia y revisión
   explícita. No agregar productos fuera del pedido desde esta recepción inicial:
   usar la recepción general existente para esa mercancía adicional.
9. Recibir suma al **saldo vigente**, no fija el objetivo ni el saldo mostrado
   cuando se pidió. Ejemplo: saldo 3, pedido 4, venta 2, recepción 4 => saldo 5.
   Una venta concurrente puede exigir renovar la previsión, nunca perder ventas.
10. Tras recepción parcial, conservar faltantes o cerrarlos explícitamente.
    Cerrar faltantes libera el pendiente sin generar inventario. Cancelar se
    permite sin recepciones; con recepciones solo se cierra el remanente.
    Recepciones confirmadas no se editan ni borran en este alcance.
11. Los precios reales e importe recibido quedan en la recepción; no cambiar
    automáticamente precio de venta, costo estándar ni cotización del proveedor.
    El ticket distingue importe pedido, importe de esta recepción y acumulado.
    No sumar cantidades de dimensiones distintas en un único total físico.
12. Compartir/reimprimir no modifica pedido ni inventario y no acredita entrega
    al proveedor. Imprimir usa los perfiles existentes, sin nuevos drivers.
13. Sugerencias offline usan la información local conocida. Dos terminales sin
    conexión pueden emitir pedidos distintos para el mismo faltante: mostrar
    advertencia al detectar solapamiento, sin prometer exclusividad global offline.

## Navegación

**Gestión de inventario → Pedidos a proveedores**:

- **Sugerencias:** agrupación por proveedor y acceso a borradores recuperables.
- **Pendientes de recibir:** confirmados/parciales, detalle, ticket y recepción.
- **Historial:** recibidos, cerrados con faltantes y cancelados; pedido y recepciones.

Accesos adicionales al mismo flujo: «Crear pedido» desde existencias bajas y
«Preparar pedido / Ver pedidos» desde proveedor. Configuración en editor de
variante, edición masiva y CSV. No duplicar comandos entre accesos.

## Modelo físico propuesto, a concretar en sesión 1

| Pieza | Datos e invariantes |
|---|---|
| `product_variants` | `current_supplier_id` nullable y `target_stock_atomic` nullable, entero seguro 0..9007199254740991; objetivo en dimensión del recurso |
| `variant_suppliers` | Mantener PK variante/proveedor, precio y fecha; la selección actual debe acreditar esta pareja |
| `supplier_orders` | UUID, proveedor, estado, fecha, moneda, notas y snapshots del proveedor; base/versiones y trazabilidad del agregado |
| `supplier_order_items` | Identidad estable, variante, recurso/unidades/referencia capturados, nombres, cantidad pedida y precio cotizado |
| `supplier_receipts` | UUID e identidad idempotente, pedido, fecha y trazabilidad; documento inmutable confirmado |
| `supplier_receipt_items` | Partida del pedido, cantidad recibida, precio real, importe y movimiento de inventario asociado |

Usar CommonFields/SyncProjection donde corresponda; justificar hijos sin versión
propia. Definir snapshots mínimos necesarios para interpretar históricos sin
depender del catálogo vigente. El acumulado recibido se deriva o materializa
de forma transaccional, nunca lo edita la UI. El pendiente es
`max(0, pedido - recibido - faltante cerrado)` por partida.

Resolver la integridad de proveedor actual con pareja existente en ambos
motores. Si se elige FK compuesta, probar el ciclo variante/relaciones y el
reemplazo transaccional de hijos; una FK simple a suppliers no basta para la
pertenencia. Definir restricciones e índices por consultas reales.

Retener recursos del pedido como identidad histórica; bloquear recepción si
su vínculo/actividad/dimensión cambió y exigir resolverlo explícitamente.
No redirigir movimientos automáticamente al nuevo recurso de una variante.

## Escritura, sincronización y conservación

- Mantener el flujo UI → comando → contrato tipado → evento → handler →
  proyecciones → repositorio observable; sin SQL desde widgets.
- Propuesta: eventos de borrador, confirmación, cancelación/cierre y recepción;
  nombres y snapshots se fijan en S1. Serializar operaciones del mismo pedido
  por base/versionado del pedido, incluidas recepciones concurrentes.
- Una recepción es **un evento de negocio con todas sus partidas**, aplicado
  atómicamente a documento, movimientos, balances y estado del pedido tanto
  en SQLite como en PostgreSQL. Reutilizar reglas de movimientos existentes,
  no producir además eventos independientes que vuelvan a ingresar el stock.
- NestJS transacciona por evento: encadenar varios eventos no proporciona
  atomicidad de recepción. Incorporar el handler al transporte existente;
  probar tamaño/límites y fijar un máximo verificable de partidas en S1.
- IDs estables de recepción, evento y movimientos; mismo intento retorna el
  resultado original. Reutilizar identidad con contenido diferente se rechaza.
- Rechazo remoto restaura/reconcilia el conjunto sin sobrescribir ventas ni
  sucesores. Si ya hay operaciones dependientes, usar las reglas de conflictos
  existentes y hacer visible su resolución; no restaurar un saldo viejo a ciegas.
- Comandos declaran y validan LocalEventRef en ambos modos. Solo server_sync
  persiste event_refs; standalone usa not_required y cero servicios remotos.
  No convertir historia standalone en pendiente de sincronización.
- Incorporar metadatos nuevos a backup/restore y, donde los flujos existentes
  lo requieran, snapshot/bootstrap y recuperación de servidor. Los pedidos
  no pueden desaparecer de un respaldo ni romper la reconstrucción.
- Compatibilidad: ausencia legada conserva; null explícito retira. Proteger
  campos nuevos contra escritores antiguos y contra reemplazos completos de
  snapshots. Receptor compatible antes de habilitar escritores nuevos.
- No ampliar contabilidad: importe recibido es documental; pagos a proveedor,
  cuentas por pagar, impuestos, costo real valorizado en movimientos, lotes,
  conversiones de cajas, devoluciones de compra y envío automático quedan fuera.

## Sesión 1 — Contratos, modelo y migraciones seguras

Ejecución 2026-11-19: [[Contrato S1]], [[Estado y continuidad]] y
[[Evidencia/sesion-1-2026-11-19/README|evidencia real de S1]].

**Trabajo:** actualizar la inspección; cerrar contratos y estados, campos,
FK/índices, formato de eventos, límite de partidas y fórmulas monetarias.
Implementar tablas/entidades y migraciones aditivas con fixtures compartidos.
No fijar hoy una versión numérica: partir de la huella vigente al ejecutar.
Probar conservación de bases acreditadas y restore en staging; desconocidas
se rechazan sin borrar archivos. No usar reset de desarrollo.

**Entregables:** contrato funcional/técnico, migraciones Flutter/NestJS,
generados Drift, fixtures y ER actualizado conforme a `tools/er/README.md`:
capturas del motor afectado, notas, regeneración y `--check`. Distinguir código,
instalación acreditada y pendiente; no migrar producción para documentarla.

**Salida:** bases anteriores mantienen catálogo, ventas, eventos y saldos;
nuevos campos quedan null. Contratos validan legado, null, enteros, medidos,
precios y límites. ER y migraciones concuerdan. Sin acceso público todavía.

## Sesión 2 — Configuración de reposición y carga masiva

Ejecución 2026-11-19: [[Contrato S2]], [[Estado y continuidad]] y
[[Evidencia/sesion-2-2026-11-19/README|evidencia real de S2]].

**Trabajo:** extender comandos/snapshots/proyecciones y receptor de producto;
preservar campos en todas las rutas de edición, undo y conflicto. Capturar
proveedor actual y objetivo en variante y edición masiva. Versionar CSV de
importación/exportación preservando formatos anteriores. Resolver proveedor
por UUID, no por nombre; separar conservar, establecer y borrar. Seleccionar
proveedor exige relación con precio/fecha válidos: guiar al editor existente,
no inventar precio cero ni relaciones incompletas al importar.

**Entregables:** configuración usable, CSV de ejemplo y pruebas local/remotas
de conservación. Cambiar objetivo/proveedor no genera movimientos.

**Salida:** editar otro dato o importar CSV anterior no borra configuración;
CSV nuevo vuelve a importar lo exportado y muestra errores antes de guardar.
Backup/restore conserva los nuevos campos en ambos modos.

## Sesión 3 — Sugerencias, borradores y pedidos confirmados

Ejecución 2026-11-19: [[Contrato S3]], [[Estado y continuidad]] y
[[Evidencia/sesion-3-2026-11-19/README|evidencia real de S3]].

**Trabajo:** cálculo observable con pendientes entre proveedores; comandos y
handlers local/remoto de borrador, confirmación y cancelación; repositorios,
recuperación de borradores, versiones y pruebas de concurrencia. Implementar
UI de sugerencias/revisión y las pestañas del módulo, con accesos de proveedor
e informe. Confirmación guarda snapshots y precio/importe estimado.

**Entregables:** crear, modificar, reabrir y confirmar pedidos offline;
sincronización/replay de pedidos y consulta en otra terminal.

**Salida:** 3 de saldo / 7 objetivo produce 4; pedido confirmado de 4 deja
sugerencia cero; borrador no la reduce. Cambio de proveedor no duplica el
pendiente. Confirmar, cancelar o consultar nunca modifica inventario.

## Sesión 4 — Recepción atómica, parcial e idempotente

Ejecución 19–20 de noviembre de 2026: [[Contrato S4]], [[Estado y continuidad]] y
[[Evidencia/sesion-4-2026-11-19/README|evidencia real de S4]].

**Trabajo:** comandos, evento único y handlers completos de recepción;
validación de bases, unidades/vínculos, movimientos positivos, totales reales,
acumulados, cierre de faltantes, undo y conflictos. Integrar el contrato en
preflight/push/pull y mecanismos existentes, sin servicios remotos standalone.
Reutilizar lógica de inventario de la recepción actual sin duplicar entradas.

**Entregables:** recepción probada con SQLite y HTTP/PostgreSQL reales;
reintentos, reapertura y dos clientes con recepción concurrente del mismo pedido.

**Salida:** documento y stock se aplican o rechazan juntos; doble toque,
reentrega/replay no duplican. El caso 3 + pedido 4 − venta 2 + recepción 4
termina en 5. Recepción parcial conserva pendiente; cierre lo libera sin stock.
Rechazo remoto no elimina ventas intermedias ni deja recepción sin movimientos.

## Sesión 5 — Pantallas de recepción, historial y tickets

Ejecución 2026-11-20: [[Contrato S5]], [[Estado y continuidad]] y
[[Evidencia/sesion-5-2026-11-20/README|evidencia real de S5]].

**Trabajo:** recibir precargado desde pendiente; «Llegó conforme», edición de
excepciones, revisión de saldo/importe y confirmación. Mostrar parciales,
faltantes cerrados, conflictos y estado de sincronización. Integrar historial,
pedido/recepciones y comparación de cantidades/importes. Adaptar TicketDocument,
vista previa, compartir imagen e impresión existente para ambos documentos.

**Entregables:** recorrido público completo, sin escritura directa desde UI;
restauración de revisión/borrador y estados de errores coherentes.

**Salida:** recepción conforme requiere revisión y confirmación sin recaptura;
modificar excepciones no altera el pedido original. Ticket refleja snapshots
y totales correctos; compartir/reimprimir no duplica ni marca entrega física.
Widgets verificados en ancho de teléfono/tablet y texto ampliado.

## Sesión 6 — Verificación integral y preparación de entrega

Ejecución 2026-11-20: [[Evidencia/sesion-6-2026-11-20/README]],
[[Matriz de aceptacion]] y [[Guia de uso y entrega]]. Aceptación integral
incompleta según los límites finales; sin despliegue ni séptima sesión.

**Trabajo:** ejecutar la matriz, regresión pertinente de Flutter/NestJS,
análisis/builds, migración y backup/restore con archivos aislados acreditados,
bootstrap/replay, recuperación y cadena de conflictos. Probar el recorrido
sin red y reconexión; medir consultas, máximo de partidas y ticket. Revisar
migraciones y orden de despliegue, documentación y ER `--check`.

**Entregables:** evidencia por caso, comandos/resultados, guía de uso, continuidad
final y secuencia de despliegue: respaldo → receptor/esquema compatibles →
app compatible → verificación. Ejecutar despliegue solo si se solicita.

**Salida:** casos críticos aprobados, diferencias y pendientes explícitos.
Hacer prueba en tablet/teléfono e impresora disponibles; si faltan, registrar
la limitación dentro de esta sesión sin declarar validación física completa
ni inventar una séptima sesión. No presentar pruebas omitidas como aprobadas.

## Disciplina de cada sesión

- Consultar [[Estado y continuidad]] y [[Matriz de aceptacion]] al comenzar.
- Conservar cambios ajenos y documentar rutas/SHAs reales y alcance ejecutado.
- Ejecutar pruebas significativas de lo cambiado y registrar sus resultados.
- Todo cambio estructural adicional actualiza el ER en esa misma sesión,
  no se pospone a S6; capturas previas no acreditan un esquema instalado nuevo.
- Cerrar con lo implementado, evidencia, riesgos y punto exacto de reanudación.
- No abrir funcionalidades adicionales para completar estas seis sesiones.
