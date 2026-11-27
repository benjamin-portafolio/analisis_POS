# Comandos de S6

Ejecutar desde el proyecto del log; rutas y bases son exclusivamente sintéticas.

## Variables HTTP (harness reiniciado genera otra URL/esquema)
```sh
DATABASE_HOST=127.0.0.1 DATABASE_PORT=55494 DATABASE_USER=supplier_s4 DATABASE_NAME=pos_nest_test_supplier_s4 POS_PHASE3_URL_FILE=/tmp/pos-s4/http-s6.json npx ts-node test/support/supplier-orders-server.ts
export POS_SUPPLIER_SYNC_URL=http://127.0.0.1:55355
export POS_MINIMUM_SYNC_URL="$POS_SUPPLIER_SYNC_URL"
export POS_MINIMUM_PG_SCHEMA=seg_phase3_http_59706_1795173691071
```

## Comandos ejecutados (nombres finales)

### flutter-focused-final

```sh
flutter test --reporter expanded test/application/commands/proveedores test/application/commands/articulos/supplier_replenishment_local_test.dart test/application/commands/articulos/supplier_replenishment_bulk_test.dart test/application/sync/supplier_order_contract_test.dart test/application/sync/supplier_replenishment_availability_test.dart test/data/local/drift/supplier_order_schema_test.dart test/data/local/drift/supplier_order_restore_test.dart test/data/local/drift/supplier_receipt_backup_test.dart test/data/local/recovery test/application/recovery test/presentation/pages/gestion_inventario/pedidos test/presentation/pages/gestion_inventario/articulos/supplier_replenishment_ui_test.dart test/presentation/pages/gestion_inventario/articulos/product_supplier_ui_flow_test.dart test/presentation/pages/gestion_inventario/edicion_masiva/supplier_replenishment_task_test.dart test/presentation/tickets test/application/printing
```
### flutter-global-final

```sh
flutter test --reporter expanded
```
### flutter-http-final

```sh
flutter test --concurrency=1 --reporter expanded test/integration/supplier_receipts_server_test.dart test/integration/supplier_orders_server_test.dart test/integration/supplier_order_rejection_test.dart test/integration/supplier_orders_public_server_test.dart
```

Contexto no operativo: `{'url': 'http://127.0.0.1:55355', 'schema': 'seg_phase3_http_59706_1795173691071'}`.
### configuration-http

```sh
flutter test --reporter expanded test/integration/minimum_stock_server_test.dart --name P03/P06/P07/P27
```

Contexto no operativo: `{'url': 'http://127.0.0.1:55355', 'schema': 'seg_phase3_http_59706_1795173691071'}`.
### performance-final

```sh
flutter test --reporter expanded test/application/commands/proveedores/supplier_order_delivery_test.dart
```
### postgres-migration

```sh
npm test -- --runInBand src/migrations/1795046400000-CreateSupplierOrders.postgres.spec.ts
```

Contexto no operativo: `{'RUN_POSTGRES_INTEGRATION': '1', 'DATABASE_HOST': '127.0.0.1', 'DATABASE_PORT': '55491', 'DATABASE_NAME': 'pos_nest_test_supplier_s1'}`.
### postgres-orders

```sh
npm test -- --runInBand src/sync/supplier-order.postgres.spec.ts
```

Contexto no operativo: `{'RUN_SUPPLIER_ORDERS_PG': '1', 'DATABASE_HOST': '127.0.0.1', 'DATABASE_PORT': '55493', 'DATABASE_NAME': 'pos_nest_test_supplier_s3'}`.
### postgres-receipts

```sh
npm test -- --runInBand src/sync/supplier-receipt.postgres.spec.ts
```

Contexto no operativo: `{'RUN_SUPPLIER_RECEIPTS_PG': '1', 'DATABASE_PORT': '55494', 'DATABASE_NAME': 'pos_nest_test_supplier_s4'}`.
### recovery-http

```sh
npm test -- --runInBand src/recovery/recovery-import.postgres.spec.ts -t 'complete authored commercial baseline'
```

Contexto no operativo: `{'RUN_RECOVERY_S4_POSTGRES': '1', 'POS_SUPPLIER_S2': '1', 'POS_SUPPLIER_S3': '1', 'POS_SUPPLIER_S4': '1', 'POS_RECOVERY_PG_DIRECTORY': '/tmp/pos-s4/recovery/pg', 'DATABASE_PORT': '55484', 'DATABASE_NAME': 'pos_nest_test_recovery_s4'}`.
### flutter-build-macos

```sh
flutter build macos --debug
```
### flutter-build-apk

```sh
flutter build apk --debug
```
### flutter-build-apk-arm64

```sh
flutter build apk --debug --target-platform android-arm64
```
### sqlite-schema

```sh
flutter test test/tools/export_er_schema_test.dart '--dart-define=ER_SCHEMA_OUTPUT=/Users/benjamin/Library/CloudStorage/GoogleDrive-benjamin94833@gmail.com/My Drive/Projects/POS/analisis /08 - Roadmap/Pedidos a proveedores/Evidencia/sesion-6-2026-11-20/sqlite-estructura-codigo.json'
```
### nest-build

```sh
npm run build
```
### nest-global

```sh
npm test -- --runInBand
```

Los puertos/usuarios/database_directory deben coincidir con los guards de cada test.
Los clústeres ya fueron detenidos; arrancarlos explícitamente con pg_ctl y sus opciones loopback antes de repetir.
Rendimiento: POS_S6_EVIDENCE apunta a una carpeta privada ya creada; sin variable no escribe PNG/JSON.
ER: `python3 tools/er/generar.py --fecha 2026-11-19 --check`; fecha de las capturas conservadas, verificación S6 el 20.
Android universal falló descargando artefactos; su exit=0 tras SIGINT no es aprobación. Ver resultado arm64 separado.
