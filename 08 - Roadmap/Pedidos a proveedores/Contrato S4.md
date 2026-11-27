---
tipo: contrato_funcional_tecnico
revision: 1
actualizado: 2026-11-20
---

# Contrato S4: recepción atómica y cierre de faltantes

Continúa [[Contrato S1]], [[Contrato S2]] y [[Contrato S3]]. Evidencia:
[[Evidencia/sesion-4-2026-11-19/README]]. La sesión empezó el 19 y continuó el
20 de noviembre. Este núcleo no publica pantallas de recepción ni tickets.

## Contratos e identidad

Se mantienen los formatos v1 S1, máximo 50 partidas y 80 KiB. No cambia DDL,
versión SQLite 11 ni migración PostgreSQL S1. `SupplierOrderCommandService.receive`
recibe `ConfirmSupplierReceiptCommand` con payload tipado; `closeRemainder` recibe
`CloseSupplierOrderCommand`. El llamador reserva event_id, receipt_id y movement_id
antes de confirmar y conserva el comando para recuperar/reintentar el intento.

`ConfirmSupplierReceiptCommand.capture` acepta `SupplierReceiptInputLine` con
cantidad cero o positiva, valida todas las entradas y omite las de cero antes de
construir el contrato S1, que solo admite cantidades positivas. Todo cero rechaza;
IDs repetidos y más de 50 líneas de captura rechazan, incluso antes de filtrar.
No se relaja el parser de eventos ni se crea un movimiento cero.

La partida recibida tiene `id = movement_id` en su propia tabla: identidad estable
sin añadir un campo al wire S1. La referencia original del precio se coteja contra
la partida congelada del pedido. Proveedor, moneda, nombres, variante, recurso,
unidad, dimensión, factor y referencia históricos se interpretan mediante ese
pedido inmutable. Los precios reales e importes están en recepción/partidas;
`overage_acknowledged` permanece en el evento tipado conservado, disponible para
la revisión histórica S5. No se pierde al recuperar/bootstrap.

`intent_hash` es SHA-256 UTF-8 de JSON del `toJson()` con claves de objetos ordenadas
recursivamente; el orden de arrays se conserva. Coincide en Dart/TypeScript.
Mismo event_id/intención devuelve el resultado ya guardado antes de exigir una
base consumida. Otra intención o receipt_id ocupado se rechaza. Un intento en
conflicto/rechazado conserva su identidad e historia; no se reenvía como nuevo.
Reaplicar una recepción anterior a otra recepción tampoco suma stock de nuevo.

## Transacción, estado y stock

Evento único `supplier_receipt_confirmed`, aggregate_type supplier_order. Dentro
de la transacción existente de append/apply o recepción HTTP se aplican juntos:
recepción, partidas, movimientos stock_receipt positivos, balances y versión/estado
del pedido. No se emiten eventos adicionales de movimiento. Un error de almacenamiento
en la segunda partida revierte también todos los efectos de la primera.

PostgreSQL mantiene lock por identidad de evento, advisory lock/pessimistic write
por pedido y lock de identidad de recepción; bloquea los balances en orden de recurso
y acredita el catálogo con locks compartidos. SQLite usa la transacción escritora
existente, incluida la comprobación de base y de intentos anteriores. Base_event_id,
versión y secuencia conocida gobiernan la recepción completa, no cada hijo.

La entrada suma al saldo vigente y disponible, con aritmética exacta y rango seguro.
Reutiliza libro mayor, constraints y clasificación de inventario existentes. Como
el consumo de venta, modifica balance sin avanzar la versión de configuración del
recurso. El precio real es documental: total_cost_minor queda null; no cambia
precio de venta, costo estándar, cotización, objetivo ni proveedor actual.

Solo confirmed/partial admiten recepción. Se valida que cada partida pertenezca al
pedido, que no esté cerrada, recurso/vínculo directo, pareja de proveedor, actividad,
unidad/dimensión/factor y referencia. Un recurso cambiado no redirige la entrada.
El acumulado recibido se deriva de partidas persistidas en la misma transacción;
se mantiene separado de lo pedido y no supera el rango seguro. Superar lo pedido
exige overage_acknowledged=true. Todo cubierto pasa a received; si queda pendiente,
a partial. Las recepciones confirmadas no tienen comandos de edición o borrado.

`SupplierOrderClosedPayload` acredita exactamente **todo** el remanente positivo de
un pedido partial. Conserva recibido y closed_quantity_atomic por partida; cambia a
closed, libera pendientes/sugerencias y no escribe inventario. No admite recibir
después. La cancelación existente queda reservada a pedidos sin recepciones.
Esta concreción no cambia la forma del contrato S1.

## Sincronización, restauración y conservación

Se amplía el registro de operaciones S3 con recepción/cierre. Declara y valida refs
supplier_order affects y supplier uses; recibir añade supplier_receipt affects,
product/product_variant/unit uses, inventory_item/inventory_movement affects.
Solo server_sync persiste event_refs y exige capacidad supplier_receipts_v1 del
endpoint antes de escribir y nuevamente al hacer push. Usa los mecanismos existentes
de request individual por pedido, dependencias, preflight/pull ordenado, echo,
revalidación y restauración inversa; no introduce protocolo de transporte.

Standalone omite consulta de capacidades/red, mantiene not_required/cero event_refs.
No se promueve historia standalone a pendiente. Backup físico conserva ambos modos;
la recuperación lógica sigue exigiendo procedencia oficial, sin acreditar importación
de historia standalone.

Un rechazo restaura primero sucesores dependientes del pedido en orden inverso.
Luego retira el documento/partidas/movimientos de la recepción perdedora y **resta
solo su delta del saldo vigente**. Conserva ventas y operaciones independientes,
aunque resulte saldo negativo. No instala un saldo absoluto antiguo. Si el último
movimiento era esa recepción, recupera procedencia del último hecho superviviente;
un recurso sin movimientos vuelve a su alta. La transacción agrupa toda la inversa.
Los eventos fallidos siguen auditables y observables con motivo. No se convierten
automáticamente en borradores de compra ni se reintentan con IDs nuevos; la revisión
pública de una nueva recepción pertenece a S5.

Echo acredita cabecera de recepción, movimientos y saldo que aún tenga ese evento
como último, sin reaplicar negocio ni sobrescribir sucesores. Una tercera terminal
reconstruye documentos y stock por pull ordenado.

Recuperación lógica añade columnas/claves cerradas de ambas tablas de recepción,
parsers y dependencias, referencias, procedencia, validación semántica contra toda
la cadena y movimientos, publicación, bootstrap, comparación y binder. El bloqueo
S1/S3 se sustituye por validadores; un snapshot adulterado sigue rechazándose.
La publicación/instalación coloca recibos después de sus movimientos para respetar
FK. La ida/vuelta real conserva recepción parcial y cierre con ventas/crédito/caja.

El esquema operativo no fue migrado ni se usaron resets. Se conservan capturas ER
S1; --check valida su concordancia. Ensayos y límites exactos están en la evidencia.
