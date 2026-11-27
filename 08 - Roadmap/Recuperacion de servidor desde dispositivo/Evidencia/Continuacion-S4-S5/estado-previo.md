---
tipo: estado_continuidad
estado: s4_auditoria_ampliada_parcial_s5_parcial
sesion: 5
actualizado: 2026-11-09
---

# Estado y continuidad

## Estado actual

**S4 sigue parcial; S5 sigue parcial.** La auditoría actual corrigió omisiones de
proyecciones/procedencia, amplió validación/publicación/bootstrap a inventario
independiente y hechos financieros sin caja, y corrigió una carrera de push
financiero encontrada en regresión. Se mantiene base inicial + evidencia, sin replay.
**El encargo hasta S5 no está completo.** Ventas/ajustes/créditos/FIFO/conciliación/
cajas y catálogo completo siguen siendo dependencias técnicas pendientes; no hay
reducción de alcance aprobada ni impedimento externo identificado.

Estado vigente y detalle: [[Auditoria S4-S5]]. Los apartados siguientes y las
verificaciones originales conservan su fotografía histórica S1–S5; no atribuirles
las capacidades añadidas por esta auditoría. Logs/hashes/comandos nuevos en
`Evidencia/Auditoria-S4-S5`. S5 no incorporó transferencia ni vinculación y no
resolvió las familias comerciales de S4. No se inició S6.

Antes de implementar se verificaron los entregables/decisiones de S1 y el código
S2 existente sin commit. Se conserva base inicial con evidencia histórica sin replay,
corte limpio V1 confirmado en S2 y exclusión de borradores/cotizaciones/preferencias/
diarios, conservándolos en origen/respaldo. No se pidió volver a decidir esas reglas.

| Sesión | Estado | Salida / límite |
| --- | --- | --- |
| S1 Contrato y viabilidad | Completa; producto confirmado al iniciar S2 | Contratos, inventario, matriz y experimentos históricos; no integración A→B→C. |
| S2 Protocolo y destino | Completa; representación ampliada en S3 | Se preservan locks/autorización/staging. Sidecars de procedencia y checkpoint nullable documentados en contrato actualizado. |
| S3 Snapshot y paquete | **Completa para su alcance** | SQLite/WAL inmutable, diagnóstico, paquete canónico por lotes, revisión durable v10, conservación y evidencia. |
| S4 Motor y bootstrap | **Parcial, ampliada por auditoría** | Añade inventario independiente y hechos financieros sin caja; faltan catálogo, ventas, crédito/FIFO, ajustes, conciliaciones y caja. |
| S5 Pantalla y vinculación | **Parcial: preparación independiente** | Dos accesos, diagnóstico y consulta de destino con pausa de red; sin transferencia, reanudación remota ni vinculación. |
| S6 Ensayo | No iniciada | Matriz integral, copia instalada, hardware/energía y A→B→C. |

## Avance S5: preparación sin activación

Se contrastaron S1–S4 y los servicios reales antes de implementar. Sigue vigente
`commercial_recovery_complete=false` y el validador rechaza familias comerciales.
El instalador bootstrap actual crea solo una base privada nueva. **La dependencia
S4 no quedó resuelta; S5 no cumple cierre.** Alcance y verificaciones detalladas
en [[Verificacion S5]]; inventario, delta y logs en `Evidencia/S5`.

Implementado: acceso desde FirstRunSetupScreen y Configuración sin resetear setup;
RecoveryReadinessScreen muestra captura/fecha/diagnóstico/exclusiones y permite
comprobar URL, identidad/generación, autorización y eligibility por canal dedicado.
Standalone solo diagnostica localmente. Se cierran admisión HTTP operativa y WS
mientras está abierta; al volver se restablece solo el monitor previamente iniciado.
No se guarda token ni se modifica endpoint, identidad, checkpoint, refs o entregas.
No se genera/transfiere paquete ni se crea sesión remota. No hay botones ficticios
de publicación/vinculación ni éxito de recuperación anunciado.

17 archivos Flutter: siete componentes nuevos (servicio/puerto/inspector,
compuerta/cliente HTTP y dos widgets), cuatro archivos nuevos de pruebas, seis
editados (DI ×2, monitor, socket, onboarding y ajustes). Lista exacta en
[[Verificacion S5]]. Sin cambios NestJS, Drift ni migraciones; no build_runner.
54 archivos Flutter previamente sucios/no versionados y los 37 NestJS iniciales
conservan bytes; solo se añaden registros a las dos composiciones DI previas.

Verificación S5: analyze sin incidencias; 55 pruebas dirigidas de recuperación,
widgets y compuerta pasaron (incluyen regresiones anteriores; no sumar como nuevas).
Las 25 nuevas cubren dos modos/accesos, revisión, conservación SQLite, HTTP fixture,
rechazos y pausa de red. Build NestJS y 19 contratos pasaron sin nuevo ensayo PG.
Suite global: **3318 pasaron / 36 omitidas**. Después de precisar el texto sobre
preferencias externas y proteger el acceso durante guardados/sync previos, analyze
y las 55 dirigidas se repitieron sobre la entrega.
Logs y alcance temporal en `Evidencia/S5/README.md`.
No se hicieron verificaciones manuales de app instalada, reinicio de pantalla,
TLS real ni publicación/vinculación. No se avanzó a S6.

Siguiente paso: completar S4 comercial conforme a su matriz; luego completar S5
con paquete/protocolo, sesión durable, progreso y reanudación, confirmación/aborto,
rebootstrap con respaldo/diario, bloqueo por cambios posteriores y configuración
operativa coherente con binding nuevo y primera sincronización >H. El estado de
pantalla actual en memoria no reemplaza ese diario ni acredita esas capacidades.

## Avance S4: archivos, migración y evidencia

NestJS (raíz `pos-nest`):

- Nuevos `src/recovery/recovery-staging.service.ts`, `recovery-validation.service.ts`,
  `recovery-publication.service.ts`, `recovery-logical-schema.ts`,
  `baseline-bootstrap.service.ts`, `baseline-bootstrap.controller.ts` y
  `recovery-import.postgres.spec.ts`.
- Ampliados `recovery-session.service.ts`, `recovery.controller.ts`,
  `recovery-authorization.service.ts`, `recovery-admin.ts`, `recovery-schema.ts`,
  `recovery-contract.ts`, `recovery-runtime-policy.service.ts` y
  `server-state.service.ts`. `app.module.ts` registra servicios/migración;
  `sync.service.ts` mantiene watermark público ≥H también en preflight.
- Migración explícita `src/migrations/1794182400000-CreateRecoveryDataset.ts`:
  recovery_rows, recovery_datasets, recovery_dataset_chunks y
  recovery_bootstrap_grants; MAXVALUE seguro de secuencia de eventos. El runtime
  necesita UPDATE de esa secuencia para setval, sin ownership/DDL. No es automática.
- `recovery.postgres.spec.ts` adapta sus fixtures al esquema S4 y sustituye la
  expectativa histórica 501 por DTOs obligatorios. Nuevo arnés
  `test/support/recovery-s4-server.ts`; copia exacta del paquete S3 en
  `test/fixtures/recovery_s3`.

Flutter (raíz `pos_flutter`):

- Nuevos `lib/application/recovery/baseline_bootstrap_service.dart`,
  `baseline_bootstrap_transport.dart` y `baseline_bootstrap_installer.dart`.
- Nuevos adaptadores `lib/data/local/recovery/sqlite_baseline_bootstrap_installer.dart`
  y `http_baseline_bootstrap_transport.dart`.
- `test/data/local/recovery/baseline_bootstrap_test.dart`,
  `test/support/baseline_bootstrap_http_worker.dart` y fixtures S3 copiados.
- **Sin cambios nuevos de tablas/Drift ni versión**: sigue v10 de S3. No se ejecutó
  build_runner nuevamente. Los 43 archivos heredados inventariados al inicio
  conservan exactamente sus bytes; ver `conservacion.json`.

Comprobado con paquetes sintéticos, PostgreSQL/HTTP/SQLite reales y roles aislados:
validación idempotente; rollback del ensayo; publicación/artefacto/recibo atómicos;
respuesta perdida; reinicios Node y PostgreSQL; SIGKILL durante staging, ensayo
con negocio no confirmado y publicación; fallo tras setval sin reducir generador;
finalizaciones concurrentes; rechazo de negocio no soportado y clientes incompatibles;
refs reconstruidas y aborto pospublicación rechazado. C vacío instala H=99, edita
el proveedor recuperado y sincroniza solo el evento nuevo, con eco idempotente.
No se acredita todavía venta, abono, ajuste o inventario sobre baseline comercial.

Verificaciones registradas (se solapan): build Nest pasó; 37 dirigidas S4/contrato;
43 de regresión S2/contrato; 56 suites/844 pruebas de regresión con PostgreSQL;
26 suites/551 pruebas sin PG. Flutter: analyze sin incidencias; suite global
3294 pasaron/36 omitidas; después de últimas comprobaciones locales, toda
recuperación 30/30 y arnés HTTP real 1/1. Logs finales y fallos intermedios en
`Evidencia/S4/README.md`; no atribuir a la corrida global cambios posteriores.

Solo bases fixture explícitas, sin .env productivo. Clúster nuevo S4
`/tmp/pos-recovery-s4-pg`, 127.0.0.1:55484; dos bases UTF8 de recuperación y
regresión. Se reutilizó el clúster fixture S2 para sus regresiones. Sin commits,
despliegue, modificación de origen productivo ni cambio de eventos a pending.

## Siguiente paso obligatorio

Continuar S4 implementando validadores/materializadores y bootstrap inverso de
las familias comerciales faltantes. Construir paquetes de corte completos con
procedencia existente (no reparar los harness históricos inventando hechos),
comparar importes/cantidades exactos, remanentes/FIFO/conciliaciones/cierres/saldos
y probar ventas, abonos, ajustes e inventario nuevos y sync sin duplicaciones.
Completar la matriz S1 de bootstrap concurrente y reanudación/publicación local.
**No habilitar las partes dependientes de S5 ni marcar S4 completa con el subconjunto actual.**
La preparación independiente ya añadida se limita al apartado S5 anterior.

## Registro histórico de S3 (conservado)

Los apartados siguientes describen la implementación y evidencia al cierre de S3;
las capacidades S4 actuales son las del apartado anterior y [[Verificacion S4]].

## Implementado en S3

- `DriftRecoverySnapshotSource` usa exclusión del executor Drift y VACUUM INTO
  fuera de una transacción. SQLite incluye WAL correctamente; espera writers en
  curso y bloquea operaciones nuevas del executor durante la captura. Otro proceso
  escritor queda protegido por el snapshot transaccional SQLite. Metadata, conteos,
  fechas, H, diagnóstico y exportación se obtienen de la misma copia readOnly.
- Huella DDL/índices/triggers reconocida e integrity_check; diagnóstico de FK,
  pending/failed/shared not_required, contratos/agregados/rangos/fechas incompatibles,
  dependencias ausentes, secuencias duplicadas, incidentes sin resolución acreditada,
  efectos huérfanos, intención reservada, undo y diferencias de libro/saldo.
  Avisos de cobertura/identidad legada/rechazos históricos separados de bloqueos.
- Evidencia original sin handlers ni push. Identidades/estados/versiones intactos
  en origen; costos unknown siguen null. Venta/línea usan confirmación y snapshot
  original, no catálogo actual. Refs canónicas UUIDv5 y conjunto sin duplicados;
  originales conservadas localmente. Totales NUMERIC de caja exactos, sin double.
- Conciliación entregada se contrasta con payload, rama/revisión y hechos físicos;
  un efecto reconocido se exporta una vez. Documento perdedor va a sidecar; cuando
  un saldo aún señala al perdedor, se enlaza al reconocimiento oficial con su
  referencia original conservada en projection_provenance. No se escriben esos
  cambios en la base origen. S4 mantiene la comprobación comercial completa.
- Snapshot y paquete quedan en ubicaciones privadas separadas. Canonicalidad,
  hashes, límites, PK ordenadas, extras y rutas se verifican antes del rename.
  Cancelación/fallo limpia solo su staging; paquete válido y captura se conservan.
  SIGKILL real del worker fixture, regeneración idéntica y limpieza del temporal
  identificado verificados. No hay barrido global de intentos ajenos.
- Servicios/puertos registrados por DI. No se añadió UI, HTTP, health, push, pull,
  preflight, WebSocket ni cambios de endpoint desde estos servicios. Standalone
  ofrece diagnóstico local y bloquea paquete remoto, sin promover not_required
  ni insertar refs.

## Migración local y corte para S5

Drift **v10**, una tabla técnica `recovery_local_state` y 114 triggers sobre las
38 tablas previas (39 tablas en total). La revisión avanza por escritura de fila,
incluyendo entregas, refs, checkpoints y diarios, dentro de su mismo commit.
Rollback no avanza. Identidad/generación/dataset son nullable; origen legado
conserva null y legacy_unknown. No se fabrica generación.

`prepareAppDatabase` reconoce huellas completas v8/v9/v10 y migra aditivamente
v8→v9→v10 o v9→v10. Preserva filas y estados en ambos modos; desconocidos se
rechazan conservando archivo y sidecars. Restore continúa migrando solo su staging.
No se hizo migración ni apertura sobre una instalación productiva.

`cut.json` conserva package_id/cut_at, revisión, SHA del snapshot, identidad y
dataset anterior. `package-receipt.json` registra digest y ubicación. Se reabre el
corte verificando su hash. `hasChangesSince` compara revisión/identidad/dataset y,
si coinciden, otra captura/hash: un restore no puede ocultar cambios por volver a
usar el mismo contador. S5 deberá excluir escrituras también entre esa comprobación
y la sustitución/vinculación; esa coordinación aún no está implementada.

## Formato y compatibilidad

Formato `pos-server-recovery/1`: manifest.json canónico y chunks NDJSON de una
entidad, hasta 1000 filas/4 MiB, SHA-256 sobre bytes UTF-8 exactos con LF final.
Límites 100000 chunks/100 GiB y manifest 16 MiB. Lectura por cursor/una fila,
SQLite con temp_store=FILE/cache 2 MiB y buffers por lote. Manifest y descriptors
se conservan acotados por sus límites. No se transmite source.sqlite/cut.json ni
el informe/recibo privado, credenciales, tokens o archivos de configuración.

Origen legado sin generación permanece explícitamente desconocido. El checkpoint
preserva solo un pull completo conocido: nunca se usa la fecha de preflight.
Ausencia de checkpoint se representa null/null y se advierte; cursor conocido sin
fecha conserva ese cursor y fecha null. Se corrigió en S2 su exigencia accidental
inicial de fecha, que no debía convertir la incertidumbre en una fecha inventada
ni exigir contactar al servidor perdido para rescatar un corte limpio.

S3 necesitó añadir a recepción S2 `event_provenance` y `projection_provenance`,
además de concretar sidecars ya reservados. Requiere ese receptor actualizado.
Conserva secuencia SQLite observada como procedencia, no como secuencia original
del emisor; events.local_sequence será null. Fechas del servidor ausentes no se
fabrican: updated_at_server desconocido de eventos es null y S4 debe usar fecha
importada con procedencia explícita cuando PostgreSQL la requiera.
`dependency_closure=unchecked` reserva la acreditación autoritativa a S4.

## Archivos y conservación

Flutter: `lib/application/recovery/` (puertos, captura, diagnóstico/contratos,
serialización, paquete/lector y procedencia), `lib/data/local/recovery/` (adaptadores
SQLite/Drift y mapeo cerrado); `app_database.dart/.g.dart`, reconocimiento/evolución
física, tabla y DDL de revisión, y las dos composiciones DI. Pruebas nuevas en
`test/data/local/recovery/` y worker aislado en `test/support/`.

Se actualizaron expectativas del esquema actual y helpers de fotografías de
negocio para separar el contador técnico, sin retirar verificaciones de eventos,
refs, checkpoints, dinero o mercancía. El inventario exhaustivo de **43 archivos
Flutter** con SHA-256, incluidos los nuevos y tests, está en
`Evidencia/S3/archivos.json`; también el patch completo contra HEAD inicial.

NestJS: solo `src/recovery/recovery-schema.ts`, `recovery-contract.ts` y
`recovery-contract.spec.ts`. Los otros **19 archivos** inventariados de S2 se
mantienen byte por byte; preimagen S2 y delta de los tres modificados verificados
contra hashes de su evidencia. No se restauró ni limpió trabajo ajeno.

Análisis: Contrato S3, Verificación S3, este estado, notas aditivas de Contrato
S1/S2 y matriz/plan; evidencia S1/S2 conservada. HEAD Flutter sigue
`d95f0c29119d0f754bc8c0795b70324dc292d42f` y NestJS
`cd94513a144ed8acbbf15196b502bfe097f977f6`. Sin commits ni despliegues.

## Verificación de cierre S3

- build_runner: pasó; huella fresca/migrada v10, conservación/rollback y rechazo
  no destructivo de desconocidos acreditados por pruebas actuales.
- dart analyze final: **No issues found!**
- Suite global Flutter: **3288 pasaron / 36 omitidas**, sin fallos en su corrida
  con concurrencia 2. Después de los últimos ajustes de exportación se repitieron
  **27 pruebas S3 sobre el código final**, todas pasaron. No sumar ambas cifras.
- NestJS: build y **19 contratos** pasaron; parser real acepta bytes Flutter,
  sidecars y representación null del checkpoint. No se repitió PG porque no se
  modificaron DDL, exclusión, autorización ni persistencia de staging.
- Volumen final: 20001 eventos y 20001 proveedores; snapshot **9539584 bytes**,
  NDJSON **22291065 bytes**, **65 chunks**. Captura **150 ms**, proceso completo
  **4743 ms**; RSS inicial **274710528**, pico muestreado **326713344**,
  aumento **52002816 bytes**. Es el proceso Flutter de pruebas, no un máximo de
  heap ni acreditación de todos los dispositivos/100 GiB.
- Éxito, fallo de espacio inyectado, cancelación, SIGKILL, WAL y escritura en otro
  isolate, origen/admisión negativa, integridad/corrupción y corte posterior
  verificados. Fuente antes/después conserva todas sus tablas, incluido control.
- Fallos intermedios conservados: probe PK duplicada, errores/avisos de análisis,
  fecha con microsegundos rechazada por S2, comparaciones antiguas del contador,
  fixture newer-version y timeout UI de proveedores; este último pasó al repetir
  la suite dirigida. Una edición errónea del worker se detectó y corrigió, y su
  corrida intermedia se interrumpió antes de repetir limpia. Ver logs exactos.

## Cierre histórico de S3 y relevo a S4

**Al cierre de S3 se detuvo el trabajo antes de S4.** El relevo indicaba, cuando se
solicite: releer AGENTS/contratos S1–S3, matriz, inventarios/huellas, verificaciones
y árboles reales. Implementar validación tipada, clausura completa, FIFO/caja/libros,
publicación PG y bootstrap según S1, sin handlers de replay ni push normal.
El gate S2 todavía bloquea la escritura de negocio incluso al motor inexistente;
S4 necesita una vía de publicación controlada bajo el lock, no un bypass libre.

No hay prueba con copia productiva, app instalada, TLS/transferencia real, pérdida
eléctrica o A→B→C. El experimento S1 era un harness histórico v9, no importador de
esta tabla técnica ni prueba integral vigente. Las omisiones por flags no son
pruebas aprobadas. Los paquetes siguen candidatos a la validación S4; admitir
transporte/diagnóstico local no equivale a publicar un servidor recuperado.

## Registro histórico de S2 (conservado)

Las afirmaciones de esta sección describen el cierre de S2, antes del trabajo S3
resumido arriba; sus omisiones Flutter no describen el estado actual.

### Implementado en S2

- `GET /recovery/eligibility`: cuenta todas las 33 tablas de negocio/eventos/refs/
  conflictos, sin filtro active/saldo/synced. Solo semillas unitarias exactas S1,
  ausentes admitidas, control técnico permitido y migraciones conocidas. Catálogo
  desconocido/columnas/tipos/enums o huella divergente bloquean. Health 0 no basta.
- CLI local `recovery-admin`: migrate, status, enable/disable, grant/renovación;
  deshabilitado por defecto, secretos 256 bits hasheados, TTL 30 min y scope de
  intento/servidor/generación/paquete/digest/origen. Sin endpoint administrativo
  público y sin copiar credenciales del dispositivo.
- Identidad/generación durable y health con H/negociación. Guard por metadata en
  todas las rutas de sync/conflictos/informes y WS. Legado 426, generación ajena
  409, recovering 423, binding/bootstrap obligatorio. Credencial recovery no sirve
  para sync. Canales WS genéricos sin autenticación eliminados.
- Inicio idempotente, chunks NDJSON/bytes SHA-256 privados en PostgreSQL, límites,
  progreso paginado y CAS de aborto. Ack después del commit. Repetir contenido
  idéntico no duplica; cambiarlo se rechaza. No se ejecutan handlers históricos.
- Singleton FOR SHARE/UPDATE y triggers BEFORE STATEMENT en las 33 tablas para
  INSERT/UPDATE/DELETE/TRUNCATE: incluidos jobs/seed, conflictos, referencias y
  rutas de error. Estado recovering sobrevive a reinicios/expiración. Seed no
  corrige unidades alteradas ni escribe durante recuperación.
- Runtime SQL separado de propietario/operador: arranque rechaza rol privilegiado,
  propietario/miembro o con CREATE. Roles de ensayo no pueden desactivar gate,
  omitir triggers ni crear tablas. Precondición real: retirar procesos/credenciales
  antiguas; no se operó sobre infraestructura productiva.
- Estados y DTOs de validación/finalización definidos; endpoints responden
  **501 sin transición ni éxito ficticio**. PK tipadas, clausura y publicación
  quedan para S4. Los sidecars requeridos por S1 tienen nombres wire explícitos;
  todavía requieren adaptadores/validación de negocio.

### Migración explícita y operación

`src/migrations/1794096000000-CreateRecoveryProtocol.ts`, registrada en
`app.module.ts` y CLI. Crea seis tablas: server_state, recovery_sessions,
recovery_chunks, recovery_authorizations, recovery_audit y sync_bindings;
constraints/índice de intento único y función/triggers de exclusión. Se aplicó
solo a bases de ensayo nuevas. Up/down/up preservó las unidades; down rechaza
negocio/modo activo/dataset/bindings o intentos no abortados.
`synchronize=false` y `migrationsRun=false` se conservan. La app exige la migración
previa; no hace DDL/recuperación automática al arrancar.

S4 deberá ampliar la migración/inventario técnico y habilitar una vía de publicación
controlada bajo el lock exclusivo: el gate S2 bloquea también cualquier escritura
de negocio de un motor todavía inexistente. No desactivar triggers ni aceptar un
bypass global/GUC libre. Dataset/generación/H/recibo/negocio se confirmarán juntos,
como exige S1. No basta devolver ready_to_commit al terminar de recibir chunks.

### Archivos modificados en NestJS

Relativos a `/Users/benjamin/Library/CloudStorage/GoogleDrive-benjamin94833@gmail.com/My Drive/Projects/POS/pos-nest`.
Inventario y SHA-256 exactos: `Evidencia/S2/archivos.json`.

- `src/app.module.ts`
- `src/events/events.gateway.ts`
- `src/inventory/inventory-unit-seed.service.ts`
- `src/main.ts`
- `src/migrations/1794096000000-CreateRecoveryProtocol.ts`
- `src/recovery/recovery-admin.ts`
- `src/recovery/recovery-authorization.service.ts`
- `src/recovery/recovery-body-parser.ts`
- `src/recovery/recovery-contract.spec.ts`
- `src/recovery/recovery-contract.ts`
- `src/recovery/recovery-eligibility.service.ts`
- `src/recovery/recovery-errors.ts`
- `src/recovery/recovery-runtime-policy.service.ts`
- `src/recovery/recovery-schema.ts`
- `src/recovery/recovery-session.service.ts`
- `src/recovery/recovery.controller.ts`
- `src/recovery/recovery.postgres.spec.ts`
- `src/recovery/server-state.interceptor.ts`
- `src/recovery/server-state.service.ts`
- `src/sync/sync.controller.ts`
- `src/sync/sync.service.ts`
- `test/support/recovery-server.ts`

Análisis: actualizados Contrato S1, Plan, Aceptación y mapa S1, nota del inventario
y este Estado;
creados Contrato S2, Verificación S2 y Evidencia/S2 (comandos/logs, fallos,
identidad de cluster, hashes y patch). Guía de sesiones y evidencia S1 conservadas.
Flutter no tiene archivos editados por esta sesión.

### Verificación y evidencia

- Build final: **pasó**.
- Dirigidas finales con PostgreSQL aislado y módulo real en dos procesos:
  **2 suites / 39 pruebas pasaron** (24 PG/HTTP/WS + 15 contrato).
- Regresión amplia con PostgreSQL en otra base aislada: **56 suites / 840 pruebas
  pasaron**, 24 S2 omitidas por flag exclusivo y ejecutadas en la dirigida.
- Regresión sin PG: **26 suites / 547 pruebas pasaron**; omitidas las PG según flag.
  Son ejecuciones con solapamiento, no una suma de pruebas únicas.
- Salud 0 con proyecciones/rechazos/refs/conflictos; semilla exacta/alterada;
  dos inicios iguales/distintos; reserva vs writer de producto/conflicto y
  push/report HTTP; acceso/identidades/protocolo/bindings/cursores; repetición,
  alteración/tamaño/integridad; SIGKILL/reinicio Node, reinicio PostgreSQL,
  renovación y aborto; lecturas/WS bloqueados y ausencia de negocio en staging.
- CLI real en base nueva distinta: migrate/enable/grant/disable, archivo 0600,
  hash verificado y token revocado. Nunca se guardó el secreto en el vault.
- `git diff --check` pasó. Fallos y omisiones registrados en [[Verificacion S2]],
  con todos los intentos disponibles, incluido harness de restart interrumpido.

Cluster nuevo exclusivo `/tmp/pos-recovery-s2-pg`, loopback:55482; bases UTF8
`pos_nest_test_recovery_s2`, `pos_nest_test_recovery_admin`,
`pos_nest_test_recovery_regressions`, `pos_cash_test_recovery_regressions`.
Sin .env productivo; sin consultar/modificar datos productivos ni desplegar.
Cluster detenido al terminar, archivos temporales conservados para inspección;
la suite crea fixtures nuevos y no debe apuntarse a una base ajena con esos nombres.

### Límites y conservación

- No hay publicación, recibo real, baseline descargable, binding emitido por
  bootstrap, validación tipada/FK/PK entre chunks ni ensayo A→B→C; son S4/S6.
- No hay paquete/diagnóstico/UI Flutter ni pruebas de red standalone nuevas;
  no se editó Flutter ni se alteraron sus reglas LocalEventRef/not_required.
- El caso completed/abort y binding acreditado usan fixtures SQL explícitos;
  verifican los guards, no una publicación o instalación de baseline real.
- Rollback precommit de chunk se probó por rollback explícito; el SIGKILL fue
  después de ack durable. Caída durante validación/publicación queda para S4/S6.
- Sin TLS real, volumen máximo/100 GiB, auditoría productiva/retirada de procesos
  antiguos o copia instalada. El runtime es servidor confiable; un administrador
  SQL que cambie el control está fuera del protocolo. No se entrega acceso SQL
  arbitrario a clientes por tener un binding.
- No se ejecutó Flutter analyze/test sin cambios Flutter, ni e2e antiguo con
  entorno no aislado, ni lint --fix global que tocaría archivos ajenos.
- Código sin commits de esta sesión. NestJS inició limpio en
  `cd94513a144ed8acbbf15196b502bfe097f977f6`; Flutter sigue limpio en
  `d95f0c29119d0f754bc8c0795b70324dc292d42f`. Cambios ajenos del vault preservados.



Entregables/evidencia S1 permanecen en sus documentos y `Evidencia/S1`;
85 regresiones Flutter, 2 experimentos SQLite y 155 contratos NestJS históricos.

Ambos clústeres fixture quedaron detenidos al terminar, después de verificar
`data_directory` contra sus rutas exactas. Se conservan sus archivos temporales.
