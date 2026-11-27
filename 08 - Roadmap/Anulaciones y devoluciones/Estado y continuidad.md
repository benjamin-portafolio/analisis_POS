---
tipo: seguimiento_implementacion
estado: sesion_5_completada_habilitada_con_fallos_previos_ajenos
revision_plan: 3
actualizado: 2026-10-29
---

# Estado y continuidad

**Sesión 5 «Verificación integral y habilitación» completada en ambos bloques.**
A01–A30/S01–S20 tienen resultado y evidencia individual en la
[matriz](Matriz%20de%20aceptacion.md). La compuerta temporal pública se retiró
tras verificar integración, conflicto y conciliación. Se conserva el bloqueo
real ante servidor desconocido/incompatible y todas las validaciones de negocio.

Resultado final: dart analyze limpio; focal **242 aprobadas**; HTTP real con UI
y seis clientes SQLite aprobado; widgets visuales **7 aprobados**; build NestJS
correcto y PostgreSQL **748 pruebas / 52 suites aprobadas**. Suite Flutter completa:
**2983 aprobadas, 27 omitidas, 3 fallos previos ajenos**, exit 1; no está verde.

Standalone está habilitado con not_required, sin event_refs ni actividad remota.
Server_sync está habilitado en el código entregado: pending/refs→aceptación, y
captura offline con capacidad compatible previamente observada para ese endpoint.
Se verificaron comandos/handlers públicos sin bypass y DI real; los comandos
siguen declarando/validando LocalEventRef en ambos modos. Cambiar de modo no
convierte historial standalone en pendientes. No hubo despliegue ni migración de
bases de uso; un servidor requiere las migraciones explícitas ya verificadas.

[Verificación, comandos y límites](Evidencia/sesion-5-2026-10-29/Verificacion.md),
[archivos y hashes](Evidencia/sesion-5-2026-10-29/Archivos.md),
[logs completos](Evidencia/sesion-5-2026-10-29/flutter-suite-final.log).
No se certifican impresora, banco, destinatario real de compartir ni tablet física.

| Sesión vigente (revisión 3) | Estado | Alcance |
| --- | --- | --- |
| 1. Contratos, reglas y fixtures | Completada con numeración original | Contratos v1 compartidos, fixtures y 127 pruebas por lenguaje |
| 2A. Esquema, persistencia y lectura conjunta | Completado | Drift, FK/unicidad, diario, DAO/puerto/repositorio reactivo y DI |
| 2B. Anulación integral por error | Completado | Servicio/handler atómicos, históricos, dinero/caja/crédito y reintentos |
| 2C. Devolución parcial y total | Completado | Sucesivas, destinos, acumulados, remanentes, crédito y límites |
| 3A. PostgreSQL y receptor NestJS | Completado y verificado | Migración explícita, receptor, libros, FIFO, locks y carreras PG reales |
| 3B. Sincronización Flutter | Completado y verificado | Causalidad, bases efectivas, preflight, ACK/ecos, incidencias durables, restore y replay HTTP |
| 4A. Hoy, formularios, comprobantes e informes | Completado y verificado | Menús, intención estable, commit, historial y lecturas netas compartidas |
| 4B. Incidencias y conciliación explícita | Completado y verificado | UI, evidencia durable, reconocimiento/recuperación, receptor PG, ACK/eco y HTTP |
| 5. Verificación integral y habilitación | Completada con fallos previos ajenos documentados | 5A/5B y A01–A30/S01–S20 acreditados; ambos modos habilitados con compatibilidad real |

Se adopta la revisión 3: las sesiones antiguas 2–4 corresponden a la actual 2;
las antiguas 7–8 a la 3; las antiguas 5 y 9 a la 4; las antiguas 6 y 10 a la 5.
El estado anterior se conserva íntegro en
[[08 - Roadmap/Anulaciones y devoluciones/Evidencia/sesion-2-2026-10-28/Estado previo revision 2|Estado previo revisión 2]].
No faltó un requisito imprescindible de contratos/fixtures de sesión 1: se
reutilizaron, sin cambiar versión ni bytes del fixture común. Solo se actualizó
el mensaje de compuerta a la numeración vigente y se extrajo construcción del
sobre para consultar idempotencia antes de validar bases.

## 2A — Esquema, persistencia y lectura conjunta

- Nuevas tablas: `sale_adjustments`, `sale_adjustment_lines`,
  `sale_credit_reductions`, `sale_adjustment_intents`. Cabecera con CommonFields;
  libros inmutables con excepción documentada. Identidades, fecha/offset,
  revisión/base comercial, pago/cliente, liquidación, importes/costos y orígenes.
- FK y origen compensatorio exclusivo en cash_movements; inventario referencia
  ajuste y consumo original, con tipos sale_void_restock/sale_return_restock.
  Unicidad de operación/evento, anulación por venta y revisión por venta.
- `SaleAdjustmentDao` registrado en AppDatabase; puerto/adaptador
  SaleAdjustmentStore; SaleAdjustmentRepository/AdjustedSale registrados en DI.
  Una consulta reactiva combina originales y ajustes, entrega separada, estado
  comercial current/voided/partiallyReturned/fullyReturned y cantidades restantes.
- `schemaVersion` permanece **8**, sin nueva migración ni modificación de
  onUpgrade. Detección del esquema ampliada; `_resetDatabaseOnStartup` delega en
  `resetDevelopmentDatabase`, probado exclusivamente con archivos temporales y
  protección de respaldo restaurado. Drift regenerado.
- Punto de verificación antes de 2B: prueba SQLite temporal de esquema/FK,
  unicidad, lectura reactiva, rollback e idempotencia aprobada. Después se
  ampliaron constraints, detección y reinicio en la focal final.

## 2B — Anulación integral por error

- `SaleAdjustmentCommandService.anular(AnularVentaCommand)` y
  SaleAdjustmentEventHandler registrados en EventProcessor/DI. Command y handler
  consultan originales/historia dentro de la transacción. Motivo normalizado,
  IDs estables, refs declaradas/validadas y revisión esperada según contrato v1.
- Compensa consumos históricos exactos, receta incluida; cajón actual por neto o
  corrección de no recibido; transferencia documentada sin banco; reducción de
  cargo y FIFO sin modificar deuda/abonos/pago/documento originales.
- Rechaza inexistente/borrador/anulada/con devolución. Busca intención aplicada
  antes de validar base antigua: igual devuelve duplicate/accepted; colisiones
  de operación o evento rechazan sin sobrescribir. Diario durable recuperable
  antes de aplicar, incluso tras reinicio; no regenera IDs por fallo.
- Punto de verificación antes de 2C: **49 pruebas aprobadas**. Incluye A01–A07,
  fallo tras cada familia de escritura, caja y crédito con dos deudas/abonos.

## 2C — Devolución parcial y total

- `SaleAdjustmentCommandService.devolver(RegistrarDevolucionVentaCommand)` usa
  el mismo límite transaccional y los contratos existentes. Cantidades restantes,
  varias operaciones con nuevas identidades y revisión serializada por venta.
- Half-up acumulado BigInt y diferencia de acumulados: 33/34/33 cierra 100;
  acumulado comercial y recuperable separados. Residuo monetario cero válido,
  sin pagos/caja/reducciones cero. Recupera solo stock/costo histórico admisible.
- No reintegrable no vuelve a descontar; sin seguimiento no crea stock; receta
  no recupera componentes al devolver. Catálogo editado/inactivo no se consulta
  ni reactiva. Costos desconocidos siguen null.
- Cargo neto/FIFO también en devolución parcial/total; liberación de abonos a
  otra deuda/saldo a favor sin efectivo automático. Límites y unicidad evitan
  sobredevolución y efectos duplicados. Dos formularios sobre misma revisión
  tienen un ganador, aunque ambas cantidades aparenten caber.
- Punto de verificación inicial: **24 pruebas aprobadas**. Focal final ampliada
  incluye concurrencia, reinicio antes/después del commit, medianoche, caja y
  triggers de fallo para todas las familias de efectos.

## Archivos, evidencia y resultados reales

Rutas completas y SHA-256 de archivos modificados/nuevos de esta sesión:
[[08 - Roadmap/Anulaciones y devoluciones/Evidencia/sesion-2-2026-10-28/Archivos|Manifiesto de sesión 2]].
Pruebas/comandos, logs, plataforma, cobertura y limitaciones:
[[08 - Roadmap/Anulaciones y devoluciones/Evidencia/sesion-2-2026-10-28/Verificacion|Verificación de sesión 2]].

Archivos principales: tablas/DAO/AppDatabase y generado, detección/reinicio,
DriftSaleAdjustmentStore, servicio y handler, puerto/repositorio reactivo,
AdjustedSale, integración de caja/crédito y DI. La lista exacta incluye los
contratos de sesión 1 ampliados y los cuatro archivos de pruebas/arnés.
No se sustituyeron contratos/fixtures ni se descartaron archivos previos sin
commit. Sin cambios de dependencias. NestJS conserva solo entregables anteriores.

| Verificación final | Resultado |
| --- | --- |
| `dart run build_runner build` | exit 0, sin warnings |
| `dart analyze` | limpio, exit 0 |
| Flutter focal (incluye 127 contractuales) | 211 pasadas, exit 0 |
| Flutter global | 02:42 +2949 ~26 -3: Some tests failed., exit 1 |
| `git diff --check` | limpio |

Solo persisten los tres fallos previos acreditados en sesión 1: conteo `$109.00`
en caja_screen_test y finder Card ambiguo en search weighs and accumulates,
grams=false/true. No se tocaron esas pantallas/tests. Dos fallos nuevos iniciales
de fixtures de migración 5/6 fueron resueltos adoptando la política AGENTS de
recreación de desarrollo; las pruebas de esquema finales pasan. No se abrió ni
reseteó una base del usuario. Las omisiones no cuentan como aceptación.

## Casos cubiertos y límites

A01–A17 verificados a nivel de **servicios/handlers/proyecciones locales con
SQLite temporal**, no como recorridos de UI ni aceptación distribuida. Además,
núcleo de A21/A22 y A23–A28; A29 solo política standalone y bloqueo temporal de
server_sync; A30 solo reapertura y regresiones aplicables. La tabla de evidencia
vincula cada grupo con pruebas reales. Lectura reactiva, fallos entre escrituras,
rollback completo, reintentos, colisiones y dos formularios están cubiertos.

Pendientes: A18–A20, informes de A21/A22, UI/comprobantes, backup/restore con
ajustes y aceptación A30 integral, S02–S20, compatibilidad y hardware cuando
corresponda. S01 conserva evidencia contractual de sesión 1; no se ejecutó
TypeScript ni se montó HTTP/PostgreSQL en esta sesión.

## Decisiones de continuidad

1. Diario de intención se confirma antes de la transacción comercial. Tras fallo
   conserva el sobre/IDs/fecha/not_required; no tiene envío automático ni efectos
   financieros. Evento, refs según modo, documento/líneas, inventario/caja y
   reducción/FIFO comparten commit/rollback. Recuperar por operationId y llamar
   al mismo comando; no crear otra intención por timeout.
2. Timestamps de ajuste usan occurred_at_ms del payload para conservar precisión
   de milisegundos frente al DateTime de events de Drift. Fecha comercial y offset
   están congelados, no se recalculan al reintentar ni cambiar de zona.
3. Repositorio conjunto separado de ConfirmedSaleRepository; la UI consumirá
   SaleAdjustmentRepository en sesión 4. La cuenta ya deriva cargos netos sin
   editar documentos. En standalone local/oficial coinciden; todavía no existe
   overlay distribuido ni persistencia de incidencias/conciliación aplicada.
4. La compuerta server_sync es fija en servicios y handler, sin flag habilitable
   por UI. Standalone conserva not_required y cero event_refs, sin servicios
   remotos nuevos. No promover historial al cambiar de modo.
5. Se conserva Contrato técnico v1 como evidencia de decisiones de sesión 1;
   sus menciones de sesiones 7–10 se interpretan con la equivalencia revisión 3.
   ConciliarOperacionVentaCommand sigue como contrato de sesión 1, para sesión 4B.

## Punto de reanudación al cerrar sesión 2 (histórico)

Releer AGENTS de Flutter/NestJS, plan revisión 3, Contrato funcional/técnico,
Modo servidor, matriz y este estado. Preservar todos los cambios sin commit.

- **3A primero:** PostgreSQL aislado, entidades/migración explícita/receptor
  NestJS, locks por cuenta→venta→recursos/caja, idempotencia y validación histórica;
  persistencia/rollback/carreras reales S02–S06/S12–S15. Homologar las relaciones
  de ajustes/inventario/caja y cargos netos/FIFO implementadas localmente.
- **3B después:** bases oficiales efectivas, refs/dependencias causales,
  preflight/push/pull, ACK/eco sin efectos dobles y reconstrucción con dos SQLite.
  Separar contexto de captura actual del replay en sesión de origen. Preparar
  los puertos/datos de incidencias para 4B y verificar S07–S11/S18–S19.
- Mantener compuerta temporal de operaciones server_sync hasta sesión 5;
  arneses aislados para integración. No comenzar pantallas ni resolver conflictos
  mediante limpieza destructiva. No alterar cortes ni documentos originales.


## Sesión 3 — 3A: PostgreSQL y receptor NestJS

Se conservaron contratos/fixtures y operaciones de sesiones 1/2. No faltó un
requisito imprescindible anterior. Primer control antes de avanzar a Flutter:
731 pruebas backend con PostgreSQL real y build correctos; la cobertura final
amplió a **740 pruebas/52 suites aprobadas sin omisiones**.

- Migración `1793145600000-CreateSaleAdjustments`: up/down explícitos, documentos,
  líneas, reducciones, FK de efectos, unicidad/revisión/anulación e índices.
  Down se niega a retirar evidencia existente. AppModule registra la migración,
  conserva migrationsRun=false y desactiva synchronize para proteger ese esquema.
  No se aplicó en una base de uso ni se desplegó.
- SaleAdjustmentEventHandler registrado en SyncService/AppModule; payloads v1
  existentes, validación histórica y acumulada contra confirmación aceptada,
  base oficial exacta y revisión. No consulta precios/recetas actuales.
- Exclusión de identidad antes de caja; caja dispositivo→sesión, cuenta→venta,
  recursos→saldos por IDs ordenados. Relee historia después del lock de venta.
  El mismo EntityManager confirma evento/refs/documento/líneas/stock/caja/crédito
  y FIFO. Venta, pago, cargo y abonos originales permanecen intactos.
- Comparación de intención también tras esperar una carrera y en la recuperación
  de una violación única. Duplicate conserva estado original, incluido terminal;
  payload distinto no sustituye la identidad. Dependencia ausente retorna pending.
- Nuevos casos PG: aceptación, manipulación, rollback por familia (incluido
  evento y FIFO), sobredevolución, anulación contra parcial, base obsoleta aun
  cuando ambas cabrían, abono concurrente y dos ventas con recurso compartido.
  Caja deriva salida de documento de ajuste y comprueba evidencia del corte.

Cobertura 3A: S01–S06/S12–S15; alcance concreto y pruebas A/S en la evidencia.
Los arneses HTTP usan el esquema de ajustes instalado por la migración explícita.

## Sesión 3 — 3B: entrega, proyecciones e incidencias

- Payloads registrados, revalidador específico y resolución causal desde historia
  durable. Confirmación→ajustes sucesivos; apertura→operaciones→cierre. La base
  oficial efectiva se resuelve tras ACK, sin cambiar la intención congelada.
- Preflight conserva el cursor global; una página parcial pide pull completo.
  Cuando falta contexto para aplicar un ajuste recibido por preflight, no aplica
  una proyección parcial ni avanza su checkpoint: exige replay causal completo.
- ACK y ecos avanzan metadatos de documento/stock/caja/refs sin repetir efectos.
  Comparación de contenido protege también ecos con identidad alterada.
- `commercial_active` permite conservar el documento perdedor fuera de la rama
  comercial vigente. `sale_delivery_incidents` guarda ID local estable, venta,
  ganador/bloqueante conocidos, causa, payload preservado y resolución nullable.
  Nuevas intenciones quedan suspendidas sobre esa venta. Ningún conflicto borra
  documentos, devuelve dinero ni resta mercancía automáticamente.
- `SaleAdjustmentStore.readDeliveryState` entrega registrado/oficial/diferencia
  local por recurso, sesión de caja y reducción de crédito; incluye efectos aún
  pendientes de confirmación/apertura. FIFO efectivo usa cargos netos de la rama
  vigente, manteniendo reducciones y abonos originales como evidencia.
- Repositorio conjunto mantiene documentos, revisión/estado oficial y local e
  incidentId. Estos son puntos de integración para consulta/conciliación de 4;
  la UI y la materialización/consumo de conciliaciones no se implementan aquí.
- Otra tablet aplica la caja del origen; no usa su propia sesión abierta.
  Tres SQLite independientes y HTTP real verifican ganadora A/perdedora B/replay
  limpio C. A se restaura con un ajuste pendiente usando snapshot/restore reales
  y luego entrega los mismos IDs/refs por HTTP. B reabre conservando incidencia.
- `sale_adjustments_v1` extiende la negociación existente de health. Receptor sin
  capacidad produce incompatibilidad visible y deja pendiente. Tipo desconocido
  recibido detiene replay sin avanzar cursor. No existe habilitación pública ni
  se da por verificada la política offline de capacidad previamente conocida de 5.
- Producción conserva isolatedSyncHarness=false en servicios y handler de captura.
  Solo tests inyectan true. Standalone mantiene not_required, cero event_refs y
  sin servicios remotos; no se promociona historial al cambiar de modo.

Cobertura 3B: S07–S11/S18–S19. El escenario distribuido prepara la conservación de
S16, sin dar por completados S16 desde UI, S17 ni S20. Las referencias por modo
y A29 siguen con compuerta pública, no con habilitación final.

## Evidencia y límites de sesión 3

[[08 - Roadmap/Anulaciones y devoluciones/Evidencia/sesion-3-2026-10-28/Archivos|Archivos modificados y SHA-256]];
[[08 - Roadmap/Anulaciones y devoluciones/Evidencia/sesion-3-2026-10-28/Verificacion|Comandos, logs, casos y contratos definitivos]].
Drift regenerado, schemaVersion fijo en 8 sin nueva migración local; análisis y
build limpios. Sin cambios de dependencias ni bytes del fixture compartido.
La suite Flutter final conserva los tres fallos previos (caja $109.00 y Card
ambiguo de pesaje false/true); las omisiones no acreditan aceptación. Una primera
corrida añadió un timeout de proveedores que no se repitió en sus siete casos
separados ni en la segunda corrida global. Ambas corridas quedan guardadas.

No se hicieron pantallas, tickets nuevos, informes netos ni conciliación
operativa. El ID local de incidencia se vincula al registro remoto por evento
perdedor; no equivale a conflict_id del servidor. Sesión 4 debe consumir esa
relación y la evidencia durable con resolución explícita, sin otra devolución.
Las pruebas no acreditan impresión, bancos ni dispositivos físicos. Sesión 5
conserva regresión integral, capacidades offline/habilitación y S20.

## Registro histórico: reanudación prevista tras sesión 3

Releer los tres AGENTS y los documentos canónicos revisión 3; conservar los
cambios sin commit de sesiones 1–3 y partir de la evidencia final anterior.

1. **4A:** Hoy/venta anterior, formularios y cancelación, historial/tickets,
   operaciones por fecha, informes netos y beneficio. Usar lectura conjunta de
   originales/ajustes y distinguir entrega pendiente/incidencia del estado
   comercial; no descontar dos veces ni excluir originales y restar ajustes.
2. **4B:** Detalle y relación de incidencias locales/remotas, resolución explícita
   con `OperacionVentaConciliadaPayload`/`ConciliarOperacionVentaCommand`, validación
   contra evidencia y base oficial, libros/consumo único y propagación al corte.
   No sumar de nuevo efectos preservados ni inventar recuperación física; no
   modificar cortes cerrados. Completar S16/S17 y sus recorridos UI.
3. Mantener el bloqueo público de server_sync hasta cerrar sesión 5. No usar
   limpieza genérica destructiva ni convertir historial standalone en pending.


## 4A — Hoy, formularios, comprobantes e informes (28–29 de octubre)

- Menú ⋮ en Hoy y acciones en ticket según estado. Formularios separados de
  cantidades/destino, liquidación y coordinación; preparación read-only contra
  snapshot histórico. Reutiliza reglas y comandos v1. Checkbox/consecuencias,
  doble toque bloqueado, captura e IDs estables ante error, cancelación sin
  escrituras y navegación después de commit. Recupera intención inconclusa.
- Conserva ticket/venta originales; estado comercial e historial de ajustes y
  comprobantes vinculados. Reutiliza impresión/compartir existentes sin reejecutar
  operaciones. UI de incidencia accesible desde original y ajuste.
- Lectura conjunta compartida alimenta Hoy, método, fecha, informes netos,
  beneficio, cuenta/resumen de cliente, transferencias y caja. Ajustes de venta
  anterior pertenecen a su fecha de operación; no crean otra venta ni doble
  descuento. Crédito distingue cargo reducido, abono real y nota independiente.
- Verificación: punto inicial 4A de 111 pruebas, ampliado con widgets de commit
  fallido/doble toque y recorrido de menú en ambos modos. A18–A24 y regresiones
  indicadas en [Verificación](Evidencia/sesion-4-2026-10-28/Verificacion.md).
  Cuatro capturas finales inspeccionadas, 1280×900 DPR1 sobre macOS.

## 4B — Incidencias y conciliación explícita (28–29 de octubre)

- Se completó el requisito faltante de persistencia de reconocimiento: libro
  sale_reconciliation_effects y migración PostgreSQL explícita; comando,
  handler/payload, diario, repositorio, referencias, preflight, capacidades,
  persistencia/ACK/eco, receptor y pantalla. Drift mantiene schemaVersion 8 y
  detección/reset de desarrollo; sin nueva ruta onUpgrade.
- Detalle presenta ganador/base oficial disponible, operación local, causa,
  efectos y saldos separados. Sin confirmación oficial recibida no inventa una.
  Mientras hay incidencia abierta se suspenden nuevas acciones sobre la venta.
  Reconocer requiere motivo, revisión y evidencia exacta; recuperaciones son
  explícitas con límite, signo, fecha y caja actual cuando corresponde.
- La aceptación reconoce el efecto local preservado sin repetirlo, consume la
  superposición una vez y permite a otros clientes aplicarlo una vez. Rechazo
  conserva documento, incidente y efectos/recuperaciones. Revisión obsoleta
  exige otra intención; reintento idéntico mantiene identidad e idempotencia.
- Conciliar no incrementa cantidades comerciales devueltas. Notas/FIFO de
  crédito tienen libro independiente, sin ventas ni abonos inventados. Los
  cortes cerrados permanecen inmutables; un corte nuevo puede referenciar los
  efectos de una conciliación aceptada sin cambiar la fila física original.
- Verificados S16/S17 y transversales de dependencias, rollback, revisión,
  colisiones, crédito, transferencias, caja, respuesta perdida, ACK/eco, reapertura
  y replay. HTTP real con A/B/C/D SQLite separados y PostgreSQL temporal;
  respuesta perdida tras commit y retry comprobado. El escenario pasó con el
  código y esquema finales. Captura pública server_sync permanece bloqueada.

## Evidencia y límites de sesión 4

[Decisiones](Evidencia/sesion-4-2026-10-28/Decisiones.md),
[verificación y cobertura](Evidencia/sesion-4-2026-10-28/Verificacion.md),
[archivos y SHA-256](Evidencia/sesion-4-2026-10-28/Archivos.md),
[suite Flutter completa](Evidencia/sesion-4-2026-10-28/flutter-completo.log).
Se preservan cambios anteriores; sin modificación de fixtures ni dependencias.

La suite completa final conserva exactamente los tres fallos previos: caja
espera dos textos $109.00 y encuentra uno; pesaje de código de barras usa un
finder Card ambiguo en grams=false y grams=true. **No se declara suite Flutter
verde.** Las 27 omisiones no acreditan aceptación. Focal nueva, HTTP y backend
pasan. No se probó impresión física, banco, destinatario real de compartir ni
hardware tablet; la evidencia visual es widget-test macOS con fuentes reales.
No hubo habilitación pública ni cierre integral del plan.

## Registro histórico: siguiente paso previsto tras sesión 4

Releer AGENTS, contratos revisión 3 y evidencia 1–4; conservar todo cambio ajeno.
Ejecutar la verificación integral local/distribuida y compatibilidad, completar
S20 y los controles de habilitación. Revisar por separado los tres fallos previos
y las omisiones; no usar su existencia como evidencia de casos aprobados.
La apertura de la compuerta pública server_sync requiere el cierre verificado
de sesión 5, sin convertir historial standalone en eventos pendientes.


## 5A/5B — Verificación integral y habilitación (29 de octubre)

Se reejecutaron las suites focales SQLite y backend PostgreSQL vigentes, y se
amplió el escenario HTTP con UI real de widgets y dos SQLite adicionales E/F.
Recorre captura offline desde Hoy, conflicto, conciliación, revisión obsoleta
local, rechazo remoto por otra operación oficial, nueva intención y aceptación
recibida por otra tablet. Conserva evidencia y cortes y consume la diferencia
una sola vez; neto comercial cero/revisión 3/stock oficial 11 sin inflar devoluciones.
Se reutilizan además backup/restore, replay limpio, rollback por familia y
carreras existentes, ejecutados nuevamente con el código integrado.

La negociación ahora persiste capacidades por endpoint en metadatos de esta
instalación. Fallo de transporte/503 conserva el último conocimiento compatible;
servidor incompatible/404 lo revoca. Endpoint desconocido o archivo corrupto
bloquea. No se transporta este permiso en respaldo comercial. El error de
persistencia no autoriza usar una caché antigua. El push exige tanto ajustes
como conciliación antes de enviar; no basta con soportar solo la devolución.
Health es perezoso y standalone no lo construye al resolver los comandos.

La integración/conflictos/conciliación pasaron antes de conectar la DI pública;
tras conectarla se repitieron UI/HTTP/DI y suite completa. Se corrigieron la
aserción setState al refrescar incidencia, pérdida visual de cantidades al
revisar y confusión entre diario sin aplicar y evento pendiente. Las pruebas
iniciales de desarrollo no se presentan como aceptación; sus errores y
correcciones están registrados en la evidencia.

Los tres fallos globales permanecen idénticos a sesiones 1–4: conteo $109.00 de
caja_screen_test y finder Card ambiguo del pesaje de buscador false/true. No hubo
regresiones nuevas de esta función. Las omisiones no cuentan como pruebas
aprobadas; HTTP se ejecutó aparte con NestJS y PostgreSQL reales. No cambió el
esquema Drift, generado, dependencias, backend ni fixture común en esta sesión.
El manifiesto separa 22 archivos de código/tests nuevos o modificados en sesión
5 de 125 archivos anteriores preservados exactamente por hash.

Se inspeccionaron once capturas 1280×900/DPR1 sobre macOS, con fuentes reales:
Hoy/detalle, formularios, comprobante e incidencia/conciliación. No equivalen a
hardware tablet, impresión, destinatario de compartir ni transferencia bancaria.
Todos los ensayos usaron bases y archivos temporales; procesos HTTP detenidos y
clúster PostgreSQL exclusivo detenido (cleanup.log). No queda trabajo funcional
pendiente de las sesiones 1–5; la suite global y los límites físicos mantienen
las salvedades explícitas anteriores.
