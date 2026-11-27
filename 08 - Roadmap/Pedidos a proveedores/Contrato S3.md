---
tipo: contrato_funcional_tecnico
revision: 1
actualizado: 2026-11-19
---

# Contrato S3: sugerencias y pedidos sin movimientos

Complementa [[Contrato S1]] y [[Contrato S2]]. Evidencia y límites:
[[Evidencia/sesion-3-2026-11-19/README]]. No habilita recepción, cierre de
faltantes, tickets, impresión o compartir. No instala migraciones operativas.

## Lectura observable

`SupplierOrderRepository` entrega candidatos, configuración incompleta,
resúmenes e intentos fallidos como modelos de dominio; Drift permanece en data.
`DriftSupplierOrderStore.candidates` utiliza dos consultas agrupadas: catálogo
por pareja elegible y pendientes por partida con recepciones agregadas. No hay
una consulta por variante/proveedor. Los observables invalidan con cambios de
catálogo, balance, pedidos y recepciones.

Cantidad sugerida = `max(0, objetivo − saldo vigente − pendiente abierto)`.
El pendiente resta cantidades recibidas y cerradas de todos los proveedores;
solo estados confirmed/partial. No reserva borradores ni documentos terminales.
Se usan átomos enteros y BigInt para las operaciones agregadas; fuera de rango
se informa error, nunca se redondea o trunca una cantidad para enviarla.

Exige producto, variante, proveedor, recurso y unidad activos, vínculo directo,
sin receta, dimensión compatible y pareja cotizada válida. La unidad del recurso
puede diferir de la unidad comercial medida si comparten dimensión; la referencia
de precio es la cantidad atómica contractual del producto. Null de objetivo no
propone; cero es válido. Seguimiento desactivado conserva configuración dormida.
El listado de configuración incompleta permite abrir el editor existente.

## Escritura e identidades

`SaveSupplierOrderCommand`, `CancelSupplierOrderCommand` y
`RecoverSupplierOrderCommand` se procesan con `SupplierOrderCommandService`.
La UI no escribe Drift. Comando → payload tipado v1 → evento → handler →
proyección → repositorio observable. La operación local exige un almacén
transaccional: lectura, cotejo y append/apply comparten SQLite.

Los tres eventos habilitados son `supplier_order_draft_saved`,
`supplier_order_confirmed` y `supplier_order_cancelled`. Se reutilizan tablas,
parsers y límites S1: 1–50 partidas, 80 KiB de payload, enteros seguros,
precios desconocidos/cero e importe round_half_up por referencia. No cambia
SQLite v11 ni el DDL PostgreSQL S1.

El llamador fija event_id, order_id y los IDs de partida antes del intento.
Reintentar el mismo comando devuelve el resultado original; otra intención con
el mismo event_id se rechaza. Cambiar variante requiere otro ID de partida.
También se consulta el historial para impedir reutilizar una identidad retirada
para otra variante o pedido. Una base de pedido gobierna todos sus hijos.

Creación: base_event_id null, versión 1 y sin base oficial. Guardados siguientes,
confirmación y cancelación cotejan last_event_id/version; NestJS toma lock del
pedido y el lock de identidad del evento dentro de su transacción. La secuencia
oficial del evento base resuelve dependencias locales sin exigir que una base
capturada offline ya tenga secuencia. Una base obsoleta produce conflicto visible.

Draft solo se edita como draft. Confirmar congela la intención documental completa:
proveedor, nombres/teléfono, partidas, cantidades, recurso/unidad/dimensión/factor,
referencia, cotización capturada, importe, moneda y notas. El handler revalida
actividad, relación y recurso/unidad; no sustituye precios por la cotización nueva.
Cambios posteriores del catálogo no reescriben pedidos confirmados.

Cancelled solo desde draft/confirmed y sin ninguna recepción. Conserva partidas
e historia y libera pendiente; estados partial/received/closed no se cancelan.
La consulta de recepciones protege documentos ya existentes, sin implementar
el escritor de recepción de S4. No se crean balances ni movimientos en S3.

## Preparación y revisión

Gestión de inventario → Pedidos a proveedores abre sugerencias agrupadas por
proveedor actual, borradores, pendientes e historial. El proveedor y el informe
de existencias restantes ofrecen accesos al mismo módulo. No se publican
botones de funcionalidades futuras.

Preparar persiste el borrador antes de abrirlo. Editar permite cambiar cantidad,
precio (vacío desconocido/cero explícito) y notas, quitar partidas conservando
al menos una, y agregar variantes elegibles del mismo proveedor aunque no tengan
objetivo. Muestra cantidades en unidad y precio por su referencia; total null
se presenta como estimación desconocida. No suma dimensiones diferentes.

Buscar/filtrar no descarta documentos; volver desde una captura modificada intenta
guardarla. Un fallo conserva la captura y hace visible la causa. Tras reabrir,
la proyección persistida recupera notas, partidas e identidades.

La revisión compara una base explícita por partida (eventos de catálogo/recurso/
proveedor, unidades/referencia, cotización, proveedor actual, objetivo, saldo y
pendiente). Ante cambios muestra datos vigentes y conserva cantidades/precios.
Solo la acción explícita de revisión renueva esa base; el comando vuelve a
cotejarla dentro de la transacción antes de confirmar. El pedido también valida
su propia base. Recuperar una base de borrador conserva la captura para revisarla.

## Sincronización, conflictos y conservación

Declara refs de pedido affects, proveedor uses y, al guardar/confirmar,
producto/variante/recurso/unidad uses. Ambos modos declaran y validan referencias;
solo server_sync las persiste. Standalone conserva not_required y no consulta
capacidades ni ejecuta servicios remotos. No promueve historia local a pendiente.

Captura server_sync exige capacidad acreditada `supplier_orders_v1` del endpoint;
push la vuelve a comprobar. Cada request que contiene un pedido lleva un único
evento, dentro del sobre HTTP ordinario de 100 KiB. Espera eventos base y escritores
de catálogo referenciados; preflight con documentos exige pull ordenado para
obtener sus dependencias. Se registran handler, echo, revalidación, push, pull,
preparación del ganador oficial y restauración inversa de la cadena optimista.

Un rechazo restaura el documento completo, sin escribir inventario. Los intentos
permanecen auditables y visibles con su motivo. Recuperar intención es una acción
explícita: crea otro borrador con IDs nuevos, copia cantidades/precios/notas y
exige revisión antes de confirmar; no sobrescribe al ganador ni cancela pedidos.

Dos documentos independientes offline no tienen exclusividad global. Al conocer
más de un pedido abierto con pendiente de la misma variante, ambos muestran
advertencia de solapamiento. No se cancelan ni ajustan automáticamente.

Recuperación lógica amplía solo supplier_orders/supplier_order_items: columnas,
claves, contratos, procedencia, validación semántica de la cadena y snapshots,
publicación, referencias, bootstrap, comparación y binder. El servidor contrasta
proyecciones con historia tipada; snapshots adulterados se rechazan. Las familias
de recepción siguen bloqueadas hasta sus validadores de S4. Backup/restore físico
sigue usando conservación y staging existentes, sin reset.
