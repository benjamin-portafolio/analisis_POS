# Evidencia S4 — parcial

S4 **no cerrada**. Alcance efectivo, decisiones preservadas y pendientes comerciales:
`../../Verificacion S4.md` y `../../Estado y continuidad.md`.

Resultados vigentes:

- `build-verified.log`: build Nest final pasó.
- `final.log`: **37/37**, 18 casos S4 PG/HTTP/Flutter + 19 de contrato. Incluye
  SIGKILL en staging, ensayo con filas no confirmadas y publicación, reinicio real
  de PostgreSQL, fallo pos-setval, reintentos y finalizaciones concurrentes.
- `s2-regression-final.log`: **43/43**, regresión S2 PostgreSQL/HTTP/WS y contratos;
  incluye up/down/up con la migración de dataset y límite de secuencia.
- `nest-full-pg.log`: **56 suites/844 pasaron**, 38 omitidas por flags en ese árbol.
  Las suites de recuperación tienen flags propios y se ejecutaron separadamente;
  las ampliaciones S4 posteriores no se atribuyen a esa corrida amplia.
- `nest-unit.log`: **26 suites/551 pasaron**, 328 omitidas según flags en esa corrida.
- `analyze-verified.log`: **No issues found!**, código Flutter final.
- `flutter-full.log`: **3294 pasaron/36 omitidas**, corrida global anterior a las
  últimas comprobaciones locales de hashes/clausura. No se presenta como corrida
  global del último cambio. Después se ejecutó toda recuperación y HTTP real.
- `flutter-recovery-verified.log`: **30/30**, suite S3/S4 completa sobre código final.
- `flutter-http.log`: **1/1**, C vacío real descarga por HTTP, instala SQLite,
  edita proveedor recuperado con comando existente y hace push/pull/eco sin replay.
  Esta ejecución también forma parte del arnés Nest; no sumar como prueba única.
- `cluster-identity.json`, `shutdown-55482.log`, `shutdown-55484.log`: identidad,
  versión, H/límite de secuencia y detención de ambos clústeres fixture.
- `estado-inicial.json`, `conservacion.json`, `archivos.json`: inventario SHA-256
  inicial, preservación y archivos S4. Ningún archivo heredado Flutter cambió.
- `*-acumulado.patch`: archivos tocados por S4, contra HEAD para los versionados y
  contenido completo para los no versionados. En archivos heredados incluyen
  cambios S2/S3 que ya existían sin commit. **No son un delta puro S3→S4 ni un
  parche autónomo de todas las sesiones**; usar inventarios y árbol fuente.

Los demás logs conservan intentos intermedios y fallos descritos en Verificación S4.
`delivered.log` y `flutter-recovery-complete.log` **fallaron** por el literal SQL
`"delivered"`; `flutter-http-failed.log` conserva ese fallo antes de sobrescribir
el log operativo del worker con su ejecución corregida. `analyze-delivered.log`
falló por extensión Drift fuera de un import restringido. Los nombres de archivo
no implican éxito: mandan su salida y los resultados finales anteriores.

Datos sintéticos, sin secretos productivos. El archivo privado de enrolamiento
usado por el arnés HTTP se eliminó. Los directorios PostgreSQL temporales se
conservan detenidos para inspección; no se borraron archivos del origen ni se
hicieron migraciones/despliegues productivos.
