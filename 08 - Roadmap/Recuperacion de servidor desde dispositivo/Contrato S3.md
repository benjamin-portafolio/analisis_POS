---
tipo: contrato_captura_paquete
sesion: 3
estado: implementado_origen_sin_importador
---

# Captura y paquete — S3

Complementa [[Contrato S1]] y [[Contrato S2]]. Conserva base inicial y evidencia
histórica, sin replay. La recepción sigue sin motor de validación/publicación,
bootstrap, pantalla ni vinculación. La admisión local del paquete es un filtro;
S4 debe contrastar los datos y su clausura antes de publicar. Por eso el manifest
conserva `coverage.dependency_closure=unchecked`, sin prometer aceptación remota.

## Componentes Flutter

Puertos `RecoverySnapshotSource` / `RecoverySnapshot`; implementaciones
`DriftRecoverySnapshotSource` / `SqliteRecoverySnapshot`; servicios registrados
por DI. `RecoveryDiagnostic`, `RecoveryEventContract`,
`RecoveryReconciliationValidator` y `RecoveryPhysicalProvenance` son validadores
puros. `RecoveryPackageService` genera y `RecoveryPackageReader` verifica/lee lotes.
Los servicios no reciben URL, cliente HTTP, credenciales ni monitor de sync.
S5 deberá suministrar modo, device_id y revisión real de la app, además del
almacenamiento privado; esta sesión no incorpora accesos de UI.

1. Esperar transacciones en curso mediante `AppDatabase.exclusively` y ejecutar
   `VACUUM INTO` fuera de una transacción. Drift bloquea temporalmente su executor
   compartido; otro proceso SQLite sigue sujeto a la consistencia transaccional
   de SQLite/WAL. No se copia directamente el archivo abierto.
2. Abrir la captura readOnly, comprobar huella completa v10 e `integrity_check`.
   El diagnóstico consulta `foreign_key_check` y las dependencias desde esa copia.
   El modo/device/build son argumentos explícitos congelados al solicitar el corte;
   generación, esquema, revisión de datos y checkpoints se leen de la captura.
3. Leer diagnóstico, filas, manifest y hashes sobre esa misma captura. No consultar
   metadata viva después del vacuum. Una escritura posterior nunca entra a sus lotes.
4. Publicar el paquete cerrado y verificado mediante rename de staging privado.
   No sustituir un paquete ya publicado. Revalidar el SHA-256 de la captura antes
   y después de exportar. El recibo local se escribe fuera del paquete.

## Evolución física local v10

Nueva tabla técnica `recovery_local_state`, singleton 1, revisión durable e identidad
anterior nullable (`server_instance_id`, `generation_id`, `dataset_id`). No contiene
credenciales. No hereda CommonFields: no es evento, agregado ni negocio distribuible.

114 triggers, INSERT/UPDATE/DELETE sobre las 38 tablas previas, incrementan la revisión
por fila dentro de la misma transacción. Incluyen referencias, checkpoints, diarios
y metadatos de entrega. Un rollback revierte el contador; un UPDATE sin cambio de
valor también puede incrementarlo, de forma conservadora. La tabla técnica no se
autoincrementa ni se exporta como negocio.

`prepareAppDatabase` reconoce DDL/índices/triggers completos de v8/v9/v10. Migra
v9→v10 y v8→v9→v10 aditivamente, bajo transacción; conserva columnas y filas previas.
Un esquema desconocido conserva archivo/WAL/SHM y se rechaza. Restore migra su copia
staging antes de sustituir, como ya hacía el mecanismo seguro existente. La captura
y exportación no ejecutan restore ni modifican el negocio de origen.

Para S5, `cut.json` conserva revisión, hash de snapshot, identidad y dataset previo.
`hasChangesSince` compara revisión/identidad/dataset y, si coinciden, vuelve a obtener
un VACUUM aislado y compara hashes. Este segundo paso detecta que un restore haya
reinstalado un contador antiguo y vuelto a alcanzar el mismo número con otros datos.
Es una comprobación al instante de consulta; S5 debe coordinar también el intervalo
entre la comprobación y la sustitución/vinculación.

## Archivos y publicación

```text
privado/capture-<aleatorio>/
  source.sqlite                 # preservación local, nunca se transmite
  cut.json                      # identidad fija del corte y SHA-256
  diagnostic.json               # conteos, estados, tipos, avisos y bloqueos
  package-receipt.json           # digest, revisión y ruta del paquete publicado
privado-paquetes/<package_id>/
  manifest.json                 # bytes canónicos, sin hash propio
  000000-<entidad>.ndjson
  ...
```

`manifest.json` mantiene exactamente los campos raíz/nombres de [[Contrato S2]].
`cut_at` y fechas de checkpoint son ISO UTC con **tres** decimales. No se usa
last_preflight_at como fecha de último pull completo. Si no hay checkpoint `full_pull` conocido, sus dos campos son null y el diagnóstico
informa `no_full_pull_known`. Si hay cursor pero no fecha, se conserva el cursor
y la fecha null con `full_pull_date_unknown`. Son advertencias de cobertura, sin
inventar un epoch, anunciar preflight como pull ni exigir contactar al servidor
perdido. Se corrigió la restricción accidental inicial de S2 que exigía fecha: el
receptor ahora admite esa incertidumbre explícita; una fecha sin cursor se rechaza. H considera todas las secuencias
conocidas, incluyendo preflight, sin interpretar los huecos como pérdida.

Cantidades por entidad se obtienen de descriptors de chunks; el diagnóstico
conserva además inventario completo local y cantidades por tipo/estado de evento.
Exclusiones wire: `drafts`, `quotations`, `preferences`, `local_journals`.
Preferencias se declaran `outside_sqlite_not_read`, count 0: no se leyó su archivo,
ni ese cero significa que la instalación carezca de configuración privada.

Un origen anterior a identidad/generación conserva ambos null y
`identity_provenance=legacy_unknown`. No se asigna generación al dispositivo legado.
El manifest no contiene endpoint, token, cuenta de Google ni configuración privada.
Los parsers tipados y su forma JSON rechazan campos de payload no admitidos antes
de exportarlos. No se transmite la base SQLite completa.

NDJSON usa claves ordenadas, UTF-8, LF final y enteros seguros; payloads conservan
sus números y contenido original validado, sin reescritura normalizadora. Un número JSON integral y seguro como 1.0 se
serializa como 1, igual que S2; decimales no integrales, -0 y números inseguros
se rechazan, sin redondear importes.
Dinero/cantidades/secuencias de columnas lógicas son cadenas decimales; los totales
NUMERIC de caja conservan BigInt exacto incluso por encima del entero JSON seguro.
No se convierten a double ni a número JSON. Bool,
versiones e índices mantienen sus tipos. Las fechas Drift almacenadas en segundos
se exportan como instantes UTC, sin fabricar milisegundos perdidos.

Chunks de hasta 1000 filas/4 MiB; una fila que excede ese límite se rechaza. Límite
100000 chunks/100 GiB y manifest 16 MiB. Lectura por cursor, una fila a la vez;
SQLite usa temp_store=FILE y cache de 2 MiB. Buffers de escritura/lectura por lote,
no por tabla completa. El manifest/lista de descriptors también está acotado por
los límites de sesión. El lector verifica tamaños, hash, canonicalidad, LF, entidad,
PK ordenada y duplicados entre lotes, además de archivos extra y rutas derivadas.
`verify(expectedDigest: ...)` permite contrastar el digest durable del recibo.

Mismo snapshot y cut.json fijo producen los mismos archivos. Una nueva captura
recibe package_id/fecha nuevos, aunque el negocio no haya cambiado.

## Acreditación, mapeo y sidecars

`recovery_columns.dart` es una lista cerrada contrastada con las entidades NestJS
S2; no se infiere un mapeo arbitrario de columnas al ejecutar el exportador.
Se preservan identidades, bajas, versiones, null de costos e historia disponible.
Ventas usan la moneda de su confirmación original; líneas usan el ConfirmedSaleLine
completo y contrastan su snapshot y consumos con las proyecciones. Una identificación de espacio vacía se rechaza por la diferencia de unicidad
SQLite/PostgreSQL acordada en S1. No consultan
precio/nombre/costo del catálogo actual para reconstruir una venta histórica.

Eventos entregados van como `synced`, con secuencia/fecha oficial y payload original;
`local_sequence=null`. Rechazos/conflictos históricos solo van a `events` con
secuencia y fecha remota conocidas; los demás quedan como evidencia separada.
`updated_at_server` de eventos no existe en SQLite: se exporta **null desconocido**.
S4 debe asignar la fecha de importación requerida por PostgreSQL con procedencia
explícita, sin anunciarla como fecha del servidor perdido. Lo mismo aplica a los
timestamps de proyecciones que no existen localmente; no se fabrican en Flutter.

Extensión aditiva del inventario de transporte S2 necesaria para cumplir S1:

| Entidad | PK lógica | Contenido |
| --- | --- | --- |
| `event_provenance` | event_id | observed_local_sequence decimal y `sequence_origin=sqlite_insertion_order`, estados originales, non_official_evidence con sobre/payload original cuando falta secuencia o fecha remota suficiente para EventEntity. No satisface búsquedas a EventEntity. |
| `projection_provenance` | entity, row_id | source_row, canonical_event_id y regla `delivered_reconciliation_once` cuando un saldo físico aún señala al perdedor ya conciliado. No ejecuta hechos ni asigna versiones nuevas. |
| `sale_adjustment_evidence` | id | Documento perdedor resuelto y payload original; sale_adjustment_lines/reductions comerciales del perdedor no se importan como oficiales. Nombre ya reservado en S2. |
| `sale_presentation_metadata` | sale_id | Creación/modificación local original y timestamp_origin=source_sqlite. |
| `inventory_item_discards` | inventory_item_id | Tombstone y eventos originales, sin resucitar un recurso ausente. |
| `sale_delivery_incidents` | id | Solo resoluciones acreditadas, con payload preservado y enlace original de resolución. |

En los sidecars de filas locales, *_json se convierte a objeto JSON; flags se
codifican bool; versiones/revisión/offset como enteros; otras columnas numéricas
como cadenas decimales. `non_official_evidence` conserva los escalares originales
SQLite en el sobre observado; esa evidencia tiene formato propio y no es una fila
EventEntity. Se interpreta únicamente por su esquema de procedencia en S4.

NestJS amplía RECOVERY_ENTITIES con los dos nombres faltantes y permite los
campos null del checkpoint desconocido. No incorpora motor, transiciones, DDL ni
endpoints nuevos. Los nombres estaban ausentes del transporte
S2 inicial; requiere ese receptor actualizado. El parser real acepta los paquetes
Flutter generados. Esto no acredita validación semántica de sidecars en S2.

Las refs presentes se contrastan con su evento, excluyen eventos locales y reciben
UUIDv5 determinista del namespace `edca57ad-e713-5b34-9658-a340690a788f` sobre el
JSON canónico de (event_id,ref_type,ref_id,relationship). Se marcan `source=server`
solo en el paquete; el origen conserva IDs/estados originales. Tuplas repetidas
(por ejemplo, dos líneas que usan el mismo producto) se deduplican como conjunto
canónico, con un único valor previo y orden SQL, sin retener todas las refs en RAM. Las refs recibidas
faltantes se reconstruirán desde registros tipados en S4, como establece S1.

Conciliaciones: validar payload de resolución entregada, rama/ganador oficial,
revisión, evidencia original del perdedor, cada effect_id/ledger/target/delta/caja,
consumo y presencia física. No deducir resolución solo de active/applied_locally.
Una fila física consumida se exporta por su efecto canónico una vez, sin duplicarla
como inventory_movement/cash_movement perdedor. El ajuste perdedor queda en sidecar.
Un saldo cuyo último evento sigue siendo ese perdedor puede referenciar la
conciliación acreditada; conserva cantidad/versión y se registra la referencia
original en projection_provenance. La suma canónica de movimientos y efectos se
contrasta con ambos saldos usando BigInt. S4 conserva la validación de remanentes,
FIFO, cierres/caja y consistencia de negocio completa antes de publicar.

## Política de diagnóstico y archivos fallidos

Bloquean: standalone para recuperación, pending, aplicación no aplicada/failed,
not_required compartido, contratos/tipos/agregados/fechas/enteros incompatibles,
FK/dependencias esenciales ausentes, secuencia oficial duplicada o metadata de
proyección incompatible, intención reservada sin evento aplicado, undo optimista,
incidente sin resolución acreditada, efecto huérfano y saldo/libro inexplicado.
Las intenciones concluidas y diarios cerrados quedan excluidos del servidor.
Un rechazo histórico sin proyección/efecto vigente no bloquea por sí solo.

Avisan: generación legada desconocida, completitud global desconocida y rechazo
histórico preservado. Sin evidencia remota del perdedor que necesita una
conciliación, se bloquea según S1; el sidecar no inventa una fila oficial para FK.
Los ejemplos generales de bloqueos están limitados a 200, conservando el conteo
de condiciones evaluadas. foreign_key_check devuelve hasta 200 muestras: ese
conteo no pretende enumerar más violaciones FK, pero cualquier muestra bloquea.
El inventario de filas por tabla y estados recorre el snapshot completo.
Tipos/estados desconocidos usan un bucket acotado en el inventario.

Ante fallo/cancelación se elimina únicamente el staging de esa ejecución;
source.sqlite/cut.json y paquetes publicados se conservan. Una captura que falla
antes de quedar validada limpia su directorio nuevo, manteniendo origen intacto.
Cancelación es cooperativa entre filas/lotes; VACUUM en curso termina antes de
atenderla. No hay borrado global de directorios ni limpieza de intentos ajenos.
SIGKILL puede dejar un staging `.recovery-<package_id>-<aleatorio>` huérfano: se
conserva hasta identificar propietario y completitud. Una prueba mata el proceso
exportador aislado mientras escribe un lote, verifica origen/WAL y paquete válido,
reabre cut.json/source.sqlite, regenera con el mismo digest y retira únicamente
el temporal conocido de ese proceso ya terminado. No se reanuda una línea parcial
ni se ejecuta un barrido global. La prueba de pérdida eléctrica/fsync del directorio
no se ejecutó y sigue siendo un límite explícito. El servicio valida package_id
antes de derivar cualquier ruta, incluso al reabrir metadata local alterada.
