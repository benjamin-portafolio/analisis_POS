---
tipo: mapa_implementacion
estado: documentado
actualizado: 2026-10-30
---

# Mapa de cambios y dependencias

Raíces completas y HEAD están registrados en [[Contrato funcional y de eventos]].
Rutas de abajo son relativas al proyecto indicado. Son puntos de modificación
previstos, no archivos ya implementados. Carpetas significan auditar sus consumidores;
los archivos nuevos se indican expresamente. Conservar cambios ajenos al retomar.

## Flutter

| Sesión | Archivos / áreas | Cambio y dependencia |
|---|---|---|
| 2 | `lib/data/local/drift/tables/product_variants.dart`, `sales.dart`, `sale_items.dart` | Oferta, modo y snapshots/versión; nulos legados y restricciones v2 |
| 2 | `lib/data/local/drift/app_database.dart`, `current_database_schema.dart`, `development_database_reset.dart` | Registro de migración y huellas, actualización antes de reset, rechazo conservando archivo |
| 2 | `lib/data/local/backup/database_restore_service.dart`, `database_snapshot_service.dart`, `database_state_reader.dart`; `lib/application/backup/backup_manifest.dart` | Staging, compatibilidad vieja/nueva, hash, integridad y sustitución recuperable; revisar manifiesto |
| 2 | Nuevos archivos de migración/huellas y pruebas de esquema en `lib/data/local/drift/` y `test/` | Fijar nombres/número al definir la ruta soportada; no presuponer versión 8 suficiente |
| 2 | `lib/data/local/drift/app_database.g.dart` y generados correspondientes | Solo por build_runner después del esquema |
| 2–3 | `lib/application/sync/sync_capability_store.dart`, `sync_health_service.dart`; `lib/core/di/application_dependencies.dart` | Capacidad offer_pricing_v2, lectura compatible y cableado; sin health standalone |
| 3 | `lib/domain/articulos/variante_detalle.dart`, `variante_listado.dart`, `variante_por_codigo_barras.dart`, `precio_venta.dart`; `lib/domain/repositories/producto_repository.dart` | Modelo nullable de oferta y validación común; no confundir costo |
| 3 | `lib/application/commands/articulos/crear_articulo_variante_command.dart`, `crear_articulo_command.dart`, `editar_articulo_comercial_command.dart`, `producto_command_service.dart` | Alta/edición explícita conservar/establecer/retirar; validar N1 confirmada |
| 3 | `lib/application/commands/articulos/asignar_codigo_barras_variante_command.dart`, `actualizar_articulo_csv_command.dart`, `actualizar_articulo_variante_csv_command.dart` | Auditar todos los snapshots completos; barcode/CSV no borran oferta |
| 3 | `lib/application/sync/payloads/producto_creado_payload.dart`, `producto_actualizado_payload.dart` | Presencia/conocimiento, igualdad de estado y base, JSON round-trip |
| 3 | `lib/application/sync/handlers/producto_event_handler.dart`; `lib/application/sync/projections/producto_projection_store.dart` | Lectura/escritura y validación de conocimiento, sin perder campos en retiro |
| 3 | `lib/data/local/drift/drift_producto_projection_store.dart`, `daos/producto_dao.dart`, `daos/producto_listado_row.dart`, `daos/producto_codigo_barras_row.dart`, `tables/product_update_undo.dart` | Adaptadores, consultas y backup/restore de oferta/presencia; revisar necesidad de cambio en formato undo |
| 3 | `lib/data/repositories/producto_repository_impl.dart`; `lib/application/sync/revalidation/producto_pending_event_validator.dart`, `remote_event_preparer.dart`, `remote_event_applier.dart`, `sync_conflict_projection_cleaner.dart` | Conflictos, bases, eco/pull/revalidación, preservación del contrato |
| 3 | `lib/presentation/pages/gestion_inventario/articulos/widgets/variant_editor_screen.dart`, `advanced_variants_section.dart`; formulario de artículo y proveedores en esa área | Captura/preview con normal, oferta y costo independientes |
| 3 | `lib/application/edicion_masiva/cambio_variante_masiva.dart`, `fila_catalogo_masivo.dart`, `operacion_edicion_masiva.dart`, `cambio_explicito.dart`; `lib/application/commands/edicion_masiva/edicion_masiva_command_service.dart` | Reutilizar CambioExplicito<int?>; base/preview/diario/idempotencia incluyen oferta |
| 3 | `lib/data/repositories/drift_catalogo_edicion_masiva.dart`, `lib/presentation/pages/gestion_inventario/edicion_masiva/` | Modelo de filas y tres intenciones explícitas de oferta |
| 3 | `lib/application/import/articulo_csv_contract.dart`, `articulo_import_variante_local.dart`, `articulo_import_variante_cambio.dart`; `lib/data/local/import/articulo_import_csv.dart`, `export/articulo_catalog_csv.dart` | Columnas oferta/acción, formato viejo, exportación revisable |
| 4 | Nuevo `lib/application/commands/ventas/cambiar_tarifa_venta_borrador_command.dart` | Intención con operation_id y condiciones esperadas |
| 4 | Nuevo `lib/application/sync/payloads/tarifa_venta_borrador_cambiada_payload.dart` | Contrato tipado con before/after absolutos; constantes y fromJson/toJson |
| 4 | Nuevo `lib/application/sync/handlers/tarifa_venta_borrador_cambiada_event_handler.dart` | Aplicación transaccional, revisión exacta e idempotencia por identidad |
| 4 | `lib/application/commands/ventas/venta_borrador_command_service.dart`, `agregar_producto_borrador_command.dart`, `actualizar_producto_borrador_command.dart` | Resolver modo antes de preparar precio/cantidad; selección estable y guardas de diálogos |
| 4 | `lib/application/sync/payloads/sale_item_snapshot.dart`, `confirmed_sale_line.dart`, `venta_confirmada_payload.dart`; `lib/application/commands/ventas/venta_command_service.dart` | Snapshot v2, agrupación, refs/dependencias de precio separadas de consumo |
| 4 | `lib/application/sync/projections/sale_projection.dart`, `sale_item_projection.dart`, `sale_draft_projection_store.dart`; `lib/data/local/drift/daos/sale_dao.dart` | Persistir modo y todos los snapshots; consultar operación aplicada antes de validar revisión |
| 4 | `lib/application/sync/handlers/venta_borrador_event_handler.dart`, `venta_borrador_actualizado_event_handler.dart`, `venta_borrador_eliminado_event_handler.dart`, `venta_borrador_limpiada_event_handler.dart`, `venta_confirmada_event_handler.dart` | Ninguna edición/limpieza/confirmación pierde estado, snapshots ni tombstone |
| 4 | `lib/data/local/drift/drift_local_event_store.dart`; `lib/core/di/application_dependencies.dart` | Añadir evento a familia local y registrar handler/servicio; refs por modo |
| 4 | `lib/domain/ventas/sale_draft.dart`, `sale_draft_item.dart`, `confirmed_sale.dart`; `lib/data/repositories/sale_draft_repository_impl.dart`, `confirmed_sale_repository_impl.dart`; `lib/data/local/drift/drift_confirmed_sale_store.dart` | Lectura íntegra de datos capturados sin catálogo |
| 4 | `lib/domain/ventas/measured_sale_calculator.dart`, `lib/domain/inventario/inventory_quantity_codec.dart`, `lib/application/sync/revalidation/sale_pending_event_validator.dart` | Conservar aritmética; adaptar entradas/dependencias, sin alterar redondeo |
| 4 | `lib/application/commands/cotizaciones/cotizacion_command_service.dart`; `lib/application/sync/quotation_recovery_validator.dart`, `quotation_draft_validator.dart`, `prepared_quotation_line.dart`; contratos/proyecciones de cotización | Revisar todas las construcciones/copias de snapshots y recuperación, sin reescribir cotizaciones históricas |
| 4–5 | `lib/application/tickets/ticket_document.dart`, `lib/presentation/pages/caja/sale_receipt_screen.dart`, `models/sale_receipt_display.dart`, `sale_receipt_image_generator.dart`; renderers en `lib/data/printing/` | Precio efectivo y origen acreditado conservados al imprimir/reimprimir |
| 4 | `lib/presentation/pages/informes/models/sales_reports_calculator.dart`; `lib/application/sync/payloads/sale_adjustment_rules.dart`, `sale_adjustment_stock.dart`; `lib/application/commands/ventas/prepare_sale_adjustment.dart` | Verificar conservación de históricos, márgenes y devolución acumulada; cambiar solo propagación que lo requiera |
| 5 | `lib/presentation/pages/caja/caja_screen.dart`, `models/sale_draft_display.dart`, `sale_draft_tabs_controller.dart`, `draft_item_inline_editor.dart`, `payment_method_screen.dart` | Botón/preview/estado por venta, revisión a cobro y bloqueo de doble acción |
| 5 | `lib/presentation/pages/articulos/article_search_screen.dart`; `lib/presentation/pages/caja/barcode/sale_barcode_read_coordinator.dart`, `sale_barcode_scanner_screen.dart`; `weighing/sale_weighing_controller.dart`, `sale_measured_quantity_dialog.dart`, `sale_weighing_dialog.dart` | Todos los puntos de captura comparten precio efectivo y condiciones esperadas |
| 6 | `test/application/commands/ventas/`, `test/application/sync/`, `test/presentation/pages/caja/`, `test/integration/` | Regresión de matriz, carreras, corte/reintento, modos, HTTP y hardware |

No todos los lectores requieren cambiar su cálculo: tickets, reportes y ajustes
ya usan snapshots; confirmar con pruebas que los nuevos campos sobrevivan a sus
mapeos. No introducir descuentos calculados desde precios vigentes.

## NestJS

| Sesión | Archivos / áreas | Cambio y dependencia |
|---|---|---|
| 2 | `src/entities/product-variant.entity.ts`, `sale.entity.ts`, `sale-item.entity.ts` | Oferta nullable/rango, modo/versión y snapshot JSONB extendido |
| 2 | Nueva migración y prueba en `src/migrations/` | Aditiva, datos anteriores intactos y segunda ejecución segura; timestamp por fijar |
| 2 | `src/app.module.ts` | Registrar migración sin pisar cambios ajenos; synchronize=false no ejecuta migraciones automáticamente |
| 2 | `src/sync/payloads/producto-creado.payload.ts`, `producto-actualizado.payload.ts` | Presencia monotónica, before/after, normalización de base legada y serialización |
| 2 | `src/sync/producto-event.handler.ts` | Oferta en creación/actualización/proyección/base, rechazo escritor desconocedor y retiros lógicos |
| 2 | `src/sync/payloads/venta-confirmada.payload.ts`, `src/sync/venta-event.handler.ts` | Conservar campos v2, validar origen/precio contra evento histórico separado, aceptar legado y dependencia nueva |
| 2 | `src/sync/sync.service.ts`, `dto/sync-health.dto.ts` | Anunciar capacidad solo tras soportarla; revisar preflight/push/pull sin pérdida de campos |
| 2/4 | `src/sync/payloads/sale-adjustment-rules.ts`, `sale-adjustment-event.handler.ts`, `sale-reconciliation-event.handler.ts` | Compatibilidad de snapshot original, sin alterar distribución/costo/restock por oferta |
| 2/6 | `src/sync/payloads/producto-actualizado.payload.spec.ts`, `venta-confirmada.payload.spec.ts`, `src/sync/producto-event.handler.postgres.spec.ts`, `venta-event.handler.postgres.spec.ts`, `variant-tracking-late-sale.postgres.spec.ts` | Fixtures viejo/nuevo, conocimiento, replay, recepción tardía, precio/consumo distinto |
| 4/6 | `src/sync/sale-adjustments.postgres.spec.ts`; pruebas nuevas de oferta en `src/sync/` | Devolución histórica, redondeo y recepción duplicada sin doble efecto |

Servidor no implementa handler ni envío remoto de `tarifa_venta_borrador_cambiada`.
Esquemas, contratos y receptor se completan en sesión 2; sesión 4 solo ajusta lo
que la integración local revele, sin habilitar clientes contra receptor incompleto.

## Dependencias y puertas de salida

1. **Sesión 1 cerrada:** respuestas N1–N4 aceptadas e incorporadas el
   2026-10-30; contrato/ejemplos/matriz coherentes. Siguiente paso: sesión 2.
2. **Sesión 2:** inspeccionar nuevamente estado de ambos repositorios; fijar huellas
   SQLite soportadas y versión de destino, migraciones/restore seguras, receptor
   compatible y pruebas sintéticas. Sin respaldo se registra límite real, no se
   bloquea todo desarrollo ni se certifica producción.
3. **Sesión 3:** depende de 2; catálogo completo conserva oferta en toda escritura,
   conflictos, CSV y masiva; dos terminales de ensayo. Caja aún sin uso comercial.
4. **Sesión 4:** depende de 2–3; motor/snapshots y comando global con carrera de
   cobro, idempotencia y legado verificados; UI puede seguir sin botón conectado.
5. **Sesión 5:** depende de 4; botón y captura de todos los canales, pestañas,
   reinicio, preview y ticket; registrar hardware realmente probado.
6. **Sesión 6:** depende de 2–5; revisar A01–A53, ensayo con copias de respaldo y
   aceptación de piloto con evidencia/versiones. No desplegar ni consolidar.
7. **Consolidación posterior:** A54 y [[Estrategia de migracion de datos]], con
   manifiesto propio, lotes idempotentes y comprobación de saldos/historia.

No ejecutar sesiones en paralelo. Los fixtures JSON de contrato deben convertirse
en fixtures compartidos F/N durante sesión 2; cubrir reglas de presencia y todas
las variantes de legado, no solo el ejemplo feliz de dos piezas.
