---
tipo: contrato_funcional_tecnico
revision: 1
actualizado: 2026-11-20
---

# Contrato S5: recepción pública, historial y tickets

Continúa [[Contrato S1]], [[Contrato S2]], [[Contrato S3]] y [[Contrato S4]].
Evidencia: [[Evidencia/sesion-5-2026-11-20/README]]. No cambia estructura,
SQLite v11, DDL PostgreSQL, formato de eventos ni reglas por modo.

## Lectura y navegación

Gestión de inventario → Pedidos a proveedores → Pendientes de recibir → Detalle
→ Recibir mercancía. Los mismos accesos desde proveedor e informe mantienen
el módulo común. El editor de borrador enlaza al detalle una vez confirmado;
las operaciones terminales se consultan en Historial.

`SupplierOrderReader` expone detalle puntual y observable. Su adaptador reutiliza
`DriftSupplierOrderRepository`; una transacción de lectura reúne pedido congelado,
recepciones y eventos tipados, cantidades recibidas/cerradas, saldos, estado de
entrega y errores. Recibir no depende de una cotización nueva para mostrar el
precio histórico. La consulta de candidatos sirve para acreditar la base vigente,
no para sustituir snapshots. No hay escrituras de negocio desde widgets.

El detalle separa cantidades pedidas, recibidas, cerradas y pendientes por partida,
importe original estimado, importe de cada recepción y acumulado. Las recepciones
se ordenan por secuencia causal local de sus eventos; replay conserva ese orden.
No ofrece edición ni borrado de recibos confirmados.

## Captura, revisión e identidad

La captura precarga remanente y precio del pedido. «Llegó conforme» abre la misma
captura directamente en revisión; nunca modifica existencias sin confirmación.
Se editan únicamente cantidad recibida y precio real, con errores junto a cada
partida. No existe selector de productos ajenos. Precio desconocido permanece
vacío; cero recibido no genera movimiento y todo cero se rechaza.

La revisión muestra pedido/recibido anterior/pendiente, esta entrada, saldo vigente
+ entrada = saldo previsto, precio por referencia/unidad e importe real. Suma
solo dinero; no suma kg, piezas y litros como total físico. Cada exceso requiere
su propio reconocimiento explícito, renovado al revisar otra base.

Antes de confirmar se coteja la lectura completa. Como prerrequisito indispensable,
`ConfirmSupplierReceiptCommand` admite una base de catálogo/saldo revisada, que
`SupplierOrderCommandService.receive` vuelve a cotejar **dentro de su transacción**,
después de recuperar un resultado ya aplicado y antes de escribir. Evita la carrera
entre lectura de la UI y append/apply, sin cambiar payload ni handler S4. Los
llamadores de núcleo previos conservan compatibilidad; el recorrido público siempre
proporciona esa base. La base del pedido sigue cotejándose por el contrato S4.

Cambiar la base conserva cantidad/precio, sale de confirmación y exige revisar de
nuevo. El comando reserva event_id/receipt_id/movement_id antes de enviarse; un error
conserva el mismo intento. Reintentar devuelve el resultado original incluso si
la respuesta inicial se perdió después del COMMIT. Doble toque y salida durante
la confirmación quedan bloqueados. Consultar resultado permite liberar la edición
solo cuando no hay evento persistido para esa identidad.

La captura sin confirmar vive en la ruta y **no es un borrador persistido**.
Volver desde revisión conserva texto. Salir requiere descarte explícito, con aviso
de que cerrar/reabrir la aplicación no recupera este formulario. Tras confirmar,
el resultado se recupera por repositorio/evento y en historial al reabrir SQLite;
abrir el detalle nunca vuelve a ejecutar la recepción.

## Parciales, conflictos y documentos

Una recepción parcial deja remanente observable y permite recibir otra vez.
Cerrar faltantes muestra todas las cantidades que dejan de esperarse y ejecuta
`CloseSupplierOrderCommand`; cancelar se ofrece solo sin recepciones. Ambos usan
la base mostrada y no escriben inventario desde presentación.

Se distinguen guardado local/not_required, pendiente, aceptación remota y conflicto/
rechazo. La inversa S4 retira el recibo perdedor; el intento y motivo permanecen.
«Revisar intención rechazada» copia explícitamente cantidades/precios a una nueva
captura sobre la base vigente, sin reenviar el evento rechazado, aceptar sus excesos
ni reutilizar sus IDs. Esa captura todavía requiere revisión y confirmación.

`SupplierDocumentTicket` adapta snapshots a `TicketDocument`. El pedido usa precio
estimado congelado. El recibo usa cantidades/precios reales, referencia histórica,
importe del pedido, esta recepción y acumulado causal hasta ese documento; una
recepción posterior no reescribe ese acumulado. Se identifica proveedor, moneda,
fecha y UUID completo, sin inventar folios. El ticket informa el estado de entrega
al abrirlo; una aplicación pendiente no se acredita como aceptación remota.

`SupplierDocumentScreen` fija el documento seleccionado y copia los bytes para
compartir. Reutiliza `TicketImageGenerator`, SharePlus y `TicketPrintAction` con
perfiles/gateways existentes; no agrega drivers. Generar, cancelar selector,
compartir, reintentar o reimprimir no emite eventos de negocio ni acredita entrega
al proveedor. Una invalidación observable del recibo mientras la vista previa
está abierta muestra aviso y bloquea nuevos envíos; no sustituye silenciosamente
la imagen seleccionada. Los errores de generación/compartir permiten reintento.

Standalone sigue declarando/validando referencias, not_required y cero event_refs;
no se agregan transportes ni consultas de capacidad/red. Server_sync reutiliza el
núcleo y los gates S4. No se promueve historia standalone a sincronización.
