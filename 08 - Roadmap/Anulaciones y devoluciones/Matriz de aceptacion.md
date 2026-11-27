---
tipo: matriz_aceptacion
estado: verificada_con_fallos_previos_ajenos
revision: 3
actualizado: 2026-10-29
---

# Casos de aceptación A01–A30 y S01–S20

A01–A30 verificados automáticamente en sesión 5 con SQLite temporal y UI cuando corresponde. A30 conserva tres fallos previos ajenos; no se declara suite global verde. Evidencia física y omisiones no se consideran aprobadas.

| ID | Caso | Resultado exigido | Estado sesión 5 | Evidencia ejecutada |
| --- | --- | --- | --- | --- |
| A01 | Anular efectivo recibido y devuelto | Documento original intacto; compensación por neto, no recibido más cambio | Verificado | [V: cash_received_change_net; original y pago intactos, caja por neto](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A02 | Anular duplicado sin cobro real | Motivo y corrección diferenciada de devolución física | Verificado | [V: unreceived_correction; declaración diferenciada](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A03 | Anular crédito sin abonos | Cargo neto cero; no salida de efectivo | Verificado | [V: credit_void; reducción sin cajón](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A04 | Anular crédito con abonos y otras ventas | Originales intactos; FIFO recalculado; excedente disponible o aplicado a otras deudas | Verificado | [V: A04 crédito con abonos; FIFO a otra deuda/saldo a favor](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A05 | Anular transferencia | Referencia y compensación registradas; sin cajón ni llamada bancaria | Verificado | [V: transfer; referencia y cero cajón](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A06 | Anular con consumos directos/receta | Inversos exactos de movimientos originales | Verificado | [V: consumos directos/receta; inversos históricos](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A07 | Venta inexistente/borrador/anulada/con devolución | Rechazo sin efectos; reintento de la misma operación devuelve resultado existente | Verificado | [V/R: inexistente/borrador, anulada y con devolución; reintento previo a base](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A08 | Devolver una de varias piezas | Importe y cantidad correctos; original conservado | Verificado | [R: piezas; documento/líneas/pago originales comparados](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A09 | Varias devoluciones parciales | Acumulados limitados; devolución final cierra total original | Verificado | [R: sucesivas 33/34/33 y remanente cero](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A10 | Granel y residuo de centavos | Cálculo acumulado exacto; fixture que exponga diferencia frente a redondeo por captura | Verificado | [R: measured_first_33/second_34/final_exact_100](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A11 | Devolución válida de incremento monetario cero | Cantidad registrada; sin movimientos financieros cero | Verificado | [R: incremento cero; no filas financieras de importe cero](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A12 | Sobredevolver, negativo, cero o línea ajena | Rechazo atómico | Verificado | [R/C: negativos/cero/línea ajena/sobredevolución; snapshot sin cambios](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A13 | Mercancía reintegrable directa | Stock aumenta por consumo histórico recuperable, sin exceder original | Verificado | [R: stock recuperable histórico y límite acumulado](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A14 | No reintegrable o sin seguimiento | Sin reingreso ni segundo descuento; motivo conservado | Verificado | [R: not_restockable/untracked; sin nuevo descuento](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A15 | Devolver producto con receta | No reintegra ingredientes automáticamente; anulación sí los revierte | Verificado | [V/R: receta restituida solo al anular](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A16 | Catálogo/precio/receta/unidad cambiados o inactivos | Usa identidad y snapshots históricos; no reactiva catálogo | Verificado | [V/R: catálogo sembrado cambiado/inactivo; snapshots y no reactivación](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A17 | Devolución crédito con abonos/saldo a favor | Ajuste de cargo, FIFO coherente, sin reembolso ficticio | Verificado | [R: crédito con abonos; cargos originales y FIFO](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A18 | Menú, formularios, cancelación y errores | Consecuencias legibles; cancelar no escribe; error conserva formulario | Verificado | [U/H: menú Hoy/detalle, cancelar, trigger de fallo y doble toque](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A19 | Estado y ticket | Anulada/parcial/total visibles; original y comprobantes accesibles | Verificado | [U/H: comprobantes, Anulada/parcial/total e historia conjunta](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A20 | Hoy y filtros por método | Bruto, ajustes y neto coherentes; no doble descuento | Verificado | [U/H: bruto/ajustes/neto y método; informes convergentes](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A21 | Ajuste de venta anterior/medianoche/reanudación | Ajuste en fecha de operación; original conserva fecha; límites locales correctos | Verificado | [R/U: medianoche congelada, reapertura y fecha de operación](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A22 | Beneficio con reintegrable/no reintegrable/anulación | Ingreso/costo tratados según contrato; desconocidos siguen desconocidos | Verificado | [U: fixtures de costo histórico, recuperable/no recuperable/null](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A23 | Caja habilitada sin apertura y caja deshabilitada | Primera bloquea efectivo; segunda conserva documento sin cajón | Verificado | [V/H: efectivo sin apertura bloqueado; caja deshabilitada sin cajón](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A24 | Corte cerrado y nueva sesión | Corte pasado intacto; compensación actual vinculada a operación y sesión actuales | Verificado | [V/H: corte pasado serializado idéntico y compensación actual](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A25 | Doble toque, respuesta perdida y reinicio tras commit | Una operación y un conjunto de efectos; IDs originales recuperados | Verificado | [V/R/U/H: doble toque, reinicio, pérdida de respuesta tras commit y eco](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A26 | Misma identidad con datos distintos | Rechazo sin sobrescritura | Verificado | [V/R/C/P: eventId/operationId con contenido diferente sin sobrescritura](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A27 | Dos formularios sobre la misma revisión | Uno aplica; otro exige refrescar; sin exceder cantidades | Verificado | [R/P/H: dos formularios/revisión y carrera oficial de base](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A28 | Fallo inyectado entre escrituras | Rollback de evento, referencias, documentos, stock, caja y crédito | Verificado | [V/R/P: triggers por familia; rollback comercial y diario recuperable](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A29 | Modos | Standalone not_required y sin event_refs/servicios remotos; server_sync persiste pending/refs y sincroniza al habilitarse; bloqueo directo temporal hasta cerrar sesión 5 | Verificado | [D/U/H: UI standalone not_required sin refs/red; pública servidor pending/refs→delivered](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| A30 | Reinicio, respaldo/restore y regresión | Documentos/efectos conservados; cobrar, cotizaciones, abonos, granel, recetas y corte siguen operando | Verificado; regresión con fallos previos | [B/R/D/H/G: reinicio, snapshot/restore, regresión global; tres fallos previos](Evidencia/sesion-5-2026-10-29/Verificacion.md) |

Ejecutar análisis y suite requeridos por AGENTS. Las pruebas visuales deben
registrar plataforma y tamaño de pantalla. Compartir/impresión física se
acreditan solo cuando se recorren realmente; no confundir PNG con papel.


## Casos del modo servidor

S01–S20 verificados con PostgreSQL aislado real y HTTP con clientes SQLite independientes. Ver el alcance concreto y los límites físicos en la evidencia de sesión 5.

| ID | Caso | Resultado exigido | Estado sesión 5 | Evidencia ejecutada |
| --- | --- | --- | --- | --- |
| S01 | Fixtures Dart/TypeScript | Mismos importes, redondeos, refs y rechazos | Verificado | [C/P: mismos 127 fixtures Dart/TypeScript; SHA-256 sin cambios](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| S02 | Migración PostgreSQL up/down | Constraints/FK válidos, rollback seguro en base temporal | Verificado | [P: migraciones up/down explícitas y rechazo de retirada con evidencia](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| S03 | Anulación/devolución aceptadas | Atomicidad sobre evento/refs/venta/ajuste/stock/caja/crédito | Verificado | [P/H: evento/refs/documento/stock/caja/crédito atómicos](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| S04 | Importe, origen o referencia manipulados | Rechazo sin proyecciones parciales | Verificado | [P/C: importes/origen/refs manipulados sin proyección parcial](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| S05 | Duplicate con respuesta perdida | Estado original recuperado; efectos una vez | Verificado | [P/H: respuesta perdida tras commit; duplicate recupera estado original](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| S06 | Mismo eventId/operationId con payload distinto | Rechazo en ruta rápida y carrera, sin sobrescritura | Verificado | [P: colisión de identidad rápida y en carreras sin sobrescritura](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| S07 | Venta pendiente y ajuste offline en cadena | Push causal tras aceptar confirmación; no adelanta ajuste | Verificado | [H: confirmación→parciales→corte; base oficial efectiva después de ACK](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| S08 | Dependencia ausente/rechazada/conflictiva | Espera transitoria cuando corresponda; incidencia terminal propagada sin deshacer operación física | Verificado | [L/P/H: dependencia ausente espera; terminal conserva incidencia y corte](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| S09 | Preflight y paginación | Devuelve ajustes relevantes por venta/recursos/cuenta/caja; no avanza cursor global con página parcial | Verificado | [P/H: preflight límite 1; checkpoint separado y replay causal](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| S10 | ACK y eco repetidos | Solo avanzan trazabilidad; no duplican stock/dinero/FIFO | Verificado | [L/H: ACK, retry y eco repetidos sin duplicar efectos](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| S11 | Otra tablet recibe ajuste | Misma proyección oficial; no repite acción física ni cambia su caja actual | Verificado | [H: SQLite B/C/D/E/F reciben oficial y caja de origen](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| S12 | Dos devoluciones sobre misma base | Ganador único; base obsoleta genera conflicto aunque el total aparente quepa | Verificado | [P: dos parciales sobre misma base; un ganador aunque ambas quepan](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| S13 | Devolución contra anulación o sobredevolución | Servidor serializa; no acepta ambas operaciones incompatibles | Verificado | [P: carrera anulación/devolución y sobredevolución](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| S14 | Concurrencia crédito/abono y recursos compartidos | Orden estable de locks; FIFO y saldos correctos, sin deadlocks persistentes | Verificado | [P: abono/devolución crédito y dos ventas con recurso compartido](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| S15 | Reembolso offline y corte antes del push | Apertura→operación→cierre causal; evidencia conservada; no inserta en corte oficial cerrado incompatible | Verificado | [P/H: apertura→operación→corte; evidencia y cortes cerrados intactos](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| S16 | Perdedor ya entregó dinero/recibió mercancía | Conserva evidencia local e incidencia; no reembolsa ni reingresa otra vez; separa saldo oficial de pendiente | Verificado | [L/U/H: perdedor conserva stock/dinero e incidencia; diferencia explícita](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| S17 | Resolución explícita y reintento | Conciliación idempotente, auditable, importes/deltas justificados; no falsea cantidades devueltas oficiales | Verificado | [Q/U/P/H: UI→HTTP→otra tablet; revisión obsoleta, rechazo, nueva intención y retry/eco](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| S18 | Reinicio/restauración con pendientes e incidencias | IDs/refs/cursor/resolución sobreviven; no reenvía eventos standalone | Verificado | [B/H: archivos reabiertos; snapshot/restore de pendientes/incidencias con IDs/refs/cursor](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| S19 | Reconstrucción cliente limpio y compatibilidad | Replay oficial reproduce ajustes; cliente/servidor antiguos no saltan eventos desconocidos ni avanzan cursor indebidamente | Verificado | [H/K: replay limpio paginado, evento desconocido sin salto; legacy incompatible, caché por endpoint](Evidencia/sesion-5-2026-10-29/Verificacion.md) |
| S20 | Aceptación en ambos modos y regresión | HTTP real verde, informes coherentes, A29 final verificado; standalone sin actividad remota | Verificado | [D/U/H/G: DI pública sin bypass, offline/reconexión, ambos modos e informes netos](Evidencia/sesion-5-2026-10-29/Verificacion.md) |

Claves de evidencia y comandos: [Verificación de sesión 5](Evidencia/sesion-5-2026-10-29/Verificacion.md). V/R = SQLite anulación/devolución; C = contratos; P = PostgreSQL; L = entrega local; Q = conciliación; B = backup/restore; U = widgets; D = DI pública; K = capacidades; H = HTTP real con UI; G = suite global. Cada enlace delimita automatización frente a hardware.
