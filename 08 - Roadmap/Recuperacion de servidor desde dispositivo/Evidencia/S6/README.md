# Evidencia S6 — 2026-11-10

Resultado: [[Informe S6]], [[Matriz de aceptacion S6]], [[Guia operativa S6]]. El núcleo y A/B/C por arnés pasan; no se declara recuperación productiva ni procedimiento instalado completo. Pendientes exactos R05/R35/R37 y O01–O03 en la matriz.

## Árbol y conservación

`estado-inicial.json` registra HEAD/status/SHA-256 antes de S6; `conservacion.json` comprueba el delta al cerrar. Flutter conserva 1.344 de sus 1.345 archivos iniciales sin cambio, modifica solo `test/support/recovery_source_binding_http_worker.dart` y agrega `test/support/recovery_s6_ui_worker.dart`. Nest conserva 278 de 281, modifica solo dos specs y `test/support/recovery-commercial-fixture.ts`, agrega `test/support/recovery-s6-rehearsal.ts`. Ningún archivo inicial eliminado, HEAD de ambos sin cambio y ninguna fuente productiva modificada por S6. Los cambios preexistentes permanecen. Las copias `fuentes-verificadas/` y sus SHA permiten identificar los tests ejecutados aunque los árboles sigan evolucionando.

`estado-previo.md` conserva la continuidad antes de S6. `entorno.json` identifica versiones y data_directory reales. Los tokens/inputs/bindings privados se mantuvieron en temporales del arnés y no se exportan a evidencia. No se leyó una SQLite productiva ni se modificó un evento suyo a pending.

## Comandos y resultados

Las cifras se solapan y no representan pruebas únicas sumables.

| Comando desde su repositorio | Resultado | Log |
| --- | --- | --- |
| `RUN_RECOVERY_POSTGRES=1 npx jest --runInBand src/recovery/recovery.postgres.spec.ts src/recovery/recovery-contract.spec.ts` | 43 pasaron, 14,318s; antes del caso nuevo writer-first | `nest-destino.log` |
| mismo entorno, `npx jest --runInBand src/recovery/recovery.postgres.spec.ts -t 'S6 R05'` | 1 pasó, 24 omitidas por filtro, 4,196s | `writer-first.log` |
| `RUN_RECOVERY_S4_POSTGRES=1 npx jest --runInBand src/recovery/recovery-import.postgres.spec.ts` | 64 pasaron, 67,685s; antes de agregar el recorrido UI S6 | `nest-abc.log` |
| misma spec con `POS_RECOVERY_S6=1`, filtro `-t 'complete authored commercial baseline'` | 1 pasó, 63 omitidas por filtro, 26,899s; comparación lógica original→C añadida | `ui-abc-cuarto.log`, `abc-metrics-small.json` |
| misma ejecución con `POS_RECOVERY_S6_SUPPLIERS=2000` | 1 pasó, 63 omitidas, 60,093s; tras corregir expectativa BUSY | `ui-abc-volume-final.log`, `abc-metrics-volume-final.json` |
| corrida pequeña posterior con ventas nuevas receta/oferta | 1 pasó, 63 omitidas, 27,580s | `ui-abc-final.log`, `abc-metrics-final.json` |
| corrida **entregada** con 2.000 proveedores extra + receta/oferta + pérdida/reanudación de lote C | 1 pasó, 63 omitidas, 57,167s | `ui-abc-delivered.log`, `abc-metrics-delivered.json`, `delivered-s6-ui.log` |
| `flutter test --no-pub --concurrency=2 test/application/recovery test/data/local/recovery test/presentation/pages/recovery test/application/sync/sync_installation_test.dart test/application/sync/sync_network_gate_test.dart --reporter expanded` | 64 pasaron | `flutter-dirigidas.log` |
| `POS_RECOVERY_METRICS=… flutter test --no-pub test/data/local/recovery/recovery_capture_test.dart --plain-name '20 mil eventos' --reporter expanded` | 1 pasó, 4s; exportación20.001, sin importación de ese volumen | `volume.log`, `volume-metrics.json` |
| `dart analyze` final | Sin incidencias | `analyze-final.log` |
| `flutter build macos --debug --no-pub` | Pasó; advertencia de deprecación en mobile_scanner de dependencia | `build-flutter.log` |
| `POS_IGNORE_ENV_FILE=1 npm run build` | Pasó sobre helper/specs finales | `build-nest-final.log` |
| `git diff --check` ambos repositorios | Pasó | `diff-check-{flutter,nest}.log` |
| `python3 reproducir.py --check` / compilación Python | Pasó; no arranca ni cambia datos | script en esta carpeta; ejecución completa del envoltorio no repetida |

Nest usa `POS_IGNORE_ENV_FILE=1`, `DATABASE_HOST=127.0.0.1`, usuario fixture `recovery_test`, contraseña sintética `recovery_fixture_only`; S2 puerto55482/base `pos_nest_test_recovery_s2`, S4 puerto55484/base `pos_nest_test_recovery_s4`. Los runtimes HTTP usan sus roles separados. Estas credenciales de fixture no conceden acceso a bases reales.

Las suites globales verdes de S4–S5 se conservan como historia, no se atribuyen a este árbol. No se repitieron por no cambiar runtime. Las dirigidas Flutter son anteriores a los dos workers de S6 nuevos/modificados, ejecutados después como hijos de la corrida entregada. Analyze final incluye ambos. No cambios Drift/migraciones, por lo que no se ejecuta build_runner; la suite dirigida sí prueba migraciones/conservación existentes. El build de la aplicación corresponde al mismo runtime conservado byte a byte.

Los 63 omitidos de cada corrida filtrada no son aprobados por esa corrida: sus casos originales se ejecutaron en `nest-abc.log`. El writer nuevo se ejecutó solo en su filtro; no se suma como si estuviera dentro de los43 anteriores.

## Fallos conservados y su resolución

- `analyze-inicial.log`: errores de invocar resultado Future<void> de pause como función y lints en worker nuevo. Se corrigió al contrato pause/resume; analyze final limpio. Una corrida intermedia dejó dos lints más, corregidos sin afectar runtime.
- `ui-abc-inicial.log` / `ui-worker-inicial.log`: timeout del widget por iniciar IO fuera de runAsync. Se mueve el tap de la acción real al contexto de IO; no se cambió código productivo.
- `ui-abc-segundo.log` / `ui-worker-segundo.log`: expectativa equivocada synced=1 para C usando base obsoleta tras el cambio A sobre el mismo recurso. Se separan recursos en el ensayo de reconexión y se mantienen pruebas explícitas de conflictos en el worker comercial. No se cambió un pending para aprobarlo.
- `ui-abc-volume.log` / `source-binding-volume-fallo.log`: el recorrido UI A/B/C ya pasó, pero el worker de regresión posterior esperaba leer mientras rollback-journal estaba en exclusión por spill. Recibió SQLITE_BUSY5. Se permite únicamente ese bloqueo seguro; rollback/commit posterior sigue comparando contenido completo y conservación. La corrida volume-final y delivered pasaron sobre esta corrección. Los logs contienen el marcador del lector bloqueado cuando ocurre.
- No se reportan esas corridas fallidas como verdes por contener métricas parciales. `abc-metrics-volume.json` pertenece al subrecorrido UI aprobado dentro de una suite que falló después; la autoridad final es `abc-metrics-delivered.json` más su log completo aprobado.

Advertencias Drift múltiples AppDatabase: corresponden a conexiones/archivos distintos del fixture; no se silencian. Los SIGKILL producen logs hijos de terminación esperada; el padre exige marcador del punto exacto y proceso reiniciado con resultado correcto. No se considera cualquier error del hijo evidencia de crash recovery.

## Reproducción y archivos

`reproducir.py` fija clústeres/puertos/bases fixture, comprueba identidad y rechaza clústeres ya activos para evitar compartir propiedad. Genera logs `repro-*`, sin sobrescribir esta ejecución. En condiciones nuevas requiere herramientas y dependencias instaladas, crea cluster/base UTF8 fixture si faltan, construye esquema solo por el harness y aplica las migraciones de recuperación reales. El puente administrativo se usa solo durante la prueba, nunca por la app en producción.

`abc-metrics-delivered.json` contiene IDs de origen/A/C, dataset/H, conteos de ambas comparaciones, excepciones explícitas de procedencia, tiempos por etapa, RSS muestreado y resultados de operaciones. El paquete mide3.045.734 bytes y42 chunks; la medición de20.001 filas es otra corrida con otra cobertura. No hay artefacto real/productivo, capacidad100GiB ni máximo de memoria acreditado.
