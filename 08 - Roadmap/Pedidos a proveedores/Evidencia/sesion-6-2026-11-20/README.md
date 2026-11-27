# Evidencia S6 — verificación integral y preparación de entrega

Ejecutada el 20 de noviembre de 2026. **Aceptación integral incompleta**:
P33/P34/P35/P36 conservan límites. La funcionalidad tiene recorrido público,
inventario y sincronización verificados en aislamiento; no se presenta como
despliegue ni validación física. No se abre otra sesión.

Guía de uso/despliegue/recuperación: [[../../Guia de uso y entrega]].
Resultado individual de los 37 casos: [[../../Matriz de aceptacion]] y
[auditoria-P01-P37.json](auditoria-P01-P37.json), con código, prueba y límite por ID.

## Estado real y preservación

Se leyeron AGENTS de análisis, Flutter y NestJS; plan, continuidad, matriz,
contratos S1–S5 y sus evidencias; flujo/checklist offline, código de migraciones,
restore/staging, sincronización/recuperación y guía operativa de recuperación.
Se contrastaron las marcas históricas con comandos, handlers, proyecciones,
repositorios, navegación, tickets, migraciones y pruebas ejecutadas en S6.

HEAD Flutter `4328a5fb19ff29590ed75f96bb1d2e09ed945ded`; NestJS
`a1e05f32fb0d73ab69c7abee387316a1d8b9a6d3`. Los árboles ya contenían S1–S5 sin
commit, y el vault tenía trabajo ajeno. `*-inicial-status.txt`, `*-inicial-head.txt`,
`*-inicial-diff.txt` y `*-hashes-iniciales.json` preservan esa base. Los diffs Git
son acumulados y por sí solos no contienen archivos no rastreados.

S6 modifica **cinco archivos Flutter**, sin archivos iniciales ausentes:
dos pruebas nuevas, dos pruebas ampliadas/corregidas y documentación de arquitectura.
NestJS: **cero archivos modificados respecto del inicio S6**. Ver
`flutter-cambios-S6.json` y `nest-cambios-S6.json`; `fuentes/` conserva las versiones
Flutter finales identificadas por hashes. No hubo commits, reset, despliegue,
publicación ni migración sobre bases operativas.

## Correcciones y pruebas nuevas

- El timeout del editor de proveedores se reprodujo en la primera global S6:
  el helper de widget cedía solo 30 ms reales antes de esperar animaciones bajo
  reloj simulado, dejando SQLite nativo pendiente bajo carga. Se añadió espera
  acotada que bombea cuadros y cede tiempo real mientras hay indicador de progreso.
  No se cambió UI, persistencia ni expectativa comercial. Las nueve pruebas de
  editor+restore pasaron; la global final también pasa el editor.
- Restore con recepción ahora incluye una venta real de dos piezas y caja, compara
  catálogo, selección/objetivo, ventas/pagos/caja, eventos/refs, documentos/hijos,
  movimientos y balances, y reintenta la identidad original tras staging/reapertura
  en ambos modos. El saldo restaurado es 4: 3 + recepción 3 − venta 2.
- Nuevo test público con HTTP/Nest/PG y dos archivos SQLite: preparar, modificar
  notas, guardar al volver y reabrir, confirmar, recibir 3 concurrentemente sobre
  una base, ver conflicto remoto real, retirar perdedor y revisar otra intención
  de 1. Convergen a dos recibos aceptados, saldo 7 y pendiente 0. El gateway remoto
  es real. La UI se desmonta/reabre entre fases HTTP para drenar observadores bajo
  el reloj de widget; no se afirma sincronización de fondo simultánea a una vista
  abierta por este ensayo. La reacción observable con inversa está cubierta en S5.
- Nuevo ensayo de catálogo de 1.000 variantes y pedido/recepción de 50, con contador
  SQL, tiempos, payload, rasterización y memoria observados. Se mantiene el límite
  contractual; no se añade paginación ni otra funcionalidad.
- Se corrigió documentación desfasada: las notas ER todavía describían el bloqueo
  lógico inicial S1, ya sustituido por validadores S2–S4. La guía distingue soporte
  aislado de recuperación, respaldo real y aprovisionamiento operativo pendiente.

No se halló un defecto nuevo en los efectos de negocio de pedidos/recepciones
que exigiera cambiar handlers o esquema. Las correcciones anteriores son de
verificación/documentación, con pruebas adicionales de conservación y recorrido.

## Ejecuciones finales

No sumar suites superpuestas. Una omisión por guard/filtro no es una aprobación.
Cada log contiene el comando; los manifiestos `*-checks.json` conservan exit y
duración de proceso. Los tiempos de proceso incluyen compilación/arranque.

| Ejecución | Resultado | Evidencia |
|---|---|---|
| dart analyze final | Sin incidencias | [log](logs/analyze-final.log) |
| Flutter enfocado: contratos, comandos, configuración/masiva/CSV, migración/restore, recuperación, UI/tickets/printing | 252 aprobadas, sin omisiones | [log](logs/flutter-focused-final.log) |
| Flutter global final | 3490 aprobadas, 41 omitidas y 1 fallo previo | [log](logs/flutter-global-final.log) |
| HTTP/PG: recepción, pedidos, rechazo y nuevo recorrido público | 4 aprobadas, sin omisiones | [log](logs/flutter-http-final.log) |
| HTTP/PG configuración S2, medidos/rechazo/eco/stock intacto | 1 aprobada; otros nombres fuera del filtro | [log](logs/configuration-http.log) |
| PostgreSQL migración real | 12 aprobadas | [log](logs/postgres-migration.log) |
| PostgreSQL pedidos | 3 aprobadas | [log](logs/postgres-orders.log) |
| PostgreSQL recepción atómica/50 partidas/carrera/fallos | 4 aprobadas | [log](logs/postgres-receipts.log) |
| Recuperación comercial HTTP/PG → bootstrap SQLite → exportar/publicar → bootstrap/binder | 1 aprobada, 63 fuera del filtro | [Nest](logs/recovery-http.log), [Flutter](logs/recovery-commercial-flutter.log) |
| npm run build | Aprobado | [log](logs/nest-build.log) |
| Nest suite ordinaria | 609 aprobadas; 401 omitidas por guards | [log](logs/nest-global.log) |
| Flutter build macOS debug | Aprobado | [log](logs/flutter-build-macos.log) |
| Flutter build Android arm64 debug | Aprobado, 31,57 s; multiarquitectura no acreditada | [arm64](logs/flutter-build-apk-arm64.log), [intento universal](logs/flutter-build-apk.log) |
| SQLite exportado desde código vigente | v11, 43 tablas; hash idéntico a captura S1 | [comparación](comparacion-er.json), [log](logs/sqlite-schema.log) |
| ER regenerado y --check | Coincide con capturas conservadas | [log](logs/er-check.log) |
| git diff --check | Flutter limpio; Nest conserva avisos CRLF previos y cero cambios S6 | logs/flutter-diff-check.log, logs/nest-diff-check.log |

El build universal falló al descargar JAR Flutter armeabi_v7a_debug y x86_64_debug
desde storage.googleapis.com. Se interrumpió su reintento automático tras unos
31 minutos; Flutter devolvió 0 al recibir SIGINT, lo cual **no** acredita APK.
El intento específico android-arm64, con artefactos ya disponibles, sí completó
y produjo app-debug.apk. No se cambiaron dependencias ni el proyecto Android
para eludir el fallo. Artefacto/hashes en `build-artifacts.json`.

La global incluye regresión de catálogo/CSV/proveedores/seguimiento, ventas,
recepción general, tickets y sincronización. Incluye gates de red standalone,
migración por huellas, SIGKILL y pruebas de recuperación. Sus 41 omisiones incluyen
el nuevo widget HTTP cuando no se proporciona URL; ese mismo caso se ejecutó
explícitamente con infraestructura en la suite HTTP final y pasó.

El único fallo global final es `physical_barcode_assignment_test.dart`,
«segundo plano conserva asignación y exige reanudar antes de agregar», línea 756:
espera una partida y encuentra dos. La primera global S6 tuvo 3488 aprobadas,
40 omitidas y dos fallos: este y timeout del editor. El fallo del lector ya fue
reproducido contra HEAD original en S1, no se atribuye por conjetura a trabajo
ajeno: [baseline original](../sesion-1-2026-11-19/flutter-lector-baseline-4328a5f.log).
No se cambió Caja para ocultarlo. P36 permanece parcial; la suite global no es verde.

## Evidencia de invariantes y recuperación

Las pruebas locales usan SQLite nativo, incluidos archivos privados en ambos
modos. Comparan filas persistidas y reabren antes de reintentar. PG prueba fallo
en segunda partida y rollback completo, locks/carrera, duplicados e intención
distinta. SIGKILL antes/después de COMMIT recupera cero o una aplicación.

HTTP usa SyncController/SyncService y handlers reales, sin mocks del servidor.
El caso de venta es una venta confirmada real: 3 → pedido 4 → venta 2 → recepción
4 = 5. Se prueban parciales, cierre, rechazo tardío con venta y cierre dependiente,
eco/replay a cliente vacío, reapertura y comparación de documentos/partidas,
movimientos, balances y pendientes entre terminal reconstruida y reabierta.
Pedidos independientes offline muestran solapamiento al conocerse, sin anularse.

Los tickets usan snapshots propios, medidos/piezas, precio real/cero/desconocido y
acumulado causal. Generación, cancelar selector, compartir/reimprimir y reintentar
se contrastan contra documentos/eventos/stock con gateways/selectores falsos.
Eso acredita aplicación, no envío externo ni impresión física.

La recuperación publica una historia comercial válida con selección/objetivo,
pedido confirmado, recepción parcial y cierre, además de ventas/crédito/caja.
Bootstrap/reexportación/publicación/binder conservan datos nuevos. Restore físico
usa staging/diario y valida huellas/integridad/FK. Las desconocidas conservan archivo
y sidecars. No se recibió respaldo operativo; no se inventa esa acreditación.
No se importó historia standalone ni se convirtió not_required a pending.

## Rendimiento y presentación

[performance.json](performance.json): una observación local, macOS arm64 con
Flutter tester/software rendering, SQLite en archivo, 1.000 variantes y 50 partidas.
Los valores no son percentiles, un SLA ni un presupuesto aprobado. Se cargó Arial
del sistema como Roboto en el test de medición; no se cambió la fuente de la app.
El entorno exacto (OS, memoria, CPU, SDKs, Node, PG) está en [entorno.json](entorno.json).

| Operación | Tiempo observado |
|---|---:|
| Sugerencias, 2 SELECT | 64,001 ms |
| Preparar/guardar 50 | 137,946 ms |
| Confirmar 50 | 105,259 ms |
| Listado, 1 SELECT | 5,584 ms |
| Recibir 50 | 129,476 ms |
| Leer detalle | 43,652 ms |
| Generar ticket pedido | 1771,277 ms |
| Generar ticket recepción | 2156,489 ms |

Payload medido: 39.856 bytes. Contrato: máximo 50 y 81.920 bytes UTF-8; el parser
HTTP ordinario acepta 100 KiB y los pedidos se envían individualmente. Los tests
de contrato/parser comprueban 50/51, Unicode y límite de sobre; el payload de
medición no pretende ser el máximo posible de 80 KiB.

PNG largo: pedido 880×32728, 5.375.283 bytes; recepción 880×33028, 5.375.018 bytes.
RGBA de recepción 116.258.560 bytes; RSS final 471.891.968 y máximo 614.301.696
del proceso completo de prueba, no memoria incremental exclusiva del ticket.
Se abrieron y revisaron recortes de inicio/medio/final en `visual/`, con nombres
largos, columnas, unidades e importes legibles; también se conservan PNG completos.
El recibo usa fecha sintética de época 1970 (1969 local); no es una compra real.
Generar ese PNG localmente no demuestra límites de memoria, compartir o spooler
de teléfonos/tablets. P33 permanece parcial sin presupuesto operativo aprobado.

UI: regresión a 320/1024 px y texto 1.5, foco/scroll/teclado simulado, captura,
revisión, parciales/cierre, descarte, conflicto y reapertura. Los PNG S5 siguen
siendo evidencia visual del mismo código de presentación; S6 no cambió widgets.
[devices.log](logs/devices.log) muestra Mac, Chrome e iPhone **simulador**, sin
teléfono/tablet físico. P34 conserva pendiente físico.

[printers.log](logs/printers.log) detecta la cola Brother_DCP_T530DW de macOS.
La factoría POS solo habilita Windows o Bluetooth Android; en macOS devuelve
unsupported. No se envió un trabajo por una vía nueva ajena al producto ni se
observó papel, desconexión/reintento o legibilidad física. P35 no ejecutado físico.

## Infraestructura, esquema y limpieza

Todo ensayo remoto fue loopback y sintético, sin cargar .env operativo:

- HTTP/recepción: clúster propio S4 `/tmp/pos-s4/pg`, 55494, supplier_s4,
  pos_nest_test_supplier_s4. Harness `test/support/supplier-orders-server.ts`;
  URL/esquema en [http-target.json](http-target.json). Solo su schema aislado
  `seg_phase3_http_59706_1795173691071` aplica DDL S1 para HTTP.
- Migración: clúster nuevo `/tmp/pos-s6-migration/pg`, 55491, supplier_s1,
  pos_nest_test_supplier_s1. Suite crea/elimina su schema supplier_s1_*.
- Pedidos: clúster nuevo `/tmp/pos-s6-orders/pg`, 55493, supplier_s3,
  pos_nest_test_supplier_s3; schemas supplier_s3_* por ejecución.
- Recuperación: clúster de ensayo S4 `/tmp/pos-s4/recovery/pg`, 55484,
  recovery_test/base pos_nest_test_recovery_s4. Guard comprueba base y
  data_directory antes de recrear **solo este fixture**. No reutilizar comandos
  de ensayo sobre una base operativa. Runtime separado sin permisos de DDL.

PostgreSQL de HTTP tiene su captura de estructura propia
[postgresql-estructura-ensayo.json](postgresql-estructura-ensayo.json), 37 tablas;
no representa catálogo operativo. SQLite S6 exportado coincide byte a byte con
tools/er/sqlite.json, SHA `6d7e208900821a89e5352060fa6448445de312f73277c4a37633b116503ea64c`.
No cambió DDL, tablas, columnas, migraciones ni generados Drift en S6. Se conserva
captura PG operativa S1; su estado actual no se consultó. --check no lo acredita.
Solo se actualizaron notas/ER por descripción vigente de recuperación.

[entorno-y-limpieza.json](entorno-y-limpieza.json) acredita eliminación completa
del schema HTTP antes de detener los cuatro clústeres propios. Los directorios
de ensayo se conservan; no se eliminó ninguna base desconocida ni operativa.

## Iteraciones y reproducción

Los logs sin sufijo final incluyen errores de desarrollo del ensayo, no nuevas
aprobaciones: fixture de performance sin last_event_id obligatorio, skip textual
no admitido por testWidgets, I/O nativo bajo reloj falso, selección no filtrada
cuando el servidor de ensayo ya contenía otros pedidos y falta de pump tras
editar antes de volver. Se corrigió el ensayo sin relajar invariantes. Dos
ejecuciones de widget se interrumpieron para corregir esperas; no cuentan como
aprobadas. Analyze intermedio señaló tres llaves de estilo; final sin incidencias.

Para reproducir, usar los comandos de la primera línea de cada log y las variables
de [comandos.md](comandos.md). Mantener `--concurrency=1` entre archivos HTTP que
comparten schema; la carrera interna de dos clientes sí es real. Los tests PG
exigen nombres/puertos/directorio de ensayo. Los guards no se deshabilitan.

La preparación no acredita instalación productiva, respaldo real, downgrade,
enrolamiento público completo de terminal vacía ni disponibilidad física. Las
comprobaciones posteriores y recuperación coordinada están en la guía de entrega.
