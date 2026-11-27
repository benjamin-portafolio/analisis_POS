---
tipo: inventario_recuperacion
sesion: 1
actualizado: 2026-11-08
---

# Inventario y mapeo SQLite → PostgreSQL → cliente

Las exclusiones y política de corte limpio llamadas «propuestas» en este registro
de S1 fueron confirmadas por el usuario al iniciar S2 (2026-11-08). Se conserva
el inventario original; contrato vigente y nombres wire en [[Contrato S2]].

Inventario del **código actual**, no de bases instaladas. Raíces: Flutter
`/Users/benjamin/Projects/POS/pos_flutter`; NestJS
`/Users/benjamin/Library/CloudStorage/GoogleDrive-benjamin94833@gmail.com/My Drive/Projects/POS/pos-nest`.
Fuentes primarias: `lib/data/local/drift/app_database.dart`, `tables/*.dart`,
`src/entities/*.entity.ts` y handlers citados. El anexo
`Evidencia/S1/inventario-fuentes.json` registra HEAD, cambios preexistentes, campos
Dart y SHA-256 por archivo. Flutter declara esquema 9, 38 tablas; NestJS registra
33 entidades concretas (la base `SyncProjectionEntity` no es tabla).
No se conectó a SQLite del usuario ni a PostgreSQL.

Leyenda: **R** recuperable si existe y pasa validación/clausura; **D** reconstruible
con entradas acreditadas; **X** excluido del servidor bajo propuesta de producto;
**N** no disponible íntegramente en el dispositivo. R no significa obligatorio en
cantidad >0 ni garantía de completitud del servidor perdido. Todas las filas de
negocio de PostgreSQL, incluidas D, deben estar vacías al reservar destino salvo
las unidades admitidas expresamente.

| SQLite (tabla real) | PostgreSQL | Clase / contenido y tratamiento |
| --- | --- | --- |
| `categories` | `categories` | R: UUID, nombre/color/orden, active/version/eventos; respetar bajas y unicidades reales, no crear categorías faltantes. |
| `products` | `products` | R: producto, categoría, modo de venta, unidad/referencia de precio; preservar versiones y tombstones activos/inactivos. |
| `product_variants` | `product_variants` | R: variante/producto, nombre/name_key, barcode, precio normal/oferta/costo, mínimos, vínculo directo y orden; null histórico sigue null, validar índices parciales y triggers de oferta. |
| `recipe_components` | `recipe_components` | R: PK variante/recurso, cantidad atómica y metadatos presentes; no recalcular consumos históricos con receta actual. |
| `suppliers` | `suppliers` | R: proveedor y campos comerciales/identificación del esquema; no equivalen a usuarios de autenticación. |
| `variant_suppliers` | `variant_suppliers` | R: relación, precio/fecha/unidad y prioridad que declare la fila; validar proveedor, variante, unicidad y dependencia de evento. |
| `clientes` | `clientes` | R: identidad/contacto, active/version y evento creador; indispensable para abonos. No es un respaldo de cuentas de acceso. |
| `espacios` | `espacios` | R: nombre/identificación/visibilidad 0/1; no hay recuperación de mesas por su mera existencia visual en UI. |
| `units` | `units` | R / semilla: UUID y todos los campos, incluidas unidades inactivas del origen si el contrato las admite. Destino vacío admite solo seed exacto; en baseline incluir catálogo admitido completo y no asignar UUID nuevos. |
| `inventory_items` | `inventory_items` | R: recursos, unidad, origen y configuración; incluir inactivos referenciados por historia. |
| `inventory_movements` | `inventory_movements` | R: libro físico con IDs/eventos, tipo, delta, costo, consumo/línea, reversión/ajuste y fecha/secuencia. No reejecutar contra el saldo importado. |
| `inventory_balances` | `inventory_balances` | R con comprobación D: existencia física/disponible, versión/base. Recalcular cantidad como verificación de libros canónicos, conservar versión acreditada; diferencia inexplicada bloquea. No aceptar saldo sin su evidencia ni sumar sobre el capturado. |
| `variant_inventory_memory` | `variant_inventory_memory` | R/D: último recurso directo, evento/secuencia de procedencia. Validar o reconstruir con eventos de configuración; no elegir recurso por nombre. |
| `inventory_item_discards` | Sin tabla equivalente | R como evidencia/tombstone en sidecar del dataset, no como recurso inexistente. Conservar `discard_event_id` y disparador de producto; bootstrap lo instala en tabla local. No resucitar recurso al leer un alta antigua. |
| `sales` confirmadas | `sales` | R: venta original, cliente, total/moneda, usuario/dispositivo históricos, precios v2 cuando existen. Estado original sigue `confirmada`; las compensaciones son documentos aparte. |
| `sale_items` de venta confirmada | `sale_items` | R: línea original y snapshot histórico completo desde `venta_confirmada`; no derivar precio/costo/nombre del catálogo actual. Contrastar columnas locales contra payload y consumos. |
| `sale_payments` | `sale_payments` | R: pago directo, amount/received/change, cash/transfer, referencia/moneda y metadatos. No convertir crédito en un pago ni contabilizar cambio como ingreso. |
| `credit_sales` | `credit_sales` | R: deuda original por venta/cliente, importe y fecha; monto original nunca disminuye al abonar o devolver. |
| `customer_payments` | `customer_payments` | R: abono/anticipo, fecha, método y referencia; conserva sobrante a favor. No es venta adicional. |
| `credit_allocations` | `credit_allocations` | D: reconstruir FIFO por fecha/id usando netos, abonos y notas; comparar con proyección canónica esperada. No importar como hecho de dinero nuevo. |
| `financial_categories` | `financial_categories` | R: nombre, dirección/naturaleza, metadatos. |
| `financial_entries` | `financial_entries` | R: ingreso/gasto adicional y snapshots de categoría/dirección/naturaleza, método, fecha, importe/moneda; no duplicar cobros de venta/abonos. |
| `cash_sessions` | `cash_sessions` | R: aperturas/cierres por dispositivo histórico; previous_close_event, fondo y snapshot/cantidades congeladas. No cambiar dispositivo ni cerrar automáticamente. Nuevos bindings abren su caja. |
| `cash_movements` | `cash_movements` | R: un origen entre sale_payment/customer_payment/financial_entry/sale_adjustment, sesión, importe/dirección. No sumar fondo inicial como movimiento. |
| `account_balance_baselines` | `account_balance_baselines` | R: declaración única de saldo bancario (admite negativo), `as_of_ms`, responsable/dispositivo. No reconstruir desde ventas sin declaración original. |
| `sale_adjustments` | `sale_adjustments` | R solo rama comercial acreditada: documento, revisión, tipo, liquidación, cliente/pago y evento/payload. Filas físicas perdedoras requieren conciliación, no copiarlas como oficiales; ver mapeo específico. |
| `sale_adjustment_lines` | `sale_adjustment_lines` | R: operación/línea original, cantidad, importe, costo recuperado, destino y motivo. Remanente/costo acumulado se validan con regla histórica. |
| `sale_credit_reductions` | `sale_credit_reductions` | R: operación/crédito/importe; solo documento oficial. No reducir importe original en credit_sales. |
| `sale_reconciliation_effects` | `sale_reconciliation_effects` | R: identidad física única, evento, ledger/target/delta/caja, is_recovery y payload completo. Transformar proyección local a canónica sin duplicar efectos ya aplicados. |
| No hay tabla local equivalente | `sale_reconciliation_credit_allocations` | D: `CustomerCreditProjector.rebuild` reparte fuentes/cargos incluidos efectos de conciliación; cliente reconstruye su vista con `CustomerAccount` y notas, no precisa copiar esa tabla física al SQLite. |
| `events` compartidos | `events` | R condicional: evidencia original, sin replay. `delivered`→`synced` con secuencia oficial; rechazados/conflictos resueltos solo con procedencia acreditada. Secuencia local recibida no es original; ver contrato. Eventos locales de borrador/cotización se excluyen de la historia distribuida. |
| `event_refs` | `event_refs` | D/R: SQLite conserva refs locales y marca entregadas, pero `_markEventRefsSynced` no genera refs para cada recibido. Por ello NO es inventario completo de refs del servidor. Reconstruir desde registros tipados equivalentes al servidor, validar refs presentes y generar IDs deterministas de `(event_id,type,id,relationship)` en namespace de recuperación. `source=server`, secuencia oficial. No inventar refs de standalone. |
| `sync_checkpoints` | Sin equivalente actual | R como procedencia; no importar como cursor del destino. Bootstrap genera checkpoint nuevo H + instalación/generación/dataset/binding. |
| `sale_delivery_incidents` resueltas | Sin tabla equivalente | Evidencia auxiliar: conservar en sidecar solo resoluciones acreditadas con evento entregado. Para C puede omitirse el incidente cerrado si no lo necesita su vista; si se instala debe llevar resolution_event_id válido, nunca una incidencia abierta inventada. Historial administrativo global del servidor sigue N. |
| `sale_delivery_incidents` sin resolver | `sync_conflicts` no equivalente directo | No son convertibles por copia de columnas. Bloqueo propuesto; una incidencia local no reconstruye participantes/decisión oficial del servidor. |
| `sale_adjustment_intents` | Sin equivalente | X como diario de reintentos local; intención sin evento/commit bloquea propuesta de corte limpio. Una intención ya concluida se conserva en respaldo, no como comando ejecutable en destino. |
| `bulk_edit_operations` | Sin equivalente | X: diario local de capturas; `confirmada` sin finalizar requiere diagnóstico y bloqueo del corte limpio. Eventos/filas comerciales ya confirmados se recuperan por sus entidades. |
| `product_update_undo` | Sin equivalente | X: respaldo de reversión optimista. Si aún es necesario, no está acreditado el estado definitivo: bloquear según propuesta. No usarlo silenciosamente para elegir una rama. |
| `sales` borrador/descartada y sus `sale_items` | Sin equivalente semántico | X propuesto: NestJS solo proyecta venta confirmada. Excluir sus eventos de edición/limpieza, sin perderlos en el respaldo original. Una línea inactiva que sí forma parte de historia confirmada debe analizarse contra el evento, no eliminarse por el flag. |
| `quotations`, `quotation_items` | Sin equivalente | X propuesto: cotizaciones/ligas locales, sin protocolo de distribución. No convertir en ventas ni eventos remotos. |
| No existen completas en SQLite | `sync_conflicts`, `sync_conflict_participants` | N: historia administrativa de conflictos/participantes remotos no distribuida íntegramente por pull. No anunciar recuperación equivalente ni crear participantes imaginarios. Cero filas en destino vacío obligatorio. Evidencia local disponible queda en sidecar y diagnóstico. |

## Mapeos físicos que impiden copiar tablas a ciegas

El modelo lógico de `Contrato S1` usa nombres de columna PostgreSQL. Conversión
explícita en exportador/validador; bootstrap hace la inversa. Todo campo de negocio
no mencionado como excepción conserva valor y nullabilidad del esquema actual.
Para campos y archivos concretos consultar el inventario JSON; no generar el
mapeador por reflexión a partir de este texto.

| Entidad | Regla de transformación |
| --- | --- |
| Identidades básicas | SQLite `id` → PG `category_id`, `product_id`, `variant_id`, `espacio_id`, `inventory_item_id` según entidad; SQLite `clientes.id` → `cliente_id`, `suppliers.id` → `supplier_id`; otras PK conservan su nombre declarado. En bootstrap volver a `id`, sin UUID nuevos. |
| CommonFields | `active,version,created_event_id,last_event_id,last_server_sequence` se preservan donde existan. PG agrega timestamps de importación de proyección; el lado local no permite recuperarlos como originales. |
| Productos/oferta | Conservar precio normal/oferta, estándar nullable, mínimos y configuración de medida; no migrar una captura histórica legada inventando un precio normal/oferta. Contrato pricing v2 se valida con parsers/triggers actuales; legado mantiene desconocidos. |
| Espacio | Índice SQLite permite identificación vacía, PG solo ignora null. Entrada vacía sin normalización acreditada se diagnostica/rechaza para evitar colisiones; no cambiar identidad comercial silenciosamente. Visibilidad solo 0/1, valores de enum conocidos. |
| Sale | Moneda PostgreSQL se obtiene del payload original de confirmación (SQLite sales no tiene columna currency); contrastar pago/crédito y MXN admitido. Preservar `created_at_local` capturado; registrar aparte fecha de confirmación, pues Flutter puede conservar creación del borrador y NestJS usa fecha del evento al proyectar. Esta diferencia de fecha es cobertura explícita, no equivalencia certificada con el servidor perdido. SQLite `updated_at_local` no tiene columna PG: conservar en sidecar si se necesita para presentación; C lo reconstruye con fecha de confirmación acreditada si falta. No sustituir `created_at_local`. |
| Sale item | PG `snapshot` es `ConfirmedSaleLine` completo (no solo `snapshot` interior): reconstruir con la línea original del evento de confirmación, incluyendo `configuration_event_id`, consumptions y campos v2. `total_minor/sort_order/variant_id` fuera del JSON deben coincidir. Bootstrap desnormaliza a columnas locales, `consumption_configuration_key` es auxiliar validado/reconstruible. |
| Ajuste | Local `id` es operation_id; `amount_minor` → PG `total_minor`; `sale_payment_id` → `payment_id`; `settlement_reference` → `reference`. `confirmation_event_id,base_event_id,payload_json,user_id,device_id,cash_enabled` locales se acreditan con el evento original y se recuperan de él en C. No crear nuevas columnas comerciales para valores ya contenidos en payload. |
| Rama de ajuste | PG no tiene `commercial_active`, sus índices de revisión/void son incondicionales. Importar solo ajustes comerciales oficiales; guardar documentos perdedores resueltos como evidencia fuera de esa tabla. Sus efectos físicos reconocidos van al libro canónico de conciliación, no a una segunda devolución oficial. Una fila perdedora con movimientos/efectos no explicados impide publicar. |
| Conciliación | `payload_json` → PG `payload`; no hay `applied_locally` en PG. Para C marcar aplicado solo después de que la base canónica represente ese efecto exactamente una vez. No copiar un flag de otra instalación como prueba de aplicación. |
| Memoria y descartes | Preservar evento/secuencia de memoria. Tombstone de descarte sobrevive a recurso inexistente, sin FK forzada; se guarda en sidecar tipado/versionado del dataset y en bootstrap local. La evidencia de evento en PG protege idempotencia futura. |
| Refs | No trasladar UUID local para una ref ausente en otro lado; namespace determinista de reconstrucción. La igualdad funcional es `(event_id,ref_type,ref_id,relationship)`, no el UUID arbitrario de transporte. |

Sidecar del dataset no significa secreto privado del dispositivo: solo evidencia
permitida para consistencia/bootstrap (descartes, procedencia, documentos físicos
resueltos y campos de presentación sin equivalente). Tiene esquema/PK/hash propios,
se valida y publica atómicamente con el descriptor; no ejecuta comandos ni completa
por sí solo FKs a `events`. Un diario local entero o endpoint privado nunca va allí.

## Datos ausentes o no demostrables

- Operaciones que nunca llegaron a ese dispositivo; conflictos/rechazos globales,
  participantes y auditoría administrativa del servidor perdido.
- Orden local original de eventos recibidos de otros dispositivos; hora original
  de creación/actualización de proyecciones PostgreSQL; roles, contraseñas o
  sesiones autenticadas no modeladas en las tablas de negocio.
- Exactitud actual del banco, existencia física real, entrega bancaria real de
  transferencias o equivalencia del corte con el último estado del servidor.
- Fotos, archivos externos, configuración de periféricos, jobs y secretos del
  servidor no quedan acreditados por estas tablas. No inventar un canal de respaldo.

Estos límites se muestran antes de publicar. Falta de historia administrativa
remota no equivale por sí sola a falta de una venta recuperable; falta de evento
de confirmación, configuración necesaria o movimiento original sí impide garantizar
operación futura sobre el registro y bloquea activación de ese paquete.

## Validación por dependencia y orden de carga

Capturar todas las filas, luego clasificar, no filtrar primero por estado de entrega.
Validar grafo desde negocio compartido: creador/último evento y dependencias tipadas;
confirmación → configuración/precio/cliente; ajuste → confirmación/previo/apertura y
consumo; conciliación → perdedor/ganador/ancestros/aperturas/efectos. Verificar FK
físicas y referencias semánticas dentro de payloads, con reporte de rutas ausentes.
Los eventos sin dependencias necesarias pueden permanecer como evidencia adicional
si son compatibles, no obligan a reproducir el pasado completo.

Orden de materialización orientativo bajo una transacción: eventos acreditados;
unidades/categorías/clientes/proveedores/espacios; productos/recursos/variantes;
recetas/relaciones/memorias; ventas/líneas/pagos/créditos/abonos; categorías y
movimientos financieros; cajas (aperturas/cierres ya validados); ajustes/líneas/
reducciones; movimientos inventario/caja y conciliaciones; saldos/derivados/refs;
sidecar y descriptor. Resolver ciclos con orden real de FK o constraints diferibles
explícitas, no desactivar integridad en producción. El ensayo S1 usa deferencia en
SQLite exclusivamente para copiar fixtures y no define orden del motor PG.
