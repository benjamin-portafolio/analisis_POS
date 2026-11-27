---
tipo: contrato_funcional_tecnico
revision: 1
actualizado: 2026-11-19
---

# Contrato S1: pedidos y recepciones a proveedores

Este contrato fija el modelo y el formato v1. S1 no registra eventos en los
procesadores, ni incorpora comandos, handlers, pantallas, CSV o sugerencias.
Los cinco parsers existen en `application/sync/payloads/supplier_*` de Flutter
y `src/sync/payloads/supplier-*` de NestJS. El sobre `SyncEvent` sigue heterogéneo.

## Configuración y compatibilidad

`current_supplier_id` y `target_stock_atomic` pertenecen a la variante. Son
nullable y no cambian mínimo, cotización, precio de venta, costo ni inventario.
El objetivo es entero seguro 0..9007199254740991; cero es una configuración
válida, null excluye sugerencias. No exigir objetivo >= mínimo: advertir en S2.
No seleccionar proveedor automáticamente.

`SupplierReplenishmentPatch` conserva presencia por campo: omisión = conservar,
null explícito = retirar, valor = establecer. `toJson` omite lo desconocido.
Un snapshot legado nunca acredita que un campo conocido deba borrarse.
La integración en producto, undo, conflictos, CSV y edición pertenece a S2;
ningún escritor nuevo se habilita en S1. Los reemplazos de proveedores intervenidos conservan la selección si su
pareja sigue existiendo y rechazan retirarla sin decisión explícita previa.
La conservación en todas las rutas de snapshots/undo/conflictos se debe
acreditar en S2 antes de habilitar los escritores nuevos.

## Estados y transiciones

| Origen | Destino permitido | Condición |
|---|---|---|
| draft | draft | Guardado de intención editable; no reserva stock ni pendiente |
| draft | confirmed | Revisión explícita; congela proveedor, partidas y precios |
| draft | cancelled | Descartar; conservar trazabilidad |
| confirmed | partial | Recepción positiva y queda pendiente |
| confirmed | received | Recepción cubre todo, sin faltantes cerrados |
| confirmed | closed | Cierre explícito de remanente |
| confirmed | cancelled | Cero recepciones; nunca revierte inventario |
| partial | partial / received / closed | Nueva recepción o cierre explícito; no cancelar |
| received / closed / cancelled | ninguno | Terminal; no reabrir ni editar documentos en este alcance |

Recepción confirmada es inmutable. Las correcciones/devoluciones de compra
quedan fuera. Un pedido parcial no pasa a cancelled para simular devolución.
`received` exige todas las partidas cubiertas por cantidades recibidas;
si se cerró algún faltante, el terminal es `closed`. Cerrar no es recibir.

Por partida: recibido = suma de recepciones confirmadas;
pendiente = max(0, quantity_atomic − recibido − closed_quantity_atomic).
El acumulado recibido se deriva de partidas de recepción; no hay contador
editable adicional. El faltante cerrado es 0..max(0, pedido − recibido),
solo puede aumentar al cerrar y nunca se convierte en movimiento.

Confirmar pedido no modifica inventario. Recepcionar suma al saldo vigente:
3 iniciales − venta 2 + recepción 4 = 5. Nunca escribir el objetivo como saldo.
Sugerencias futuras restan todos los pendientes abiertos de la variante, incluso
los de otro proveedor; borradores y terminales no reservan.

## Identidad y snapshots

Pedido/recepción, partida, evento y movimiento usan UUID v4 estables, generados
antes del intento de escritura. Reordenar conserva ID. Se admite una partida
por variante y pedido; posición 0..49, única por pedido. Cambiar la variante de
una partida exige otra identidad; no reutilizarla para otro producto.

Pedido: proveedor UUID + nombre y teléfono capturados, moneda ISO de tres letras
mayúsculas, fecha UTC ms y notas opcionales. No consultar el nombre vigente al
reimprimir. Partida: variante UUID, recurso UUID, unidad UUID, dimensión,
nombre de producto/variante, código/símbolo de unidad, factor atómico, cantidad
de referencia, cantidad pedida, precio e importe estimados. No usar floats.
La unidad y el recurso se conservan aunque cambie el catálogo.

La recepción referencia pedido/partida originales; no añade variantes ajenas.
Sus cantidades y precios reales quedan separados. Moneda y snapshots de
interpretación se heredan del pedido inmutable; la referencia de precio del
payload de recepción debe coincidir con su partida original. No actualizar
cotización, costo estándar o venta al recibir. No sumar masa, volumen y piezas
en un total físico común.

Antes de recibir, S4 validará actividad, seguimiento directo, vínculo exacto
variante/recurso, unidad/dimensión y factor vigentes frente al snapshot. Si no
coinciden se bloquea y exige resolución; nunca redirigir al recurso nuevo.
El exceso exige `overage_acknowledged=true` en esa partida y revisión explícita.
Un cero en el formulario significa omitir partida: los contratos confirmados
solo admiten cantidades positivas y rechazan una recepción sin partidas.

## Dinero, cantidades y límites

Cantidad y referencia: enteros 1..9007199254740991; precios:
0..9007199254740991. Solo objetivo/cierre admiten cero. Dimensiones permitidas:
count, mass, volume. En count, factor y referencia = 1; en medidas, factor y
referencia son enteros positivos del snapshot. El futuro handler debe cotejar
unidad/factor con el catálogo, no aceptar equivalencias implícitas de cajas.

Importe de línea = round_half_up(precio_minor × cantidad_atomic / referencia).
Se usan intermediarios BigInt y el redondeo existente del POS:
`MeasuredSaleCalculator.totalMinor` (adaptación explícita para precio cero) y
`rounded` de `venta-confirmada.payload.ts`. Ejemplo 3501 × 750 / 1000 = 2626;
3501 × 500 / 1000 = 1751. Redondear cada línea y sumar sus enteros; no redondear
un promedio ni un total flotante. Rechazar overflow de línea o total.

Precio estimado desconocido = null, e importe de línea null. Si alguna partida
no tiene precio, el total estimado es null: no presentar suma incompleta como
importe completo. Se permite confirmar pedido con esa incertidumbre explícita.
Recepción exige precio real conocido, incluido cero, e importe exacto.

Máximo 50 partidas por pedido/evento/recepción/cierre. Límite adicional de
payload JSON UTF-8: 81920 bytes, incluidos campos desconocidos. Nombres hasta
160 caracteres Unicode, teléfono 80, código/símbolo 16, notas 1000. Se rechazan
textos vacíos o con espacios exteriores; S2/S3 normalizan antes de construir.
El transporte ordinario vigente usa 100 KiB: en S3/S4 enviar este evento solo
en su lote y comprobar también tamaño del sobre; no concatenar varios pedidos
máximos en un request. Se ensaya parser HTTP real con 50 partidas, no se afirma
aún rendimiento de UI/tickets ni transporte de comandos todavía inexistentes.

## Eventos, referencias y atomicidad futura

Todos usan `aggregate_type=supplier_order`, `aggregate_id=order_id`,
`contract_version=1`, `occurred_at_ms` y bases del sobre vigente.

| event_type | Contrato | Contenido |
|---|---|---|
| supplier_order_draft_saved | SupplierOrderDraftSavedPayload | Documento completo; base_event_id null solo para creación |
| supplier_order_confirmed | SupplierOrderConfirmedPayload | Documento completo congelado; base_event_id requerido |
| supplier_order_cancelled | SupplierOrderCancelledPayload | Pedido, base y fecha; cero stock |
| supplier_order_closed | SupplierOrderClosedPayload | Pedido, base, fecha y faltantes positivos por partida |
| supplier_receipt_confirmed | SupplierReceiptConfirmedPayload | Pedido, base, receipt_id, fecha, partidas positivas, movimientos y total real |

La base del pedido serializa todos sus hijos, incluidas recepciones. Antes de
mutar: lock de pedido PostgreSQL / transacción escritora SQLite, cotejo exacto de
last_event_id, versión y base_server_sequence cuando exista. Dos recepciones
con la misma base no se fusionan silenciosamente: una debe revalidarse mediante
el mecanismo vigente de conflictos. El reloj informado no arbitra concurrencia.

En S3/S4 declarar y validar LocalEventRef en ambos modos: `supplier_order`
affects; `supplier` uses; `product` y `product_variant` uses para identidad y
configuración; `unit` uses. Recepción añade `supplier_receipt` affects,
`inventory_item` affects y `inventory_movement` affects por ID estable; revisar
estos tipos con el registro/preflight al habilitar el receptor. No inventar un
segundo evento de entrada por cada movimiento.

Una recepción será UN evento y UNA transacción que persiste documento/hijos,
movimientos positivos, incrementos de balances y estado/base del pedido. Un fallo
en cualquier partida revierte todo. No se implementa esa aplicación en S1.

`receipt_id`, `event_id` y cada `movement_id` son únicos. El handler calculará
`intent_hash` SHA-256 sobre JSON canónico ordenado del contrato `toJson()`;
excluir secuencia del servidor/reintentos, mantener IDs y toda intención. La
misma identidad y hash retorna el resultado original antes de revisar una base
ya consumida. Misma identidad con contenido diferente se rechaza; no regenerar
IDs en doble toque/reintento. No afirmar idempotencia funcional por la sola FK.

En rechazo remoto, reconciliar operación completa usando conflictos/efectos
vigentes. No restaurar un balance absoluto de undo si hubo ventas o sucesores.
La prueba 3−2+4, undo tardío y concurrencia de clientes pertenecen a S4.
Dos pedidos distintos offline pueden solaparse: no hay exclusividad global.

Standalone: delivery_status=not_required, cero event_refs persistidos, cero
push/pull/preflight/health/WebSocket. Server_sync persiste refs para dependencias
y conflictos. No promover historia standalone a pendiente al migrar/restaurar.

## Esquema, integridad y migraciones

Cabeceras usan CommonFields / SyncProjectionEntity. Hijos no tienen versión
independiente: el pedido gobierna su concurrencia y trazabilidad. FK RESTRICT
retiene proveedor, variante, recurso, unidad y documentos históricos. Las FK
compuestas de recepción garantizan que cabecera y partida sean del mismo pedido.
Movimiento único impide asociar una entrada a dos recepciones. Los importes
cruzados, sumas y transiciones se validarán en el handler atómico, no se presentan
como restricciones SQL ya implementadas.

Proveedor actual: SQLite usa triggers simétricos sobre variante y pareja;
PostgreSQL añade FK compuesta diferible para impedir carreras entre sesiones,
además de triggers inmediatos equivalentes. Orden obligatorio: crear variante
sin selección → insertar pareja → seleccionar. Reemplazo dentro de transacción:
comprobar si la selección sobrevive → quitar selección → reemplazar parejas →
restaurar selección. Fallo revierte todo; retirar selección exige intención
explícita en S2. Borrados físicos de documentos relacionados quedan restringidos.

Índices: pedido por proveedor/estado/fecha; partida por variante/pedido y claves
únicas pedido/posición, pedido/variante; recepción por pedido/fecha y evento
único; partida recibida por partida original/recepción y movimiento único.
Las nuevas consultas de S3 deberán verificar estos planes sin N+1.

SQLite: versión real anterior 10; destino 11. Registro por DDL completo de
creación y migración, no por versión o columnas aisladas. Se admiten v8, v9 y
v10 acreditadas; una transacción conserva filas, secuencias, refs, entrega,
ventas y saldos. Huella desconocida conserva archivo y sidecars. Restore usa
staging, validación física y reemplazo con diario existentes. No reset.

PostgreSQL: `CreateSupplierOrders1795046400000`, ejecución transaccional por
TypeORM, sin arranque automático; downgrade destructivo rechazado. No ejecutar
con recuperación activa. Extiende gates y huella del servidor sin alterar datos
de negocio. La migración histórica de recuperación congela su inventario previo
para poder ejecutarse antes de existir las tablas nuevas.

## Conservación y frontera de recuperación

Backup/restore físico conserva columnas, cuatro tablas y relaciones completas,
probado con archivos privados en ambos modos. Los triggers de data_revision
incluyen documentos nuevos: no puede sustituirse el origen tras cambios ocultos.

La recuperación lógica v1 tiene mapeo/validación cerrados. Se acreditan las tres
huellas físicas v11 sin configuración/documentos nuevos; las huellas v10 siguen
admitidas. Si hay configuración nueva o documentos, el diagnóstico/receptor
rechaza explícitamente, antes de perderlos por un mapeo que no los reconoce.
No se afirma recuperación lógica, bootstrap o replay de pedidos en S1.
S2 debe ampliar el contrato lógico y probar ida/vuelta de configuración antes
de habilitar escritores. S3/S4/S6 deben incorporar validadores semánticos,
procedencia, referencias e inversa de documentos al habilitar sus eventos.
Este bloqueo es conservación explícita, no una recuperación verificada.

Ver [[Estado y continuidad]] y evidencia S1 para ejecuciones y limitaciones.
