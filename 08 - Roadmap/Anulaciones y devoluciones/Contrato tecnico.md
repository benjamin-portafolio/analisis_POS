---
tipo: contrato_tecnico
revision_plan: 2
version_contrato: 1
estado: sesion_1_contratos_verificados
actualizado: 2026-10-28
---

# Contrato técnico de anulación, devolución y conciliación

Alcance de sesión 1: tipos, preparación **pura**, validadores y oráculos de
cálculo, fixtures y pruebas Dart/TypeScript. No hay tablas nuevas, migraciones,
proyectores, handlers, registro en DI/EventProcessor/SyncService, transporte ni
pantallas. Los comandos son intenciones preparadas, no servicios ejecutables.
Los tipos de lectura y resultado se conservan expresamente para las siguientes
sesiones. No habilitar ninguna acción de usuario con esta entrega.

## Contraste con código y decisiones adoptadas

| Evidencia vigente revalidada | Decisión técnica v1 |
| --- | --- |
| `VentaConfirmadaPayload`, `ConfirmedSaleLine` y `SaleConsumption` congelan cantidad, unidad/factor, configuración, deltas y movimientos | Validar exclusivamente contra la confirmación histórica autoritativa, no contra catálogo actual ni contra un snapshot nuevo enviado por quien devuelve |
| Flutter y Nest usan `sale` y `base_version = 1` para confirmar | Ajustes siguen en agregado `sale`; contador comercial de ajustes inicialmente 0; `base_version = expected_revision + 1` |
| Borrador usa estados distintos; Hoy reconstruye confirmaciones desde eventos | No reutilizar descartada ni editar confirmaciones; lectura conjunta en sesión 2 |
| `SaleConsumption` permite consumo redondeado cero, sin movimiento | Anulación conserva esa ausencia; no inventar movimiento cero ni compensar componentes calculados nuevamente |
| `SalesReportsCalculator.lineCost` usa costo estándar histórico por piezas o por referencia medida | Congelar el costo de línea con la misma regla; recuperar proporcionalmente ese total, no el costo de catálogo ni `inventory_movement.total_cost_minor` (consumo actual lleva null) |
| Stock admite reversión; caja exige un origen de tres y cantidad positiva | Tipos nuevos derivados del ajuste, no emitir reversión genérica ni pago adicional. Las constraints/FK se extenderán en sesión 2/7 |
| FIFO local y `CustomerCreditProjector` ordenan cargos/abonos por fecha e ID | Oráculo puro reproduce ese orden sobre cargos netos. No modificar todavía los proyectores existentes |
| `SalePendingEventValidator.restore` no deshace cobros | Un perdedor físico conserva evidencia e incidencia; nunca usar limpieza genérica destructiva |
| `cashDuplicateMatches` actual exige base oficial null en sus familias | Los ajustes necesitan comparación propia: su base efectiva de transporte puede completarse tras ACK de una dependencia; no extender esa función mecánicamente |
| `DriftLocalEventStore` decide entrega por modo y solo persiste refs remotas | Preparación declara y valida refs en ambos modos; integración posterior conserva esta separación |

No se encontró una contradicción de negocio que impida esta sesión. Las políticas
propuestas de recetas, FIFO, mismo método, caja y fecha de operación se adoptan
como decisiones de implementación de esta revisión; no se atribuyen a una nueva
confirmación del usuario. No hay nuevos roles ni capacidades remotas habilitadas.

## Sobre, identidades y reintento

UUID v4 para operación/documento, evento, venta, línea histórica y movimientos.
`operation_id` identifica el documento y la intención; no se necesita otro ID
para la cabecera. `event_id` es distinto, se repite en el payload para comprobar
su correspondencia con el sobre. Cada movimiento de inventario/caja reserva su
propio ID distinto de los originales y de los ya usados en la cadena. La
aplicación reserva y conserva estas identidades y todos los datos antes del
primer intento; una recuperación tras reinicio debe recuperarlas del diario
que se implemente, no generar otras por timeout.

Sobre `SyncEvent`/contrato `AdjustmentEnvelope`:

- `aggregate_type = sale`, `aggregate_id = sale_id`.
- `event_type = venta_anulada` (`kind = void`) o
  `devolucion_venta_registrada` (`kind = return`).
- `device_id`, `user_id` obligatorios y estables; `created_at_local` es el instante
  `occurred_at_ms` convertido a UTC, también estable.
- `base_version = 1 + expected_revision`: confirma versión 1, primer ajuste
  espera 1 y produce 2. La revisión de ajustes cuenta solo anulaciones y
  devoluciones aceptadas/aplicadas de esa historia, no abonos ni conciliaciones.
- `base_server_sequence` es null en standalone. En server_sync se resuelve desde
  el evento base **aceptado**: confirmación si revisión 0; último ajuste comercial
  si revisión mayor. No usar secuencia local, cursor global de pull ni contador
  de ajustes. Un contador comercial separado evita confundir conciliaciones con
  cantidades devueltas. La sesión 2 debe guardar ese origen explícitamente.

Buscar primero por **event_id y operation_id**, bajo transacción/locks y con
unicidad en persistencia. Coincidencia de contenido devuelve el resultado
original antes de validar una revisión antigua. Colisión de cualquiera de los
IDs con otro contenido: rechazo, nunca sobrescritura. `sameIntention` compara
tipo/agregado/IDs, autor/dispositivo, instante, base_version y payload canónico
(claves de objetos ordenadas; listas conservan orden). Solo excluye metadatos de
transporte/entrega: secuencias local/oficial/base oficial efectiva, timestamps de
servidor y resultado de entrega. No excluye revisión, cantidades, destinos,
motivo, dinero, movimientos ni fecha de negocio. Buscar por operación con otro
ID de evento también es colisión, no nueva ejecución. El helper compara
intenciones; **no acredita idempotencia transaccional**, pendiente de sesiones 3/7.

## Payload canónico v1

Todos los campos de la tabla son obligatorios, incluidos los null indicados.
Sin formatos legados; campos desconocidos en objetos nuevos se rechazan. Los
textos se recortan, obligatorios 1–500 caracteres, opcionales null o texto no
vacío. UUID, booleanos y enteros no se convierten desde strings/doubles.

| Campo JSON | Tipo y regla |
| --- | --- |
| `schema_version` | 1 |
| `kind` | `void` / `return`, coincide con event_type |
| `operation_id`, `event_id`, `sale_id`, `confirmation_event_id` | UUID v4 |
| `expected_revision` | Entero ≥ 0; coincide con historia comercial revalidada; preparación exige margen para sumar 1 |
| `previous_adjustment_event_id` | null en primera operación; UUID del ajuste inmediato anterior en las siguientes |
| `occurred_at_ms` | Instante positivo, entero en milisegundos; fecha válida de cuatro dígitos |
| `utc_offset_minutes`, `business_date` | Offset capturado de la operación (−840…840) y fecha `YYYY-MM-DD` consistente con instante+offset; no recalcular al cambiar de zona o reintentar |
| `reason`, `currency`, `total_minor` | Motivo normalizado, MXN, suma exacta de líneas en centavos |
| `dependency_event_ids` | UUID únicos; incluye confirmación, ajuste anterior cuando existe y apertura actual si hay caja; no incluye al propio evento |
| `settlement` | Contrato de liquidación de la tabla siguiente |
| `lines` | Lista no vacía, una entrada por línea original seleccionada |

`SaleAdjustmentPayload` contiene los datos comunes; `VentaAnuladaPayload` y
`DevolucionVentaRegistradaPayload` fijan tipo/versión. `fromJson` comprueba forma,
normalización y tipos; `SaleAdjustmentRules.validate` comprueba el conjunto
contra confirmación autoritativa, venta y prefijo ordenado de historia. Ambos
pasos son obligatorios en comandos y futuros receptores. El llamante proporciona
la confirmación real de esa venta y su event_id; nunca tomar esos parámetros del
payload sin consultar la venta. No se transmite un nuevo catálogo dentro del ajuste.

Línea (`SaleAdjustmentLine`): `sale_item_id`, `quantity_atomic > 0`, `destination`
(`void`, `restock`, `not_restockable`, `untracked`), `reason` nullable (obligatorio
para no reintegrable), `amount_minor ≥ 0`, `recovered_cost_minor ≥ 0` o null y
`stock` (lista, incluso vacía). Para piezas, un átomo es una pieza; para medidos,
usar cantidad atómica y unidad/factor de la confirmación. Nunca recapturar una
cantidad con el factor actual. Un destino por línea/operación; distintos destinos
sobre la misma línea se expresan mediante parciales sucesivos de la historia.

Stock (`SaleAdjustmentStock`): `movement_id`, `original_movement_id`,
`inventory_item_id`, `quantity_atomic > 0`. Tipos de movimiento derivados:
`sale_void_restock` y `sale_return_restock`; ambos son compensatorios positivos,
referencian consumo original, operación y línea. No aceptar el tipo/delta de un
movimiento financiero/inventario libre del cliente. La anulación exige todas las
líneas, cantidades completas y destino void; solo una y sin devoluciones previas.
Una venta totalmente devuelta o anulada no acepta otra intención comercial.

## Aritmética, históricos, destinos y beneficio

Todos los valores transportados son enteros seguros, hasta 9007199254740991.
Multiplicaciones, sumas y comparaciones potencialmente grandes usan BigInt;
validar rango antes de convertir de nuevo. Redondeo no negativo:
`C(T,q,Q) = floor((2*T*q + Q)/(2*Q))` (half-up). No usar float/double ni
redondeo bancario ni redondeo por captura.

Para cada línea, `q` es cantidad **total devuelta** acumulada. Nuevo importe:
`C(T,q+n,Q)-C(T,q,Q)`, donde T/Q vienen del original. Mantener `0 ≤ q+n ≤ Q`.
Devolver todo suma exactamente T. Un incremento monetario cero es válido:
documentar cantidad y eventual stock, con acción no_money; sin pago ni movimiento
financiero/caja de importe cero. En crédito, el documento conserva credit_reduction
pero no crea una fila de reducción monetaria cero.

`r` es otro acumulado: cantidad reintegrada recuperable. Restitución por cada
consumo histórico absoluto H: `C(H,r+n,Q)-C(H,r,Q)`. No usar el acumulado q para
reintegrar stock: una parcial dañada no regala residuos de redondeo a la siguiente
parcial reintegrable. Exigir `r ≤ q ≤ Q` y suma restituida ≤ H. Originales cero
no crean movimientos. Anulación usa H exacto para todos los consumos, incluidas
recetas y recursos desactivados. No reactivar recursos/productos.

Devolución directa recuperable: restock. Sin seguimiento: untracked, sin stock.
No reintegrable: sin stock y sin segundo descuento. Receta: solo no reintegrable;
rechazar reintegro automático de ingredientes, aun con receta actual editada.

Costo histórico de línea K: costo estándar × piezas, o half-up de costo estándar
× cantidad medida / referencia histórica. Recuperación de costo conocida:
`C(K,r+n,Q)-C(K,r,Q)`; anulación recupera K íntegro. No reintegrable/untracked
recupera cero cuando costo conocido; costo desconocido permanece null. Ingreso
compensado es amount_minor; el delta de beneficio es `−amount + recoveredCost`
con cobertura desconocida explícita. No calcular costo desde precio/catálogo
actual ni convertir null en cero. La contabilidad del ingreso/costo corresponde
a la fecha de la operación; no reescribir el período de venta original ni
excluir la original y restar además el ajuste.

## Liquidación, caja y crédito

Settlement: `method` cash/transfer/credit del original; `payment_id` original
(null en crédito), `cliente_id` original (incluye cliente opcional de venta
pagada), `action`, `reference` nullable, `cash_enabled` boolean y `cash` null o
binding `{session_id, opening_event_id, movement_id}`. No hay pago nuevo de venta.

| Situación | Acción y efectos |
| --- | --- |
| Dinero pagado y devuelto | `refund_completed`, mismo método; transferencia exige referencia declarada; no llama a banco |
| Cobro ficticio en anulación | `unreceived_correction`, compensa ingreso contable neto; evidencia distingue que no hubo salida física |
| Dinero recibido que se conserva | No admitido como liquidado; devolver antes de confirmar |
| Parcial pagada de importe cero | `no_money`, cash null; sin movimiento financiero cero |
| Venta crédito | `credit_reduction`, reduce cargo efectivo de esa venta, no genera reembolso ni abono |

En efectivo, compensar **neto original**, no recibido más cambio. Si caja está
habilitada, un importe positivo requiere binding a la sesión abierta **actual de
la terminal operadora**, con apertura como dependencia. `validateCash` comprueba
configuración, apertura y IDs contra contexto autoritativo; el futuro servicio
debe además comprobar dispositivo/terminal/permiso con las rutas vigentes. Una
caja habilitada sin apertura bloquea efectivo, no transferencia ni crédito.
Si caja está deshabilitada se documenta dinero sin movimiento de cajón.

La caja usa salida contable por el monto en refund_completed y
unreceived_correction, con naturaleza distinguible (salida física versus
corrección). En el segundo caso, si ya se contó el faltante en otro corte,
advertir su impacto de conciliación en la sesión actual, conservar aquel
faltante. No insertar en sesión cerrada ni reabrirla. Receptor/pull utiliza la
sesión de origen, no la sesión abierta de la tablet receptora. El validador de
captura actual y el de replay son contextos diferentes.

Cargo neto = cargo original − reducciones acumuladas, nunca negativo. No editar
cargo/deuda ni abonos. FIFO se reconstruye por fecha histórica e ID de cargo y
fecha/ID de abono, sin depender de llegada; un abono puede cubrir cargos posteriores
según el comportamiento vigente (incluye anticipos). Liberado cubre otros cargos o
queda a favor. Saldo a favor no produce efectivo automático. Oráculo
`SaleAdjustmentCreditRules.allocate` solo calcula asignaciones; no aplica un libro.

Persistencia posterior: evento, refs según modo, documento/líneas, movimientos,
reducción de cargo y FIFO deben compartir transacción. En PostgreSQL conservar
cuenta antes de venta, recursos y saldos por IDs ordenados; integrar lock de caja
y revisar todos los escritores al implementar sesión 7. No certificar atomicidad
ni carreras con las pruebas puras de esta sesión.

## Dependencias, resultados y modos

Primera operación depende de confirmación; cada siguiente depende también del
ajuste anterior; caja depende de su apertura. Confirmación garantiza sus
referencias históricas transitivamente. Cola espera ACK de bases locales antes
de push; no confunde pending con rechazo terminal. Cierre de caja posterior debe
depender del ajuste físico, aunque el ajuste derive en incidencia.

`SaleAdjustmentDeliveryPolicy.resolveBase` recibe estados normalizados por el
adaptador: accepted con server_sequence positiva segura, pending, conflict,
rejected, not_required o evento aún ausente. Ausente/pending: espera causal;
conflict/rejected/not_required: incidencia; todas aceptadas: ready con secuencia
del evento base indicado. `synced`/`delivered` existentes se mapearán explícitamente
a accepted en la integración, sin modificar el historial. Backend valida por
su estado durable; dependencia desconocida aún entregable da pending transitorio.
No se acepta una base obsoleta aunque dos parciales quepan simultáneamente.

Resultado tipado `SaleAdjustmentOutcome`: pending/accepted/duplicate/conflict/
rejected, eventId, operationId, serverSequence nullable, causa, ganador y
bloqueante cuando apliquen. Duplicate incluye originalStatus y devuelve el
resultado durable original; un duplicate de rechazo no significa aceptación.
ACK/eco nunca reaplica efectos físicos. Servidor recalcula todo desde históricos.

Refs derivadas, deduplicadas y validadas en **ambos modos**:

- affects sale común, sale_adjustment, sale_item seleccionado.
- uses event por cada dependencia (confirmación, ajuste anterior, apertura).
- uses payment original y cliente cuando existan; crédito afecta credit de venta
  y customer_account del cliente.
- uses product, product_variant, unit histórica y recipe si corresponde;
  uses inventory_item por consumos históricos incluso sin reingreso.
- Cada restitución afecta inventory_item e inventory_movement nuevo y usa
  inventory_movement original. Binding usa cash_session y afecta cash_movement.

Los fixtures contienen el conjunto exacto de refs esperado; Dart usa
`LocalEventRef`, TypeScript `AdjustmentRef` con la misma representación de wire.
No confiar en refs manipuladas del remitente: sesión 7 las deriva o compara con
este conjunto bajo validación autoritativa.

Standalone: not_required, cero event_refs persistidas y cero servicios remotos.
Server_sync integrado: pending con refs persistidas. La preparación pura bloquea
server_sync por defecto con `integrationVerified = false`; el flag solo sirve
para arneses contractuales aislados ahora. No existe servicio/DI/UI que lo active.
Sesiones 3/4 mantendrán esta compuerta también en command services; sesión 10 la
habilita tras verificar 7–10/capacidad compatible, incluso offline según capacidad
conocida. No convertirla en un bloqueo permanente por modo o falta de red.
Nunca promocionar historial standalone: una importación futura necesita contrato
explícito y reconstrucción de refs, sin cambiar not_required silenciosamente.

## Conciliación de operaciones físicas en conflicto

Evento específico `operacion_venta_conciliada`, agregado sale. Payload tipado
`OperacionVentaConciliadaPayload`, comando `ConciliarOperacionVentaCommand`.
No fabricar venta, abono ni devolución adicional. Campos: schema_version 1,
operation_id/event_id estables, incident_id, sale_id, loser_event_id,
winner_event_id, official_base_event_id actual, expected_revision comercial,
occurred_at_ms/utc_offset_minutes/business_date, reason, preserved_effects y
recovery_effects (listas explícitas). La conciliación no aumenta cantidades
comerciales devueltas ni el contador de ajustes; serializa por venta y valida su
base comercial actual e incidente aún abierto.

Cada efecto tipado tiene effect_id durable, ledger stock/cash/credit/transfer,
target_id, delta firmado no cero (átomos para stock, centavos para dinero),
fecha/offset/día propios, cash_session_id/opening_event_id ambos null o UUID
solo para cash. Para stock target es recurso; crédito cuenta del cliente;
cash es identidad de movimiento de cajón; transferencia identidad de ajuste
documentado. Un efectivo con caja deshabilitada puede tener ambas referencias
null y permanece documentado. La naturaleza física/contable del efecto se
conserva en su documento/movimiento origen; una corrección de cobro no recibido
no se presenta como devolución física.

preserved_effects debe copiar **exactamente** el conjunto durable del incidente
bajo lock: IDs, tipos, destinos, importes, fechas y sesiones. No es una nueva
captura. validateIncident compara esa evidencia, venta, perdedor, ganador,
revisión/base oficiales y si ya fue consumida. Identidades de efecto únicas,
separadas de operación/evento; no aceptar efectos futuros respecto de conciliación.

recovery_effects declara únicamente actos físicos posteriores que el operador
asegura haber realizado, con IDs/fecha propios y caja de esa recuperación.
No se presume recuperación por hacer refresh/reintentar. Sesiones 7–9 validarán
que sesiones/recursos/cuentas pertenecen a la evidencia y que cualquier nueva
recuperación cash usa sesión actual abierta de la terminal, con su apertura como
dependencia. Fecha del efecto conservado sigue siendo original; fecha de
recuperación/regularización es propia. No reescribir cortes cerrados.

Aceptar consume cada effect_id preservado **una vez** en la regularización
oficial y retira su superposición local; no ejecuta otra vez dinero o stock en el
origen. Otras tablets aplican la representación oficial una vez. Efectos de
recuperación ya capturados físicamente también se reconocen, no se repiten al ACK.
No sumar perdedor encima de ganador en la proyección oficial comercial. Rechazo
de conciliación conserva incidencia/evidencia; no la resuelve. Nueva intención
sobre base actual requiere nuevos IDs y conserva el intento rechazado.

Dependencias de conciliación: base oficial y ganador aceptados, y aperturas de
recuperaciones nuevas. El perdedor terminal es vínculo auditable, **no dependencia
que deba alcanzar accepted** (de lo contrario nunca podría conciliarse). Refs:
affects sale, sale_incident, sale_reconciliation, physical_effect y destinos de
cada libro; uses eventos base/ganador/perdedor/aperturas y sesiones vinculadas.
La unicidad de consumo del incidente/efectos, libros y overlays se implementa y
prueba realmente en sesiones 7–9. Mientras exista incidente abierto, suspender
nuevos ajustes de esa venta en esa terminal y propagar atención al corte dependiente.

## Fixtures compartidos y cálculo independiente

Archivo idéntico `contracts/sale_adjustments/v1.json` en ambos proyectos; copia de
revisión en `Fixtures/v1.json` junto a este documento. Las suites fijan SHA-256
idéntico, sin depender de rutas absolutas ni del otro checkout. Cambiar un caso
requiere revisar números a mano, actualizar las tres copias y el digest de ambas
suites. No generar el esperado llamando al calculador bajo prueba.

| Vector manual | Esperado |
| --- | --- |
| Efectivo 2×500; recibido 2000, cambio 1000 | Compensación 1000, stock +2, costo recuperado 600 |
| Medido Q=3, T=100, K=50; parciales de 1 | Importes 33,34,33 (C=33,67,100); costos 17,16,17 (C=17,33,50) |
| Primera dañada de 1, siguiente recuperable de 1 | Segundo importe 34; recuperación de costo 17, no 16, porque r empieza en cero |
| T=1/Q=3, parcial 1 | Importe cero, cantidad/stock +1, sin caja cero, costo desconocido null |
| T=1/Q=2, parcial 1 | Half-up = 1 |
| T=Q=MAX_SAFE, último átomo | Delta 1 pese al producto intermedio fuera de rango seguro |
| Receta 2 piezas, consumos 6 y 4 | Anulación devuelve 6 y 4; devolución no reintegra ingredientes |
| Receta medida con consumos históricos 2 y 1 | Anulación devuelve 2 y 1 exactos; componente redondeado cero no crea movimiento |
| Cargos 1000 y 600, abono 800; reducción 500 | Cargos netos 500/600; asignación 500/300; pendiente 300 |
| Mismos cargos/abono, anulación reduce 1000 | Asignación 600 al otro cargo, saldo a favor 200, sin reembolso |
| Perdedor conservó stock +1 y caja −100 | Conciliación reconoce esos mismos efectos; no mueve +1/−100 de nuevo |
| Recuperación física declarada posterior | Nuevos efectos stock −1 y caja +100, con fecha/caja propios |

54 escenarios de ajustes (17 válidos, 37 inválidos), cada uno ejecutado en ambos
modos; seis vectores aritméticos; tres FIFO (incluye reducción excesiva); cinco
conciliaciones (incluye base obsoleta, efecto duplicado y evidencia alterada).
Además: digest, preparación de sobre/refs, reintento frente a cambio de negocio,
compuerta temporal y resolución causal de base. Pruebas de forma/redondeo no
acreditan transacciones, persistencia, HTTP ni hardware. A01–A30/S02–S20 siguen
pendientes como aceptación integral; S01 acredita el contrato común, no transporte.


## Implementación verificada en sesión 4 (2026-10-29)

Los efectos físicos preservan sus IDs originales. Para crédito, transferencia
y efectivo sin cajón, la implementación Dart/TS deriva una identidad documental
propia con SHA-256 de `pos.sale-adjustment.effect.v1/{ledger}/{operationId}`,
primeros 16 bytes y bits UUID v4/RFC4122. No reutiliza la operación como effect_id.
Transferencia y efectivo documental apuntan al ajuste; crédito al cliente.
`is_recovery` distingue reconocimiento de recuperación en el libro persistente.
Una evidencia vacía solo es válida si el ajuste no produjo efectos, sin fabricar
movimientos de importe cero. Los reconocimientos de un nuevo corte no alteran
snapshots cerrados. FIFO de notas tiene libro independiente de abonos reales.
Decisiones y pruebas: [[08 - Roadmap/Anulaciones y devoluciones/Evidencia/sesion-4-2026-10-28/Decisiones|sesión 4]].
