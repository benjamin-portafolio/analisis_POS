---
tipo: contrato_protocolo
sesion: 2
estado: implementado_transporte_sin_motor
actualizado: 2026-11-08
---

# Contrato implementado S2

Concreta [[Contrato S1]], sin sustituir la estrategia de base inicial y evidencia
histórica. Las dos decisiones pendientes de S1 fueron aceptadas expresamente en
esta conversación: bloquear publicación con pendientes/fallos/conflictos abiertos,
y excluir borradores/cotizaciones/preferencias/diarios locales conservándolos en
origen/respaldo. No queda una dependencia de producto abierta para este alcance.
La aceptación no acredita todavía la implementación de esas validaciones en S4.

## Negociación y autorización

`GET /sync/health` sigue público. Añade identidad, generación candidata/activa,
modo durable, watermark `max(H, max(synced))`, protocolos recovery=1 y sync=2,
habilitación y capacidades `recovery_transport_v1`, `sync_identity_v2`,
`baseline_bootstrap_required`. Informa `validation_available=false` y
`publication_available=false`: no anuncia un motor ni descarga bootstrap instalada.
Un servidor anterior carece de estas capacidades: el futuro cliente dedicado debe
rechazarlo, sin fallback a push. Flutter aún no se modifica en S2.

La herramienta local `src/recovery/recovery-admin.ts` ofrece `migrate`, `status`,
`enable`, `disable` y `grant input.json secret-output.json`. No carga `.env`, no
tiene endpoint HTTP y usa DATABASE_* explícitas del operador. `migrate` aplica
exclusivamente la migración de S2 con historial TypeORM/transacción; requiere el
esquema de negocio previo, no crea una instalación desde cero ni reemplaza las
migraciones históricas. `grant` también renueva: conserva intento/paquete/digest,
revoca los tokens anteriores de ese intento y jamás libera el destino.

Input de grant: `recovery_id`, `package_id`, `manifest_digest`,
`source_device_id`, `issuer`, `recipient`. Genera 32 bytes criptográficos (64 hex),
TTL 30 minutos, guarda solo SHA-256 y limita operaciones a recuperación,
instalación/generación/paquete/digest/origen/intento. Se entrega una sola vez en
archivo nuevo modo 0600; no se imprime el secreto. El token de inicio se consume
para ese intento, conservando reintentos idempotentes del mismo manifest. No es
credencial de vinculación. Habilitación desactivada por defecto. Deshabilitar o
expirar credenciales no modifica `recovering`. Auditoría sin secretos de grant,
inicio y aborto; chunks conservan su registro inmutable.

Todas las operaciones recovery llevan `Authorization: Bearer <token>`,
`X-POS-Protocol: 1`, `X-POS-Server`, `X-POS-Generation`. Estos headers transportan
la versión/identidad común de los DTO lógicos S1; no se duplican en cada archivo.
Errores JSON `{code,details?}` usan los estados S1. Errores del parser de cuerpo
son JSON acotado (400/413/415), sin stack ni contenido de clientes.

## Operaciones y bytes

| Ruta | Request y resultado |
| --- | --- |
| `GET /recovery/eligibility` | Token habilitado. Identidad, schema fingerprint, conteos de las 33 tablas, unidades inválidas, tablas/columnas desconocidas, razones y límites. Es informativa. |
| `POST /recovery/sessions` | Body **bytes canónicos del manifest** (`application/json`), `X-Manifest-Sha256`, `Idempotency-Key=package_id`. Reserva y comprueba vacío bajo lock exclusivo. Devuelve mismo intento para mismos bytes; no admite cambiar digest/paquete/origen autorizado. |
| `PUT /recovery/sessions/:id/chunks/:index` | Bytes exactos `application/x-ndjson`, `X-Chunk-Sha256`. 201 al primer commit durable, 200 si mismos bytes/hash, 409 al reutilizar identidad alterada; 422 integridad contra manifest. |
| `GET /recovery/sessions/:id?offset=0` | Estado/revisión, digest, diagnóstico/recibo si existen, recibidos/hash/bytes y faltantes en ventana de hasta 500 índices; `next_offset` o null. No devuelve filas ni secretos. |
| `POST /recovery/sessions/:id/abort` | JSON estricto `{protocol_version:1,expected_revision,reason}`. CAS, verifica nuevamente ausencia de negocio, borra chunks de ese intento y confirma aborto/control vacío. Repetición devuelve mismo estado aunque se perdió respuesta. Token queda limitado a progreso/aborto hasta TTL; operaciones de transferencia revocadas. |
| `POST .../:id/validate` | Autentica sesión y devuelve **501 `recovery_validation_not_installed`** sin cambiar estado. Contrato S4: `{protocol_version:1,manifest_digest,expected_revision}`. |
| `POST .../:id/finalize` | Autentica sesión y devuelve **501 `recovery_publication_not_installed`** sin cambiar estado. Contrato S4: `{protocol_version:1,validation_digest,expected_revision}`. |

No existen respuestas de validación/publicación simuladas. La migración reserva
estados `validating`, `failed_validation`, `ready_to_commit`, `completed` y campos
de diagnóstico/digest/recibo; S2 solo permite `receiving → aborted`. Motor S4 debe
implementar las responsabilidades S1 antes de habilitar esas transiciones.

Manifest: se exige formato S1, campos conocidos, identidad/procedencia explícita,
server_sync, SHA-256, enteros seguros/cadenas decimales, ISO UTC, contratos v1 y
pricing [1,2], índices contiguos/nombres derivados, conteos y tamaños acotados.
JSON canónico sin espacios, claves ordenadas, sin duplicación de claves, UTF-8
válido. NDJSON exige LF final, entidad coincidente, fila objeto no vacío,
conteo/digest/longitud exactos y ausencia de líneas idénticas repetidas en el lote.
No se truncan filas ni se aceptan rutas arbitrarias, compresión o SQL del cliente.

Límites S1: manifest 16 MiB; chunk 4 MiB/1000 filas; 100000 chunks/100 GiB;
progreso paginado. Buffers acotados por petición, **sin acreditar aún capacidad
operativa a volumen máximo ni concurrencia de cargas masivas** (S3/S6).

La lista wire comprende las entidades R/D PostgreSQL del inventario, excluye
`sync_conflicts`/`sync_conflict_participants` (historia remota N), y nombra los
sidecars requeridos por S1: `inventory_item_discards`, `sale_delivery_incidents`
(solo resueltos), `sale_adjustment_evidence` (documentos perdedores resueltos),
`sale_presentation_metadata` (fechas/campos locales sin equivalente). El nombre de
sidecar no se convierte en SQL. Es una concreción de nombres de transporte:
los adaptadores tipados/procedencia, PK/FK, orden por PK, duplicados entre chunks,
clausura, ramas y contabilidad siguen siendo responsabilidad de validación S4.
Recibir un paquete no lo declara admisible para publicar. Pendientes/fallos y
clausura declarada se registran como afirmaciones del manifest hasta contrastarlas.

## Vacío, exclusión y reinicio

La migración `1794096000000-CreateRecoveryProtocol.ts` crea seis tablas:
`server_state`, `recovery_sessions`, `recovery_chunks`, `recovery_authorizations`,
`recovery_audit`, `sync_bindings`, más índice único parcial de intento vivo,
constraints y función/triggers de protección. Identidad/generación UUID se generan
una sola vez por instalación; no cambian al reiniciar. Sin dataset publicado no
se emiten bindings. Un servidor con negocio previo queda identificado como active,
pero no obtiene por ello credenciales/bootstrap ni permiso de recuperación.

Se cuentan TODAS las filas de las 33 tablas, independientemente de estado,
saldo/active. Solo se permiten unidades exactas S1 (ausentes admitidas), tablas
administrativas controladas/historial de migraciones conocidas, sin dataset ni
bindings ni intentos vivos ajenos. Tablas desconocidas en cualquier esquema de
usuario, columnas/tipos/nullabilidad/enums incompatibles y deriva de huella
bloquean. La huella SHA-256 cubre columnas/defaults/constraints/índices/triggers,
su habilitación y funciones. Se fija por instalación administrativa explícita;
la app además contrasta columnas/tipos contra sus 33 contratos de entidad.
La identidad numérica del contador de eventos no determina elegibilidad.

Orden de exclusión: singleton `FOR SHARE` antes del flujo HTTP de negocio y
`FOR UPDATE` antes de autorizar/reservar/subir/abortar. HTTP mantiene SHARE hasta
terminar lecturas, transacciones internas y notificación posterior a commit;
los triggers BEFORE STATEMENT de INSERT/UPDATE/DELETE/TRUNCATE en **cada una**
de las 33 tablas adquieren SHARE antes de ejecutar negocio y rechazan recovering.
Esto incluye conflictos/participantes/referencias, caminos de error y jobs SQL
ordinarios de otros procesos. La recuperación espera a writers previos, observa
sus commits y registra recovering antes de admitir otro writer. La función usa
namespace de control calificado y search_path fijo, sin shadowing por temporales.
No se mantiene una transacción abierta entre peticiones de red.

Chunks bytea, metadata y revisión se confirman juntos por PostgreSQL/WAL. Caer
antes del commit no acredita ack; repetir después de perder respuesta no duplica.
Reiniciar Node o PostgreSQL conserva recovering y lo recibido. No hay leases que
vuelvan operativo el destino ni limpieza automática de staging activo. Un aborto
no desbloquea si detecta negocio inesperado/deriva de esquema; requiere diagnóstico.
Después de completed siempre responde conflicto al abortar. Down rechaza negocio,
dataset/bindings, modo distinto de empty o sesiones distintas de aborted.

El seed ahora usa una transacción SHARE: en recovering no escribe y nunca corrige
silenciosamente unidades alteradas; inserta únicamente semillas faltantes sin
actualizar filas existentes. No emite eventos ni notificaciones de recuperación.
S4 deberá extender el gate por un camino controlado de publicación bajo el mismo
lock exclusivo: **hoy tampoco el motor futuro puede insertar negocio en recovering**.
No usar disable-trigger, un bypass global o GUC libre para publicar.

## Lecturas, clientes y operación SQL

Interceptor global aplica a SyncController e informes por metadata de controlador/
handler, también con variantes de mayúsculas de URL. Todas las rutas salvo health
requieren protocolo 2, IDs correctos y binding opaco hasheado no revocado/vencido,
ligado a dataset/generación/device_id y H. No basta enviar headers o un token de
recovery. Cursores pull/preflight deben estar en [H,watermark]. No hay emisión de
bindings ni endpoint de bootstrap exitoso antes de S4. Un destino empty sin
baseline devuelve bootstrap_required; recovering devuelve 423; legado 426;
IDs distintos 409. Estos errores no modifican datos de Flutter.

WS verifica ese mismo acceso antes de suscripción y antes de cada emisión,
desconecta al vencer el token y elimina el canal genérico messageToServer/broadcast.
La recuperación solo escribe staging y no llama gateway ni handlers históricos.
Informes/pull/preflight/conflictos quedan bloqueados mientras recovering, incluso
sin filas de negocio aún materializadas. No hay datos parciales ni anuncios de
publicación antes de S4.

El arranque rechaza un rol SQL runtime superusuario/creador/replicador/bypass RLS,
miembro de roles privilegiados o propietarios, o con CREATE en el namespace.
Usar operador de migraciones propietario separado y runtime no propietario con
USAGE de schema/secuencias y SELECT/INSERT/UPDATE/DELETE de las tablas necesarias;
no conceder DDL, TRIGGER ni superusuario. La administración local usa el operador,
no una credencial HTTP. La identidad/huella no sustituyen TLS y almacenamiento
privado (requisitos operativos S1; ensayo loopback sin TLS).

Precondición operativa antes de habilitar: retirar/revocar credenciales de procesos
anteriores, detenerlos, comprobar sesiones SQL y restringir red a este backend.
No se ejecutó eso sobre ninguna instalación real. Un superusuario/propietario o
un proceso que modifica deliberadamente control por SQL queda fuera del protocolo;
el runtime es código servidor confiable, no un cliente SQL arbitrario. Ningún
lock protege frente al administrador que lo desactiva. No usar la habilitación
como permiso para mantener accesibles binarios antiguos.

Cambios funcionales solo en NestJS; Flutter, su origen, eventos y modo standalone
permanecen intactos. Ver evidencia/cobertura real en [[Verificacion S2]].

## Concreción aditiva de S3

S3 detectó dos sidecars necesarios para cumplir la procedencia exigida en S1:
`event_provenance` y `projection_provenance`. Se añaden a RECOVERY_ENTITIES; las
reglas de bytes, límites y autorización permanecen iguales. Formatos/PK y fechas
no disponibles se concretan en [[Contrato S3]]. Un receptor S2 anterior a esta
ampliación rechaza esos nombres y debe actualizarse; no hay fallback a push.
No se agregó motor ni validación semántica de esos registros al receptor S2.

El checkpoint de procedencia admite ahora `last_full_pull_sequence=null` y
`last_full_pull_at=null` cuando no existe un pull completo acreditado. Si solo se
conserva el cursor, la fecha puede ser null; una fecha no null exige cursor decimal
válido. H debe seguir siendo entero conocido y ≥ cualquier cursor conocido.
Esto corrige la exigencia accidental de fecha del transporte inicial, que habría
bloqueado cortes limpios sin ese metadato o forzado un contacto con el servidor
perdido. No cambia la política de pendientes/conflictos ni acredita completitud.
