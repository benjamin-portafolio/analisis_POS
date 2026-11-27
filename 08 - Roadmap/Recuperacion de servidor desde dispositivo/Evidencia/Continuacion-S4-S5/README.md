# Evidencia de continuación y cierre S4–S5

Fecha de cierre: 2026-11-10. Alcance y matriz: [[Cierre tecnico S4-S5]].
No se ejecutó S6 ni se acredita recuperación productiva con estos fixtures.

## Trazabilidad de archivos y conservación

- `estado-inicial.json`: HEAD y SHA-256 de fuentes/tests/docs al comenzar esta
  continuación; registra el trabajo anterior todavía sin commit.
- `preimage-location.json`: ubicación privada temporal de las preimágenes reales.
- `nest-continuacion.patch` / `flutter-continuacion.patch`: delta exacto contra
  esas preimágenes, **no** patch acumulado contra HEAD. Permiten revisar este
  trabajo sin atribuirle los cambios heredados.
- `conservacion-y-archivos.json`: paths, SHA-256 finales, agregados, modificados,
  eliminados, cantidad conservada y HEAD antes/después.
- Nest: 14 archivos anteriores modificados, 12 nuevos, 235 conservados sin cambio.
  Flutter: 16 anteriores modificados, 20 nuevos, 1145 conservados sin cambio.
  Ningún archivo inicial eliminado; HEAD de ambos repositorios permanece igual.
- No nueva migración. Las dos explícitas de recuperación S2/S4 existentes se
  conservan byte a byte. Drift sigue v10 y `app_database.g.dart` conserva su hash
  inicial después de build_runner. No hubo cambios de tablas/DDL en esta continuación.
- Cambios ajenos del vault (.DS_Store/.obsidian/mapa y otros proyectos) preservados.
  No commits, despliegues ni operaciones sobre producción.

Los directorios de logs históricos S1–S5 y Auditoria-S4-S5 permanecen intactos.
Los logs de esta carpeta no contienen los archivos privados con credenciales ni
los tokens temporales generados por los arneses.

## Comandos y resultados

Raíz Nest: `/Users/benjamin/Library/CloudStorage/GoogleDrive-benjamin94833@gmail.com/My Drive/Projects/POS/pos-nest`.
Raíz Flutter: `/Users/benjamin/Projects/POS/pos_flutter`.
Todos los comandos Nest usaron `POS_IGNORE_ENV_FILE=1`, loopback y bases fixture.
Las cifras se solapan: **no sumarlas como pruebas únicas**.

| Ejecución | Resultado | Log |
| --- | --- | --- |
| `npm run build` | Pasó | `build-closure.log` |
| `RUN_RECOVERY_S4_POSTGRES=1 npx jest --runInBand src/recovery/recovery-import.postgres.spec.ts` | 64/64 pasaron, 112.521 s | `s4-s5-closure-final.log` |
| `RUN_POSTGRES_INTEGRATION=1 npx jest --runInBand` | 58 suites, 847 pasaron / 88 omitidas, 17.365 s | `nest-pg-closure.log` |
| `RUN_RECOVERY_POSTGRES=1 npx jest --runInBand src/recovery/recovery.postgres.spec.ts src/recovery/recovery-contract.spec.ts` | 43/43 pasaron, 19.443 s | `s2-closure.log` |
| `dart run build_runner build` | Pasó, 302 salidas, 11 s; generado/DDL conservados | `build-runner-closure.log` |
| `dart analyze` final | No issues found | `analyze-closure-final.log` |
| `flutter test test/application/recovery test/data/local/recovery test/application/sync/sync_installation_test.dart test/presentation/pages/recovery` final | 61/61 pasaron | `directed-closure-final.log` |
| `flutter test --concurrency=2` | 3327 pasaron / 36 omitidas, 6 min 7 s | `flutter-closure.log` |
| `git diff --check` en ambos repositorios | Pasó | `diff-check.log` |

Entorno S4/regresión: `DATABASE_HOST=127.0.0.1 DATABASE_PORT=55484
DATABASE_USER=recovery_test DATABASE_PASSWORD=recovery_fixture_only`;
`DATABASE_NAME=pos_nest_test_recovery_s4` para S4,
`DATABASE_NAME=pos_cash_test_recovery_s4` para regresión. Clúster exclusivo
`/tmp/pos-recovery-s4-pg`, verificado mediante SHOW data_directory antes del cierre.
S2 usa el cluster fixture previo `/tmp/pos-recovery-s2-pg`, puerto 55482,
base `pos_nest_test_recovery_s2`, mismo rol fixture. La suite S4 verifica ruta/base
dedicada antes de resetear esquema; S2 verifica host/puerto/base.

Los 88 casos omitidos en la regresión Nest son S2 (24) y S4 (64), ejecutados
separadamente con sus flags. Flutter omite 36 integraciones que requieren otros
entornos explícitos; las integraciones comerciales de recuperación se ejecutan
desde la suite Nest con procesos Flutter/HTTP/PG reales y no se omiten.

La integración de 64 casos y la suite global Flutter se ejecutaron antes del
endurecimiento final del lector de journal privado (rechazo explícito de JSON no objeto); las 61 dirigidas y analyze
se ejecutaron después de ese cambio e incluyen su nueva prueba de conservación.
No se atribuye ese caso añadido a la corrida global anterior. El resto de la
implementación funcional comercial/S5 ya estaba en esa corrida.

## Integraciones reales incluidas en las 64

- Historia comercial nueva admisible, autoría mediante servicios normales;
  publicación por base inicial más evidencia original, sin replay histórico.
- Cliente vacío con bootstrap completo, nuevos venta/abono/ajuste/inventario,
  caja propia y push/pull/eco repetidos, sin duplicaciones.
- Rama perdedora física original, ganador y conciliación real; exportación S3 del
  SQLite resultante, segunda validación/publicación y binding del origen.
- Corrupciones comerciales parametrizadas y cinco alteraciones de sidecars físicos,
  dependencias ausentes, refs/PK/completitud, importes exactos y versiones.
- Publicación/finalización concurrentes, rollback e invisible parcial, setval,
  SIGKILL de receptor durante staging/ensayo/publicación y reinicio Node/PostgreSQL.
- Respuesta perdida en start/chunk/validate/finalize, coordinador nuevo y consulta
  durable del mismo intento; aborto listo antes de publicar y aborto después de
  completar sin borrar negocio/operaciones nuevas.
- Origen: todas las tablas comparadas, mutaciones por cada tabla poblada, contador
  restaurado con distinto contenido, exclusión final y writers antiguos rechazados.
- SIGKILL real del proceso Flutter antes del commit local y después del commit
  antes de la identidad externa; procesos nuevos recuperan estado completo correcto.
- Evento remoto creado durante sustitución local, primer pull >H, activación,
  WebSocket real y push/pull de otra operación sobre el origen ya vinculado.
- Legacy y generación ajena por SyncPushService real, rechazo sin alterar pendientes.

Logs hijos: `commercial-flutter.log`, `source-binding.log`,
`source-killed-{before,after}.log`, `source-restarted-{before,after}.log`,
`transfer-{start,chunk,validate,finalize,abort}.log`. Los logs killed muestran la
terminación esperada; el padre exige marcador en el punto exacto y la recuperación
posterior correcta, no trata un fallo arbitrario del hijo como prueba aprobada.

## Fallos intermedios y advertencias

Se conservan para no presentar solo intentos verdes:

- `intermedio-ws-overflow.log`: timer de binding de 30 días desbordaba int32;
  desconexión inmediata y timeout real. Corregido rearmando timer limitado;
  `ws-expiry-test.log` y la integración comercial completa acreditan la reparación.
- `intermedio-directed-missing-event.log`: regresión de diagnóstico missing_event
  al admitir intención perdedora resuelta. Se restauró el diagnóstico específico;
  `directed-closure-final.log` pasa sobre la corrección.
- `intermedio-build-enotempty.log`: fallo transitorio ENOTEMPTY al limpiar dist
  en carpeta sincronizada. Reintento previo y build de cierre pasaron; no se
  borraron fuentes ni trabajo ajeno para eludirlo.
- Logs de regresión PG muestran `injected reconciliation failure`: inyección
  deliberada comprobada por pruebas de rollback, no fallo ocultado del producto.
- Avisos Drift de múltiples AppDatabase corresponden a conexiones/archivos de
  fixture aislados; no se deshabilitó el aviso global. PG avisa de consultas
  concurrentes del harness que se deprecarán en pg9; dependencia actual pg8.
- Se preservan evidencias históricas de fixtures incompletos. El nuevo fixture no
  les inventa creadores/saldos para hacerlos admisibles.

## Límites

HTTP real loopback y SQLite/PostgreSQL aislados, no TLS de producción ni app
instalada/hardware. Sin copia productiva, ensayo eléctrico, capacidad máxima o
100 GiB. Las mediciones de volumen S3 permanecen como observación de aquel fixture.
No se ejecutó S6, no hay guía operativa S6 ni acreditación de rescate productivo.
No se modificaron eventos originales a pending ni se habilitó sync en standalone.

Ambos clústeres quedaron detenidos después de verificar su data_directory.
Identidades y salida del apagado: `pg-identidades-cierre.json`,
`pg-s4-shutdown.log` y `pg-s2-shutdown.log`.
