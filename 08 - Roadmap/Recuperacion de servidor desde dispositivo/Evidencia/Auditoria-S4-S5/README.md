# Evidencia de auditoría S4–S5

Estado y límites: `../../Auditoria S4-S5.md`. **No cierra S4/S5 ni ejecuta S6**.
Datos exclusivamente sintéticos; sin credenciales productivas ni copia del usuario.

## Comandos

NestJS, raíz `pos-nest`, siempre `POS_IGNORE_ENV_FILE=1`:

```sh
npm run build
DATABASE_HOST=127.0.0.1 DATABASE_PORT=55484 DATABASE_USER=recovery_test DATABASE_PASSWORD=recovery_fixture_only DATABASE_NAME=pos_nest_test_recovery_s4 RUN_RECOVERY_S4_POSTGRES=1 npm test -- --runInBand src/recovery/recovery-import.postgres.spec.ts src/recovery/recovery-contract.spec.ts src/recovery/recovery-payload-shape.spec.ts
DATABASE_HOST=127.0.0.1 DATABASE_PORT=55484 DATABASE_USER=recovery_test DATABASE_PASSWORD=recovery_fixture_only DATABASE_NAME=pos_cash_test_recovery_s4 RUN_POSTGRES_INTEGRATION=1 npm test -- --runInBand
git diff --check
```

Flutter, raíz `pos_flutter`:

```sh
dart analyze
flutter test --no-pub --concurrency 1 test/data/local/recovery test/application/sync/sync_network_gate_test.dart test/presentation/pages/recovery test/data/local/drift/cash_backup_test.dart --reporter expanded
flutter test --no-pub --concurrency 2 --reporter expanded
git diff --check
```

El arnés S4 ejecuta también tres casos `flutter test --no-pub
test/support/baseline_bootstrap_http_worker.dart --reporter expanded`. Datos de
enrolamiento en archivo privado 0600 bajo /tmp/pos-recovery-s4-http-*, eliminado
por el finally; no se copió el secreto al vault. Los tres usan PG, módulo Nest,
HTTP loopback, SQLite, comandos y sync reales.

Clúster fixture preexistente, iniciado por esta auditoría:
`/tmp/pos-recovery-s4-pg`, loopback:55484; bases exclusivas S4 anteriores. El arnés
comprueba `data_directory` y nombre antes de reconstruir el schema fixture o
reiniciar. No se cargó .env. Las migraciones S2/S4 se ejercitan solo allí; ninguna
migración nueva. Sin cambios de tablas/DDL Drift; no corresponde build_runner.

## Resultados

- `pg-final.log`: **3 suites / 61 pruebas**, todas pasaron. Contiene tres arneses
  Flutter/HTTP. Incluye contratos, nuevas omisiones/corrupciones, inventario,
  finanzas, compatibilidad legada, caídas/reinicios/publicación del arnés S4.
- `flutter-directed-delivery.log`: **60 pasaron**, incluidos los cuatro casos que
  fallaron por timeout en la primera global. Sin ampliar sus timeouts/assertions.
- `analyze-delivery.log`: sin incidencias.
- `nest-build-delivery.log`: build final.
- `nest-regression-pg-delivery.log`: **57 suites / 846 pruebas pasaron**,
  64 pruebas omitidas según flags; regresión PG sobre la entrega. S2/S4 requieren flags propios; las omisiones no son aprobación.
- `flutter-full-repeat.log`: **3321 pasaron / 36 omitidas**, sin fallos.
  No sustituye ni oculta la global fallida anterior.

No sumar las cifras de corridas solapadas. Las inyecciones de caída históricas del
arnés S4 usan el fixture proveedor; no acreditan interrupciones para cada familia
comercial nueva. Los fixtures nuevos no contienen venta, crédito, ajuste, caja ni
conciliación. No atribuirles cobertura FIFO o recuperación comercial completa.

## Fallos conservados

- `pg-inicial.log`: 38 pasaron, un timeout en ensayo pos-setval. Ese caso pasó al
  repetir aislado (`pg-sequence-repeat.log`), y la suite completa pasó después.
- `pg-inventory-first.log`: ocho fallos: el INSERT genérico pasaba un parámetro
  de timestamp a tablas sin timestamps. Se corrigió la selección de parámetros.
  `pg-inventory-second.log`: ocho aprobadas. No se ignoraron constraints.
- `analyze-first.log`: dos lints de llaves. Corregidos, análisis posteriores limpios.
- `nest-regression-pg.log`: 843 pasaron / uno falló por carrera financiera real
  del mismo event_id; corregida y reforzada con ocho requests concurrentes.
  `nest-financial-concurrency.log` y `nest-regression-pg-final.log` acreditan
  repetición dirigida (14) y global PG (844) antes del último helper de forma.
- `flutter-full.log`: **3315 pasaron / 36 omitidas / 4 fallaron**. Timeouts en
  captura/cancelación, interrupción SIGKILL, volumen 20 mil y cash backup. Hubo
  errores secundarios de archivo inexistente/base readonly después de que sus
  teardowns retiraran temporales al expirar el test. No se atribuye causa externa
  ni se anuncia esta corrida verde. `flutter-directed-final.log`: 58 pasaron
  antes de añadir las dos pruebas de compatibilidad; la entrega dirigida tiene 60.

Los demás logs son corridas intermedias con solapamiento. El nombre de un archivo
no acredita éxito: consultar salida y fecha/árbol de ejecución.

## Huellas y conservación

`estado-inicial.json`: HEAD y SHA-256 de los archivos sucios/no versionados previos.
`archivos-y-conservacion.json`: hashes anteriores/posteriores, archivos preservados
y nuevos/ediciones intencionales. **68 archivos Flutter y 31 NestJS** que ya tenían
cambios conservaron bytes. Se editaron tres archivos Flutter previos y seis NestJS
previos; además una prueba Flutter nueva, cinco helpers/pruebas NestJS nuevos y
la prueba financiera que estaba limpia al iniciar.

Los patches `*-recovery-cumulative.patch` son **fotografías acumuladas**, no delta
puro de esta auditoría: los archivos que ya estaban sin seguimiento se incluyen
completos, y sync.service conserva cambios S2–S4 contra HEAD. No usarlos para
revertir entregas anteriores; mandan hashes y archivos reales. Sin commits ni
restauraciones de cambios ajenos.

## Último ajuste acotado de compatibilidad

Después de iniciar la segunda global se restringieron las excepciones de null
opcional a su event_type: `cash:null` no se admite como campo desconocido en
inventario/proveedores. Se preserva únicamente en los contratos que lo declaran;
`inventory_item.origin_variant_id:null` solo en alta de recurso. No cambian DDL,
publicación, cálculo de dinero/stock ni coordinación de red.

Verificación de ese código final: `nest-build-scoped.log`,
`pg-shape-scoped.log` (**24 aprobadas / 37 omitidas por filtro**),
`analyze-scoped.log` y `flutter-directed-scoped.log`. La global PG de 846 y
S4 completa de 61 corresponden al árbol anterior a esa restricción; sus resultados
no sustituyen las pruebas del ajuste. La global Flutter de 3321 se inició antes
del ajuste; no se atribuye a ella la prueba nueva del null fuera de contrato.

`cluster-identity-final.log` acredita el directorio/puerto exactos antes de
`pg-shutdown-final.log`. Clúster fixture detenido, archivos conservados. Sin
procesos de prueba remotos activos, commits o despliegue.
