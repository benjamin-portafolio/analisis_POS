# Verificación de sesión 3 — revisión 3

Fecha local: 2026-10-28, America/Mexico_City (algunos logs llevan UTC del 29).
macOS 27.0.1 (26A434), arm64; Node v26.0.0; Flutter 3.41.6/Dart 3.11.4; PostgreSQL 18.4 (Postgres.app).
Se leyeron los tres AGENTS, las dos guías offline de Flutter, los cinco documentos
solicitados, Contrato técnico y las evidencias de sesiones 1/2. No se encontró
un requisito anterior imprescindible faltante. Se conservaron sus cambios sin
commit y los fixtures v1, sin repetir su implementación.

## Aislamiento y reproducción

Clúster nuevo creado con `initdb -D /tmp/pos-session3/pg -A trust -U pos_session3`;
`pg_ctl -D /tmp/pos-session3/pg -l /tmp/pos-session3/postgres.log -o '-p 55483 -h 127.0.0.1' start`.
Bases exclusivas del ensayo: `pos_session3` (primer control),
`pos_cash_test_session3` (suite global, nombre exigido por sus protecciones) y
`pos_nest_test_adjustments` (HTTP). Credencial de prueba `isolated`, sin cargar
`.env`. Cada suite usa esquemas temporales; los servidores HTTP eliminan los
suyos al recibir SIGTERM. Al cerrar se detuvieron ambos arneses (exit 0) y
el clúster exclusivo con `pg_ctl -D /tmp/pos-session3/pg stop -m fast`.
No se ejecutó AppModule contra una base de uso.

SQLite usa archivos distintos en `Directory.systemTemp`: A, B, C y los arneses
locales. Respaldo mediante `DriftDatabaseSnapshotService` (`VACUUM INTO`,
SHA-256/integridad) y `DriftDatabaseRestoreService`, con path_provider dirigido
a un directorio temporal. No se abrió, reinició ni restauró una base del usuario.

Desde NestJS, con las variables DATABASE_* anteriores y
`RUN_POSTGRES_INTEGRATION=1`, se ejecutó `npm test -- --runInBand`.
Para HTTP se ejecutaron dos procesos reales con `npx ts-node`:

- `test/support/sale-adjustments-server.ts`, con
  `POS_ADJUSTMENTS_URL_FILE=/tmp/pos-session3/http.json`.
- `test/support/variant-tracking-server.ts`, con
  `POS_PHASE3_URL_FILE=/tmp/pos-session3/legacy-http.json`, como receptor sin la
  capacidad nueva. Este arnés existente no se modificó.

El arnés nuevo crea solo la base histórica por synchronize en su esquema vacío;
retira el esquema vacío de ajustes y ejecuta la migración explícita **down/up
transaccionalmente** antes de servir HTTP. No vuelve a usar synchronize después.
Los puertos HTTP se asignan dinámicamente y se leen de esos JSON. La ejecución
final usó `POS_ADJUSTMENTS_SYNC_URL=http://127.0.0.1:50654` y
`POS_ADJUSTMENTS_LEGACY_URL=http://127.0.0.1:63973` al ejecutar:

```sh
flutter test --no-pub test/integration/sale_adjustments_server_test.dart
```

La prueba libera la sustitución HTTP de TestWidgetsFlutterBinding: el binding
solo provee el canal de path_provider para restauración; las solicitudes usan
HTTP real. `/test/unknown` existe únicamente en este arnés aislado y registra
un evento incompatible para comprobar el bloqueo del cursor. No existe en
AppModule ni en la API pública.

## Comandos y resultados

| Verificación | Resultado real | Log |
| --- | --- | --- |
| `npm run build` | exit 0 | [Build](backend-build.log) |
| Backend global con PostgreSQL opt-in real | **52 suites, 740 pruebas aprobadas, cero omisiones**, exit 0 | [Backend](backend-pg-suite.log) |
| Primer punto de control 3A antes de implementar Flutter | 52 suites/731 pruebas aprobadas y build correcto | ampliado por la suite final |
| Nuevas pruebas PG/HTTP del receptor | 26 casos incluidos en las 740; rollback, locks, carreras, manipulación, migración y caja/crédito | `src/sync/sale-adjustments.postgres.spec.ts` |
| `dart run build_runner build` | exit 0, Drift regenerado, schemaVersion 8 | [Drift](drift-build.log) |
| `dart analyze` final | exit 0, No issues found | [Análisis](dart-analyze.log) |
| Flutter focal final | **223 aprobadas**, exit 0 | [Focal](flutter-focal-final.log) |
| HTTP real final con PostgreSQL migrado y tres SQLite | **1 escenario compuesto aprobado**, exit 0 | [HTTP](flutter-http-final.log) |
| Flutter global final `flutter test --no-pub` | **2961 aprobadas, 27 omitidas, 3 fallidas**, exit 1 | [Suite final](flutter-suite-final.log) |
| `git diff --check`, ambos proyectos | exit 0 | comprobación final |

Focal final: los cinco archivos de la focal de sesión 2 más
`test/application/sync/sale_adjustment_delivery_test.dart` y
`test/data/local/drift/sale_adjustment_backup_test.dart`. Incluye las 127 pruebas
contractuales Dart; las 127 TypeScript están incluidas en backend global.
El JSON común conserva SHA-256
`494a26a085fa980dfeeb4e6279c4cb9b1a5007f99f65a0c4170f164ec77252e2`
en las tres copias.

La primera corrida Flutter global terminó `2958 ~27 -4`: los tres fallos previos
más `pumpAndSettle timed out` en el caso de fallo atómico de proveedores. Sus
siete pruebas pasaron al ejecutar ese archivo por separado; el comando combinado
inicial detectó además un error de compilación en un nuevo test S08, corregido
antes de la focal final. La segunda corrida global **no reprodujo el timeout**.
Se conserva [la primera corrida](flutter-suite.log); no se atribuye ese timeout
a un fallo previo demostrado ni se modifican pruebas/pantallas de proveedores.

La suite final conserva únicamente los tres fallos ya acreditados en sesiones
1/2: conteo `$109.00` de caja_screen_test y finder Card ambiguo en pesaje de
buscador (grams false/true). Las 27 omisiones incluyen el escenario HTTP nuevo
sin variable de entorno; se ejecutó por separado con HTTP real y pasó. Las
restantes omisiones/hardware siguen sin acreditarse. No se declara suite global
Flutter verde.

El SDK resolvió localmente meta 1.17.0/test_api 0.7.10 para las pruebas. Se
restauró pubspec.lock al contenido limpio de entrada (1.18.0/0.7.11), como en
sesión 2; no se entregan cambios de dependencias.

## Cobertura asignada a 3A

| Casos | Evidencia concreta y límite |
| --- | --- |
| S01 | Fixtures idénticos, 127 casos por lenguaje, sin cambio de bytes |
| S02 | down/up explícitos con venta histórica presente; aceptación posterior; down con documento existente se niega a destruir evidencia; mismo esquema migrado en arnés HTTP |
| S03 / A28 | Aceptación de anulación, devoluciones y reducción; triggers AFTER en eventos, refs, cabecera, líneas, movimiento/saldo de inventario, caja, reducción y FIFO. Comparación íntegra antes/después y reintento único |
| S04 / A12/A16/A26 (núcleo) | Total/pago/consumo/cantidad/costo/método manipulados rechazados sin proyección parcial; reglas compartidas recalculan desde confirmación/historia, sin catálogo actual |
| S05–S06 / A25/A26 | Respuesta perdida, duplicate con estado original, contenido diferente rápido y tras espera de carrera, colisión concurrente de operation_id; identidad no sobrescrita |
| S12–S13 / A07/A27 | Dos parciales que cabrían con una misma base: un ganador y un conflicto; anulación contra devolución; revisión actual con sobredevolución rechazada |
| S14 / A03/A04/A17 | Abono concurrente con devolución de crédito: FIFO sobre neto 500, cargo original 1000 intacto. Dos ventas que comparten recurso restituyen sin perder saldo; locks ordenados |
| S15 / A23/A24 | Cierre previo a entrega de su ajuste permanece pending; después acepta evidencia exacta. Una operación posterior no se inserta en esa caja cerrada |

Los casos A son acreditación de núcleo/servicios, no del recorrido UI. Los
vectores medidos/recetas y reglas monetarias adicionales conservan las pruebas
contractuales y SQLite de sesiones anteriores; no se presentan como ensayos
físicos ni como verificación integral de sesión 5.

## Cobertura asignada a 3B

| Casos | Evidencia concreta y límite |
| --- | --- |
| S07 | Confirmación pendiente → ajuste, y otra confirmación → dos devoluciones parciales sucesivas → cierre, capturados offline antes de entregar. Cada envío espera ACK y usa la secuencia oficial de su base |
| S08 | Ausente mantiene pending sin HTTP; terminal conserva documento/efectos e identifica bloqueante, propagando conflicto al cierre. Ocho respuestas de entrega incluyen pending/conflict/rejected y duplicates de cada estado original |
| S09 | Preflight con límite 1, refs de venta/recursos/caja; el cursor global no cambia. Página parcial exige pull completo. Si falta contexto causal para aplicar un ajuste, tampoco avanza checkpoint de preflight y pide replay completo |
| S10 / A25 | ACK/eco/replay repetidos solo actualizan trazabilidad; conteos y saldos registrados no cambian. Retry HTTP explícito recupera original_sync_status=synced |
| S11 / A24 | B mantiene su caja abierta y aplica la operación aceptada en la sesión A de origen. C reconstruye la misma operación oficial sin ejecutar otra acción física |
| S18 / A30 (núcleo) | Reapertura de archivo B conserva incidencias/refs/cursor. Snapshot/restore reales con pendientes y con incidencia. Además, A se restaura con anulación pendiente y posteriormente la entrega por HTTP, conservando IDs e intención |
| S19 | C empieza vacío y reproduce desde origen con pull de límite 1. Evento desconocido detiene sin avanzar cursor; servidor sin capacidad sale_adjustments_v1 deja pendiente y expone incompatibilidad |
| A29 | Producción sigue bloqueada por servicio y por handler de captura; solo arneses inyectan isolatedSyncHarness=true. Pruebas standalone anteriores conservan not_required, refs vacías y ausencia de servicios remotos |

El conflicto distribuido ejercita la **preparación para S16**: B ya devolvió
mercancía/dinero, recibe ganador oficial de A, conserva documento/movimientos y
la causa/ganador, informa stock registrado 11 = oficial 10 + diferencia local 1,
y conserva el cajón B. Reportarlo al servidor no repite efectos. No se da por
completado S16 desde UI ni S17: la conciliación ejecutable pertenece a sesión 4.
S20 y habilitación pública permanecen pendientes de sesión 5.

## Contratos y continuidad

- Receptor usa payloads v1 ya existentes. Agregado sale, base_version =
  expected_revision + 1, base oficial efectiva exacta de confirmación/ajuste
  anterior. Solo base_server_sequence y local_sequence son metadatos excluidos
  de identidad; contenido/autor/dispositivo/fecha no pueden cambiar al reintentar.
- Orden de exclusión: identidad de evento en SyncService; envoltorio existente
  de caja (dispositivo → sesión), cuenta de cliente → venta, recursos ordenados
  → saldos ordenados. Sin locks de venta/cuenta tomados desde un cierre o desde
  inventario en orden inverso. Revalidación histórica tras lock de venta.
- Una transacción conserva evento/refs/documento/líneas/stock/caja/reducción/FIFO.
  La venta, pago, cargo y abonos originales no se reescriben. Estado comercial
  se deriva de los documentos de ajustes de la rama vigente.
- AppModule desactiva synchronize y registra la migración con migrationsRun=false.
  El esquema nuevo requiere aplicación explícita; no hubo despliegue ni migración
  de una base de uso. Esto evita que synchronize retire FK/constraints explícitos.
- Flutter guarda commercial_active: la unicidad de venta/revisión y anulación
  protege la rama vigente; un perdedor desactiva esa rama conservando sus filas.
  sale_delivery_incidents usa ID estable del evento perdedor, venta, ganador y
  bloqueante cuando se conocen, motivo, payload congelado y resolución nullable.
  No confundir este ID local con conflict_id remoto: el servidor relaciona su
  incidencia por el evento perdedor; sesión 4 debe consumir esa relación al conciliar.
- SaleAdjustmentStore.readDeliveryState entrega libro registrado, oficial y
  diferencia local, junto con IDs de incidencias. Incluye movimientos pendientes
  de la cadena y fondo de apertura no oficial. No retira ni vuelve a sumar
  evidencia física. Cargo/FIFO efectivos excluyen la rama comercial en incidencia,
  preservando el registro de reducción. Las nuevas consultas de sesión 4 deben
  usar esta separación, no sumar todos los documentos indiscriminadamente.
- SaleAdjustmentRepository conserva original, historial completo, estado y
  revisión oficiales/locales e incidentId. Servicio bloquea nuevas intenciones
  sobre una venta con incidencia; retry de la identidad original sigue consultable.
- Consulta/ticket/informes, detalle de causa/ganador desde UI y consumo explícito
  de evidencia en OperacionVentaConciliadaPayload quedan para sesión 4. Mantener
  identidades reales de movimientos de stock/caja y los vínculos de transferencia/
  reducción al definir la materialización de preserved_effects; no fabricar otra
  venta, abono o reembolso. La capacidad offline previamente conocida y la retirada
  de la compuerta se verifican integralmente en sesión 5.
