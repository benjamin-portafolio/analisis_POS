---
tipo: evidencia_verificacion
sesion: 4
estado: completa_con_evidencia_comercial
actualizado: 2026-11-10
---

# Verificación vigente S4 — cierre de continuación

**S4 completa** según [[Cierre tecnico S4-S5]] y [[Estado y continuidad]].
La evidencia final está en `Evidencia/Continuacion-S4-S5/README.md`: integración
comercial real aislada, pruebas negativas/crashes y regresiones con alcance temporal
explícito. S6 no iniciada; no se acredita recuperación productiva.

## Fotografía histórica anterior — parcial en su fecha

Lo que sigue conserva la entrega original. Sus pendientes y afirmaciones de
capacidad describen ese momento, anterior al cierre enlazado arriba.


# Verificación S4 — avance parcial

**S4 no está completa.** Se implementó y ensayó el motor transaccional y un recorrido
vertical real para unidades, proveedores y clientes con su evidencia. Faltan las
familias comerciales del contrato S1. No se cambió ese contrato ni se consideran
sustituibles sus criterios por este subconjunto. S5 no se inició.

## Auditoría posterior

Estado vigente: [[Auditoria S4-S5]] y [[Estado y continuidad]]. S4 se amplió sin
cerrarse; S5 sigue parcial. Este documento conserva la evidencia de su entrega
original, anterior a esa auditoría. No se inició S6.

## Contraste inicial y dependencias

Se leyeron los AGENTS de análisis, NestJS y Flutter, Plan, Guía, continuidad,
contratos S1/S2/S3, inventario, matriz y verificaciones S1–S3. Los cambios de S2/S3
seguían sin commit. `Evidencia/S4/estado-inicial.json` registra sus SHA-256.

S1 eligió base inicial más evidencia, sin replay. S2 tenía recepción durable y
validate/finalize 501. S3 produjo un paquete wire real con un proveedor, un evento,
una referencia y cinco unidades. Ese paquete se copió byte por byte a fixtures de
ambos repositorios; el original de evidencia se conserva.

Los fixtures de venta/conciliación de S1/S3 tienen omisiones de procedencia y saldo
inicial documentadas. No se les asignaron creadores o movimientos inventados para
hacerlos admisibles. Sigue faltando construir cortes sintéticos completos para las
familias comerciales y sus validadores autoritativos. **Es trabajo técnico restante
de S4, no una decisión de producto pendiente ni un bloqueo externo.**

## Implementación comprobada

- Lectura canónica e íntegra del manifest y cada chunk desde PostgreSQL durable;
  completitud, cantidades, columnas cerradas, tipos, PK ordenadas entre lotes,
  contratos y huella SQLite v10 acreditada en S3. H debe dejar espacio seguro.
- `receiving → validating` se confirma antes del trabajo. Un error de proceso deja
  validating reanudable; rechazo semántico produce failed_validation con informe
  y digest estables. No se aceptan nuevos chunks tras congelar la recepción.
- Validación de proveedores/clientes mediante parsers existentes, cadena de bases,
  versiones, creadores/últimos eventos, secuencias, estado acreditado y contenido
  de la proyección. Unidades contra el seed exacto. Referencias UUIDv5 del namespace
  S3; referencias ausentes se reconstruyen como conjunto para esas familias.
- Ensayo de materialización con los tipos y constraints reales bajo SAVEPOINT.
  La transacción mantiene `server_state FOR UPDATE`. Cambiar mode a active **solo
  dentro de esa transacción no confirmada** permite pasar el gate SQL existente;
  no se desactiva ni reemplaza, ni hay GUC de bypass. El ensayo se revierte antes
  de confirmar el informe; las tablas de negocio siguen vacías y recovering.
- Comparación fila a fila del staging con PostgreSQL para cada columna lógica,
  identidades y cantidades del subconjunto admitido. Se excluye de esa igualdad
  solo el timestamp de actualización del evento ausente en SQLite, que recibe
  fecha de publicación con procedencia explícita. Hashes de filas en el resumen
  complementan esta comparación; no la sustituyen.
- Finalize repite lectura/validación y comprueba informe/digest, dueño, revisión y
  vacío bajo el mismo lock. Materializa sin handlers y confirma negocio, dataset,
  chunks bootstrap, generación, H, recibo y auditoría completed en una transacción.
  Un fallo no publica un artefacto huérfano ni deja negocio parcial operativo.
- `setval` no reduce el generador; una caída posterior puede dejar huecos. La
  migración limita MAXVALUE al rango seguro y el motor rechaza un generador agotado.
  `health` y preflight toman `max(H, eventos synced)`. Pull empieza en H sin historia.
- Recibo consultable y finalize idempotente tras reinicio/pérdida de respuesta.
  Renovación administrativa de una recuperación completed concede solo progress y
  finalize, incluso si se deshabilitó recuperación; no permite cargar otro paquete.
- Baseline inmutable en PostgreSQL: descriptor y NDJSON, sin paginar tablas vivas.
  Enrolamiento emitido solo por operador local; token separado del de recuperación
  y del binding. Ack de dataset/digest produce un nuevo device_id y respuesta
  repetible, sin copiar privilegios de un user_id histórico.
- Flutter instala en una base **nueva y privada** v10, verifica bytes, PK/conteos,
  hashes de filas, dependencias, integridad/FK y huella física; no llama handlers
  históricos. Guarda identidad/dataset/H y eventos delivered/applied en el mismo
  commit local. No cambia preferencias, endpoint ni monitor. El ack sucede después
  de cerrar y verificar SQLite. El secreto del binding queda fuera del archivo.
- El adaptador HTTP dedicado exige TLS salvo loopback y no sigue redirects.
  El servicio bloquea standalone antes de red o creación de base.
- Aborto elimina solo staging propio antes de publicar; después de completed
  rechaza. El importador no emite notificaciones históricas ni invoca gateway.
  La notificación de nuevas operaciones conserva el flujo existente tras commit.

La instalación privada devuelve su ruta al arnés, no reemplaza un archivo existente.
La sustitución/vinculación coordinada de A con cambios posteriores sigue siendo S5.
Si falla el ack tras el commit local, la base privada y bootstrap.json se conservan;
se puede repetir el ack con el mismo enrolamiento. No se implementó UI de reanudación.

## Frontera efectiva de activación

El servidor anuncia `commercial_recovery_complete=false` y la lista de entidades
acreditadas. Actualmente solo puede publicar paquetes de `units`, `suppliers`,
`clientes`, `events`, `event_refs` y `event_provenance` compatibles con ese alcance.
Un evento de otra familia o una tabla comercial produce failed_validation;
los sidecars complejos no acreditados también se rechazan. No se ignoran filas.

**Pendiente, sin acreditar:** catálogo/productos/recetas, ventas/líneas/pagos,
créditos/abonos/FIFO/reducciones/asignaciones, inventario/memorias/descartes,
ajustes y conciliaciones, cajas/cierres y saldos/banco. Sus columnas wire existen
para lectura cerrada, pero no tienen motor comercial ni bootstrap inverso completos.
Por tanto no se cumplen todavía las comparaciones de dinero/mercancía ni las nuevas
ventas, abonos, ajustes e inventario solicitados sobre registros recuperados.

## Migración y operación aislada

NestJS añade `1794182400000-CreateRecoveryDataset.ts`, explícita, sin synchronize
ni migrationsRun en la aplicación. Crea recovery_rows, recovery_datasets,
recovery_dataset_chunks y recovery_bootstrap_grants; limita la secuencia de eventos
al entero seguro. Down rechaza datasets publicados; se ensayó up/down/up junto con
S2. El runtime requiere las nuevas tablas al arrancar.

El operador debe conceder UPDATE sobre la secuencia de eventos al rol runtime para
setval, además del USAGE/SELECT ya descrito en S2; no requiere propiedad ni DDL.
El comando administrativo `bootstrap-grant` escribe credencial en archivo nuevo 0600.
El grant/enrolamiento y binding reales se ensayaron mediante servicios/HTTP; el
nuevo subcomando CLI no tuvo ensayo de extremo a extremo independiente.

Cluster nuevo `/tmp/pos-recovery-s4-pg`, loopback:55484, UTF8, usuario operador
`recovery_test`, runtime no propietario `recovery_s4_runtime`. Bases nuevas:
`pos_nest_test_recovery_s4` y `pos_cash_test_recovery_s4`. La regresión S2 usa su
cluster sintético previo `/tmp/pos-recovery-s2-pg`, loopback:55482, con identidad
verificada por su arnés antes de reiniciarlo. Nunca se cargó .env productivo.
Los esquemas de negocio se construyen con synchronize **solo en las bases fixture**;
las migraciones de recuperación son las reales y transaccionales.

Flutter no modifica tablas, versión Drift ni archivos heredados de S3; no requería
build_runner nuevo. Abre solo archivos temporales nuevos; no abrió una instalación
productiva ni cambió eventos del origen a pending.

## Verificaciones y evidencia

Comandos desde NestJS, con `POS_IGNORE_ENV_FILE=1` y DATABASE_* explícitas de las
bases aisladas anteriores:

```sh
npm run build
RUN_RECOVERY_S4_POSTGRES=1 npm test -- --runInBand src/recovery/recovery-import.postgres.spec.ts src/recovery/recovery-contract.spec.ts
RUN_RECOVERY_POSTGRES=1 npm test -- --runInBand src/recovery/recovery.postgres.spec.ts src/recovery/recovery-contract.spec.ts
RUN_POSTGRES_INTEGRATION=1 npm test -- --runInBand
npm test -- --runInBand
git diff --check
```

Desde Flutter:

```sh
dart analyze
flutter test --no-pub --concurrency 2 --reporter expanded
flutter test --no-pub --concurrency 1 test/data/local/recovery --reporter expanded
```

La suite S4 Nest invoca además `flutter test --no-pub
test/support/baseline_bootstrap_http_worker.dart --reporter expanded` con archivo
privado de credencial sintética que elimina al terminar. Usa módulo Nest real,
HTTP, rol runtime restringido, SQLite real, comando existente de edición de
proveedor, push, pull y DriftSyncedEventStore para el eco.

Resultados finales y logs precisos se listan en `Evidencia/S4/README.md`. La suite
Flutter global pasó antes de las últimas comprobaciones locales de hashes y
clausura; estas se repitieron con toda recuperación y el arnés HTTP en el código
final. Las cifras de corridas solapadas no se suman como pruebas únicas.

Casos del arnés: paquete S3 válido; incompleto/corrupto/contrato desconocido;
creador ausente/tipo inválido/seed alterado; PK duplicada dentro y entre chunks;
rechazo de familia no implementada; validación/finalización repetidas y
concurrentes; fallo durante artefacto y después de setval; SIGKILL durante staging,
ensayo de validación y publicación con negocio aún invisible; reinicios Node/PG;
respuesta final perdida y renovación para recibo; refs reconstruidas; bootstrap
inmutable; credenciales separadas; cliente antiguo/generación ajena; aborto
pospublicación y conservación de operaciones nuevas.

La ausencia de llamadas al gateway en importación está acreditada por código y
la regresión S2 de WS bloqueado, además de comprobar ausencia de completed antes
del commit. No se afirma un nuevo ensayo S4 de observador WS autenticado ni entrega
recuperable de notificaciones. No hay outbox nuevo.

## Fallos intermedios conservados

- Build inicial: interfaz source no declaraba schema_version/schema_fingerprint;
  se completó el tipo sin alterar el wire.
- Primeras dirigidas PG: parámetro SQL extra en INSERT units; después diferencia
  JSON bigint/cadena del seed y suposición equivocada sobre base_version de altas.
  Se contrastaron handlers: alta requiere base_version=1 y proyección versión 1.
- Una dirigida con timeout de 5 s expiró durante una ejecución demorada; no se
  consideró verde. Se fijaron límites apropiados al arnés HTTP/Flutter.
- Regresión S2 inicial: nuevas FK técnicas exigían truncar las cuatro tablas de
  dataset en su fixture; se actualizó solo el reset aislado y pasó después.
- Analyze detectó lints y luego extensión Drift fuera del import restringido;
  se corrigieron. La primera consulta adicional de clausura local usó comillas
  dobles para delivered: fallaron SQLite y el arnés HTTP, se corrigió a literal
  SQL y se repitieron verificaciones. Ver logs fallidos y finales por separado.
- Hubo un script de edición que no encontró un fragmento antes de escribir, y
  un patrón Prettier con nombres sin `.service`; se corrigieron sin alterar archivos
  ajenos. No se ocultaron como primer intento verde.

## Criterios pendientes y siguiente paso

Retomar **S4**, no S5: implementar validadores y transformaciones por las familias
restantes, con fixtures de cortes completos cuya historia acreditada realmente
exista, y extender el bootstrap SQLite. Reutilizar parsers/reglas/FIFO puros;
no reproducir handlers para materializar el baseline. Añadir comparación exacta
por entidad, remanentes 33/34/33, créditos/asignaciones, efectos conciliados,
existencias/movimientos y cierres/saldos. Acreditar venta, abono, ajuste e inventario
nuevos y convergencia posterior entre B y C sin duplicaciones. Completar rechazos
semánticos específicos, intercalado de nuevas operaciones durante descarga y
reanudación/publicación local requeridos por la matriz S1.

Sin copia productiva, TLS real, energía/hardware ni ensayo de volumen comercial
máximo. Los fixtures no acreditan recuperación productiva ni S6.

Ambos clústeres fixture quedaron detenidos al terminar, después de verificar
`data_directory` contra sus rutas exactas. Se conservan sus archivos temporales.
