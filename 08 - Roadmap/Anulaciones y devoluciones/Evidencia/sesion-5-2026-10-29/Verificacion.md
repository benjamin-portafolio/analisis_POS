# Sesión 5 — verificación integral y habilitación

Fecha de registro: 2026-10-29, America/Mexico_City. Se leyeron los tres AGENTS,
las dos guías offline, los cinco documentos canónicos, el contrato técnico y
la evidencia de sesiones 1–4. Se preservaron sus cambios sin commit. La matriz
[A01–A30/S01–S20](../../Matriz%20de%20aceptacion.md) registra resultado y evidencia
por caso; sus claves se desarrollan aquí. Las pruebas previas se reutilizaron,
pero se ejecutó verificación nueva antes y después de habilitar.

## Entorno y aislamiento

macOS 27.0.1 (26A434), host arm64; Flutter 3.41.6 (db50e20168), Dart 3.11.4,
Node 26.0.0, PostgreSQL 18.4 de Postgres.app. SQLite nativo **3.53.2**, consultado
mediante el paquete sqlite3 resuelto por el proyecto ([consulta](sqlite-version.log)).
Los widgets se ejecutaron con Flutter sobre macOS a **1280×900, DPR 1**; fuentes
Arial cargadas como TabletQA/Roboto y MaterialIcons reales. No tablet física.

Clúster creado exclusivamente para esta sesión: `/tmp/pos-session5/pg`, puerto
55485, loopback, usuario `pos_session5`, autenticación trust local y contraseña
ficticia `isolated`. Bases nuevas `pos_cash_test_session5` (suite PG) y
`pos_nest_test_session5` (arneses HTTP); esquemas temporales por ejecución.
No se cargó .env de producción. Cada arnés HTTP instala las migraciones
explícitas después de preparar su esquema vacío; los tests comprueban up/down
sin retirar evidencia existente. No hubo despliegue ni consultas a bases de uso.

SQLite usa archivos en directorios temporales. A/B/C/D conservan el escenario
integrado anterior; E/F añaden comandos/handlers públicos, sin
`isolatedSyncHarness`. Snapshot/restore dirige path_provider a temporales antes
de abrir AppDatabase. Los tests DI hacen lo mismo. Capacidades se guardan en
archivos de instalación temporales y por endpoint; no forman parte del respaldo
comercial. Restaurar en otra instalación exige negociar su servidor.

## Resultados finales y comandos

| Control | Resultado | Evidencia |
| --- | --- | --- |
| `dart analyze` | Sin incidencias, exit 0 | [log](dart-analyze-final.log) |
| Focal SQLite/contratos/entrega/capacidades/DI/widgets | **242 aprobadas**, exit 0 | [log](flutter-focal-final.log) |
| HTTP real con PostgreSQL y SQLite A–F, incluida UI | **1 escenario compuesto aprobado**, exit 0 | [log](http-acceptance-final.log) |
| Widgets con fuentes reales y capturas | **7 aprobadas**, exit 0 | [log](visual-final.log) |
| `flutter test --no-pub --reporter expanded` final | **2983 aprobadas, 27 omitidas, 3 fallos previos**, exit 1 | [log](flutter-suite-final.log) |
| `npm run build` | Correcto, exit 0 | [log](backend-build.log) |
| `RUN_POSTGRES_INTEGRATION=1 npm test -- --runInBand` | **52 suites / 748 aprobadas / cero omisiones**, exit 0 | [log](backend-tests.log) |
| `git diff --check` en ambos proyectos | Correcto | [log](diff-check.log) |

La focal ejecutada:

```sh
flutter test --no-pub \
  test/application/commands/ventas/sale_adjustment_void_test.dart \
  test/application/commands/ventas/sale_adjustment_return_test.dart \
  test/application/commands/ventas/sale_reconciliation_test.dart \
  test/application/sync/payloads/sale_adjustment_contract_test.dart \
  test/application/sync/sale_adjustment_delivery_test.dart \
  test/application/sync/sale_adjustment_availability_test.dart \
  test/data/local/drift/sale_adjustment_schema_test.dart \
  test/data/local/drift/sale_adjustment_backup_test.dart \
  test/presentation/pages/ajustes \
  test/core/di/sale_adjustment_dependencies_test.dart --reporter expanded
```

Backend, desde pos-nest, con DATABASE_HOST=127.0.0.1, DATABASE_PORT=55485,
DATABASE_USER=pos_session5, DATABASE_PASSWORD=isolated,
DATABASE_NAME=pos_cash_test_session5 y RUN_POSTGRES_INTEGRATION=1.
No hubo cambios de esquema Drift en sesión 5: no se regeneró ni cambió
schemaVersion 8. El manifiesto compara hashes de entrada y salida de los archivos
anteriores y confirma que el generado permanece intacto. No se modificaron
fixtures compartidos ni dependencias.

Para repetir HTTP: crear un clúster nuevo con initdb/pg_ctl y bases con los
prefijos de prueba anteriores; instalar uuid-ossp en public de la base HTTP.
Arrancar `test/support/variant-tracking-server.ts` con DATABASE_* de esa base y
POS_PHASE3_URL_FILE temporal. Arrancar `test/support/sale-adjustments-server.ts`
con POS_ADJUSTMENTS_URL_FILE diferente. Leer ambas URL reales de los JSON y
exportar POS_ADJUSTMENTS_SYNC_URL/POS_ADJUSTMENTS_LEGACY_URL al ejecutar:

```sh
flutter test --no-pub test/integration/sale_adjustments_server_test.dart --reporter expanded
```

Cada repetición requiere arnés/esquema nuevo: el escenario termina insertando un
tipo desconocido deliberadamente. [Script utilizado](run-http.py) y [URL/esquema
finales](http-acceptance-final.json). El binding de widgets tiene HttpOverrides
desactivado durante el ensayo: las peticiones llegan a NestJS y PostgreSQL.
`_SwitchableLink` corta explícitamente el transporte del cliente E/F y lo vuelve
a conectar; las peticiones online usan http.Client real. `_LosePushResponse`
descarta una respuesta recibida después del commit, no simula un ACK local.

Variables visuales: POS_SESSION4_FONT=`/System/Library/Fonts/Supplemental/Arial.ttf`,
POS_SESSION4_ICONS=`/opt/homebrew/Caskroom/flutter/3.41.6/flutter/bin/cache/artifacts/material_fonts/MaterialIcons-Regular.otf`,
POS_SESSION4_VISUAL_DIR apuntando a `visual` de esta evidencia. El nombre SESSION4
en esas variables se conserva por compatibilidad con los tests existentes.

## Evidencia de 5A

- **V/R/C:** suites SQLite de anulación y devolución y 127 contratos Dart.
  Dinero recibido/no recibido, transferencia, crédito sin/con abonos y otra
  deuda, FIFO/saldo a favor, consumos directos/recetas, varios destinos, unidades
  medidas y residuo 33/34/33; incremento cero sin filas financieras cero.
  Originales comparados, catálogo cambiado/inactivo, unicidad y límites,
  reintento/cambio de contenido, dos formularios, milisegundos, medianoche y
  reapertura. Triggers inyectan fallos por familia; el diario durable permanece,
  mientras evento/refs/documentos/stock/caja/crédito hacen rollback.
- **U:** tres archivos de widgets de ajustes. Hoy/detalle, formularios, cancelación,
  commit fallido/captura estable, doble toque y comprobante después de commit;
  bruto/ajustes/neto, métodos, beneficio histórico y costo desconocido.
- **B:** `sale_adjustment_backup_test.dart`, snapshot/restore real con pendiente
  y con incidencia, comparando identidad, referencias, cursor y efectos.
- **D:** `sale_adjustment_dependencies_test.dart`, configuración DI pública real
  de ambos modos. Dos llamadas al comando producen un solo documento; standalone
  no construye cliente HTTP ni abre servicios remotos al arrancar su runtime.
  Cambiar luego a server_sync deja los eventos not_required y sin referencias.
  Servidor sin conocimiento previo bloquea antes del diario; tras capacidad
  conocida registra pending/refs. El ensayo HTTP acredita su aceptación real.
- **G:** suite global y regresiones existentes de cobrar, abonos, cotizaciones,
  granel, recetas y corte; omisiones y tres fallos previos separados abajo.

## Evidencia de 5B y criterio de habilitación

- **P:** `sale-adjustments.postgres.spec.ts` dentro de las 748 pruebas backend:
  migraciones, manipulación, atomicidad/rollback, duplicates originales de
  estados terminales, eventId/operationId en carreras, dos parciales sobre base
  común, devolución/anulación/sobredevolución, abono concurrente/FIFO,
  inventario compartido y corte que espera causalmente su ajuste.
- **L/Q:** entrega local y conciliación SQLite: dependencia ausente/transitoria o
  terminal; ocho resultados de ACK/duplicate; validación de evidencia,
  reconocimiento/recuperaciones explícitas, revisión obsoleta, rechazo,
  idempotencia y rollback sin retirar efectos físicos ya declarados.
- **H, A–D:** confirmación→ajustes sucesivos→corte con base efectiva; preflight
  paginado sin saltar cursor global; ACK/eco/retry sin efecto doble. Perdedor
  conserva documento, stock/dinero, causa y diferencia local. Restauración real
  con pendiente antes de push, reapertura con incidencia, conciliación con
  pérdida de respuesta después de commit, retry/eco, corte nuevo y corte anterior
  serializado idéntico. D vacío reconstruye el oficial por pull de límite 1.
- **H, E/F (nuevo):** capacidades negociadas por HTTP; sin bypass en comandos ni
  handlers. Hoy→devolución de una pieza capturada offline en dos SQLite. Se
  verifica pending/refs y fallo de transporte sin cambiar identidad; reconexión,
  ganador y perdedor. UI muestra incidencia; una segunda devolución oficial
  vuelve obsoleta la revisión preparada y el commit local se rechaza sin efectos.
  Se revisa nueva intención desde UI; una tercera devolución oficial se adelanta
  a su push y el servidor rechaza esa conciliación. La evidencia y la incidencia
  permanecen; UI consulta causa, prepara otra intención y obtiene aceptación.
  La otra tablet la recibe: stock registrado/oficial **11/11**, diferencia **0**,
  revisión comercial **3**, neto de ventas **0** en ambas; reconciliar no suma otra
  devolución comercial. Nueva recepción tampoco duplica. La captura local fallida
  se muestra «captura sin aplicar», separada del evento rechazado y del aceptado.
- **K:** `sale_adjustment_availability_test.dart`: desconocido bloqueado,
  compatible, reinicio con archivo real y red caída, endpoint nuevo bloqueado,
  503 conserva conocimiento, servidor sin capacidad revoca incluso offline,
  404 revoca y recuperación compatible. Archivo corrupto falla cerrado y escritura
  concurrente es atómica; error al persistir incompatibilidad no se trata como
  desconexión ni permite la caché antigua. Push exige **ambas** capacidades,
  probado por separado sin cada una: cero POST y efectos/identidad pendientes
  intactos. Servidor legacy HTTP también bloquea y un evento desconocido no se
  omite avanzando el cursor.

Antes de conectar la DI pública pasaron [integración/conflictos/conciliación](http-integration-verified.log)
y [correcciones UI](http-ui-corrections.log). Tras ello se inyectó
SaleAdjustmentAvailability en servicios y handlers y se acreditaron de nuevo
DI/HTTP/UI con el código final. No queda compuerta temporal en la configuración
pública; el flag de arnés solo evita negociar en pruebas aisladas anteriores.

## Correcciones, fallos y límites

Correcciones de esta funcionalidad:

1. Persistencia de capacidades por endpoint y negociación perezosa: standalone no
   inicializa health; una respuesta incompatible revoca el permiso offline.
2. Botón «Consultar estado actualizado»: `setState` ahora tiene callback síncrono;
   se corrigió la aserción detectada al recorrerlo después de rechazo/aceptación.
3. Identidad estable del bloque de líneas del formulario: la cantidad y destino
   permanecen visibles al revisar consecuencias. UI HTTP verifica el texto `1`.
4. Diario sin commit diferenciado de entrega pendiente; después de resolver se
   desactiva recuperar declaraciones históricas. Originales y cortes no cambian.
5. Push exige capacidad de ajustes **y** conciliación; bloqueo antes de POST.

La corrida global inicial añadió un error de compilación por exponer un miembro
nuevo de SyncHealthService ante un fake que implementa su interfaz. Se corrigió
haciendo privado ese detalle. No es un fallo previo. La inspección de capturas
corrigió además el etiquetado inicial que usaba localSequence: el adaptador no lo
incluye; ahora usa applicationStatus explícito para diarios sin commit. Hubo
fallos de preparación del test HTTP (árboles perezosos, scroll horizontal,
conteos globales de otras ventas y cursor previo a eventos válidos nuevos);
se corrigió el arnés, conservando sus logs de desarrollo. No son aceptación.
Una corrida global intermedia se interrumpió al ampliar el control de capacidad;
la última corrida completa es la que se informa al pie.

Los tres fallos globales previos documentados en sesiones 1–4 son caja que espera
dos textos `$109.00` y encuentra uno (`caja_screen_test.dart`), y finder Card
ambiguo en `sale_barcode_weighing_test.dart`, grams=false/true. No se editaron
esos archivos para forzar resultados. No se declara suite global Flutter verde.
Las omisiones tampoco acreditan aceptación; HTTP se ejecutó aparte con sus URL.

Capturas inspeccionadas: [Hoy](visual/today-1280x900.png),
[detalle original](visual/sale-detail-1280x900.png),
[anulación](visual/void-1280x900.png), [devolución](visual/return-1280x900.png),
[incidencia](visual/incident-1280x900.png), [pie](visual/incident-bottom-1280x900.png),
[Hoy servidor](visual/server-today-1280x900.png),
[devolución servidor](visual/server-return-1280x900.png),
[comprobante pending](visual/server-adjustment-receipt-1280x900.png),
[conciliación pendiente](visual/server-reconciliation-pending-1280x900.png) y
[resuelta](visual/server-reconciliation-resolved-1280x900.png).
Texto legible y controles accesibles por scroll, sin overflow. El ticket original
conserva el importe y contenido original; se cargó Roboto en el test para no
confundir los bloques Ahem de una primera captura con el documento real.

No se verificó impresora física, destinatario real de compartir, banco ni
hardware tablet. Un PNG no acredita papel, y un método transferencia registrado
no acredita movimiento bancario. Estos límites físicos se registran aparte del
cierre automatizado solicitado. No hay despliegue ni migración de bases de uso.


Resultado global final confirmado: **03:03 +2983 ~27 -3**, exit 1. Solo los tres
fallos previos identificados arriba; cero errores nuevos de esta funcionalidad.
[Clúster detenido](cleanup.log). Estado final: **standalone y server_sync
habilitados en código**, con compatibilidad real y sin despliegue.
