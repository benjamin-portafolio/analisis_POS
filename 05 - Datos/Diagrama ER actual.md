---
tipo: datos
estado: verificado_con_codigo_y_catalogo
actualizado: 2026-11-23
---

# Diagrama ER actual

Archivo de consulta del esquema fisico del POS. Abrir en Obsidian para ver los
diagramas Mermaid. Incluye tablas, columnas, tipos, nulabilidad, PK, FK y
unicidad simple. Se divide por motor y modulo para facilitar la lectura.

## Alcance y fuentes

- SQLite: 43 tablas, `schemaVersion = 11`, creadas en memoria
  por el `AppDatabase` actual de Flutter. No se abrio la base del usuario.
- PostgreSQL: 51 tablas del esquema `public` de la conexion POS, consultadas
  solo mediante metadatos. Incluye recuperacion y la tabla tecnica `migrations`.
- El catalogo PostgreSQL describe lo instalado; las diferencias pendientes del
  codigo se documentan expresamente mas abajo. La consulta de metadatos no ejecuta migraciones.
- Definiciones: `pos_flutter/lib/data/local/drift/tables/`, `app_database.dart`,
  `pos-nest/src/entities/` y `pos-nest/src/migrations/`.
- Capturas reproducibles de estructura: `tools/er/sqlite.json` y
  `tools/er/postgresql.json`. Incluyen DDL SQLite, constraints e indices;
  no contienen filas de negocio, credenciales ni tokens.

Esta es la referencia fisica de consulta. El codigo y el catalogo son la evidencia
para corregirla; los modelos conceptuales del vault pueden describir propuestas.
Procedimiento de mantenimiento: [tools/er/README.md](../tools/er/README.md).

## Como leer los diagramas

- `PK`: clave primaria; varias columnas PK forman una clave compuesta.
- `FK`: referencia fisica comprobada; `UK`: unicidad de una sola columna.
  Las claves compuestas e indices parciales completos estan en las capturas JSON.
- `||`: exactamente uno; `o|`: cero o uno; `o{`: cero o muchos.
  Una FK no exige que un padre ya tenga hijos, por eso el minimo de hijos es cero.
- Linea continua: FK incluida en la PK del hijo; discontinua: no identificadora.
  Ambas representan FK fisicas; la linea discontinua **no** significa sin FK.
- Las etiquetas indican columnas del hijo y accion `ON DELETE`.
- Un nombre sin columnas dentro de un modulo es una tabla de otro modulo;
  su definicion completa aparece una sola vez por motor.
- Los tipos SQLite son los fisicos: texto para UUID/JSON y enteros para muchos
  valores de dominio. No se asume igualdad de columnas entre ambos motores.

## Inventario por motor

| Grupo | Cantidad | Tablas |
|---|---:|---|
| Compartidas | 34 | `account_balance_baselines`, `cash_movements`, `cash_sessions`, `categories`, `clientes`, `credit_allocations`, `credit_sales`, `customer_payments`, `espacios`, `event_refs`, `events`, `financial_categories`, `financial_entries`, `inventory_balances`, `inventory_items`, `inventory_movements`, `product_variants`, `products`, `recipe_components`, `sale_adjustment_lines`, `sale_adjustments`, `sale_credit_reductions`, `sale_items`, `sale_payments`, `sale_reconciliation_effects`, `sales`, `supplier_order_items`, `supplier_orders`, `supplier_receipt_items`, `supplier_receipts`, `suppliers`, `units`, `variant_inventory_memory`, `variant_suppliers` |
| Solo SQLite | 9 | `bulk_edit_operations`, `inventory_item_discards`, `product_update_undo`, `quotation_items`, `quotations`, `recovery_local_state`, `sale_adjustment_intents`, `sale_delivery_incidents`, `sync_checkpoints` |
| Solo PostgreSQL | 17 | `migrations`, `pos_deployment_migrations`, `pos_deployment_state`, `recovery_audit`, `recovery_authorizations`, `recovery_bootstrap_grants`, `recovery_chunks`, `recovery_connection_requests`, `recovery_dataset_chunks`, `recovery_datasets`, `recovery_rows`, `recovery_sessions`, `sale_reconciliation_credit_allocations`, `server_state`, `sync_bindings`, `sync_conflict_participants`, `sync_conflicts` |

## SQLite local

### Relaciones generales

```mermaid
erDiagram
    account_balance_baselines
    bulk_edit_operations
    cash_movements
    cash_sessions
    categories
    clientes
    credit_allocations
    credit_sales
    customer_payments
    espacios
    event_refs
    events
    financial_categories
    financial_entries
    inventory_balances
    inventory_item_discards
    inventory_items
    inventory_movements
    product_update_undo
    product_variants
    products
    quotation_items
    quotations
    recipe_components
    recovery_local_state
    sale_adjustment_intents
    sale_adjustment_lines
    sale_adjustments
    sale_credit_reductions
    sale_delivery_incidents
    sale_items
    sale_payments
    sale_reconciliation_effects
    sales
    supplier_order_items
    supplier_orders
    supplier_receipt_items
    supplier_receipts
    suppliers
    sync_checkpoints
    units
    variant_inventory_memory
    variant_suppliers
    sale_adjustments o|..o| cash_movements : "sale_adjustment_id / NO ACTION"
    financial_entries o|..o| cash_movements : "financial_entry_id / RESTRICT"
    customer_payments o|..o| cash_movements : "customer_payment_id / RESTRICT"
    sale_payments o|..o| cash_movements : "sale_payment_id / RESTRICT"
    cash_sessions ||..o{ cash_movements : "session_id / RESTRICT"
    credit_sales ||--o{ credit_allocations : "credit_id / NO ACTION"
    customer_payments ||--o{ credit_allocations : "payment_id / NO ACTION"
    clientes ||..o{ credit_sales : "cliente_id / NO ACTION"
    sales ||..o| credit_sales : "sale_id / NO ACTION"
    clientes ||..o{ customer_payments : "cliente_id / NO ACTION"
    financial_categories ||..o{ financial_entries : "category_id / RESTRICT"
    inventory_items ||--o| inventory_balances : "inventory_item_id / CASCADE"
    units ||..o{ inventory_items : "default_unit_id / RESTRICT"
    sale_adjustments o|..o{ inventory_movements : "sale_adjustment_id / NO ACTION"
    inventory_movements o|..o{ inventory_movements : "reversal_of_movement_id / RESTRICT"
    sale_items o|..o{ inventory_movements : "sale_item_id / RESTRICT"
    inventory_items ||..o{ inventory_movements : "inventory_item_id / RESTRICT"
    inventory_items o|..o| product_variants : "inventory_item_id / RESTRICT"
    products ||..o{ product_variants : "product_id / CASCADE"
    units o|..o{ products : "sale_unit_id / RESTRICT"
    categories o|..o{ products : "category_id / RESTRICT"
    quotations ||..o{ quotation_items : "quotation_id / RESTRICT"
    inventory_items ||--o{ recipe_components : "inventory_item_id / RESTRICT"
    product_variants ||--o{ recipe_components : "variant_id / CASCADE"
    sale_items ||--o{ sale_adjustment_lines : "sale_item_id / NO ACTION"
    sale_adjustments ||--o{ sale_adjustment_lines : "operation_id / NO ACTION"
    clientes o|..o{ sale_adjustments : "cliente_id / NO ACTION"
    sale_payments o|..o{ sale_adjustments : "sale_payment_id / NO ACTION"
    events ||..o| sale_adjustments : "event_id / NO ACTION"
    events ||..o{ sale_adjustments : "base_event_id / NO ACTION"
    events ||..o{ sale_adjustments : "confirmation_event_id / NO ACTION"
    sales ||..o{ sale_adjustments : "sale_id / NO ACTION"
    credit_sales ||..o{ sale_credit_reductions : "credit_id / NO ACTION"
    sale_adjustments ||--o| sale_credit_reductions : "operation_id / NO ACTION"
    events o|..o{ sale_delivery_incidents : "winner_event_id / NO ACTION"
    events ||..o| sale_delivery_incidents : "loser_event_id / NO ACTION"
    sales ||..o{ sale_delivery_incidents : "sale_id / NO ACTION"
    product_variants ||..o{ sale_items : "variant_id / RESTRICT"
    sales ||..o{ sale_items : "sale_id / RESTRICT"
    sales ||..o| sale_payments : "sale_id / RESTRICT"
    events ||..o{ sale_reconciliation_effects : "event_id / NO ACTION"
    clientes o|..o{ sales : "cliente_id / NO ACTION"
    units ||..o{ supplier_order_items : "unit_id / RESTRICT"
    inventory_items ||..o{ supplier_order_items : "inventory_item_id / RESTRICT"
    product_variants ||..o{ supplier_order_items : "variant_id / RESTRICT"
    supplier_orders ||..o{ supplier_order_items : "order_id / RESTRICT"
    suppliers ||..o{ supplier_orders : "supplier_id / RESTRICT"
    supplier_order_items ||..o{ supplier_receipt_items : "order_id,order_item_id / RESTRICT"
    supplier_receipts ||..o{ supplier_receipt_items : "order_id,receipt_id / RESTRICT"
    inventory_movements ||..o| supplier_receipt_items : "movement_id / RESTRICT"
    supplier_order_items ||..o{ supplier_receipt_items : "order_item_id / RESTRICT"
    supplier_orders ||..o{ supplier_receipt_items : "order_id / RESTRICT"
    supplier_receipts ||..o{ supplier_receipt_items : "receipt_id / RESTRICT"
    supplier_orders ||..o{ supplier_receipts : "order_id / RESTRICT"
    inventory_items ||..o{ variant_inventory_memory : "inventory_item_id / CASCADE"
    product_variants ||--o| variant_inventory_memory : "variant_id / CASCADE"
    suppliers ||--o{ variant_suppliers : "supplier_id / RESTRICT"
    product_variants ||--o{ variant_suppliers : "variant_id / CASCADE"
```

### SQLite: Catalogo y proveedores

```mermaid
erDiagram
    categories {
        text id PK "NOT NULL"
        integer active  "NOT NULL"
        integer version  "NOT NULL"
        text created_event_id  "NULL"
        text last_event_id  "NULL"
        integer last_server_sequence  "NULL"
        text name  "NOT NULL"
        text color_key  "NOT NULL"
        integer sort_order  "NOT NULL"
    }
    espacios {
        text id PK "NOT NULL"
        integer active  "NOT NULL"
        integer version  "NOT NULL"
        text created_event_id  "NULL"
        text last_event_id  "NULL"
        integer last_server_sequence  "NULL"
        text nombre  "NOT NULL"
        text identificacion  "NULL"
        integer visibilidad  "NOT NULL"
    }
    product_variants {
        text id PK "NOT NULL"
        integer active  "NOT NULL"
        integer version  "NOT NULL"
        text created_event_id  "NULL"
        text last_event_id  "NULL"
        integer last_server_sequence  "NULL"
        text product_id FK "NOT NULL"
        text name  "NULL"
        text name_key  "NULL"
        text barcode  "NULL"
        integer sale_price_minor  "NOT NULL"
        integer offer_price_minor  "NULL"
        integer standard_cost_minor  "NULL"
        text inventory_item_id FK, UK "NULL"
        integer minimum_stock_atomic  "NULL"
        text current_supplier_id  "NULL"
        integer target_stock_atomic  "NULL"
        integer sort_order  "NOT NULL"
    }
    products {
        text id PK "NOT NULL"
        integer active  "NOT NULL"
        integer version  "NOT NULL"
        text created_event_id  "NULL"
        text last_event_id  "NULL"
        integer last_server_sequence  "NULL"
        text name  "NOT NULL"
        text category_id FK "NULL"
        text sale_mode  "NOT NULL"
        text sale_unit_id FK "NULL"
        integer price_reference_quantity_atomic  "NULL"
    }
    suppliers {
        text id PK "NOT NULL"
        integer active  "NOT NULL"
        integer version  "NOT NULL"
        text created_event_id  "NULL"
        text last_event_id  "NULL"
        integer last_server_sequence  "NULL"
        text name  "NOT NULL"
        text phone  "NULL"
        text notes  "NULL"
    }
    units {
        text unit_id PK "NOT NULL"
        text code UK "NOT NULL"
        text name  "NOT NULL"
        text symbol  "NOT NULL"
        text dimension  "NOT NULL"
        integer atomic_factor  "NOT NULL"
        integer max_fraction_digits  "NOT NULL"
        integer active  "NOT NULL"
    }
    variant_suppliers {
        text variant_id PK, FK "NOT NULL"
        text supplier_id PK, FK "NOT NULL"
        integer quoted_price_minor  "NOT NULL"
        integer quoted_at_ms  "NOT NULL"
    }
    inventory_items o|..o| product_variants : "inventory_item_id / RESTRICT"
    products ||..o{ product_variants : "product_id / CASCADE"
    units o|..o{ products : "sale_unit_id / RESTRICT"
    categories o|..o{ products : "category_id / RESTRICT"
    suppliers ||--o{ variant_suppliers : "supplier_id / RESTRICT"
    product_variants ||--o{ variant_suppliers : "variant_id / CASCADE"
```

### SQLite: Pedidos y recepciones a proveedores

```mermaid
erDiagram
    supplier_order_items {
        text id PK "NOT NULL"
        text order_id FK "NOT NULL"
        text variant_id FK "NOT NULL"
        text inventory_item_id FK "NOT NULL"
        text unit_id FK "NOT NULL"
        text product_name_snapshot  "NOT NULL"
        text variant_name_snapshot  "NULL"
        text dimension  "NOT NULL"
        text unit_code_snapshot  "NOT NULL"
        text unit_symbol_snapshot  "NOT NULL"
        integer unit_atomic_factor  "NOT NULL"
        integer reference_quantity_atomic  "NOT NULL"
        integer quantity_atomic  "NOT NULL"
        integer quoted_price_minor  "NULL"
        integer total_minor  "NULL"
        integer closed_quantity_atomic  "NOT NULL"
        integer position  "NOT NULL"
    }
    supplier_orders {
        text id PK "NOT NULL"
        integer active  "NOT NULL"
        integer version  "NOT NULL"
        text created_event_id  "NULL"
        text last_event_id  "NULL"
        integer last_server_sequence  "NULL"
        text supplier_id FK "NOT NULL"
        text status  "NOT NULL"
        integer occurred_at_ms  "NOT NULL"
        text currency  "NOT NULL"
        text supplier_name_snapshot  "NOT NULL"
        text supplier_phone_snapshot  "NULL"
        text notes  "NULL"
        integer total_minor  "NULL"
    }
    supplier_receipt_items {
        text id PK "NOT NULL"
        text receipt_id FK "NOT NULL"
        text order_id FK "NOT NULL"
        text order_item_id FK "NOT NULL"
        integer quantity_atomic  "NOT NULL"
        integer actual_price_minor  "NOT NULL"
        integer total_minor  "NOT NULL"
        text movement_id FK, UK "NOT NULL"
    }
    supplier_receipts {
        text id PK "NOT NULL"
        integer active  "NOT NULL"
        integer version  "NOT NULL"
        text created_event_id  "NULL"
        text last_event_id  "NULL"
        integer last_server_sequence  "NULL"
        text order_id FK "NOT NULL"
        text event_id UK "NOT NULL"
        text intent_hash  "NOT NULL"
        text base_event_id  "NOT NULL"
        integer occurred_at_ms  "NOT NULL"
        integer total_minor  "NOT NULL"
    }
    units ||..o{ supplier_order_items : "unit_id / RESTRICT"
    inventory_items ||..o{ supplier_order_items : "inventory_item_id / RESTRICT"
    product_variants ||..o{ supplier_order_items : "variant_id / RESTRICT"
    supplier_orders ||..o{ supplier_order_items : "order_id / RESTRICT"
    suppliers ||..o{ supplier_orders : "supplier_id / RESTRICT"
    supplier_order_items ||..o{ supplier_receipt_items : "order_id,order_item_id / RESTRICT"
    supplier_receipts ||..o{ supplier_receipt_items : "order_id,receipt_id / RESTRICT"
    inventory_movements ||..o| supplier_receipt_items : "movement_id / RESTRICT"
    supplier_order_items ||..o{ supplier_receipt_items : "order_item_id / RESTRICT"
    supplier_orders ||..o{ supplier_receipt_items : "order_id / RESTRICT"
    supplier_receipts ||..o{ supplier_receipt_items : "receipt_id / RESTRICT"
    supplier_orders ||..o{ supplier_receipts : "order_id / RESTRICT"
```

### SQLite: Inventario

```mermaid
erDiagram
    inventory_balances {
        text inventory_item_id PK, FK "NOT NULL"
        integer quantity_on_hand_atomic  "NOT NULL"
        integer quantity_available_atomic  "NOT NULL"
        integer version  "NOT NULL"
        text last_event_id  "NOT NULL"
        integer last_server_sequence  "NULL"
    }
    inventory_item_discards {
        text inventory_item_id PK "NOT NULL"
        text discard_event_id  "NOT NULL"
        text trigger_product_event_id  "NOT NULL"
    }
    inventory_items {
        text id PK "NOT NULL"
        integer active  "NOT NULL"
        integer version  "NOT NULL"
        text created_event_id  "NULL"
        text last_event_id  "NULL"
        integer last_server_sequence  "NULL"
        text default_unit_id FK "NOT NULL"
        text name  "NOT NULL"
        text origin_variant_id  "NULL"
    }
    inventory_movements {
        text movement_id PK "NOT NULL"
        text inventory_item_id FK "NOT NULL"
        text sale_item_id FK "NULL"
        text event_id  "NOT NULL"
        text reversal_of_movement_id FK "NULL"
        text sale_adjustment_id FK "NULL"
        text movement_type  "NOT NULL"
        integer quantity_delta_atomic  "NOT NULL"
        integer total_cost_minor  "NULL"
        text reason  "NULL"
        integer created_at_local  "NOT NULL"
        integer server_sequence  "NULL"
    }
    recipe_components {
        text variant_id PK, FK "NOT NULL"
        text inventory_item_id PK, FK "NOT NULL"
        integer quantity_atomic  "NOT NULL"
    }
    variant_inventory_memory {
        text variant_id PK, FK "NOT NULL"
        text inventory_item_id FK "NOT NULL"
        text source_event_id  "NOT NULL"
        integer source_server_sequence  "NULL"
    }
    inventory_items ||--o| inventory_balances : "inventory_item_id / CASCADE"
    units ||..o{ inventory_items : "default_unit_id / RESTRICT"
    sale_adjustments o|..o{ inventory_movements : "sale_adjustment_id / NO ACTION"
    inventory_movements o|..o{ inventory_movements : "reversal_of_movement_id / RESTRICT"
    sale_items o|..o{ inventory_movements : "sale_item_id / RESTRICT"
    inventory_items ||..o{ inventory_movements : "inventory_item_id / RESTRICT"
    inventory_items ||--o{ recipe_components : "inventory_item_id / RESTRICT"
    product_variants ||--o{ recipe_components : "variant_id / CASCADE"
    inventory_items ||..o{ variant_inventory_memory : "inventory_item_id / CASCADE"
    product_variants ||--o| variant_inventory_memory : "variant_id / CASCADE"
```

### SQLite: Ventas y cotizaciones

```mermaid
erDiagram
    quotation_items {
        text id PK "NOT NULL"
        integer active  "NOT NULL"
        integer version  "NOT NULL"
        text created_event_id  "NULL"
        text last_event_id  "NULL"
        integer last_server_sequence  "NULL"
        text quotation_id FK "NOT NULL"
        text variant_id  "NOT NULL"
        text product_name_snapshot  "NOT NULL"
        text variant_name_snapshot  "NULL"
        text sale_mode_snapshot  "NOT NULL"
        integer quantity  "NULL"
        integer measured_quantity_atomic  "NULL"
        text sale_unit_code_snapshot  "NULL"
        text sale_unit_symbol_snapshot  "NULL"
        integer sale_unit_atomic_factor_snapshot  "NULL"
        integer sort_order  "NOT NULL"
    }
    quotations {
        text id PK "NOT NULL"
        integer active  "NOT NULL"
        integer version  "NOT NULL"
        text created_event_id  "NULL"
        text last_event_id  "NULL"
        integer last_server_sequence  "NULL"
        text user_id  "NOT NULL"
        text device_id  "NOT NULL"
        integer issued_at_local  "NOT NULL"
        text source_sale_id  "NOT NULL"
        text source_draft_event_id  "NOT NULL"
        text current_sale_id  "NULL"
    }
    sale_items {
        text id PK "NOT NULL"
        integer active  "NOT NULL"
        integer version  "NOT NULL"
        text created_event_id  "NULL"
        text last_event_id  "NULL"
        integer last_server_sequence  "NULL"
        text sale_id FK "NOT NULL"
        text variant_id FK "NOT NULL"
        text consumption_configuration_key  "NULL"
        text product_name_snapshot  "NOT NULL"
        text variant_name_snapshot  "NULL"
        text sale_mode_snapshot  "NOT NULL"
        integer quantity  "NULL"
        integer measured_quantity_atomic  "NULL"
        integer unit_price_minor  "NOT NULL"
        integer price_snapshot_version  "NULL"
        integer normal_price_minor_snapshot  "NULL"
        integer offer_price_minor_snapshot  "NULL"
        text effective_price_source  "NULL"
        text price_selection  "NULL"
        text price_configuration_event_id  "NULL"
        integer standard_cost_minor_snapshot  "NULL"
        integer price_reference_quantity_atomic_snapshot  "NULL"
        text sale_unit_code_snapshot  "NULL"
        text sale_unit_symbol_snapshot  "NULL"
        integer sale_unit_atomic_factor_snapshot  "NULL"
        integer total_minor  "NOT NULL"
        integer sort_order  "NOT NULL"
    }
    sale_payments {
        text id PK "NOT NULL"
        integer active  "NOT NULL"
        integer version  "NOT NULL"
        text created_event_id  "NULL"
        text last_event_id  "NULL"
        integer last_server_sequence  "NULL"
        text sale_id FK, UK "NOT NULL"
        integer amount_minor  "NOT NULL"
        text method  "NOT NULL"
        text reference  "NULL"
        integer received_minor  "NOT NULL"
        integer change_minor  "NOT NULL"
        text currency  "NOT NULL"
    }
    sales {
        text id PK "NOT NULL"
        integer active  "NOT NULL"
        integer version  "NOT NULL"
        text created_event_id  "NULL"
        text last_event_id  "NULL"
        integer last_server_sequence  "NULL"
        integer pricing_contract_version  "NULL"
        text pricing_mode  "NULL"
        text cliente_id FK "NULL"
        text user_id  "NOT NULL"
        text device_id  "NOT NULL"
        text status  "NOT NULL"
        integer total_minor  "NOT NULL"
        integer created_at_local  "NOT NULL"
        integer updated_at_local  "NOT NULL"
    }
    quotations ||..o{ quotation_items : "quotation_id / RESTRICT"
    product_variants ||..o{ sale_items : "variant_id / RESTRICT"
    sales ||..o{ sale_items : "sale_id / RESTRICT"
    sales ||..o| sale_payments : "sale_id / RESTRICT"
    clientes o|..o{ sales : "cliente_id / NO ACTION"
```

### SQLite: Credito de clientes

```mermaid
erDiagram
    clientes {
        text id PK "NOT NULL"
        integer active  "NOT NULL"
        integer version  "NOT NULL"
        text created_event_id  "NULL"
        text last_event_id  "NULL"
        integer last_server_sequence  "NULL"
        text nombre  "NOT NULL"
        text telefono  "NULL"
    }
    credit_allocations {
        text payment_id PK, FK "NOT NULL"
        text credit_id PK, FK "NOT NULL"
        integer amount_minor  "NOT NULL"
    }
    credit_sales {
        text id PK "NOT NULL"
        integer active  "NOT NULL"
        integer version  "NOT NULL"
        text created_event_id  "NULL"
        text last_event_id  "NULL"
        integer last_server_sequence  "NULL"
        text sale_id FK, UK "NOT NULL"
        text cliente_id FK "NOT NULL"
        integer amount_minor  "NOT NULL"
        integer occurred_at_ms  "NOT NULL"
    }
    customer_payments {
        text id PK "NOT NULL"
        integer active  "NOT NULL"
        integer version  "NOT NULL"
        text created_event_id  "NULL"
        text last_event_id  "NULL"
        integer last_server_sequence  "NULL"
        text cliente_id FK "NOT NULL"
        integer amount_minor  "NOT NULL"
        text method  "NOT NULL"
        text reference  "NULL"
        integer occurred_at_ms  "NOT NULL"
    }
    credit_sales ||--o{ credit_allocations : "credit_id / NO ACTION"
    customer_payments ||--o{ credit_allocations : "payment_id / NO ACTION"
    clientes ||..o{ credit_sales : "cliente_id / NO ACTION"
    sales ||..o| credit_sales : "sale_id / NO ACTION"
    clientes ||..o{ customer_payments : "cliente_id / NO ACTION"
```

### SQLite: Caja y finanzas

```mermaid
erDiagram
    account_balance_baselines {
        text id PK "NOT NULL"
        integer active  "NOT NULL"
        integer version  "NOT NULL"
        text created_event_id  "NULL"
        text last_event_id  "NULL"
        integer last_server_sequence  "NULL"
        text device_id  "NOT NULL"
        text declared_by_user_id  "NOT NULL"
        integer amount_minor  "NOT NULL"
        integer as_of_ms  "NOT NULL"
    }
    cash_movements {
        text id PK "NOT NULL"
        integer active  "NOT NULL"
        integer version  "NOT NULL"
        text created_event_id  "NULL"
        text last_event_id  "NULL"
        integer last_server_sequence  "NULL"
        text session_id FK "NOT NULL"
        text direction  "NOT NULL"
        integer amount_minor  "NOT NULL"
        text sale_payment_id FK, UK "NULL"
        text customer_payment_id FK, UK "NULL"
        text financial_entry_id FK, UK "NULL"
        text sale_adjustment_id FK, UK "NULL"
    }
    cash_sessions {
        text id PK "NOT NULL"
        integer active  "NOT NULL"
        integer version  "NOT NULL"
        text created_event_id  "NULL"
        text last_event_id  "NULL"
        integer last_server_sequence  "NULL"
        text device_id  "NOT NULL"
        text opened_by_user_id  "NOT NULL"
        text closed_by_user_id  "NULL"
        text status  "NOT NULL"
        integer opened_at_ms  "NOT NULL"
        integer closed_at_ms  "NULL"
        integer opening_minor  "NOT NULL"
        integer counted_minor  "NULL"
        text income_minor  "NULL"
        text expense_minor  "NULL"
        text expected_minor  "NULL"
        text difference_minor  "NULL"
        text close_snapshot  "NULL"
        text previous_close_event_id  "NULL"
        text notes  "NULL"
    }
    financial_categories {
        text id PK "NOT NULL"
        integer active  "NOT NULL"
        integer version  "NOT NULL"
        text created_event_id  "NULL"
        text last_event_id  "NULL"
        integer last_server_sequence  "NULL"
        text name  "NOT NULL"
        text direction  "NOT NULL"
        text nature  "NOT NULL"
    }
    financial_entries {
        text id PK "NOT NULL"
        integer active  "NOT NULL"
        integer version  "NOT NULL"
        text created_event_id  "NULL"
        text last_event_id  "NULL"
        integer last_server_sequence  "NULL"
        text category_id FK "NOT NULL"
        text category_name_snapshot  "NOT NULL"
        text direction  "NOT NULL"
        text nature  "NOT NULL"
        integer amount_minor  "NOT NULL"
        text currency  "NOT NULL"
        text method  "NOT NULL"
        integer occurred_at_ms  "NOT NULL"
        text notes  "NULL"
        text reference  "NULL"
    }
    sale_adjustments o|..o| cash_movements : "sale_adjustment_id / NO ACTION"
    financial_entries o|..o| cash_movements : "financial_entry_id / RESTRICT"
    customer_payments o|..o| cash_movements : "customer_payment_id / RESTRICT"
    sale_payments o|..o| cash_movements : "sale_payment_id / RESTRICT"
    cash_sessions ||..o{ cash_movements : "session_id / RESTRICT"
    financial_categories ||..o{ financial_entries : "category_id / RESTRICT"
```

### SQLite: Anulaciones, devoluciones y conciliacion

```mermaid
erDiagram
    sale_adjustment_intents {
        text operation_id PK "NOT NULL"
        text event_id UK "NOT NULL"
        text event_json  "NOT NULL"
    }
    sale_adjustment_lines {
        text operation_id PK, FK "NOT NULL"
        text sale_item_id PK, FK "NOT NULL"
        integer quantity_atomic  "NOT NULL"
        integer amount_minor  "NOT NULL"
        integer recovered_cost_minor  "NULL"
        text destination  "NOT NULL"
        text reason  "NULL"
    }
    sale_adjustments {
        text id PK "NOT NULL"
        integer active  "NOT NULL"
        integer version  "NOT NULL"
        text created_event_id  "NULL"
        text last_event_id  "NULL"
        integer last_server_sequence  "NULL"
        integer commercial_active  "NOT NULL"
        text sale_id FK "NOT NULL"
        text confirmation_event_id FK "NOT NULL"
        text base_event_id FK "NOT NULL"
        text event_id FK, UK "NOT NULL"
        text kind  "NOT NULL"
        integer revision  "NOT NULL"
        text business_date  "NOT NULL"
        integer occurred_at_ms  "NOT NULL"
        integer utc_offset_minutes  "NOT NULL"
        text reason  "NOT NULL"
        text user_id  "NOT NULL"
        text device_id  "NOT NULL"
        integer amount_minor  "NOT NULL"
        text method  "NOT NULL"
        text sale_payment_id FK "NULL"
        text cliente_id FK "NULL"
        text currency  "NOT NULL"
        text settlement_reference  "NULL"
        integer cash_enabled  "NOT NULL"
        text settlement_action  "NOT NULL"
        text payload_json  "NOT NULL"
    }
    sale_credit_reductions {
        text operation_id PK, FK "NOT NULL"
        text credit_id FK "NOT NULL"
        integer amount_minor  "NOT NULL"
    }
    sale_delivery_incidents {
        text id PK "NOT NULL"
        integer active  "NOT NULL"
        integer version  "NOT NULL"
        text created_event_id  "NULL"
        text last_event_id  "NULL"
        integer last_server_sequence  "NULL"
        text sale_id FK "NOT NULL"
        text loser_event_id FK, UK "NOT NULL"
        text winner_event_id FK "NULL"
        text blocked_by_event_id  "NULL"
        text reason  "NOT NULL"
        text preserved_payload_json  "NOT NULL"
        text resolution_event_id  "NULL"
    }
    sale_reconciliation_effects {
        text effect_id PK "NOT NULL"
        text event_id FK "NOT NULL"
        text ledger  "NOT NULL"
        text target_id  "NOT NULL"
        integer delta  "NOT NULL"
        text cash_session_id  "NULL"
        text payload_json  "NOT NULL"
        integer is_recovery  "NOT NULL"
        integer applied_locally  "NOT NULL"
    }
    sale_items ||--o{ sale_adjustment_lines : "sale_item_id / NO ACTION"
    sale_adjustments ||--o{ sale_adjustment_lines : "operation_id / NO ACTION"
    clientes o|..o{ sale_adjustments : "cliente_id / NO ACTION"
    sale_payments o|..o{ sale_adjustments : "sale_payment_id / NO ACTION"
    events ||..o| sale_adjustments : "event_id / NO ACTION"
    events ||..o{ sale_adjustments : "base_event_id / NO ACTION"
    events ||..o{ sale_adjustments : "confirmation_event_id / NO ACTION"
    sales ||..o{ sale_adjustments : "sale_id / NO ACTION"
    credit_sales ||..o{ sale_credit_reductions : "credit_id / NO ACTION"
    sale_adjustments ||--o| sale_credit_reductions : "operation_id / NO ACTION"
    events o|..o{ sale_delivery_incidents : "winner_event_id / NO ACTION"
    events ||..o| sale_delivery_incidents : "loser_event_id / NO ACTION"
    sales ||..o{ sale_delivery_incidents : "sale_id / NO ACTION"
    events ||..o{ sale_reconciliation_effects : "event_id / NO ACTION"
```

### SQLite: Eventos y operacion local

```mermaid
erDiagram
    bulk_edit_operations {
        text operation_id PK "NOT NULL"
        text batch_id  "NOT NULL"
        text product_id  "NOT NULL"
        text mode  "NOT NULL"
        text intent_json  "NOT NULL"
        text local_state  "NOT NULL"
        text result_json  "NULL"
        integer confirmed_at  "NOT NULL"
        integer finished_at  "NULL"
    }
    event_refs {
        text event_ref_id PK "NOT NULL"
        text event_id  "NOT NULL"
        text ref_type  "NOT NULL"
        text ref_id  "NOT NULL"
        text relationship  "NOT NULL"
        integer server_sequence  "NULL"
        text source  "NOT NULL"
    }
    events {
        text event_id UK "NOT NULL"
        text aggregate_type  "NOT NULL"
        text aggregate_id  "NOT NULL"
        text event_type  "NOT NULL"
        text device_id  "NOT NULL"
        text user_id  "NOT NULL"
        integer local_sequence PK "NOT NULL"
        integer server_sequence  "NULL"
        integer base_server_sequence  "NULL"
        integer base_version  "NULL"
        integer created_at_local  "NOT NULL"
        integer created_at_server  "NULL"
        text payload  "NOT NULL"
        text application_status  "NOT NULL"
        text delivery_status  "NOT NULL"
        text rejection_reason  "NULL"
    }
    product_update_undo {
        text event_id PK "NOT NULL"
        text product_id  "NOT NULL"
        text snapshot_json  "NOT NULL"
        text memory_json  "NOT NULL"
    }
    recovery_local_state {
        integer singleton PK "NOT NULL"
        integer data_revision  "NOT NULL"
        text server_instance_id  "NULL"
        text generation_id  "NULL"
        text dataset_id  "NULL"
    }
    sync_checkpoints {
        text checkpoint_id PK "NOT NULL"
        integer last_full_pull_server_sequence  "NOT NULL"
        integer last_preflight_server_sequence  "NOT NULL"
        integer last_full_pull_at  "NULL"
        integer last_preflight_at  "NULL"
    }
```

## PostgreSQL instalado

### Relaciones generales

```mermaid
erDiagram
    account_balance_baselines
    cash_movements
    cash_sessions
    categories
    clientes
    credit_allocations
    credit_sales
    customer_payments
    espacios
    event_refs
    events
    financial_categories
    financial_entries
    inventory_balances
    inventory_items
    inventory_movements
    migrations
    pos_deployment_migrations
    pos_deployment_state
    product_variants
    products
    recipe_components
    recovery_audit
    recovery_authorizations
    recovery_bootstrap_grants
    recovery_chunks
    recovery_connection_requests
    recovery_dataset_chunks
    recovery_datasets
    recovery_rows
    recovery_sessions
    sale_adjustment_lines
    sale_adjustments
    sale_credit_reductions
    sale_items
    sale_payments
    sale_reconciliation_credit_allocations
    sale_reconciliation_effects
    sales
    server_state
    supplier_order_items
    supplier_orders
    supplier_receipt_items
    supplier_receipts
    suppliers
    sync_bindings
    sync_conflict_participants
    sync_conflicts
    units
    variant_inventory_memory
    variant_suppliers
    financial_entries o|..o| cash_movements : "financial_entry_id / RESTRICT"
    customer_payments o|..o| cash_movements : "customer_payment_id / RESTRICT"
    sale_payments o|..o| cash_movements : "sale_payment_id / RESTRICT"
    cash_sessions ||..o{ cash_movements : "session_id / RESTRICT"
    sale_adjustments o|..o| cash_movements : "sale_adjustment_id / RESTRICT"
    credit_sales ||--o{ credit_allocations : "credit_id / RESTRICT"
    customer_payments ||--o{ credit_allocations : "payment_id / RESTRICT"
    sales ||..o| credit_sales : "sale_id / RESTRICT"
    clientes ||..o{ credit_sales : "cliente_id / RESTRICT"
    clientes ||..o{ customer_payments : "cliente_id / RESTRICT"
    financial_categories ||..o{ financial_entries : "category_id / RESTRICT"
    inventory_items ||--o| inventory_balances : "inventory_item_id / CASCADE"
    units ||..o{ inventory_items : "default_unit_id / RESTRICT"
    inventory_movements o|..o{ inventory_movements : "reversal_of_movement_id / RESTRICT"
    sale_items o|..o{ inventory_movements : "sale_item_id / RESTRICT"
    inventory_items ||..o{ inventory_movements : "inventory_item_id / RESTRICT"
    sale_adjustments o|..o{ inventory_movements : "sale_adjustment_id / RESTRICT"
    inventory_items o|..o| product_variants : "inventory_item_id / RESTRICT"
    products ||..o{ product_variants : "product_id / CASCADE"
    variant_suppliers o|..o| product_variants : "variant_id,current_supplier_id / NO ACTION"
    units o|..o{ products : "sale_unit_id / RESTRICT"
    categories o|..o{ products : "category_id / RESTRICT"
    inventory_items ||--o{ recipe_components : "inventory_item_id / RESTRICT"
    product_variants ||--o{ recipe_components : "variant_id / CASCADE"
    recovery_datasets ||..o{ recovery_bootstrap_grants : "dataset_id / NO ACTION"
    recovery_sessions ||--o{ recovery_chunks : "recovery_id / NO ACTION"
    recovery_datasets ||--o{ recovery_dataset_chunks : "dataset_id / NO ACTION"
    recovery_sessions ||..o| recovery_datasets : "recovery_id / NO ACTION"
    recovery_sessions ||--o{ recovery_rows : "recovery_id / NO ACTION"
    sale_adjustments ||--o{ sale_adjustment_lines : "operation_id / RESTRICT"
    sale_items ||--o{ sale_adjustment_lines : "sale_item_id / RESTRICT"
    clientes o|..o{ sale_adjustments : "cliente_id / RESTRICT"
    events ||..o| sale_adjustments : "event_id / RESTRICT"
    sale_payments o|..o{ sale_adjustments : "payment_id / RESTRICT"
    sales ||..o{ sale_adjustments : "sale_id / RESTRICT"
    credit_sales ||..o{ sale_credit_reductions : "credit_id / RESTRICT"
    sale_adjustments ||--o| sale_credit_reductions : "operation_id / RESTRICT"
    product_variants ||..o{ sale_items : "variant_id / RESTRICT"
    sales ||..o{ sale_items : "sale_id / RESTRICT"
    sales ||..o| sale_payments : "sale_id / RESTRICT"
    clientes ||..o{ sale_reconciliation_credit_allocations : "cliente_id / RESTRICT"
    cash_sessions o|..o{ sale_reconciliation_effects : "cash_session_id / RESTRICT"
    events ||..o{ sale_reconciliation_effects : "event_id / RESTRICT"
    clientes o|..o{ sales : "cliente_id / RESTRICT"
    inventory_items ||..o{ supplier_order_items : "inventory_item_id / RESTRICT"
    supplier_orders ||..o{ supplier_order_items : "order_id / RESTRICT"
    units ||..o{ supplier_order_items : "unit_id / RESTRICT"
    product_variants ||..o{ supplier_order_items : "variant_id / RESTRICT"
    suppliers ||..o{ supplier_orders : "supplier_id / RESTRICT"
    inventory_movements ||..o| supplier_receipt_items : "movement_id / RESTRICT"
    supplier_orders ||..o{ supplier_receipt_items : "order_id / RESTRICT"
    supplier_order_items ||..o{ supplier_receipt_items : "order_id,order_item_id / RESTRICT"
    supplier_receipts ||..o{ supplier_receipt_items : "order_id,receipt_id / RESTRICT"
    supplier_order_items ||..o{ supplier_receipt_items : "order_item_id / RESTRICT"
    supplier_receipts ||..o{ supplier_receipt_items : "receipt_id / RESTRICT"
    supplier_orders ||..o{ supplier_receipts : "order_id / RESTRICT"
    inventory_items ||..o{ variant_inventory_memory : "inventory_item_id / CASCADE"
    product_variants ||--o| variant_inventory_memory : "variant_id / CASCADE"
    suppliers ||--o{ variant_suppliers : "supplier_id / RESTRICT"
    product_variants ||--o{ variant_suppliers : "variant_id / CASCADE"
```

### PostgreSQL: Catalogo y proveedores

```mermaid
erDiagram
    categories {
        bool active  "NOT NULL"
        int4 version  "NOT NULL"
        uuid created_event_id  "NULL"
        uuid last_event_id  "NULL"
        int8 last_server_sequence  "NULL"
        timestamptz created_at_server  "NOT NULL"
        timestamptz updated_at_server  "NOT NULL"
        uuid category_id PK "NOT NULL"
        varchar name  "NOT NULL"
        varchar color_key  "NOT NULL"
        int4 sort_order  "NOT NULL"
    }
    espacios {
        bool active  "NOT NULL"
        int4 version  "NOT NULL"
        uuid created_event_id  "NULL"
        uuid last_event_id  "NULL"
        int8 last_server_sequence  "NULL"
        timestamptz created_at_server  "NOT NULL"
        timestamptz updated_at_server  "NOT NULL"
        uuid espacio_id PK "NOT NULL"
        varchar nombre  "NOT NULL"
        varchar identificacion UK "NULL"
        int4 visibilidad  "NOT NULL"
    }
    product_variants {
        bool active  "NOT NULL"
        int4 version  "NOT NULL"
        uuid created_event_id  "NULL"
        uuid last_event_id  "NULL"
        int8 last_server_sequence  "NULL"
        timestamptz created_at_server  "NOT NULL"
        timestamptz updated_at_server  "NOT NULL"
        uuid variant_id PK, FK "NOT NULL"
        uuid product_id FK "NOT NULL"
        varchar name  "NULL"
        varchar name_key  "NULL"
        varchar barcode  "NULL"
        int8 sale_price_minor  "NOT NULL"
        int8 offer_price_minor  "NULL"
        int8 standard_cost_minor  "NULL"
        int8 minimum_stock_atomic  "NULL"
        uuid inventory_item_id FK, UK "NULL"
        int4 sort_order  "NOT NULL"
        uuid current_supplier_id FK "NULL"
        int8 target_stock_atomic  "NULL"
    }
    products {
        bool active  "NOT NULL"
        int4 version  "NOT NULL"
        uuid created_event_id  "NULL"
        uuid last_event_id  "NULL"
        int8 last_server_sequence  "NULL"
        timestamptz created_at_server  "NOT NULL"
        timestamptz updated_at_server  "NOT NULL"
        uuid product_id PK "NOT NULL"
        varchar name  "NOT NULL"
        uuid category_id FK "NULL"
        varchar sale_mode  "NOT NULL"
        uuid sale_unit_id FK "NULL"
        int8 price_reference_quantity_atomic  "NULL"
    }
    suppliers {
        bool active  "NOT NULL"
        int4 version  "NOT NULL"
        uuid created_event_id  "NULL"
        uuid last_event_id  "NULL"
        int8 last_server_sequence  "NULL"
        timestamptz created_at_server  "NOT NULL"
        timestamptz updated_at_server  "NOT NULL"
        uuid supplier_id PK "NOT NULL"
        text name  "NOT NULL"
        text phone  "NULL"
        text notes  "NULL"
    }
    units {
        uuid unit_id PK "NOT NULL"
        varchar code UK "NOT NULL"
        varchar name  "NOT NULL"
        varchar symbol  "NOT NULL"
        varchar dimension  "NOT NULL"
        int8 atomic_factor  "NOT NULL"
        int4 max_fraction_digits  "NOT NULL"
        bool active  "NOT NULL"
    }
    variant_suppliers {
        uuid variant_id PK, FK "NOT NULL"
        uuid supplier_id PK, FK "NOT NULL"
        int8 quoted_price_minor  "NOT NULL"
        int8 quoted_at_ms  "NOT NULL"
    }
    inventory_items o|..o| product_variants : "inventory_item_id / RESTRICT"
    products ||..o{ product_variants : "product_id / CASCADE"
    variant_suppliers o|..o| product_variants : "variant_id,current_supplier_id / NO ACTION"
    units o|..o{ products : "sale_unit_id / RESTRICT"
    categories o|..o{ products : "category_id / RESTRICT"
    suppliers ||--o{ variant_suppliers : "supplier_id / RESTRICT"
    product_variants ||--o{ variant_suppliers : "variant_id / CASCADE"
```

### PostgreSQL: Pedidos y recepciones a proveedores

```mermaid
erDiagram
    supplier_order_items {
        uuid id PK "NOT NULL"
        uuid order_id FK "NOT NULL"
        uuid variant_id FK "NOT NULL"
        uuid inventory_item_id FK "NOT NULL"
        uuid unit_id FK "NOT NULL"
        text product_name_snapshot  "NOT NULL"
        text variant_name_snapshot  "NULL"
        text dimension  "NOT NULL"
        text unit_code_snapshot  "NOT NULL"
        text unit_symbol_snapshot  "NOT NULL"
        int8 unit_atomic_factor  "NOT NULL"
        int8 reference_quantity_atomic  "NOT NULL"
        int8 quantity_atomic  "NOT NULL"
        int8 quoted_price_minor  "NULL"
        int8 total_minor  "NULL"
        int8 closed_quantity_atomic  "NOT NULL"
        int8 position  "NOT NULL"
    }
    supplier_orders {
        uuid id PK "NOT NULL"
        bool active  "NOT NULL"
        int4 version  "NOT NULL"
        uuid created_event_id  "NULL"
        uuid last_event_id  "NULL"
        int8 last_server_sequence  "NULL"
        timestamptz created_at_server  "NOT NULL"
        timestamptz updated_at_server  "NOT NULL"
        uuid supplier_id FK "NOT NULL"
        text status  "NOT NULL"
        int8 occurred_at_ms  "NOT NULL"
        text currency  "NOT NULL"
        text supplier_name_snapshot  "NOT NULL"
        text supplier_phone_snapshot  "NULL"
        text notes  "NULL"
        int8 total_minor  "NULL"
    }
    supplier_receipt_items {
        uuid id PK "NOT NULL"
        uuid receipt_id FK "NOT NULL"
        uuid order_id FK "NOT NULL"
        uuid order_item_id FK "NOT NULL"
        int8 quantity_atomic  "NOT NULL"
        int8 actual_price_minor  "NOT NULL"
        int8 total_minor  "NOT NULL"
        uuid movement_id FK, UK "NOT NULL"
    }
    supplier_receipts {
        uuid id PK "NOT NULL"
        bool active  "NOT NULL"
        int4 version  "NOT NULL"
        uuid created_event_id  "NULL"
        uuid last_event_id  "NULL"
        int8 last_server_sequence  "NULL"
        timestamptz created_at_server  "NOT NULL"
        timestamptz updated_at_server  "NOT NULL"
        uuid order_id FK "NOT NULL"
        uuid event_id UK "NOT NULL"
        text intent_hash  "NOT NULL"
        uuid base_event_id  "NOT NULL"
        int8 occurred_at_ms  "NOT NULL"
        int8 total_minor  "NOT NULL"
    }
    inventory_items ||..o{ supplier_order_items : "inventory_item_id / RESTRICT"
    supplier_orders ||..o{ supplier_order_items : "order_id / RESTRICT"
    units ||..o{ supplier_order_items : "unit_id / RESTRICT"
    product_variants ||..o{ supplier_order_items : "variant_id / RESTRICT"
    suppliers ||..o{ supplier_orders : "supplier_id / RESTRICT"
    inventory_movements ||..o| supplier_receipt_items : "movement_id / RESTRICT"
    supplier_orders ||..o{ supplier_receipt_items : "order_id / RESTRICT"
    supplier_order_items ||..o{ supplier_receipt_items : "order_id,order_item_id / RESTRICT"
    supplier_receipts ||..o{ supplier_receipt_items : "order_id,receipt_id / RESTRICT"
    supplier_order_items ||..o{ supplier_receipt_items : "order_item_id / RESTRICT"
    supplier_receipts ||..o{ supplier_receipt_items : "receipt_id / RESTRICT"
    supplier_orders ||..o{ supplier_receipts : "order_id / RESTRICT"
```

### PostgreSQL: Inventario

```mermaid
erDiagram
    inventory_balances {
        uuid inventory_item_id PK, FK "NOT NULL"
        int8 quantity_on_hand_atomic  "NOT NULL"
        int8 quantity_available_atomic  "NOT NULL"
        int4 version  "NOT NULL"
        uuid last_event_id  "NOT NULL"
        int8 last_server_sequence  "NULL"
    }
    inventory_items {
        bool active  "NOT NULL"
        int4 version  "NOT NULL"
        uuid created_event_id  "NULL"
        uuid last_event_id  "NULL"
        int8 last_server_sequence  "NULL"
        timestamptz created_at_server  "NOT NULL"
        timestamptz updated_at_server  "NOT NULL"
        uuid inventory_item_id PK "NOT NULL"
        uuid default_unit_id FK "NOT NULL"
        varchar name  "NOT NULL"
        uuid origin_variant_id  "NULL"
    }
    inventory_movements {
        uuid sale_adjustment_id FK "NULL"
        uuid movement_id PK "NOT NULL"
        uuid inventory_item_id FK "NOT NULL"
        uuid sale_item_id FK "NULL"
        uuid event_id  "NOT NULL"
        uuid reversal_of_movement_id FK "NULL"
        varchar movement_type  "NOT NULL"
        int8 quantity_delta_atomic  "NOT NULL"
        int8 total_cost_minor  "NULL"
        varchar reason  "NULL"
        timestamptz created_at_local  "NOT NULL"
        int8 server_sequence  "NULL"
    }
    recipe_components {
        uuid variant_id PK, FK "NOT NULL"
        uuid inventory_item_id PK, FK "NOT NULL"
        int8 quantity_atomic  "NOT NULL"
    }
    variant_inventory_memory {
        uuid variant_id PK, FK "NOT NULL"
        uuid inventory_item_id FK "NOT NULL"
        uuid source_event_id  "NOT NULL"
        int8 source_server_sequence  "NULL"
    }
    inventory_items ||--o| inventory_balances : "inventory_item_id / CASCADE"
    units ||..o{ inventory_items : "default_unit_id / RESTRICT"
    inventory_movements o|..o{ inventory_movements : "reversal_of_movement_id / RESTRICT"
    sale_items o|..o{ inventory_movements : "sale_item_id / RESTRICT"
    inventory_items ||..o{ inventory_movements : "inventory_item_id / RESTRICT"
    sale_adjustments o|..o{ inventory_movements : "sale_adjustment_id / RESTRICT"
    inventory_items ||--o{ recipe_components : "inventory_item_id / RESTRICT"
    product_variants ||--o{ recipe_components : "variant_id / CASCADE"
    inventory_items ||..o{ variant_inventory_memory : "inventory_item_id / CASCADE"
    product_variants ||--o| variant_inventory_memory : "variant_id / CASCADE"
```

### PostgreSQL: Ventas y cotizaciones

```mermaid
erDiagram
    sale_items {
        bool active  "NOT NULL"
        int4 version  "NOT NULL"
        uuid created_event_id  "NULL"
        uuid last_event_id  "NULL"
        int8 last_server_sequence  "NULL"
        timestamptz created_at_server  "NOT NULL"
        timestamptz updated_at_server  "NOT NULL"
        uuid sale_item_id PK "NOT NULL"
        uuid sale_id FK "NOT NULL"
        uuid variant_id FK "NOT NULL"
        int8 total_minor  "NOT NULL"
        int4 sort_order  "NOT NULL"
        jsonb snapshot  "NOT NULL"
    }
    sale_payments {
        bool active  "NOT NULL"
        int4 version  "NOT NULL"
        uuid created_event_id  "NULL"
        uuid last_event_id  "NULL"
        int8 last_server_sequence  "NULL"
        timestamptz created_at_server  "NOT NULL"
        timestamptz updated_at_server  "NOT NULL"
        uuid payment_id PK "NOT NULL"
        uuid sale_id FK, UK "NOT NULL"
        varchar method  "NOT NULL"
        varchar currency  "NOT NULL"
        varchar reference  "NULL"
        int8 amount_minor  "NOT NULL"
        int8 received_minor  "NOT NULL"
        int8 change_minor  "NOT NULL"
    }
    sales {
        bool active  "NOT NULL"
        int4 version  "NOT NULL"
        uuid created_event_id  "NULL"
        uuid last_event_id  "NULL"
        int8 last_server_sequence  "NULL"
        timestamptz created_at_server  "NOT NULL"
        timestamptz updated_at_server  "NOT NULL"
        int4 pricing_contract_version  "NULL"
        varchar pricing_mode  "NULL"
        uuid cliente_id FK "NULL"
        uuid sale_id PK "NOT NULL"
        varchar user_id  "NOT NULL"
        varchar device_id  "NOT NULL"
        varchar status  "NOT NULL"
        int8 total_minor  "NOT NULL"
        varchar currency  "NOT NULL"
        timestamptz created_at_local  "NOT NULL"
    }
    product_variants ||..o{ sale_items : "variant_id / RESTRICT"
    sales ||..o{ sale_items : "sale_id / RESTRICT"
    sales ||..o| sale_payments : "sale_id / RESTRICT"
    clientes o|..o{ sales : "cliente_id / RESTRICT"
```

### PostgreSQL: Credito de clientes

```mermaid
erDiagram
    clientes {
        bool active  "NOT NULL"
        int4 version  "NOT NULL"
        uuid created_event_id  "NULL"
        uuid last_event_id  "NULL"
        int8 last_server_sequence  "NULL"
        timestamptz created_at_server  "NOT NULL"
        timestamptz updated_at_server  "NOT NULL"
        uuid cliente_id PK "NOT NULL"
        text nombre  "NOT NULL"
        text telefono  "NULL"
    }
    credit_allocations {
        uuid payment_id PK, FK "NOT NULL"
        uuid credit_id PK, FK "NOT NULL"
        int8 amount_minor  "NOT NULL"
    }
    credit_sales {
        bool active  "NOT NULL"
        int4 version  "NOT NULL"
        uuid created_event_id  "NULL"
        uuid last_event_id  "NULL"
        int8 last_server_sequence  "NULL"
        timestamptz created_at_server  "NOT NULL"
        timestamptz updated_at_server  "NOT NULL"
        uuid id PK "NOT NULL"
        uuid sale_id FK, UK "NOT NULL"
        uuid cliente_id FK "NOT NULL"
        int8 amount_minor  "NOT NULL"
        int8 occurred_at_ms  "NOT NULL"
    }
    customer_payments {
        bool active  "NOT NULL"
        int4 version  "NOT NULL"
        uuid created_event_id  "NULL"
        uuid last_event_id  "NULL"
        int8 last_server_sequence  "NULL"
        timestamptz created_at_server  "NOT NULL"
        timestamptz updated_at_server  "NOT NULL"
        uuid id PK "NOT NULL"
        uuid cliente_id FK "NOT NULL"
        int8 amount_minor  "NOT NULL"
        text method  "NOT NULL"
        text reference  "NULL"
        int8 occurred_at_ms  "NOT NULL"
    }
    credit_sales ||--o{ credit_allocations : "credit_id / RESTRICT"
    customer_payments ||--o{ credit_allocations : "payment_id / RESTRICT"
    sales ||..o| credit_sales : "sale_id / RESTRICT"
    clientes ||..o{ credit_sales : "cliente_id / RESTRICT"
    clientes ||..o{ customer_payments : "cliente_id / RESTRICT"
```

### PostgreSQL: Caja y finanzas

```mermaid
erDiagram
    account_balance_baselines {
        bool active  "NOT NULL"
        int4 version  "NOT NULL"
        uuid created_event_id  "NULL"
        uuid last_event_id  "NULL"
        int8 last_server_sequence  "NULL"
        timestamptz created_at_server  "NOT NULL"
        timestamptz updated_at_server  "NOT NULL"
        uuid id PK "NOT NULL"
        text device_id  "NOT NULL"
        text declared_by_user_id  "NOT NULL"
        int8 amount_minor  "NOT NULL"
        int8 as_of_ms  "NOT NULL"
    }
    cash_movements {
        bool active  "NOT NULL"
        int4 version  "NOT NULL"
        uuid created_event_id  "NULL"
        uuid last_event_id  "NULL"
        int8 last_server_sequence  "NULL"
        timestamptz created_at_server  "NOT NULL"
        timestamptz updated_at_server  "NOT NULL"
        uuid sale_adjustment_id FK, UK "NULL"
        uuid id PK "NOT NULL"
        uuid session_id FK "NOT NULL"
        text direction  "NOT NULL"
        int8 amount_minor  "NOT NULL"
        uuid sale_payment_id FK, UK "NULL"
        uuid customer_payment_id FK, UK "NULL"
        uuid financial_entry_id FK, UK "NULL"
    }
    cash_sessions {
        bool active  "NOT NULL"
        int4 version  "NOT NULL"
        uuid created_event_id  "NULL"
        uuid last_event_id  "NULL"
        int8 last_server_sequence  "NULL"
        timestamptz created_at_server  "NOT NULL"
        timestamptz updated_at_server  "NOT NULL"
        uuid id PK "NOT NULL"
        text device_id  "NOT NULL"
        text opened_by_user_id  "NOT NULL"
        text closed_by_user_id  "NULL"
        text status  "NOT NULL"
        int8 opened_at_ms  "NOT NULL"
        int8 closed_at_ms  "NULL"
        int8 opening_minor  "NOT NULL"
        int8 counted_minor  "NULL"
        numeric income_minor  "NULL"
        numeric expense_minor  "NULL"
        numeric expected_minor  "NULL"
        numeric difference_minor  "NULL"
        jsonb close_snapshot  "NULL"
        uuid previous_close_event_id  "NULL"
        text notes  "NULL"
    }
    financial_categories {
        bool active  "NOT NULL"
        int4 version  "NOT NULL"
        uuid created_event_id  "NULL"
        uuid last_event_id  "NULL"
        int8 last_server_sequence  "NULL"
        timestamptz created_at_server  "NOT NULL"
        timestamptz updated_at_server  "NOT NULL"
        uuid id PK "NOT NULL"
        varchar name  "NOT NULL"
        text direction  "NOT NULL"
        text nature  "NOT NULL"
    }
    financial_entries {
        bool active  "NOT NULL"
        int4 version  "NOT NULL"
        uuid created_event_id  "NULL"
        uuid last_event_id  "NULL"
        int8 last_server_sequence  "NULL"
        timestamptz created_at_server  "NOT NULL"
        timestamptz updated_at_server  "NOT NULL"
        uuid id PK "NOT NULL"
        uuid category_id FK "NOT NULL"
        varchar category_name_snapshot  "NOT NULL"
        text direction  "NOT NULL"
        text nature  "NOT NULL"
        int8 amount_minor  "NOT NULL"
        varchar currency  "NOT NULL"
        text method  "NOT NULL"
        int8 occurred_at_ms  "NOT NULL"
        text notes  "NULL"
        text reference  "NULL"
    }
    financial_entries o|..o| cash_movements : "financial_entry_id / RESTRICT"
    customer_payments o|..o| cash_movements : "customer_payment_id / RESTRICT"
    sale_payments o|..o| cash_movements : "sale_payment_id / RESTRICT"
    cash_sessions ||..o{ cash_movements : "session_id / RESTRICT"
    sale_adjustments o|..o| cash_movements : "sale_adjustment_id / RESTRICT"
    financial_categories ||..o{ financial_entries : "category_id / RESTRICT"
```

### PostgreSQL: Anulaciones, devoluciones y conciliacion

```mermaid
erDiagram
    sale_adjustment_lines {
        uuid operation_id PK, FK "NOT NULL"
        uuid sale_item_id PK, FK "NOT NULL"
        int8 quantity_atomic  "NOT NULL"
        int8 amount_minor  "NOT NULL"
        int8 recovered_cost_minor  "NULL"
        text destination  "NOT NULL"
        text reason  "NULL"
    }
    sale_adjustments {
        bool active  "NOT NULL"
        int4 version  "NOT NULL"
        uuid created_event_id  "NULL"
        uuid last_event_id  "NULL"
        int8 last_server_sequence  "NULL"
        timestamptz created_at_server  "NOT NULL"
        timestamptz updated_at_server  "NOT NULL"
        uuid id PK "NOT NULL"
        uuid event_id FK, UK "NOT NULL"
        uuid sale_id FK "NOT NULL"
        int4 revision  "NOT NULL"
        text kind  "NOT NULL"
        text reason  "NOT NULL"
        int8 total_minor  "NOT NULL"
        int8 occurred_at_ms  "NOT NULL"
        int4 utc_offset_minutes  "NOT NULL"
        text business_date  "NOT NULL"
        text currency  "NOT NULL"
        text method  "NOT NULL"
        text settlement_action  "NOT NULL"
        text reference  "NULL"
        uuid payment_id FK "NULL"
        uuid cliente_id FK "NULL"
    }
    sale_credit_reductions {
        uuid operation_id PK, FK "NOT NULL"
        uuid credit_id FK "NOT NULL"
        int8 amount_minor  "NOT NULL"
    }
    sale_reconciliation_credit_allocations {
        uuid source_id PK "NOT NULL"
        uuid target_id PK "NOT NULL"
        uuid cliente_id FK "NOT NULL"
        int8 amount_minor  "NOT NULL"
    }
    sale_reconciliation_effects {
        uuid effect_id PK "NOT NULL"
        uuid event_id FK "NOT NULL"
        text ledger  "NOT NULL"
        uuid target_id  "NOT NULL"
        int8 delta  "NOT NULL"
        uuid cash_session_id FK "NULL"
        bool is_recovery  "NOT NULL"
        jsonb payload  "NOT NULL"
    }
    sale_adjustments ||--o{ sale_adjustment_lines : "operation_id / RESTRICT"
    sale_items ||--o{ sale_adjustment_lines : "sale_item_id / RESTRICT"
    clientes o|..o{ sale_adjustments : "cliente_id / RESTRICT"
    events ||..o| sale_adjustments : "event_id / RESTRICT"
    sale_payments o|..o{ sale_adjustments : "payment_id / RESTRICT"
    sales ||..o{ sale_adjustments : "sale_id / RESTRICT"
    credit_sales ||..o{ sale_credit_reductions : "credit_id / RESTRICT"
    sale_adjustments ||--o| sale_credit_reductions : "operation_id / RESTRICT"
    clientes ||..o{ sale_reconciliation_credit_allocations : "cliente_id / RESTRICT"
    cash_sessions o|..o{ sale_reconciliation_effects : "cash_session_id / RESTRICT"
    events ||..o{ sale_reconciliation_effects : "event_id / RESTRICT"
```

### PostgreSQL: Eventos y operacion local

```mermaid
erDiagram
    event_refs {
        uuid event_ref_id PK "NOT NULL"
        uuid event_id  "NOT NULL"
        varchar ref_type  "NOT NULL"
        text ref_id  "NOT NULL"
        varchar relationship  "NOT NULL"
        int8 server_sequence  "NULL"
        varchar source  "NOT NULL"
    }
    events {
        uuid event_id PK "NOT NULL"
        varchar aggregate_type  "NOT NULL"
        uuid aggregate_id  "NOT NULL"
        varchar event_type  "NOT NULL"
        varchar device_id  "NOT NULL"
        varchar user_id  "NOT NULL"
        int4 local_sequence  "NULL"
        int8 server_sequence UK "NOT NULL"
        int8 base_server_sequence  "NULL"
        int4 base_version  "NULL"
        timestamptz created_at_local  "NOT NULL"
        timestamptz created_at_server  "NOT NULL"
        jsonb payload  "NOT NULL"
        event_sync_status sync_status  "NOT NULL"
        text rejection_reason  "NULL"
        timestamptz updated_at_server  "NOT NULL"
    }
    sync_conflict_participants {
        uuid participant_id PK "NOT NULL"
        uuid conflict_id  "NOT NULL"
        uuid event_id  "NOT NULL"
        sync_conflict_participant_role participant_role  "NOT NULL"
        varchar aggregate_type  "NOT NULL"
        uuid aggregate_id  "NOT NULL"
        varchar event_type  "NOT NULL"
        varchar sync_status  "NOT NULL"
        int8 server_sequence  "NULL"
        text reason  "NULL"
        timestamptz created_at_server  "NOT NULL"
    }
    sync_conflicts {
        uuid conflict_id PK "NOT NULL"
        varchar conflict_type  "NOT NULL"
        varchar ref_type  "NOT NULL"
        varchar ref_id  "NOT NULL"
        sync_conflict_status status  "NOT NULL"
        uuid default_winner_event_id  "NULL"
        uuid resolution_event_id  "NULL"
        text reason  "NULL"
        timestamptz created_at_server  "NOT NULL"
        timestamptz updated_at_server  "NOT NULL"
    }
```

### PostgreSQL: Recuperacion del servidor

```mermaid
erDiagram
    migrations {
        int4 id PK "NOT NULL"
        int8 timestamp  "NOT NULL"
        varchar name  "NOT NULL"
    }
    pos_deployment_migrations {
        text name PK "NOT NULL"
        text sha256  "NOT NULL"
        timestamptz applied_at  "NOT NULL"
    }
    pos_deployment_state {
        int4 id PK "NOT NULL"
        text fingerprint  "NOT NULL"
        text release_id  "NOT NULL"
        timestamptz updated_at  "NOT NULL"
    }
    recovery_audit {
        int8 id PK "NOT NULL"
        timestamptz occurred_at  "NOT NULL"
        uuid recovery_id  "NULL"
        text action  "NOT NULL"
        jsonb details  "NOT NULL"
    }
    recovery_authorizations {
        bpchar token_hash PK "NOT NULL"
        uuid server_instance_id  "NOT NULL"
        uuid generation_id  "NOT NULL"
        uuid recovery_id  "NOT NULL"
        uuid package_id  "NOT NULL"
        bpchar manifest_digest  "NOT NULL"
        text source_device_id  "NOT NULL"
        _text operations  "NOT NULL"
        timestamptz expires_at  "NOT NULL"
        bool revoked  "NOT NULL"
        bool consumed  "NOT NULL"
        text issuer  "NOT NULL"
        text recipient  "NOT NULL"
    }
    recovery_bootstrap_grants {
        bpchar token_hash PK "NOT NULL"
        uuid server_instance_id  "NOT NULL"
        uuid generation_id  "NOT NULL"
        uuid dataset_id FK "NOT NULL"
        timestamptz expires_at  "NOT NULL"
        bool revoked  "NOT NULL"
        text device_id UK "NULL"
        text issuer  "NOT NULL"
        text recipient  "NOT NULL"
    }
    recovery_chunks {
        uuid recovery_id PK, FK "NOT NULL"
        int4 chunk_index PK "NOT NULL"
        bpchar digest  "NOT NULL"
        bytea content  "NOT NULL"
        int4 row_count  "NOT NULL"
    }
    recovery_connection_requests {
        uuid request_id PK "NOT NULL"
        bpchar proof_hash  "NOT NULL"
        uuid server_instance_id  "NOT NULL"
        uuid generation_id  "NOT NULL"
        uuid package_id  "NOT NULL"
        bpchar manifest_digest  "NOT NULL"
        text source_device_id  "NOT NULL"
        text decision  "NOT NULL"
        timestamptz created_at  "NOT NULL"
    }
    recovery_dataset_chunks {
        uuid dataset_id PK, FK "NOT NULL"
        int4 chunk_index PK "NOT NULL"
        bytea content  "NOT NULL"
    }
    recovery_datasets {
        uuid dataset_id PK "NOT NULL"
        uuid recovery_id FK, UK "NOT NULL"
        uuid generation_id  "NOT NULL"
        bytea manifest_bytes  "NOT NULL"
        bpchar digest  "NOT NULL"
        jsonb summary  "NOT NULL"
        timestamptz imported_at  "NOT NULL"
    }
    recovery_rows {
        uuid recovery_id PK, FK "NOT NULL"
        text entity PK "NOT NULL"
        text row_key PK "NOT NULL"
        jsonb row_data  "NOT NULL"
    }
    recovery_sessions {
        uuid recovery_id PK "NOT NULL"
        uuid package_id UK "NOT NULL"
        bpchar manifest_digest  "NOT NULL"
        bytea manifest_bytes  "NOT NULL"
        text source_device_id  "NOT NULL"
        uuid candidate_generation_id  "NOT NULL"
        text state  "NOT NULL"
        int4 revision  "NOT NULL"
        jsonb diagnostic  "NULL"
        bpchar validation_digest  "NULL"
        jsonb receipt  "NULL"
        timestamptz created_at  "NOT NULL"
        timestamptz updated_at  "NOT NULL"
    }
    server_state {
        bool singleton PK "NOT NULL"
        uuid server_instance_id  "NOT NULL"
        uuid generation_id  "NOT NULL"
        text mode  "NOT NULL"
        uuid active_recovery_id  "NULL"
        uuid dataset_id  "NULL"
        int8 baseline_high_watermark  "NOT NULL"
        int4 revision  "NOT NULL"
        text schema_fingerprint  "NOT NULL"
        bool recovery_enabled  "NOT NULL"
        bool automatic_enrollment  "NOT NULL"
    }
    sync_bindings {
        bpchar token_hash PK "NOT NULL"
        uuid server_instance_id  "NOT NULL"
        uuid generation_id  "NOT NULL"
        uuid dataset_id  "NOT NULL"
        text device_id UK "NOT NULL"
        bpchar bootstrap_digest  "NOT NULL"
        int8 baseline_high_watermark  "NOT NULL"
        timestamptz expires_at  "NOT NULL"
        bool revoked  "NOT NULL"
    }
    recovery_datasets ||..o{ recovery_bootstrap_grants : "dataset_id / NO ACTION"
    recovery_sessions ||--o{ recovery_chunks : "recovery_id / NO ACTION"
    recovery_datasets ||--o{ recovery_dataset_chunks : "dataset_id / NO ACTION"
    recovery_sessions ||..o| recovery_datasets : "recovery_id / NO ACTION"
    recovery_sessions ||--o{ recovery_rows : "recovery_id / NO ACTION"
```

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
