---
tipo: contrato_funcional
estado: implementado_verificado_con_limites_documentados
revision: 3
actualizado: 2026-10-29
---

# Contrato funcional: anulación y devolución

Reglas implementadas en sesiones 1–4 y verificadas integralmente en sesión 5.
[Resultados A01–A30/S01–S20, habilitación y límites](Evidencia/sesion-5-2026-10-29/Verificacion.md).
La redacción de propuesta de las reglas detalladas conserva el contrato de
origen; no añade funcionalidades fuera de esta revisión.

## Recorridos

1. Hoy → ⋮ de una venta → Anular por error → motivo, liquidación y resumen →
   Confirmar anulación → comprobante → regresar a Hoy.
2. Hoy → ⋮ → Registrar devolución → líneas y cantidades → destino de mercancía
   → liquidación y motivo → Confirmar devolución → comprobante → Hoy.
3. Desde el ticket existente se ofrecen los mismos recorridos y se consulta el
   historial vinculado. Solo documentos confirmados pueden originarlos.

Acciones previstas offline en standalone y server_sync. En server_sync se
aplican localmente y quedan pendientes de entrega; confirmación local no implica
aceptación del servidor. La compuerta temporal de implementación se retiró tras verificar la sesión 5.
Se exige compatibilidad conocida por endpoint; desconocida o incompatible
bloquea con causa visible también desde el servicio. Una observación compatible
permite captura offline hasta que una respuesta incompatible la revoque.

## Identidad, estado y concurrencia

No editar `venta_confirmada`, importes de pago originales ni documentos de
deuda. El ajuste es otro documento/evento auditable. Conservar fecha de venta,
fecha de operación, motivo normalizado obligatorio, usuario y dispositivo.
Estado comercial y estado de entrega son conceptos distintos.

Cada intención tiene operationId/eventId y fecha estables, conservados durante
reintentos, incluso tras reinicio cuando se recupera una intención pendiente.
Repetir mismo ID y contenido devuelve el resultado previo; otro contenido se
rechaza. Una nueva intención después de un éxito no puede duplicar anulación
ni exceder cantidades. Revisar idempotencia antes de exigir una base antigua.

Serializar ajustes por venta con revisión esperada y relectura transaccional.
Si otro formulario ya modificó la venta, pedir revisar el saldo restante.
No existe un camino UI que escriba Drift directamente.

## Anular por error

Anulación total y única, permitida si no hay devoluciones previas. Mantener la
venta visible como Anulada y permitir consultar el comprobante original.
Un error de captura se corrige anulando y creando una venta nueva.

Restituir exactamente los deltas originales de consumo, incluso receta,
porque se declara que la operación registrada no representa una venta real.
No recalcular con catálogo actual ni resucitar artículos desactivados. Un
recurso histórico desactivado conserva su identidad y admite la compensación
de saldo sin reactivarse para nuevas ventas.

Para un pago registrado por error que nunca se recibió, distinguir en la UI
«corregir cobro no recibido» de «dinero recibido y devuelto». Ambos revierten
el efecto contable registrado, pero el primero no afirma un reembolso físico.
Si el dinero sí se recibió y se conserva, no permitir declarar anulación
liquidada: debe devolverse antes de confirmar en esta revisión.

## Devolver mercancía

Permitir una o varias líneas, cantidades parciales y varias devoluciones hasta
agotar lo vendido. Rechazar cero, negativos, cantidades mayores al remanente,
líneas ajenas y devoluciones sobre venta anulada. Venta totalmente devuelta no
admite nuevas devoluciones. No se cancela un ajuste ya emitido en esta entrega.

El importe se calcula con el snapshot original. Para una línea de total T,
cantidad original Q y cantidad acumulada devuelta q, usar
`C(q) = redondeo_half_up(T*q/Q)`; el nuevo importe es `C(q_nuevo)-C(q_previo)`.
Usar BigInt para multiplicaciones y límites enteros seguros. Cuando q=Q se
restituye exactamente T. No usar precio actual ni redondear cada captura de
forma independiente. El contrato técnico debe cubrir deltas monetarios cero:
se puede devolver una cantidad válida cuyo incremento redondee a cero, sin
crear pagos o movimientos de caja de importe cero.

Destino por línea:

- **Reintegrar a existencias**: producto directo recuperable, con la cantidad
  correspondiente al consumo histórico; mismo cálculo acumulado para redondeo.
- **No reintegrable**: mercancía dañada, consumida u otro motivo registrado.
  No aumenta existencias y tampoco vuelve a descontarlas: ya salieron al vender.
- **Sin seguimiento**: conserva documento y liquidación, sin movimiento de stock.

Una devolución de producto elaborado no implica recuperar ingredientes. Para
consumo de receta, proponer por defecto «No reintegrable» y bloquear la
restitución automática de componentes en esta entrega. La anulación por error
sí revierte los consumos originales. Recuperaciones especiales de componentes
requieren otro contrato, no inventar rendimientos.

Las cantidades medidas se capturan con unidad y factor históricos. Una variante
o receta editada/desactivada después de vender no impide consultar ni devolver
el documento histórico. Distribuir entre destinos debe preservar el límite
global de cantidad y consumo restituido, sin exceder el original.

## Cobros, caja y crédito

| Caso | Regla propuesta |
| --- | --- |
| Efectivo | Registrar devolución o corrección por el importe neto, sin devolver recibido más cambio |
| Transferencia | Registrar método/referencia de devolución realizada; no ejecutar banco automáticamente |
| Crédito | Reducir el cargo efectivo de esa venta, preservando deuda original y abonos |
| Crédito con abonos | Recalcular FIFO sobre cargos netos; abonos liberados cubren otras deudas o quedan a favor |
| Saldo a favor | Mostrarlo; no emitir efectivo automático ni borrar el abono; su devolución queda fuera de alcance |

Para ventas pagadas, limitar la primera entrega al mismo método original. Sin
pagos mixtos, cambios de método ni saldos pendientes de reembolso. Confirmar una
devolución pagada requiere que el operador declare devolución realizada; si
cancela antes del commit, no se registra el documento.

Si corte de caja está habilitado, toda compensación de efectivo exige sesión
abierta actual en la terminal. Nunca insertar en una sesión cerrada ni cambiar
su evidencia: el ajuste posterior entra en el corte actual. Diferenciar salida
real y corrección de cobro no recibido en comprobante y movimientos. La segunda
compensa el ingreso ficticio; si ya se contó su faltante en un corte anterior,
advertir su efecto en la conciliación actual y no reescribir el faltante pasado.
Si caja está deshabilitada, conservar ajuste y dinero documentados sin movimiento
de cajón. Transferencia y reducción de crédito no crean salida de efectivo.

Evento, ajuste, líneas, movimientos de inventario/caja, reducción de cargo y
asignaciones FIFO se guardan en una transacción: todo o nada. No introducir un
registro financiero manual adicional que duplique la compensación.

## Consultas, fechas y beneficio

Hoy conserva las ventas del día con estado comercial y acceso a su historial.
Agregar resumen de operaciones del día para ajustes de ventas anteriores.
Propuesta temporal uniforme:

- Bruto: confirmaciones por fecha de venta.
- Anulaciones/devoluciones: importes por fecha de la operación compensatoria.
- Neto: bruto menos anulaciones menos devoluciones del período.
- Conteos separados de ventas, anulaciones y devoluciones. Una anulación del
  mismo día puede reducir el conteo de ventas vigentes, sin borrar el conteo bruto.

No descontar dos veces al excluir la original y restar además el ajuste. Para
ajustes de otro día no modificar silenciosamente el cierre monetario histórico.
Los filtros comerciales usan el método de la venta; caja usa el movimiento de
dinero actual. Crédito ajustado no se presenta como reembolso de efectivo.

Beneficio: anular revierte ingreso y costo histórico; una devolución revierte
ingreso y recupera costo solo sobre mercancía reintegrada. Para no reintegrables
el costo sigue reconocido. Con costo original desconocido conservar cobertura
parcial, sin sustituir por costo actual. Prorratear costo con regla acumulada.

## Reglas de eventos por modo

Command services declaran y validan LocalEventRef de venta, confirmación,
ajustes previos, líneas, recursos y efectos financieros pertinentes en ambos
modos. El bloqueo temporal de server_sync se ejecuta antes de append mientras no se
complete la integración. Una vez habilitado, guardar pending y event_refs, y
seguir las dependencias/ACK/conflictos de [[08 - Roadmap/Anulaciones y devoluciones/Modo servidor|Modo servidor]].
Standalone aplica localmente, conserva not_required y no persiste event_refs.
No inicia push, pull, preflight, health checks ni WebSocket. Nunca convertir
historial standalone en pendientes al cambiar de modo; seguir la política
existente de configuración y no habilitar cambios que el sistema ya rechace.
