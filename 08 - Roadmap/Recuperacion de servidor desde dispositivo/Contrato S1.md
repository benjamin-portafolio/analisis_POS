---
tipo: contrato_recuperacion
estado: contrato_confirmado_s1
sesion: 1
actualizado: 2026-11-08
---

# Contrato funcional y de datos — S1

Este contrato define lo que deben implementar S2–S5. No describe capacidades ya
instaladas. Evidencia: [[Inventario y mapeo S1]], [[Aceptacion y mapa S1]] y
[[Viabilidad y verificaciones S1]]. El objetivo es rescatar **el estado acreditado
del dispositivo al corte**, no certificar una copia del servidor perdido.

## Alcance confirmado

El pedido actual confirma acceso desde configuración inicial y desde un dispositivo
ya configurado. No se cambia `setupCompleted` para acceder. Origen sincronizado,
destino vacío, conservación de datos originales y ausencia de motor/pantalla en
S1 son alcance del encargo. No mezclar varios orígenes ni escribir en producción.

Las siguientes políticas V1 fueron **confirmadas expresamente por el usuario al
iniciar S2, el 2026-11-08** (en S1 seguían pendientes):

1. Bloquear publicación de un corte con pendientes, aplicación fallida o conflictos
   sin resolver; ofrecer diagnóstico y respaldo, sin exigir contactar al servidor
   perdido. Recuperar una rama parcial exige otro contrato.
2. Excluir del servidor borradores, cotizaciones, preferencias y diarios locales;
   conservarlos en el origen/respaldo. Si deben distribuirse a otros dispositivos,
   es una ampliación funcional, pues NestJS no tiene esas entidades.

El cierre de producto de S1 queda resuelto con esas dos respuestas. Las decisiones
técnicas siguientes conservan su alcance; S2 concreta su protocolo en [[Contrato S2]].
No implica implementar el motor ni el bootstrap antes de S4.

## Estrategia: base inicial con evidencia histórica, sin reproducción

Se materializan una vez las proyecciones y libros acreditados del corte. Se conservan
los eventos originales disponibles como **evidencia consultable**, con sus UUID,
payload, secuencias oficiales y estado acreditado. Importarlos NO invoca handlers ni
produce movimientos. No se inventan eventos de apertura, venta o saldo para llenar
huecos. No se aplican después los mismos eventos por pull.

| Alternativa | Evaluación con código actual |
| --- | --- |
| Reenviar `events` por push | Descartada: `SyncPushService` usa un emisor de lote y `validateBaseEvent` exige coincidencia; `DriftSyncedEventStore` asigna un nuevo `local_sequence` a recibidos. El índice PostgreSQL `(device_id,local_sequence)` no admite fingir ese orden original. |
| Reproducir toda la historia con importador especial | No hay prueba de historia completa del servidor: pull solo entrega `synced`, no todos los rechazos/conflictos. Versiones legadas, proyecciones optimistas e historia de varios emisores impiden asumir equivalencia. Exigir reproducción excluiría cortes útiles por razones ajenas al estado acreditable. |
| Copiar solo proyecciones/saldos | Insuficiente: `PrepareSaleAdjustment`, `SaleAdjustmentEventHandler` y `AbonoClienteEventHandler` consultan confirmación/ajustes/alta del cliente en `events`; ventas nuevas también consultan eventos de configuración/precio. |
| Base inicial + evidencia original | Elegida. Requiere nuevo bootstrap de cliente y clausura de dependencias. Conserva semántica de los handlers actuales para operaciones posteriores. El historial nuevo empieza después de la barrera del corte. |

No se exige historia global completa para usar una base inicial. Sí se exige:
clausura de todas las referencias necesarias, libros físicos consistentes y versiones
admitidas. Por cada fila importable debe existir una regla explícita de procedencia.
Si falta una dependencia esencial, se bloquea la activación completa, con IDs y
causa en el diagnóstico; no se descarta la entidad silenciosamente.

## Elegibilidad del origen y corte

Solo el recorrido `server_sync` permite recuperación remota. La comprobación del
modo precede incluso a health. `standalone` no ejecuta health/push/pull/preflight/WS;
sus comandos siguen declarando y validando `LocalEventRef`, sin persistir `event_refs`
y con `delivery_status=not_required`. No existe conversión implícita de historial.

El exportador trabaja sobre una copia consistente e inmutable. Debe inventariar:

- Huella física SQLite reconocida, versión Drift, versión de app, contratos usados,
  modo capturado, dispositivo y generación anterior conocida o `null` legado.
- Checkpoint de último pull completo con fecha (no tomar un preflight como pull).
  Un hueco numérico no prueba pérdida; un checkpoint no prueba actualidad global.
- Estados de todos los eventos y referencias; incidentes activos y resueltos;
  operaciones de edición masiva reservadas; intenciones sin evento aplicado;
  undo todavía necesario; proyecciones y libros con efectos de una rama perdedora.
- Dependencias de confirmaciones, precios/configuración, clientes/proveedores,
  caja, ajustes anteriores, conciliaciones, movimientos originales y reversiones.

**Política técnica de validación V1 confirmada:** `pending`, `failed`, un incidente
sin resolución acreditada o un diario con intención aún no aplicada bloquean el
paquete importable. Una fila `rejected/conflict` histórica no bloquea por sí sola:
debe acreditarse que no dejó proyección optimista activa ni efecto físico huérfano,
o que el efecto fue consumido exactamente una vez por conciliación entregada.
No deducir resolución solo de un texto de rechazo o un booleano `active`.
Un `not_required` de borrador/cotización local puede excluirse con su entidad;
un `not_required` de negocio compartido en origen `server_sync` requiere diagnóstico
(no legitimarlo como confirmado). El snapshot de preservación puede existir aun
si el paquete no es admisible. No limpiar pendientes ni cambiar su entrega.

Para conciliaciones ya resueltas, validar los `effect_id`, ganadores/perdedores,
consumos, orígenes de caja y payloads tipados; un efecto local `applied_locally` no
implica que el servidor lo recibió. La proyección canónica para otro cliente debe
representar cada efecto oficial una vez, aunque el origen lo hubiera aplicado
antes como hecho físico de una rama perdedora.

### Snapshot SQLite

Reutilizar `VACUUM INTO` del servicio existente con archivo nuevo y manejo de WAL
por SQLite, nunca una copia cruda del archivo abierto ni `VACUUM INTO` dentro de
una transacción de lectura. Pausar admisión de comandos y appliers durante la
captura, esperar escrituras en curso y registrar un contador durable de revisión
de datos; reanudar después de obtener el archivo. El archivo capturado es la única
fuente de manifest, checkpoint, conteos, diagnóstico y hashes.

El servicio actual lee `DatabaseStateReader` en la base viva **después** del vacuum;
esa metadata puede pertenecer a otro instante. Para recuperación debe leerse desde
la copia. Validar `integrity_check`, `foreign_key_check`, huella DDL/índices/triggers
y reglas de negocio. No abrir un esquema desconocido con reset de desarrollo.
Migrar una copia reconocida, conservando original y sidecars. Cerrar/copiar a
almacenamiento durable privado antes de transferir; publicar el paquete con rename
local después de cerrar y calcular todos los hashes.

## Identidad y secuencias

Identidades nuevas propuestas (UUID): `server_instance_id` identifica instalación;
`generation_id` identifica conjunto publicado de datos; `dataset_id` identifica
base inicial; `recovery_id` identifica intento; `package_id` identifica captura.
La generación anterior conocida se conserva como procedencia, nunca se hereda
como identidad del destino. Un origen legado queda con procedencia desconocida.

Se preservan `event_id`, identidades comerciales, `created_event_id`, `last_event_id`,
versiones de agregados y secuencias **oficiales conocidas**; no se renumeran ni se
mezclan generaciones. La secuencia SQLite del receptor es orden local de archivo,
no secuencia original del emisor. Al insertar evidencia en PostgreSQL,
`events.local_sequence=NULL`; guardar el número observado y su procedencia en
metadata de rescate, sin presentarlo como original. Las nuevas operaciones usan
nuevo `device_id` de vinculación, para no reutilizar contadores de dispositivos
anteriores ni colisionar con el índice de deduplicación.

Definir `H` como máximo de secuencias oficiales conocidas en eventos, proyecciones,
referencias, movimientos/memorias y checkpoints del snapshot. Verificar que cada
secuencia de entidad corresponda a su evento; un checkpoint puede exceder los
eventos disponibles por filtros. No rellenar huecos. Rechazar valores fuera del
rango entero seguro del protocolo actual (0..9007199254740991) y reservar espacio
para nuevas operaciones. El watermark público será `max(H, MAX(synced nuevos))`;
health no puede quedarse en `MAX(events.synced)` si es menor que H.

Insertar eventos entregados con `sync_status=synced`, secuencia/timestamp oficial
acreditados y payload original admitido. Una evidencia histórica rechazada/con
conflicto solo puede ir a `events` si tiene secuencia oficial única y estado remoto
acreditado. Si carece de esa evidencia, guardarla en archivo de procedencia separado,
sin asignarle secuencia ficticia. Si una conciliación importada la necesita y no
puede acreditarse su clausura, bloquear ese paquete. No convertir `rejected` en
`synced` para pasar una FK. El registro separado no satisface búsquedas a
`EventEntity` de los handlers actuales.

En publicación, ajustar generador PostgreSQL de eventos a un valor estrictamente
mayor que H para la siguiente inserción. `setval` no es transaccional: ejecutar bajo
exclusión, nunca reducirlo en reintentos/rollback; los huecos tras fallo son válidos.
La fila durable de generación/dataset/H se confirma junto con el negocio. Insertar
historia de evidencia no emite WS ni hace aparecer eventos anteriores como nuevos.

## Contrato lógico de datos

Formato `pos-server-recovery/1`, compuesto por manifest JSON y archivos NDJSON.
No es un dump SQLite ni SQL arbitrario. Solo entidades de la lista de
[[Inventario y mapeo S1]]; esquema lógico versionado independiente de nombres
físicos. Campos canónicos de cada entidad: columnas de negocio PostgreSQL actuales
con los mapeos allí definidos. No aceptar columnas desconocidas por omisión silenciosa.

Reglas comunes:

- UUID en minúscula; claves compuestas ordenadas según su PK. Campos ausentes
  requeridos son error; `null` conserva desconocimiento, especialmente costos.
- Importes, cantidades, timestamps en ms y secuencias se codifican como cadenas
  decimales de enteros; versiones e índices de lote como enteros JSON acotados.
  El adaptador verifica rango antes de entrar a DTOs actuales con `number`.
  Fechas con semántica de instante: UTC ISO 8601 con milisegundos; día comercial
  y offset se conservan del documento, sin recalcular por zona del destino.
- Payload de evento se conserva como JSON tipado original: sus números siguen
  el contrato del evento, no se convierten recursivamente a cadenas. Rechazar
  números no enteros/no seguros donde el contrato los prohíbe. `SyncEvent.payload`
  sigue siendo `Map<String,Object?>`, no se modifica su sobre común.
- Guardar activos e inactivos necesarios para historia; no filtrar por `active=true`.
  Registrar hashes/conteos por entidad, PK y esquema. Ninguna suma con `double`.
- `created_at_server/updated_at_server` de proyecciones no están en CommonFields
  local: se ponen al instante de importación, con marca `timestamp_origin=import`;
  nunca se anuncian como fechas del servidor perdido. Los de eventos se preservan
  si existen. Fechas de negocio locales no se sustituyen.
- No ejecutar handlers para materializar el baseline. Sí usar parsers y reglas
  puros de contratos para validar y reconstruir lo derivable. Calcular FIFO,
  comparar libros/saldos y verificar remanentes sin generar nuevos hechos.

### Manifest y archivos

Ejemplo **de diseño**, con hashes abreviados solo para lectura (en wire 64 hex):

```json
{
  "format": "pos-server-recovery/1",
  "package_id": "80000000-0000-4000-8000-000000000001",
  "cut_at": "2026-11-08T18:00:00.000Z",
  "source": {
    "mode": "server_sync", "device_id": "terminal-A",
    "server_instance_id": null, "generation_id": null,
    "identity_provenance": "legacy_unknown", "schema_version": 9,
    "schema_fingerprint": "<sha256>", "app_revision": "<revision>"
  },
  "checkpoint": {"last_full_pull_sequence": "120", "last_full_pull_at": "2026-11-07T20:00:00.000Z"},
  "baseline_high_watermark": "120",
  "contracts": {"recovery": 1, "bootstrap": 1, "sale_adjustments": 1, "pricing": [1, 2]},
  "eligibility": {"pending": 0, "failed": 0, "unresolved_incidents": 0},
  "coverage": {"global_completeness": "unknown", "dependency_closure": "validated"},
  "exclusions": [{"entity": "quotations", "count": 2, "reason": "local_only"}],
  "chunks": [{"index": 0, "entity": "sales", "file": "000000-sales.ndjson", "rows": 2, "bytes": 1024, "sha256": "<sha256>"}]
}
```

Cada línea: `{"entity":"sales","row":{...columnas canónicas...}}` sin metadatos
locales de transporte. Un archivo contiene una entidad; orden estable por PK,
UTF-8, newline LF, sin BOM. Serialización canónica: claves ordenadas, sin espacios
superfluos, arrays conservan orden, escape JSON estándar y números enteros. Hash
SHA-256 sobre bytes exactos de cada chunk; hash del manifest sobre sus bytes sin
campo de hash propio. Mismo snapshot + mismo manifest fijo produce mismos bytes;
una captura nueva tiene nuevo ID/fecha. El digest del manifest compromete índices,
orden, cantidades, bytes y hashes de todo el paquete. No aceptar archivos fuera
del manifest ni índices/PK repetidos, aunque sus hashes sean válidos.

Límites técnicos iniciales: chunks sin compresión de hasta 4 MiB y 1000 filas;
máximo 100000 chunks/100 GiB por sesión y manifest 16 MiB, ajustables por despliegue
administrativo con límites anunciados. Una fila mayor de 4 MiB se diagnostica,
no se trunca. Lectura, hash y carga streaming con buffers acotados; límites reales
de memoria/tiempo quedan por medir en S3/S6. No usar ZIP descomprimido libre ni
permitir rutas del cliente; el servidor deriva nombres de `recovery_id/index`.

No incluir tokens, contraseñas, endpoints privados, configuración de impresión,
básculas ni identidades de autenticación exportadas. El respaldo SQLite completo
se conserva local; el paquete remoto solo contiene lista permitida. Datos de
clientes y ventas requieren transporte TLS y almacenamiento privado del destino;
SHA-256 da integridad, no autorización. El token se vincula al digest del manifest.

## Destino realmente vacío, autorización y exclusión

`health.sequence=0` solo orienta la interfaz. `eligibility` informa esquema/capacidades,
identidad, modo y conteos; la comprobación vinculante ocurre al reservar y otra
vez al publicar, bajo el mismo protocolo de exclusión de escritores.

Vacío exige ausencia de filas en **todas** las tablas de negocio, eventos (cualquier
estado), referencias, conflictos y participantes de la lista del inventario,
incluidas inactivas, saldos cero, caja y derivados PostgreSQL. No basta contar
agregados principales. Consultar catálogo PostgreSQL: una tabla de negocio nueva
no clasificada bloquea por defecto. No requiere que el generador de secuencia sea
0: pudo avanzar por rollback y no contiene negocio.

Únicas excepciones: tabla de migraciones con versión/huella admitida; singleton
de identidad y control sin dataset activo; las cinco unidades con UUID/campos
exactos del seed (`piece/g/kg/ml/l`, factores `1/1/1000/1/1000`, dígitos
`0/0/3/0/3`, nombres/símbolos/dimensiones actuales, todas activas); y registros
administrativos de recuperaciones previas abortadas/fallidas sin publicación.
Unidades ausentes pueden sembrarse antes de reservar bajo el mismo guard; filas
extra o alteradas bloquean. Staging de otro intento activo impide iniciar otro;
reasumir el mismo intento no exige staging vacío. Un dataset publicado, aunque
no tenga ventas, no es un destino virgen.

No hay autenticación de recuperación implementada en `SyncController`; no reutilizar
`device_id` como credencial. Diseño: recuperación deshabilitada por defecto;
operador del servidor habilita mediante herramienta administrativa local y emite
credencial aleatoria de al menos 256 bits, almacenada solo como hash, con TTL
inicial 30 minutos. Alcance: instalación/generación candidata, `recovery_id`,
`package_id`, digest, origen declarado y operaciones permitidas. Token de inicio
se consume para una sesión; su renovación local no crea otra recuperación ni
levanta el cerrojo. Auditar emisor, destinatario, digest y transiciones, sin secreto.
Bootstrap/sync usan credenciales de vinculación distintas, revocables y acotadas
a esa generación. El usuario revisa destino, corte, alcance y exclusiones antes
de confirmar en la app. Esto no autentica por sí mismo al dueño del servidor.

### Exclusión multiproceso y recuperación de caídas

Singleton PostgreSQL `server_state` con estado durable `empty|recovering|active`,
identidad, generación candidata/activa, `active_recovery_id` y revisión CAS.
Todas las transacciones que leen/escriben negocio toman `FOR SHARE` sobre ese
singleton y verifican `active` + generación/credencial. La recuperación toma
`FOR UPDATE`: espera writers previos y bloquea nuevos hasta confirmar
`recovering`. Los nuevos writers ya encuentran `recovering` y rechazan antes de
mutar. Finalización toma `FOR UPDATE`, verifica propietario/estado/revisión y
vacío y publica con el mismo cerrojo. Orden universal: singleton, luego locks de
caja/cuenta/venta/recurso; no invertirlo. No basta un mutex del proceso Node.

Aplicar el guard a push (cada transacción del lote), `conflicts/report`, cualquier
resolución/mutación, jobs/seeds y rutas de administración que escriban negocio.
Pull, preflight, informes y WS no observan estado parcial: guard de modo/generación;
WS se autentica antes de suscribir y no notifica antes de commit. Health/progreso
pueden leerse en mantenimiento, sin exponer negocio. Bootstrap solo disponible
tras commit. Credenciales/roles SQL de operación deben impedir que procesos
antiguos o jobs con escritura libre evadan el guard; retirar esos accesos y detener
versiones antiguas es precondición operativa verificable. Una restauración no
puede protegerse de un superusuario SQL ajeno al protocolo.

El lock de transacción desaparece al caer el proceso, pero `recovering` permanece.
Expirar token o lease NO vuelve el servidor operativo. Reanudar con credencial
renovada o abortar explícitamente. No borrar staging automáticamente mientras
exista intento activo. Aborto confirmado deja destino vacío/bloqueado según el
resultado, nunca publica datos. Tras `completed`, abort devuelve conflicto.

## API de recuperación propuesta

Todos los DTOs incluyen `protocol_version=1` e identidad esperada; respuestas
incluyen `server_instance_id`, generación candidata, `recovery_id`, revisión,
estado y `server_time`. JSON estricto, límites anunciados antes de subida.
No usar push/preflight como importador. Rutas son contrato nuevo, hoy inexistente.

| Operación | Request mínimo | Respuesta / idempotencia |
| --- | --- | --- |
| `GET /recovery/eligibility` | credencial administrativa, versión | capacidades, identidad, huella destino, conteos/semillas, límites, razones de bloqueo; lectura informativa sin reserva |
| `POST /recovery/sessions` | `Idempotency-Key=package_id`, identidad esperada, manifest íntegro/digest, autorización | reserva bajo exclusión; mismo ID/digest devuelve mismo intento; otro digest o intento activo: 409 |
| `PUT /recovery/sessions/:id/chunks/:index` | sesión, bytes NDJSON, digest, longitud | 201 recibido; 200 mismo índice/bytes; 409 contenido distinto. Ack solo después de persistir bytes/registro durable |
| `GET /recovery/sessions/:id` | token de sesión | estado, índices+hashes recibidos/faltantes, diagnóstico, recibo de publicación si existe; paginar lista de índices |
| `POST .../:id/validate` | digest manifest, revisión esperada | 202/200; verifica transporte y datos a staging tipado, produce informe; repetir consulta mismo trabajo/resultado |
| `POST .../:id/finalize` | digest de informe, revisión esperada | recibo estable con dataset/generación/H/conteos/hash bootstrap; repetir tras pérdida de respuesta devuelve recibo, no reinserta |
| `POST .../:id/abort` | revisión, motivo | abortado durable y revocación; idempotente antes de publicar; 409 después |

Errores tipados: 400 formato, 401/403 autorización, 409 `destination_not_empty`,
`generation_mismatch`, `active_recovery`, `digest_reuse`, `state_changed`,
`bootstrap_required`; 412 `incompatible_contract/schema`, 413 tamaño, 422
`dependency_missing/business_invariant`, 423 `server_recovering`, 426
`client_upgrade_required`. Incluir detalles por entidad/PK sin secretos.
Un error de transporte deja el último estado confirmado, no adivinar éxito.
Reintento con backoff y consulta de progreso; la UI persiste IDs/digest, nunca
regenera un paquete en mitad de la sesión.

Estados: `receiving → validating → ready_to_commit → completed`;
`receiving|validating|ready_to_commit → aborted`. Fallo de validación es
`failed_validation` con informe inmutable: exige abortar y nuevo paquete para
corregir contenido. Error transitorio de proceso conserva estado/reanudación;
publicación fallida antes del commit conserva `ready_to_commit` y diagnóstico.
Una sola finalización por fila bloqueada. Hash/revisión del staging validado
se vuelven a comprobar; no admitir chunks nuevos después de `validating`.

## Publicación atómica y derivados

Recibir en staging durable separado del negocio (tablas con `recovery_id`, chunks
inmutables y validación tipada). No convertir nombres de entidad en SQL del cliente.
Validar primero huellas/contratos, PK, secuencias, FK, unicidades, enums, rangos,
precios, referencias, cantidades por ajuste, libros físicos y cierres/saldos.
Reconstruir asignaciones FIFO antes de comparar; nunca volver a cobrar ni consumir.

Preparar y verificar el artefacto bootstrap antes del commit. Mientras no esté
completo y durable no puede publicarse dataset. Dentro de una sola transacción
PostgreSQL: lock de control, comprobar vacío/propiedad, insertar evidencia sin
handlers, catálogos y libros en orden FK, validar constraints y derivados,
registrar procedencia y dataset/H/digest, marcar intento `completed` y servidor
`active` con generación nueva. Si falla, rollback de todas las filas de negocio.
No mantener transacción SQL abierta durante subida/red. El artefacto aún no
referenciado queda privado; el commit publica su digest/ubicación y nunca un
archivo parcial. Notificar WS después de commit, mediante outbox durable si se
requiere entrega recuperable; perder una notificación no impide pull/health.

Inventario: comparar saldo capturado con suma de movimientos y efectos canónicos
de conciliación, distinguiendo efectos ya representados en libros. No sumar
`applied_locally` dos veces. Si no se puede explicar el saldo con evidencia,
no inventar un initial_balance. Conservar versión/base del saldo validado.
Crédito: deuda original inmutable, reducciones de documentos oficiales y notas
conciliadas; recomputar FIFO por `occurred_at_ms,id`. Caja: un origen de dinero
por movimiento; conservar cierres congelados, no recalcularlos con datos nuevos.
Cuenta bancaria: baseline y frontera `as_of_ms`, signos y movimientos posteriores;
no sustituir el saldo declarado por una suma de ventas.

## Cliente vacío y continuación normal

**Nuevo protocolo obligatorio `baseline_bootstrap_v1`.** El servidor recuperado no
es compatible con `pull since=0` de clientes actuales. Rechazar esa ruta sin un
binding/bootstrap válido, aunque lleve una generación correcta. No se confía en
que la app decida descargar la base por iniciativa propia.

1. Cliente C negocia capacidades/identidad con credencial de enrolamiento. Recibe
   descriptor inmutable `dataset_id,generation_id,H,manifest_digest,bootstrap_version`.
2. Descarga chunks del baseline canónico, no un archivo privado completo del origen.
   Incluye proyecciones/libros/evidencia histórica y datos derivados para su esquema
   local. Instala en SQLite staging reconocido y vacío; no llama handlers históricos.
   Transformación a tablas locales según inventario, sin preferencias ni identidad A.
3. Verifica hashes, constraints, cierre de dependencias y resumen de negocio. Pone
   eventos oficiales en `delivered/applied`, metadatos refs `server`, estado físico
   local canónico de efectos de conciliación y checkpoint full/preflight H. Registra
   identidad/generación/dataset **en la misma publicación local**. No sintetiza
   eventos `pending` ni declaraciones monetarias nuevas.
4. Publica archivo local con diario recuperable de reemplazo; conserva respaldo.
   Completa `POST /sync/bindings` con dataset/digest verificados. Obtiene binding
   opaco ligado a generación y un **nuevo device_id**; sus secretos quedan fuera
   de exportaciones. Esta asignación requiere reautenticar al operador, no copiar
   `user_id` histórico como permiso de acceso.
5. Ejecuta pull desde H. Los eventos nuevos llegan con secuencia >H y se aplican
   por el flujo existente. Después de ponerse al día se habilitan comandos/push.
   No ejecutar historial ≤H por handlers. Los handlers pueden consultar la evidencia
   importada para una devolución, abono, cambio de precio/configuración o cierre.

El baseline publicado es inmutable, disponible para clientes que lleguen días
después. No paginar tablas vivas por offset mientras cambian. Las operaciones
posteriores al baseline no lo reescriben: permanecen en log >H sin purga hasta
que exista una política explícita de compactación. Si la descarga demora, el
cliente sigue con pull hasta watermark actual antes de operar.

## Vinculación del origen y protección de clientes anteriores

Recuperación usa un cliente HTTP dedicado, endpoint/credencial temporal y estado
durable propios. No sustituye `SyncEndpointConfig` ni activa monitor, push, pull,
preflight o WS normales hacia el destino durante comprobación/transferencia.
Accesos UI: acción en `FirstRunSetupScreen` y entrada en ajustes/menú de dispositivo
configurado, ambos al mismo servicio; datos locales existentes son precondición
del rescate, aunque el acceso aparezca en configuración inicial.

Tras éxito, vincular A es una acción explícita separada. Rebootstrap en staging con
respaldo íntegro del origen; no reutilizar cursores ni refs de la generación previa.
Antes del reemplazo, detener comandos/appliers y comparar revisión durable de
TODAS las escrituras desde el corte (no solo `MAX(local_sequence)`: también cambian
entregas/proyecciones/checkpoints). Si difiere, bloquear sustitución y conservar
archivos y cambios. Opciones posteriores: seguir usando C vacío y resolver A por
procedimiento explícito; nueva captura solo contra otro destino vacío. No ofrecer
reimportar sobre B activo ni volver pendientes eventos ya entregados. Los objetos
locales excluidos se conservan en respaldo accesible; su traslado automático al
nuevo archivo no queda implícito, pendiente de política de producto.

Las sesiones de caja abiertas se conservan con device_id histórico, no se transfieren
al binding nuevo: C abre su propia caja para nuevas operaciones. No autocerrar,
reabrir o renombrar una caja ajena. El tratamiento operativo de aperturas históricas
se informa, y si el negocio exige continuarlas deberá acordarse un flujo explícito.
No bloquea rescatar su evidencia ni operar con nueva caja.

El servidor exige en **todas** las rutas de sync/conflictos/informes y handshake WS:
versión mínima, `server_instance_id`, `generation_id` y binding autenticado. El
binding contiene dataset/H; el servidor rechaza cursores por debajo de H o mayores
que el watermark y clientes sin bootstrap acreditado. Headers orientativos:
`X-POS-Protocol: 2`, `X-POS-Server`, `X-POS-Generation` y credencial de binding.
Faltantes/cliente legado: 426 antes de cualquier mutación; identidad distinta:
409, sin datos locales borrados. Health público puede informar incompatibilidad
sin conceder permiso para sync. Se corta también el WS genérico no autenticado
existente; no dejar una vía lateral de suscripción/mensaje.

B, C y A no aceptan identidad de URL como identidad de servidor. Un cambio de
endpoint o una restauración bajo la misma URL compara IDs antes de todo sync.
Los clientes antiguos con pendientes quedan rechazados en backend y conservados
localmente. Actualizar UI no sustituye este guard. No se promete reconciliación
automática con varios dispositivos ni completitud del servidor perdido.

## Concreción de captura S3

[[Contrato S3]] documenta v10 local, revisión durable, paquete y mapeos implementados.
El estado anterior a identidad continúa como legacy_unknown; no se fabrica una
instalación/generación. S2 amplía aditivamente los nombres de evidencia necesarios
para conservar el orden SQLite observado y la procedencia de una proyección física
conciliada. Fechas oficiales ausentes permanecen desconocidas; S4 debe registrar
la fecha de importación con esa procedencia cuando PostgreSQL la requiera.
Las decisiones de producto y la estrategia de base inicial siguen vigentes.
