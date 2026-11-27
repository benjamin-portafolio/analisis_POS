# Archivos de sesión 2 — revisión 3

Raíz Flutter: `/Users/benjamin/Projects/POS/pos_flutter`.
Rutas relativas a esa raíz; SHA-256 al terminar la verificación.
Se incluyen las pequeñas extensiones de contratos de sesión 1 aún sin commit.
`pubspec.lock` se conserva byte por byte respecto al inicio; no hay nueva dependencia.
Los demás contratos/fixtures de sesión 1 se conservan sin sustituirlos.

| Archivo | SHA-256 |
| --- | --- |
| `lib/application/commands/ventas/anular_venta_command.dart` | `816ca91c912662d9f1e99660c7229deeea8278be1c8b8b408a3d175c5132cb94` |
| `lib/application/commands/ventas/registrar_devolucion_venta_command.dart` | `cf7baf71dcc4459470de356136baf7ccc46cdd861f7cede919213be49d357cf5` |
| `lib/application/commands/ventas/sale_adjustment_command_contract.dart` | `dbdf4ea41555461fb65e337571d8b63e2f27a0fb66c140b9e8e9fa73d15af516` |
| `lib/application/commands/ventas/sale_adjustment_command_service.dart` | `4c7e1bdf800b54f28d564b384a90fdc34782d9845577c09bd7f0ada1d9a0f098` |
| `lib/application/sync/handlers/sale_adjustment_event_handler.dart` | `5c4c0978c516d0ff4901c839375983a3dabe4874522004167e440348c3836bb4` |
| `lib/application/sync/payloads/cash_movement_evidence.dart` | `4496b6ba9121ca817a87e05bde366caaa1c496d0624bd4b8df7f5e45c857765e` |
| `lib/application/sync/payloads/inventory_movement_payload.dart` | `c6953b6a8ce886eff147af6e258d008d88bbccfd08f6d0ede3bb4ba79051374d` |
| `lib/application/sync/payloads/sale_adjustment_delivery_policy.dart` | `3f488c34fdd12c01fac29d6bbe354671163de1ef2320c3db09ced215b55f2e12` |
| `lib/application/sync/payloads/sale_adjustment_rules.dart` | `405328505aec5968ddc3af9deccbd3b50359c2968e8b89e20365060c9523b08b` |
| `lib/application/sync/projections/sale_adjustment_store.dart` | `45703b69889c9e20408413118d515956519c3369bb9aa9dbcf8410de4a693377` |
| `lib/core/di/application_dependencies.dart` | `b2275082ad23d6dca43e4a7860c975422009c12357dbf2ddb401910d07bc8cdc` |
| `lib/data/local/drift/app_database.dart` | `92ed938a2da2f15018033ad6cf771fca93ff38d45231fee7918acf15f7c93a33` |
| `lib/data/local/drift/app_database.g.dart` | `e59d72d3152c15f2b29fa04cffe46b0e48a4f7c5c9be1b02f363562eeddf2953` |
| `lib/data/local/drift/current_database_schema.dart` | `f4d581b9a31e0ee73a247de5bddef0e0a9fb97dab540d26272c44785dbf25141` |
| `lib/data/local/drift/daos/sale_adjustment_dao.dart` | `d58eac5586393507841ef00edbfd7e69e28038a3f0ce1f63dc4aa1c975dc7574` |
| `lib/data/local/drift/development_database_reset.dart` | `24892f64f6bb06d020c9ac501de3a4efb6db0a1492aaed33feaed25a9b56b26f` |
| `lib/data/local/drift/drift_cash_projection_store.dart` | `e72884f67612d5479d16076d1457269afce6145638f729f3c9de0c8a4e11f9fe` |
| `lib/data/local/drift/drift_customer_credit_store.dart` | `60f2b2faf8ef937b741363895778a63dc1e064791e494be87f6fe31b42358baa` |
| `lib/data/local/drift/drift_sale_adjustment_store.dart` | `6fd76d01ec86c7af6d8b73bb4a34ba74dafc0d75289553b33a92a422d65e3c9b` |
| `lib/data/local/drift/tables/cash_movements.dart` | `7e804215fe072c5c412aadfb5f9a144e1aac9697bda3f543eaaca64cca237f3e` |
| `lib/data/local/drift/tables/inventory_movements.dart` | `a2da67218b971c3cc86d3c77fac878433c8d6757809f854261acf782b44306f3` |
| `lib/data/local/drift/tables/sale_adjustment_intents.dart` | `59f7c865a62eddb699e784a6544ad41dc9752d4193f9bab3b9e466f94b427465` |
| `lib/data/local/drift/tables/sale_adjustment_lines.dart` | `bd7fdc222b25c584edcd14f7e294e83b2ddbe34b5c7a33d08494125fdd7c806b` |
| `lib/data/local/drift/tables/sale_adjustments.dart` | `a8f02c666a6b9ed018375ffe4174441a1dd55f0c385c728fac8220f0dee508a2` |
| `lib/data/local/drift/tables/sale_credit_reductions.dart` | `9b5d24926724c3aa2fac3570a4d2dcefadc3c07298398b9e0fc20abb15a3b3c4` |
| `lib/data/repositories/cash_repository_impl.dart` | `9529eb5dec006380e3341c331e61630b07b92c347c64bf60f36b9c2dbd104549` |
| `lib/data/repositories/confirmed_sale_repository_impl.dart` | `dcdc9a4eb5c55a375d5edab415c2bd0ae414beb1a4164768593cfb7ac72410e1` |
| `lib/data/repositories/customer_account_repository_impl.dart` | `eb82dacb5f8e8dee35d0d9fbce74645456baa27bcf92c61b203337339496cc6f` |
| `lib/data/repositories/sale_adjustment_repository_impl.dart` | `d16fb1496da738e49f0e594cbc243df73e5ccc15062296bc849c1f9ed75d512c` |
| `lib/domain/inventario/tipo_movimiento_inventario.dart` | `61c20e94baa6beb7c3b6c39ffe32a5f366058eeee5e5f463e59fbea50488a064` |
| `lib/domain/repositories/sale_adjustment_repository.dart` | `032425fa123c4f05d36c1f815937bc20d537e83c9c7b5fd8eac593834a19776d` |
| `lib/domain/ventas/adjusted_sale.dart` | `35186f3324ab9df512ef00c6cbc2fbc2eef30e0040ba1b715ff16311c81c1916` |
| `test/application/commands/ventas/sale_adjustment_return_test.dart` | `7c7b63f213a398102e33948dc2c594cd5016276dc5b87cbc60dff3557401911b` |
| `test/application/commands/ventas/sale_adjustment_void_test.dart` | `b8d59f3ef5d2424f84afb0b264cb2696ad3337cc152ea4a1b7ccea3b50644f05` |
| `test/data/local/drift/inventory_schema_migration_test.dart` | `e82b0614243a13cf0c592f8c1d4c3a3a361b8c0f55b2cd62cf6d70f5b09a1b34` |
| `test/data/local/drift/sale_adjustment_schema_test.dart` | `dcb2e3d70ea54160893d6dd9debbceaf2aa1fdc35945226cff7bb5023c3e396c` |
| `test/support/sale_adjustment_harness.dart` | `78b2e7aa0974d04540913c3668666d430210123a8f370a00291e9f0f5c608008` |

Documentación modificada: `Estado y continuidad.md`. Evidencia nueva: esta carpeta
(estado previo de revisión 2, manifiesto, verificación y logs). No se modificaron
NestJS, transporte remoto ni archivos de presentation. Se conservaron los demás
archivos previos sin rastrear y los cambios ajenos del vault.
