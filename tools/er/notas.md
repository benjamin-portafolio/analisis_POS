## Diferencias y reglas de interpretacion

- `sale_items`: SQLite materializa snapshots en columnas; PostgreSQL usa
  `snapshot jsonb`. Comparar la definicion de cada motor, no fusionarlas.
- `sale_adjustments`: el esquema local conserva evidencia y `payload_json`;
  el central usa su propia proyeccion, incluyendo `total_minor` y `payment_id`.
- `events`, `event_refs`, conflictos y trazabilidad incluyen referencias logicas
  que no siempre tienen FK. Un nombre terminado en `_id` no acredita una FK.
  `aggregate_id`, `ref_id` y algunos destinos de conciliacion son polimorficos.
- `event_refs` existe fisicamente en SQLite en ambos modos, pero Flutter solo
  inserta filas en `server_sync`. Los command services declaran y validan
  `LocalEventRef` en ambos modos. En `standalone`, los eventos usan
  `delivery_status = not_required`, se aplican localmente y no generan filas
  `event_refs`; no se ejecutan push, pull, preflight, health checks ni WebSocket.
  Una importacion futura debe reconstruir referencias explicitamente.
- Los esquemas de transporte/sidecars de recuperacion no implican una tabla
  PostgreSQL. Ver `pos-nest/src/recovery/recovery-sidecar-schema.ts`.
- Los CHECK, valores por defecto y condiciones completas de indices se
  conservan en las capturas. Este ER no sustituye su revision en una migracion.

## Estado instalado y arranque (2026-11-20)

Captura renovada por consulta de solo lectura del catalogo `public`: 49 tablas y
las diez migraciones registradas, incluida `CreateSupplierOrders1795046400000`.
El usuario repitio `--full` tras la primera correccion y las migraciones terminaron.
Quedaron instalados `server_state.automatic_enrollment`, las tablas de recuperacion,
las cuatro tablas de pedidos, los dos triggers de seleccion y los gates.
Esta captura reemplaza el estado incompleto de 38 tablas del primer fallo;
no se ejecutaron migraciones solo para documentar.

El siguiente fallo de arranque se debia al uso del operador `postgres` como
conexion HTTP/WS. El script ahora prepara un login `pos_nest_runtime` separado,
sin propiedad de tablas, membresias privilegiadas ni CREATE en el esquema.
Concede DML sobre las tablas operativas conocidas y lectura del historial de
migraciones; permite USAGE/SELECT/UPDATE de las secuencias operativas para
insercion y publicacion de recuperacion. No concede DDL ni escritura del historial.
`.env` conserva la conexion del operador; el arranque del script exporta la conexion
runtime desde `.tmp/first-install-runtime.env`. Su password y copia JSON se
conservan con permisos 0600, dentro de `.tmp` ignorado por Git. Si se inicia Nest
manualmente, cargar ese archivo antes de `npm run start:dev` desde `pos-nest`.
Los grants se renuevan despues de las migraciones y antes de limpiar dispositivos.
No se deshabilita `RecoveryRuntimePolicyService`.

`SCRIPTS/test_first_install_runtime.cjs` verifica preparacion repetible, rechazo
del operador, admision del runtime, bloqueo de CREATE y de desactivacion de
triggers, historial sin INSERT, permisos de secuencia y HTTP health=200 despues
del bootstrap real de Nest. El servidor local se inicio mediante la funcion
actualizada del script y respondio en el puerto 3000. No se reinstalaron apps ni
se volvio a reconstruir la base durante esta reparacion. No cambia SQLite ni las
reglas standalone/server_sync.

Correccion del bootstrap (2026-11-20): exclusivamente tras `synchronize(true)`,
el script retira las tablas/columnas S1 del esquema nuevo y vacio para ejecutar
la migracion canonica completa, sin falsear su historial. Elimina tambien la
funcion residual `check_supplier_current()` para permitir otro `--full`.
La ejecucion normal conserva datos y aplica solo migraciones pendientes.
`SCRIPTS/test_first_install_database.cjs` ejecuto el bloque real del script en
un esquema aleatorio aislado y eliminado al terminar: primera instalacion,
segundo reset, historial completo, 37 gates, dos triggers de seleccion, FK
compuesta diferible y fingerprint coincidente; sin reset conservo una fila de
proveedor. No se reconstruyo `public` ni se reinstalaron dispositivos en esta
primera reparacion. El usuario ya repitio el reset y completo las migraciones;
no requiere otro reset para corregir las credenciales runtime.

## Mantenimiento obligatorio

Cada cambio de estructura debe actualizar este archivo en la misma tarea:
tablas, columnas, tipos, nulabilidad, claves, relaciones, CHECK, indices,
triggers relevantes, migraciones y diferencias entre motores o modos.
Cambios de filas (ventas, pagos, productos, etc.) no requieren redibujar el ER.
Si solo cambia una restriccion sin representacion grafica, actualizar su captura
y documentar el efecto en estas notas. No declarar instalado un cambio pendiente.

La regla tambien vive en los `AGENTS.md` del vault, Flutter y NestJS.
No existe un observador automatico de cambios: es una instruccion de trabajo
persistente, con regeneracion y comprobacion reproducibles.

## Enlaces

- [[05 - Datos/Modelo de tablas|Modelo de tablas]]
- [[05 - Datos/Catalogo e inventario|Catalogo e inventario]]
- [[05 - Datos/Eventos|Eventos]]
- [[05 - Datos/Trazabilidad entre proyecciones y eventos|Trazabilidad entre proyecciones y eventos]]

## Pedidos a proveedores — sesión 1 (2026-11-19)

SQLite definido y ensayado: schemaVersion 11, cuatro tablas nuevas
`supplier_orders`, `supplier_order_items`, `supplier_receipts`,
`supplier_receipt_items`, y `product_variants.current_supplier_id` /
`target_stock_atomic`. La captura renovada crea realmente Drift en memoria;
las migraciones desde huellas v8/v9/v10 se probaron en archivos temporales en
ambos modos, sin abrir bases operativas. No acredita actualización de terminales.
La captura ahora conserva también los triggers, además de DDL/FK/índices.

PostgreSQL instalado: captura de metadatos renovada por consulta de solo lectura
el 2026-11-20, incluidos triggers y funciones. La migracion S1 esta registrada y
sus tablas, columnas, CHECK, FK y triggers estan instalados. La migracion se
habia ensayado previamente en cluster temporal privado PostgreSQL 18, puerto
55491. El diagrama siguiente resume el contrato ahora instalado (las cabeceras
heredan SyncProjectionEntity; los hijos dependen de la version del pedido):

```mermaid
erDiagram
    suppliers ||..o{ supplier_orders : "supplier_id RESTRICT"
    supplier_orders ||..o{ supplier_order_items : "order_id RESTRICT"
    product_variants ||..o{ supplier_order_items : "variant_id RESTRICT"
    inventory_items ||..o{ supplier_order_items : "inventory_item_id RESTRICT"
    units ||..o{ supplier_order_items : "unit_id RESTRICT"
    supplier_orders ||..o{ supplier_receipts : "order_id RESTRICT"
    supplier_receipts ||..o{ supplier_receipt_items : "order_id,receipt_id RESTRICT"
    supplier_order_items ||..o{ supplier_receipt_items : "order_id,order_item_id RESTRICT"
    inventory_movements ||..o| supplier_receipt_items : "movement_id UNIQUE RESTRICT"
    variant_suppliers o|..o| product_variants : "variant_id,current_supplier_id DIFERIBLE"
    supplier_orders {
        uuid id PK
        uuid supplier_id FK
        text status "draft,confirmed,partial,received,closed,cancelled"
        bigint occurred_at_ms
        text currency
        text supplier_name_snapshot
        text supplier_phone_snapshot "nullable"
        text notes "nullable"
        bigint total_minor "nullable: estimación incompleta"
    }
    supplier_order_items {
        uuid id PK
        uuid order_id FK
        uuid variant_id FK "UNIQUE order_id,variante"
        uuid inventory_item_id FK
        uuid unit_id FK
        text product_name_snapshot
        text variant_name_snapshot "nullable"
        text dimension
        text unit_code_snapshot
        text unit_symbol_snapshot
        bigint unit_atomic_factor
        bigint reference_quantity_atomic
        bigint quantity_atomic
        bigint quoted_price_minor "nullable"
        bigint total_minor "nullable junto con precio"
        bigint closed_quantity_atomic "default 0"
        bigint position "0..49, UNIQUE order_id,posicion"
    }
    supplier_receipts {
        uuid id PK
        uuid order_id FK
        uuid event_id UK
        text intent_hash "SHA-256, 64 caracteres"
        uuid base_event_id
        bigint occurred_at_ms
        bigint total_minor
    }
    supplier_receipt_items {
        uuid id PK
        uuid receipt_id FK
        uuid order_id FK
        uuid order_item_id FK "UNIQUE receipt_id,order_item_id"
        bigint quantity_atomic
        bigint actual_price_minor
        bigint total_minor
        uuid movement_id FK,UK
    }
    product_variants {
        uuid current_supplier_id "nullable, pareja existente"
        bigint target_stock_atomic "nullable, 0..9007199254740991"
    }
```

Integridad de selección: SQLite usa triggers inmediatos para acreditar pareja
existente e impedir DELETE/UPDATE de la seleccionada; PostgreSQL suma FK compuesta
DEFERRABLE INITIALLY DEFERRED para proteger carreras. La selección se escribe
tras la pareja. Reemplazar hijos exige quitar temporalmente la selección y
restaurarla en la misma transacción; no es SET NULL automático. Reemplazos
vigentes conservan selección cuando sigue en el conjunto y revierten ante fallo.
No hay FK simple engañosa que acredite solo la existencia del proveedor.

Recepciones/hijos tienen FK compuestas que impiden cruzar pedido, recepción y
partida; movimiento y evento son únicos. Rangos enteros seguros, precio cero
válido, precio desconocido nullable. Los acumulados recibidos se derivan. Los
CHECK no acreditan sumas/transiciones/idempotencia funcional: los handlers
atómicos S3/S4 se verifican aparte con SQLite y HTTP/PostgreSQL en S6. Confirmar pedido nunca genera movimientos.

Los triggers de revisión local incluyen las cuatro tablas; la migracion PostgreSQL
instala gates de recuperacion y renueva su huella (instalado en el catalogo actual). La migración histórica de recuperación
congela el inventario anterior para seguir siendo ejecutable antes de las tablas
nuevas. Backup/restore físico conserva documentos. El bloqueo de recuperación lógica
de S1 fue sustituido en S2–S4 por mapeos y validadores semánticos de configuración,
pedidos, recepciones y cierres. S6 reejecuta la ida/vuelta HTTP/PostgreSQL →
bootstrap SQLite → nueva publicación/bootstrap y revinculación del origen.
Esto acredita fixtures server_sync aislados, no un respaldo operativo ni la
importación de historia standalone. Ver evidencia S6 del plan de Pedidos.
No cambia delivery_status ni persiste refs standalone al migrar o restaurar.

Contrato y evidencia: [[08 - Roadmap/Pedidos a proveedores/Contrato S1]] y
[[08 - Roadmap/Pedidos a proveedores/Estado y continuidad]].


## Ensayo del servicio Windows C:\POS (2026-11-23)

Se renovo la captura mediante `tools/er/postgresql.sql`, en una transaccion de
solo lectura usando el login runtime de la API. Esta captura corresponde ahora al
servicio Windows de pruebas `pos`, entrega `pos-2c62293c7d165fb7`, reconstruida por
solicitud del usuario. No representa una nueva verificacion del servidor de
desarrollo mencionado el 20 de noviembre. La captura anterior se conserva en
`postgresql.antes-ensayo-20261123.json`. SQLite no se recapturo en esta tarea.

Se revisaron las entidades actuales y las diez migraciones registradas en
AppModule. El ensayo usa el bloque canonico de `SCRIPTS/simulate_first_install.sh`:
esquema base de entidades, historial inicial solo sobre ese esquema vacio y
migraciones explicitas de recuperacion, comentarios, conexion y pedidos.
Las cuatro tablas de pedidos/recepciones, FK compuesta y triggers de proveedor
actual estan instalados; no son cambios pendientes. No se modificaron entidades
ni migraciones del repositorio en esta tarea.

Las tablas `pos_deployment_state` y `pos_deployment_migrations` son controles
tecnicos del instalador Windows y no datos de negocio recuperables. Se incluyen
en el grupo tecnico del ER. Su registro de entrega se restablecio para la version
instalada; el historial TypeORM contiene las diez migraciones previstas.

El servidor quedo en modo `empty`, con identidad nueva, secuencia inicial cero y
solo las unidades iniciales repuestas por el arranque. La API usa un login sin
propiedad ni CREATE. El ensayo de reconstruccion y arranque temporal y 61 pruebas
aprobaron. Esto no acredita una actualizacion que conserve datos en otro equipo:
el generador rechazo el salto incremental por cambios en migraciones historicas.
El flujo completo con una caja/tablet instalada requiere comprobacion posterior.


## Plan de actualizacion conservando datos (2026-11-23)

Se reviso el salto desde la entrega `pos-e9d595d84e0cc870` a
`pos-2c62293c7d165fb7`. El plan separado
`20261123-actualizacion-conservar` aplica solamente la migracion ya existente
`CreateSupplierOrders1795046400000`, sin reconstruir entidades ni reejecutar la
migracion historica de recuperacion cuyo inventario de tablas fue congelado.
Se mantuvieron restricciones y triggers explicitos; no se elimino SQL para hacer
coincidir a la fuerza el esquema con los decoradores.

El salto se ensayó sobre la base anterior creada con su paquete original y sobre
una copia pg_dump/pg_restore. Se compararon filas completas de las tablas previas,
identidad/generacion e historial, y se verifico rollback tras un fallo simulado,
ejecucion unica y arranque HTTP/pull. Se aceptan solo las dos huellas fisicas
ensayadas, incluida la reescritura textual de ciertos CHECK al restaurar.

Esta tarea no cambio estructura ni datos del servidor local persistente y no tuvo
acceso al otro equipo. La captura acreditada sigue describiendo `C:\POS`, que ya
habia sido reconstruido con la entrega nueva en el ensayo anterior. No se renovo
esa captura como si fuera la base del otro equipo. Su actualizacion y la validacion
con sus datos reales siguen pendientes de que el usuario ejecute el paquete.
