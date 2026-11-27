# Evidencia S3

Resultados vigentes:

- `analyze-final-green-result.log`: análisis final sin incidencias.
- `directed-verified-delivery.log`: 27 pruebas S3 del código final, incluido SIGKILL.
- `flutter-test-release.log`: 3288 pruebas globales, 36 omitidas; los últimos ajustes S3 se verificaron después con la dirigida final.
- `build-runner-final.log`: generación Drift v10; migraciones/conservación en suites actuales.
- `nest-build-delivered.log`, `nest-contract-delivered.log`: build y 19 contratos.
- `metrics-verified-delivery.json`: medición final dirigida; no máximo exacto de heap.
- `wire-final.log`: receptor S2 contra los bytes de `paquete-fixture/`, más nombres de sidecar/checkpoint null. Solo transporte.
- `archivos.json`, `flutter.patch`, `nest-s3.patch`, `conservacion-s2.json`: huellas/deltas y preservación de cambios S2.

El script `verificar-paquete-s2.cjs` se ejecuta desde pos-nest con el directorio absoluto del paquete como argumento. No abre PostgreSQL ni importa datos.

Los demás logs conservan intentos intermedios y fallos. `flutter-test-full.log` falló por comparaciones antiguas/fixture de versión; `flutter-test-last.log` tuvo un timeout UI; `flutter-test-complete.log` es la corrida intermedia interrumpida por error de carga del harness, no una suite verde. Ver `Verificacion S3.md` para interpretación, comandos y omisiones.

El primer error del probe (PK duplicada) y el primer rechazo S2 por microsegundos salieron en la herramienta sin archivo autónomo; sus causas/resultados se registran en Verificacion S3. No se presentan como primeros intentos verdes.

Todos los paquetes y datos de prueba de esta evidencia son sintéticos. No hay credenciales ni copia de datos productivos. Los directorios originales de fixtures fueron eliminados por sus teardowns después de comprobar conservación.
