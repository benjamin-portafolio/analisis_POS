# Evidencia S1 — 2026-11-19

Alcance: contrato, modelo, migraciones y conservación. Sin escritores públicos,
comandos de pedidos/recepción ni handlers nuevos de negocio.

Entorno y limpieza: `entorno-y-limpieza.json`. El clúster temporal fue detenido
y eliminado tras preservar resultados; la copia de HEAD también se eliminó.
El SDK local resolvió meta/test_api para pruebas; se conservó el lockfile original.

## Estado inspeccionado

- Flutter HEAD `4328a5fb19ff29590ed75f96bb1d2e09ed945ded`, limpio al iniciar.
- NestJS HEAD `a1e05f32fb0d73ab69c7abee387316a1d8b9a6d3`, limpio al iniciar.
- Vault con cambios ajenos al iniciar; se conservaron. Se guardó copia previa del
  ER en `/tmp/supplier-er-before.md` antes de regenerarlo con las notas existentes.
- SQLite vigente real: 10. Destino definido y ensayado: 11, 43 tablas.
- PostgreSQL operativo: 44 tablas; lectura de metadatos mediante conector POS.
  No tiene las cuatro tablas ni columnas de pedidos. Captura renovada en
  `tools/er/postgresql.json`. También sigue pendiente CreateConnectionAttempts.
- PostgreSQL de pruebas: clúster propio PostgreSQL 18, trust solo local,
  `127.0.0.1:55491`, usuario `supplier_s1`, base `pos_nest_test_supplier_s1`.
  Cada ensayo crea y elimina su schema UUID temporal. No se migró ninguna base
  operativa ni se borró una base desconocida.

## Ejecuciones y resultados

| Ejecución | Resultado acreditado | Archivo |
|---|---|---|
| dart run build_runner build | Aprobado; generados Drift actualizados | drift-build-runner.log |
| dart analyze | Sin incidencias | flutter-analyze.log |
| flutter test (6 archivos enfocados) | 69 aprobadas | flutter-enfocadas.log |
| flutter test (suite completa, segunda pasada) | 3427 aprobadas, 36 omitidas, 2 fallos | flutter-suite-global.log |
| prueba aislada del editor tras timeout | 1 aprobada | flutter-editor-reintento-aislado.log |
| lector en exportación git archive HEAD original | Mismo fallo de expectativa en línea 756, 0 aprobadas/1 fallo | flutter-lector-baseline-4328a5f.log |
| editor en exportación HEAD original | 1 aprobada; no acredita ausencia de timeout bajo carga | flutter-editor-baseline-4328a5f.log |
| npm run build | Aprobado | nest-build.log |
| npm test -- --runInBand | 600 aprobadas; integraciones omitidas por sus guards | nest-suite-global.log |
| PostgreSQL real, CreateSupplierOrders | 12 aprobadas | postgres-migracion.log |
| parser HTTP y transiciones | 2 aprobadas (también en suite general) | http-limites.log |
| exportador ER en memoria | 43 tablas, v11, aprobado | sqlite-export-er.log |
| generar.py y --check | Coincide con ambas capturas; tablas/FK clasificadas | er-check.log |

No sumar estas cifras entre sí: la suite completa incluye las pruebas enfocadas.
Los errores de migración provocados/rollback pueden aparecer en el log de
PostgreSQL; son escenarios deliberados que terminaron aprobados.

Primera pasada Flutter: 3406 aprobadas, 36 omitidas, 23 fallos. Veintidós eran
expectativas de versión antigua (y un fixture «versión futura» que ya coincidía
con 11); se actualizaron a 11/12 sin relajar comprobaciones de conservación.
El restante es el fallo del lector reproducido contra HEAD original. La segunda
pasada no tuvo esos fallos estructurales: tuvo lector y timeout de editor.
El editor pasó en la primera suite y en reintento aislado; no se modificó su UI.
No se declara suite global verde ni se corrigieron funcionalidades ajenas.

## Qué prueban los casos

- Fixtures idénticos Dart/TypeScript/vault, SHA-256 `c6bde378ffe9094455a41d3296f7ac429bd74955dde62f19c4666c0068dddd37`.
  43 casos de snapshots, recepción, cancelación/cierre, ausencia/null/valor,
  enteros, UUID, unidades, precio cero/desconocido, overflow y 50/51 partidas.
- Ocho migraciones SQLite: v8, v9, v10 migrada, v10 de creación Drift,
  cada una con not_required o pending. Comparan todas las columnas anteriores
  de catálogo, ventas, crédito, eventos, refs, undo, diarios, movimientos,
  balances y cursores. Nuevos campos null; ninguna promoción de delivery.
- Rollback tras DDL, cierre abrupto, WAL con datos confirmados, segunda apertura,
  rechazo de huellas desconocidas y conservación byte a byte de archivo/sidecars.
- Restore legado mediante staging/diario, más restore físico v11 con documentos,
  selecciones y stock en dos modos, sin cambiar origen/hash del respaldo.
- Triggers de pertenencia, creación ordenada, retirada/actualización de pareja
  seleccionada rechazada, reemplazo real del DAO y fallo intermedio con rollback.
- PostgreSQL: fixture del esquema previo mediante entidades menos adiciones S1,
  migración histórica de recuperación real, luego migración S1 real transaccional.
  Conservación de todas las filas previas; rollback; desconocido rechazado;
  recuperación activa rechazada; segunda runMigrations vacía; bloqueo concurrente
  real con lock_timeout; FK entre documentos, rangos, posición, downgrade.
- El handler real de producto conserva selección/objetivo al actualizar nombre
  y cotización; retirar una pareja seleccionada revierte la transacción.
- Parser Express/Nest vigente acepta request con un evento y 50 partidas. Se
  verifican límite UTF-8 de payload e intermediarios monetarios exactos; no mide
  rendimiento de las futuras pantallas ni de un handler de recepción inexistente.
- Obsidian: se observó renderizado Mermaid del módulo SQLite y del diagrama
  PostgreSQL de código pendiente. Sin errores de sintaxis visibles.

## Comandos reproducibles

Desde Flutter:

```sh
dart run build_runner build
dart analyze
flutter test test/application/sync/supplier_order_contract_test.dart test/data/local/drift/supplier_order_schema_test.dart test/data/local/drift/supplier_order_restore_test.dart test/data/local/drift/offer_pricing_migration_test.dart test/data/local/recovery/recovery_migration_test.dart test/data/local/recovery/recovery_schema_test.dart
flutter test
```

Desde NestJS, con clúster temporal propio inicializado con initdb y base de ensayo:

```sh
npm run build
npm test -- --runInBand
RUN_POSTGRES_INTEGRATION=1 DATABASE_HOST=127.0.0.1 DATABASE_PORT=55491 DATABASE_NAME=pos_nest_test_supplier_s1 npm test -- --runInBand CreateSupplierOrders
```

El test S1 fija conexión a usuario `supplier_s1`, puerto/base de ensayo y crea su
schema; no reutilizar una base operativa para satisfacer el guard. Detener/eliminar
solo el clúster temporal creado por el ensayo. Para ER usar `tools/er/README.md`.

## Límites preservados

No hay despliegue ni ensayo con respaldo real de una terminal. PostgreSQL nuevo
se acredita en ensayo, no instalado. No se probó recepción funcional, stock
atómico, idempotencia de handler ni conflictos nuevos: son S3/S4/S6. No hay
impresión/hardware ni pantallas nuevas.

Backup físico completo está probado. Recuperación lógica v1 de documentos o
configuración nueva se bloquea explícitamente antes de perder datos: requiere
extensión de protocolo, validadores y bootstrap antes de habilitar sus escritores.
P32 permanece pendiente. No confundir este bloqueo conservador con un recorrido
lógico de recuperación aprobado. S2 debe abordar configuración primero.
