---
tipo: estrategia_migracion
estado: pendiente_de_base_real
actualizado: 2026-10-30
modo_produccion: server_sync
---

# Consolidación de variantes con precios alternativos

## Dependencia de sesión 1

El contrato técnico detallado está en [[Contrato funcional y de eventos]] y su
matriz en [[Matriz de aceptacion]]. N1–N4 fueron aceptadas por el usuario y
la sesión 1 está cerrada; esta estrategia sigue pendiente de implementación,
ensayo y respaldo real antes de ejecutarse. La consolidación utilizará snapshots
completos que conocen oferta; una omisión de un escritor antiguo sobre una base
que ya conoce oferta se rechaza, no la retira. Antes de habilitar oferta se
actualizan todas las terminales y el receptor; el cambio global de tarifa del
borrador permanece local. No se recibió ni inspeccionó respaldo real en sesión 1.

## Resultado buscado y límites actuales

Conservar una variante vendible con precio normal y oferta opcional; retirar
lógicamente la variante que solo representaba el segundo precio. Conservar
ventas, pagos, devoluciones, UUID históricos y stock. Opcionalmente sustituir
la receta de una pieza por seguimiento directo del mismo recurso existente.

Producción usa `server_sync`, confirmado por el usuario. No se ha recibido
SQLite, inspeccionado PostgreSQL de producción ni ejecutado migración alguna.
Este documento es la estrategia; la correspondencia de registros, scripts y
resultados concretos requieren la base y el contrato de oferta implementado.

Un SQLite permite diagnóstico y ensayo local. No basta para autorizar una
reescritura aislada: las modificaciones de negocio deben registrarse en eventos
aceptados por servidor y llegar por pull a todas las terminales. La base local
puede omitir operaciones todavía no enviadas desde otros dispositivos.

## Cambio recomendado con un ejemplo

Antes: variante A a $25 y B a $20; ambas consumen una pieza de recurso R.
R tiene saldo 80 y movimientos históricos.

Primera pasada:

- A conserva UUID, precio normal $25 y receta sobre R; recibe oferta $20.
- B pasa a inactiva mediante el comando/evento de producto. No reasignar a A
  las líneas históricas que apuntan a B.
- R conserva UUID, saldo 80, estado activo e historial. No registrar entrada,
  ajuste, traslado ni «existencia inicial».

Segunda pasada opcional:

- Si es compatible, A deja su receta y enlaza `inventory_item_id = R`.
- R continúa siendo el recurso físico, ahora consultado por seguimiento directo.
  No existe necesidad de borrarlo ni de crear otro «del producto».
- Ventas históricas siguen describiendo el consumo por receta; las nuevas
  describen consumo directo. Los eventos originales permanecen intactos.

Separar las pasadas permite reducir el primer lote a precios y retiro de
duplicados. La simplificación de inventario no es requisito del precio de oferta.

## Recepción segura del SQLite

1. Preferir respaldo exportado por la app. La implementación actual de snapshot
   usa `VACUUM INTO` y comprueba integridad; conservar el paquete y manifiesto
   completo si existen. Validar que correspondan a la misma captura y versión.
2. Copiar un `.sqlite` mientras la app escribe puede omitir el WAL. Si no existe
   exportación utilizable, hacer copia consistente con SQLite Backup API o con
   la app cerrada y tratamiento correcto del WAL; no copiar solo el archivo
   principal de una conexión activa ni ejecutar checkpoints sobre el original.
3. Guardar original inmutable, SHA-256, fecha de captura y versión instalada.
   Diagnóstico sobre copia en solo lectura; ensayos sobre otra copia escribible.
4. Verificar `integrity_check`, `foreign_key_check`, `user_version`, esquema
   físico y compatibilidad con la versión de código. Registrar modo, terminal,
   pendientes/conflictos y checkpoint sin exponer datos personales en informes.

## Diagnóstico y manifiesto revisable

Construir grupos candidatos por IDs de recurso y estructura de receta. Nombres
y coincidencias de precio sirven para sugerir, nunca para decidir solos.
Compartir recurso también puede significar presentaciones reales, packs o
recetas distintas; no consolidar automáticamente por esa única coincidencia.

Clasificar: elegible para precios / elegible también para directo / ambiguo /
bloqueado. Ningún caso ambiguo se convierte por inferencia silenciosa.

Manifiesto por producto, preparado antes de escribir:

| Dato | Finalidad |
|---|---|
| `batch_id`, `operation_id`, versión de herramienta/contrato | Auditoría e idempotencia |
| `product_id`, variante conservada, variantes retiradas | Identidad explícita |
| Precio normal y oferta elegidos, valor anterior de oferta | No inferir automáticamente que el mínimo es oferta |
| Costo, proveedores/precios, barcode y nombres antes/después | Detectar información que no cabe en la variante conservada |
| Recetas, unidades, cantidades de referencia y recurso R | Demostrar equivalencia de consumo |
| Base de producto: versión, evento y secuencia | Detectar edición concurrente y evitar sobreescritura |
| Saldo/versiones, memoria y vínculos directos existentes | Confirmar que el inventario no cambia |
| Ventas históricas, borradores, cotizaciones, ajustes y pendientes relacionados | Detectar referencias activas e impacto |
| Acción de pasada 1 y acción opcional de pasada 2 | Ejecución independiente y verificable |
| Motivo de bloqueo/selección manual, resultado y evento aplicado | Revisión y reanudación |

Si las variantes tienen distintos códigos de barras que deben seguir funcionando,
la variante actual solo tiene un campo barcode: no descartar uno sin resolver el
negocio. Evaluar alias como alcance aparte o mantener el caso fuera del lote.
No unir proveedores ni reemplazar costos de forma automática cuando difieren.
Dos tarifas no representan tres o más precios vigentes: esos grupos también
requieren decisión o quedan excluidos.

## Condiciones para cambiar receta a directo

Para el caso simple por piezas se requiere receta de un único componente,
cantidad atómica exactamente 1, venta unitaria y recurso en dimensión `count`
con factor atómico 1. Revisar equivalencia por cada unidad vendida; «una unidad»
visual no prueba equivalencia si hay conversiones o paquetes.

Además, R debe estar activo, tener balance y unidad válida, no estar vinculado
directamente a otra variante, y ser compatible con memoria/origen del resolver.
El resolver actual rechaza recursos originados para otra variante, selección
contraria a memoria y unidad incompatible. No modificar `origin_variant_id`
para saltarse esa validación ni insertar enlaces por SQL para evitar el comando.
Si el comando no representa la intención necesaria, ampliarlo y probarlo antes.

Inventariar también otras recetas que usan R. No implica borrarlas, pero sí
revisar la semántica de stock compartido y descartar una consolidación incorrecta.
Recursos o balances inconsistentes, casos medidos, recetas con factor distinto
de uno, múltiples componentes y vínculos ambiguos quedan fuera de conversión
automática a directo. Pueden conservar receta y recibir precio de oferta.

La identidad R debe seguir disponible para devoluciones/cancelaciones históricas
y ventas offline tardías. Un recurso con historia no se descarta por tener saldo
cero ni por retirar una variante. La política de descarte de recursos vacíos
no sirve para purgar este historial.

## Ejecución en server_sync

1. Implementar y verificar [[Plan de precio de oferta]] antes de consolidar.
   Preparar un entorno aislado, sin credenciales ni direcciones de producción:
   restaurar SQLite y PostgreSQL de ensayo o reconstruir servidor desde eventos
   si se dispone del historial completo. Nunca conectar una copia de ensayo al
   servidor real con identidad de dispositivo duplicada.
2. Inventariar todas las terminales y sus versiones. Establecer una ventana
   corta sin ediciones/ventas para los artículos afectados, drenar push/pull de
   todas las terminales y resolver conflictos. Una terminal desconectada no se
   considera drenada; posponer sus artículos o mantenerla fuera hasta actualizar
   y reconciliar. No afirmar convergencia desde un único SQLite.
3. Revisar borradores abiertos con variantes retiradas: cerrarlos, cobrarlos
   antes del corte o recapturarlos con revisión humana. El comando de confirmar
   rechaza variantes inactivas y detecta cambios de configuración de consumo.
   Cotizaciones se revisan al reutilizarse; no reescribir documentos históricos.
4. Capturar respaldo consistente de PostgreSQL y SQLite, además de configuración
   relevante de cada terminal. Congelar manifiesto sobre las bases reconciliadas.
5. Ejecutar primero un piloto pequeño. Por producto, el mismo evento debe
   incluir oferta, resto del snapshot conservado y retiro de variantes. No hacer
   primero una baja que deje la oferta sin guardar. Usar `producto_actualizado`
   y el flujo de comandos/validación, con base esperada vigente.
6. En la segunda pasada, cambiar receta a directo en otro evento por producto,
   referenciando R existente. Prohibir existencias iniciales y movimientos de
   stock en este cambio. Mantener la memoria durable según contrato actual.
7. Esperar aceptación remota, verificar proyección oficial y pull en otra
   terminal antes de ampliar. Distinguir aplicado local / pendiente / aceptado /
   conflicto / bloqueado. Un guardado local optimista no equivale a migración
   remota terminada.
8. Procesar lotes acotados con diario durable. Reintentar la misma identidad de
   operación/evento, no volver a generar eventos ante un timeout. Un producto
   cambiado desde la revisión se bloquea y se vuelve a revisar; no recalcular
   automáticamente la intención contra una base nueva.
9. Registrar éxito parcial: el sistema garantiza atomicidad por evento, no por
   catálogo completo. Pausar ante el primer tipo de anomalía no previsto;
   conservar los productos ya aceptados y el detalle exacto de los restantes.

Existe edición masiva con `batch_id`, identidad por producto, base y diario;
puede reutilizarse su patrón, pero su formato actual no cubre oferta, retiro de
variantes y cambio de receta. El CSV actual tampoco representa esta consolidación.
Preparar una herramienta/comando específico o extender el flujo formalmente;
no prometer que una importación CSV de precios resuelve toda la migración.

Las ventas ya confirmadas pero enviadas tarde requieren prueba explícita: el
servidor consulta la configuración histórica y conserva variantes retiradas,
pero hay que verificar el recorrido completo con precios nuevos y R conservado.
Un borrador antiguo sin confirmar es un caso distinto y puede necesitar recaptura.

## Verificaciones y evidencia de salida

- Conteos y hashes normalizados de ventas confirmadas, líneas históricas,
  pagos, créditos, movimientos y eventos previos idénticos antes/después.
  Se permiten solo nuevos eventos de la operación y metadatos esperados;
  no exigir hash del archivo completo, que necesariamente cambia.
- Totales históricos, pagos por método y márgenes históricos iguales.
- Por cada R: mismo ID, saldo y movimientos. Ninguna entrada/ajuste nuevo por
  la consolidación; no compensar accidentalmente stock con otro movimiento.
- Variante conservada con normal/oferta correctos; retiradas inactivas y aún
  referenciables. No actualizar `sale_items.variant_id` histórico.
- Integridad SQLite/PostgreSQL, restricciones de nombres/orden activos y vínculo
  directo único válidos. Proveedores y códigos conservados según manifiesto.
- Ensayo de venta normal, oferta, producto sin oferta, cobro, devolución de una
  venta anterior, cancelación, venta offline tardía y borrador anterior al corte.
- Otra terminal y un dispositivo inicializado desde cero reconstruyen el estado
  esperado mediante eventos; no dependen de parches SQL sobre una proyección.
- Reiniciar y restaurar respaldo no dispara reset ni pierde información.
- Segunda ejecución del lote completado no agrega eventos ni altera saldos.
- Informe final por producto con eventos aceptados, bloqueos y comprobaciones.

## Recuperación

Antes de publicar eventos y sin actividad posterior, una copia local de ensayo
se restaura desde su respaldo. En producción sincronizada no restaurar una
terminal aislada para deshacer cambios que el servidor ya aceptó: pull los
reaplicaría y los checkpoints podrían quedar inconsistentes.

Después de aceptación, usar cambios compensatorios auditables basados en el
estado vigente y en el manifiesto. Probar expresamente cómo reactivar una
variante retirada conservando su UUID; no asumir que la API actual ya lo permite.
Hasta verificar esa ruta, el lote no está listo para producción. Ventas nuevas
con oferta no se borran ni se recalculan al revertir catálogo.

Una restauración total solo sería una recuperación coordinada de servidor y
terminales, durante parada y con conciliación de toda actividad posterior.
No prometer «cero impacto» ni pérdida cero mediante un simple reemplazo SQLite.

## Entregables al recibir la base

1. Diagnóstico en solo lectura y mapa de candidatos con casos ambiguos.
2. Manifiesto revisable con precios, IDs, recetas y acciones antes/después.
3. Herramienta idempotente de simulación/aplicación, adaptada al esquema real y
   al flujo de eventos; no un SQL genérico que altere solo proyecciones.
4. Ensayo reproducible, reporte de invariantes y tiempos medidos para estimar
   la ventana de producción, más procedimiento de recuperación verificado.
5. Ejecución controlada según alcance acordado. La base real y el servidor no
   se modificaron como parte de esta planificación.

## Fuentes de implementación revisadas

Mismos HEAD y proyectos que [[Plan de precio de oferta]]. En Flutter:

- `lib/application/commands/articulos/inventory_resource_resolver.dart`: validación de selección, memoria, unidad y origen.
- `lib/application/commands/articulos/crear_articulo_variante_command.dart`: selección explícita de recurso existente.
- `lib/data/local/drift/tables/product_variants.dart`, `inventory_items.dart`, `recipe_components.dart`: FKs, unicidad y unidades de consumo.
- `lib/data/local/drift/daos/producto_dao.dart`: conservación de identidades históricas.
- `lib/data/local/backup/database_snapshot_service.dart`: snapshot consistente.
- `lib/application/sync/payloads/sale_adjustment_stock.dart`: devolución referenciada al recurso y movimiento original.

En NestJS: `src/sync/producto-event.handler.ts` conserva retiradas como inactivas;
`src/sync/venta-event.handler.ts` valida consumo contra evento histórico. Estas
lecturas sustentan el plan; no sustituyen la prueba con registros de producción.
