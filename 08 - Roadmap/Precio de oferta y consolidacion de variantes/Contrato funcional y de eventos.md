---
tipo: contrato
estado: cerrado_sesion_1
actualizado: 2026-10-30
sesion: 1
---

# Contrato funcional y de eventos — sesión 1

## Autoridad, alcance y estado

Este contrato detalla el plan tras inspeccionar ambos árboles de código el
2026-10-30. Es diseño para implementar, no funcionalidad existente. Prevalece
sobre propuestas generales del plan en los detalles técnicos aquí resueltos.
Las reglas N1–N4 fueron aceptadas explícitamente por el usuario el 2026-10-30
(«acepto las 4»). El contrato de sesión 1 queda cerrado para implementar en las
sesiones siguientes. Véanse [[Matriz de aceptacion]] y
[[Mapa de cambios y dependencias]].

Decisiones **confirmadas por el usuario**, que no se vuelven a consultar:

1. Producción usa `server_sync`.
2. Cada variante tiene normal, costo estándar y oferta opcional.
3. El botón gobierna toda la venta abierta y lo agregado después; sin oferta,
   el producto usa normal.
4. Activar oferta no cambia el costo estándar.
5. Conservar producción, historial y existencias.
6. Selección individual por producto queda para después.

Reglas adicionales **confirmadas por el usuario** el 2026-10-30, tras aceptar
las cuatro recomendaciones consultadas:

1. **N1:** exigir `offer_price_minor <= sale_price_minor`, también al bajar normal.
2. **N2:** con líneas, confirmar una vista previa de líneas afectadas y total al
   activar/desactivar; venta vacía cambia inmediatamente.
3. **N3:** al desactivar, recuperar normal capturado, aunque cambie el catálogo.
4. **N4:** conservar cantidad física en líneas existentes por peso/importe;
   recalcular su importe al cambiar tarifa.

N1–N4 ya están incorporadas en las reglas y casos de aceptación. No hay decisión
implícita del usuario sobre consolidar automáticamente
variantes, convertir recetas a directo o aceptar grupos ambiguos.

## Evidencia del código actual

Raíces: F = `/Users/benjamin/Projects/POS/pos_flutter`;
N = `/Users/benjamin/Library/CloudStorage/GoogleDrive-benjamin94833@gmail.com/My Drive/Projects/POS/pos-nest`.
Se leyeron AGENTS de análisis, F y N y se buscaron instrucciones descendientes;
no se localizaron AGENTS adicionales en los proyectos ni en este roadmap.
Las instrucciones del usuario de preservar datos prevalecen sobre el reset de
desarrollo descrito en AGENTS de Flutter. No se ejecutó la app.

| Hecho comprobado | Fuente relativa |
|---|---|
| Normal y costo existen; oferta todavía no | F `lib/data/local/drift/tables/product_variants.dart`; N `src/entities/product-variant.entity.ts` |
| Captura usa siempre normal; por importe exige precio/referencia/unidad esperados | F `lib/application/commands/ventas/venta_borrador_command_service.dart`, `_prepareDraftItem`, `_readMeasuredQuantity` |
| Agrupa por snapshot completo de condiciones, sin cantidad | F `lib/application/sync/payloads/sale_item_snapshot.dart`, `sameConditions`, `plus` |
| Los borradores son `sale_draft`, exclusivamente locales | F `lib/application/sync/payloads/producto_agregado_borrador_payload.dart`; `lib/data/local/drift/drift_local_event_store.dart` |
| Guardado de evento, refs y proyección comparte transacción | F `lib/data/local/drift/drift_local_event_store.dart`; `lib/data/local/drift/daos/sale_dao.dart` |
| Cobro exige último evento y total esperado, estado y propietario | F `lib/application/commands/ventas/venta_command_service.dart`, `confirmar` |
| Consumo capturado no contiene precios ni costo | F `lib/data/local/drift/drift_producto_projection_store.dart`, `consumptionConfigurationKey`; `lib/domain/inventario/inventory_consumption_configuration.dart` |
| Cobro obtiene evento de configuración vigente; conserva precio/costo de línea | F `venta_command_service.dart`, `configEvent` y `snapshot` |
| Servidor valida consumo histórico y unidad; no contrasta precio con catálogo | N `src/sync/venta-event.handler.ts`, `validateHistory` |
| Servidor conserva línea completa en JSONB y reconstruye evento desde payload tipado | N `src/entities/sale-item.entity.ts`; `src/sync/venta-event.handler.ts`, `saveEvent` y `snapshot: l` |
| Producto usa before/after y base evento/versión/secuencia; mínimos ya tienen conocimiento monotónico | F `producto_actualizado_payload.dart`; N `src/sync/payloads/producto-actualizado.payload.ts`, `sameEditingBase`; `src/sync/producto-event.handler.ts` |
| Devolución parcial distribuye total original por acumulados; receta no admite restock de devolución ordinaria | F `lib/application/sync/payloads/sale_adjustment_rules.dart` |
| SQLite versión 8 no identifica por sí sola el esquema físico; arranque puede eliminar base incompatible | F `lib/data/local/drift/app_database.dart`, `current_database_schema.dart`, `development_database_reset.dart` |
| Restore valida esquema actual y luego elimina destino antes de copiar | F `lib/data/local/backup/database_restore_service.dart` |
| Health anuncia capacidades; oferta aún no está anunciada | N `src/sync/sync.service.ts`, `health` |

HEAD F `58c188a8ef6147800f26fb5f8d9973f1102f5efb` (árbol limpio al leer).
HEAD N `ff2de1471c1e711db087e4914a54b4ebb114e5bd` con cambios ajenos:
`src/app.module.ts`, entidades de movimientos/ajustes/conciliación y migración
no rastreada `1793318400000-AlignSaleAdjustmentProjectionComments.ts`.
En la comprobación final, N avanzó por actividad externa a
`b99481021535e39707db7d086c54716950ea324f` (alineación de metadatos de entidades
y migración de comentarios) y quedó limpio. Los archivos de handlers/payloads
que sustentan el contrato no cambiaron en ese commit. No se editaron esos
proyectos. El análisis también tenía cambios ajenos y este
roadmap ya estaba sin seguimiento; no se hizo commit, limpieza ni reset.

## Catálogo e importes

- `sale_price_minor`: entero obligatorio de 1 a 9007199254740991.
- `offer_price_minor`: entero en ese mismo rango o `null` (sin oferta).
- `standard_cost_minor`: entero 0..9007199254740991 o `null` (desconocido).
  Cero conocido y desconocido conservan significados distintos.
- Rechazar cero como oferta, negativos, fracciones, booleanos, strings numéricos
  en JSON y enteros inseguros. UI/CSV convierten texto decimal exacto a minor,
  sin `double` ni redondeo silencioso de importes con más decimales admitidos.
- **N1 confirmada:** normal y oferta deben cumplir oferta <= normal.
  Oferta igual a normal sigue siendo origen `offer`, aunque no cambie total.
- Por venta medida, ambos precios corresponden a la misma unidad y cantidad
  de referencia; no se agrega una referencia independiente para oferta.
- No hay calendario, promociones acumuladas ni modificación automática de costo.
- Validar también total por línea, suma de venta, cantidades y consumos. Un
  importe individual válido no hace válido un producto o suma fuera de rango.

## Estado por venta y snapshots

Nombres contractuales nuevos (snake_case en payload/SQL):

| Campo | Contrato |
|---|---|
| `pricing_contract_version` | 2 en nuevas confirmaciones; ausente identifica contrato legado |
| `pricing_mode` | `normal` o `offer` en borrador nuevo y confirmación nueva; `unknown` solo para leer confirmaciones legadas |
| `price_snapshot_version` | 2 en línea nueva; ausente = legado, no fabricar trazabilidad |
| `normal_price_minor_snapshot` | Normal capturado, positivo; null únicamente para legado |
| `offer_price_minor_snapshot` | Oferta capturada positiva o null; versión 2 distingue null conocido del legado desconocido |
| `effective_price_source` | `normal`, `offer`, `unknown` legado |
| `price_selection` | `inherit` en líneas nuevas; no admitir excepciones `normal`/`offer` en esta entrega |
| `price_configuration_event_id` | Evento de producto del que se capturaron normal, oferta y costo; obligatorio en snapshot v2 |
| `unit_price_minor` | Precio realmente aplicado, conserva nombre y significado actual |
| campos actuales de costo, medida, nombres, consumo | Permanecen capturados; no cambian al alternar tarifa |

No crear hoy infraestructura ni UI de selección por producto. `inherit` describe
la herencia del modo de venta y permite evolucionar el contrato después.

Nueva venta inicia normal. Estado propio por UUID de venta/usuario/dispositivo;
pestañas y reinicio lo conservan. Activar sobre venta vacía crea cabecera durable
con UUID, revisión inicial y total cero; se usa esa misma venta al agregar líneas.
No reutilizar UUID de borrador limpiado. Una venta nueva posterior vuelve a normal.

Resolver una línea v2: si venta=offer y oferta capturada != null, aplicar oferta
con origen offer; en cualquier otro caso aplicar normal capturado y origen normal.
El modo global offer no autoriza etiquetar como oferta un producto sin ella.
Cambiar tarifa conserva IDs, orden y cantidades; no fusiona ni divide líneas.
**N2 confirmada:** con líneas se exige vista previa y confirmación; en venta
vacía el cambio es inmediato. La vista previa
muestra modo anterior/nuevo, total anterior/nuevo, líneas que cambian de importe,
líneas que cambian solo origen y líneas sin oferta. Cancelar no escribe evento.
**N3 confirmada:** desactivar usa normal capturado. Nunca refresca catálogo implícitamente.
Si la oferta se retira del catálogo después de capturar, la línea conserva la
oferta capturada; las nuevas capturas ya no la tienen.

Agrupar nuevas unidades solo si `sameConditions` actual y todos los nuevos campos
coinciden (incluidos ambos precios, evento de precio, origen y selección).
La cantidad se suma como hoy y se recalcula sobre la cantidad total. Una edición
de catálogo puede crear otra línea aun con igual precio efectivo. No fusionar
por igualdad de importe: normal 20 y oferta 20 tienen procedencias distintas.
Se conserva el redondeo por línea; no reagrupar retroactivamente para ajustar centavos.

## Piezas, peso e importe

Conservar `MeasuredSaleCalculator`, `InventoryQuantityCodec` y `SaleConsumption`:

- Piezas: `quantity` entero positivo; precio efectivo * piezas con intermediarios
  BigInt y control de rango. No admitir medidas en modo unit.
- Medida: átomos positivos exactos en unidad capturada; no fracciones de átomo.
  `total = floor((2 * precio * atomos + referencia) / (2 * referencia))`.
  Half-up sobre la línea completa; una medida pequeña puede producir total cero.
  Se mantienen restricciones de pago actuales, incluido crédito con total > 0.
- Importe objetivo positivo: `atomos = ceil(objetivo * referencia / precio_efectivo)`.
  Se cobra el total calculado, que puede superar el objetivo por granularidad;
  el objetivo no se persiste hoy ni se convierte en precio manual.
- **N4 confirmada:** alternar tarifa conserva átomos y recalcula total. No reinterpretar
  una línea existente como una nueva solicitud por importe.
- Todos los diálogos (búsqueda, manual, HID, cámara y báscula) reciben precio
  efectivo y referencia del mismo resolver. Al aceptar exigen UUID de venta,
  revisión, modo esperado, evento de precio y, para medida, unidad/precio/referencia
  esperados. Si cambian mientras están abiertos, rechazar y volver a presentar;
  no agregar a otra pestaña o con otra tarifa silenciosamente.
- Actualizar cantidad de una línea conserva sus snapshots y su precio efectivo.
  Cambiar tarifa no altera consumo por unidad ni costo; con N4 confirmada el consumo total
  también permanece igual. Consumo solo se materializa al confirmar venta.

Ejemplos de cálculo (minor = centavos, referencia 1000 átomos de gramo):

| Entrada | Normal | Oferta | Resultado esperado según decisiones confirmadas |
|---|---|---|---|
| 2 piezas | 2500 | 2000 | 5000 -> 4000 -> 5000; costo intacto |
| 700 g | 5000/kg | 4000/kg | 3500 -> 2800 -> 3500; siempre 700 g |
| Nueva captura por $10 en offer | 5000/kg | 4000/kg | ceil(1000*1000/4000)=250 g; total 1000 |
| Esa línea al desactivar | 5000/kg | 4000/kg | 250 g; total 1250, no 200 g |
| Objetivo 100, precio 300, referencia 10 | 300 | — | 4 átomos; total 120 |
| 1 átomo, precio 1, referencia 2 | 1 | — | total 1 por half-up |

## Borradores antiguos y ventas históricas

La migración no deduce origen por igualdad con catálogo. Snapshots legados leen
normal/oferta desconocidos, origen unknown, selección desconocida (null), sin
inventar evento de precio. `unit_price_minor`, cantidades, costo y total intactos.
Borrador anterior abre con modo normal como elección para futuras capturas y
aviso de líneas legadas; esto no reclasifica las líneas viejas como normal.
Confirmación histórica sin modo se presenta unknown, no como oferta ni normal.

Decisión técnica conservadora: un borrador con cualquier línea legada no permite
cambio global, ni siquiera parcial. Se explica que debe terminarse con sus precios
actuales o recapturarse explícitamente tras revisión. No enriquecerlo consultando
precios vigentes en una migración. Una venta nueva puede capturar precios v2 desde
un evento antiguo de producto: oferta ausente entonces equivale a null conocido
en esa captura; el evento sí acredita su normal/costo.

Se permite terminar borrador legado conservando condiciones y validaciones de
consumo actuales. Una confirmación nueva puede contener líneas legadas y v2;
las legadas siguen unknown y nunca participan del botón. No generar snapshot v2
incompleto ni borrar campos v2 al guardar/leer una venta mixta. Si cambia consumo,
unidad o se retira variante, aplicar el bloqueo actual y revisión/recaptura humana.
Cotizaciones legadas conservan documento; al recuperar se revalida y recaptura
según el flujo actual, con precios nuevos visibles antes de crear la venta.

## Cambio global: comando y evento local

Nuevo `CambiarTarifaVentaBorradorCommand` y payload tipado
`TarifaVentaBorradorCambiadaPayload` (`sale_draft`, `tarifa_venta_borrador_cambiada`).
No crear endpoint NestJS para alternar: solo viaja el resultado al confirmar.
Comando exige `operation_id` UUID durable, `sale_id`, modo destino, versión,
`expected_draft_event_id` y total esperado. Primera cabecera vacía puede usar
versión 0/evento null/total 0, solo si UUID no existe ni fue limpiado.

Orden obligatorio dentro de una transacción SQLite compartida:

1. Buscar resultado aplicado por `operation_id` (= `event_id`). Si existe y la
   intención original coincide, devolver resultado original, aun si después se
   cobró o editó. Identidad igual con intención distinta es error. No validar
   primero una base que el propio reintento ya volvió antigua.
2. Verificar propietario, dispositivo, borrador activo, no limpiado, revisión
   exacta (versión + último evento) y total esperado. Total igual no basta.
3. Validar todas las líneas v2 y resolver before/after completos, sin catálogo.
   Incluir todas las líneas activas, incluso sin oferta; no solo las que cambian
   de importe. Rechazar IDs duplicados, faltantes y ajenos.
4. Verificar conjunto/orden/estado anterior exactos, cantidades y costo intactos,
   coherencia de origen/precio, suma/rangos. Si ya está en el modo destino y las
   condiciones coinciden, devolver sin cambio; no emitir evento de negocio nuevo.
5. Persistir un evento con cantidades absolutas, refs y proyección de cabecera y
   líneas, revisión +1 y total calculado. Todo o nada ante fallo de cualquier línea.
   La UI observa una consulta coherente de cabecera y líneas.

Evento aplicado se reconoce por identidad exacta, no únicamente porque su versión
sea menor que la actual. No copiar el retorno por `sale.version >= nextVersion`
de los handlers actuales como única garantía de idempotencia. Reaplicar evento
ya aplicado no resucita un borrador limpiado ni reabre venta cobrada.

Cobro y cambio global usan la misma transacción/serialización del repositorio y
la misma revisión del borrador. Si gana tarifa, el cobro con revisión anterior
falla y exige revisar total/pago. Si gana cobro, tarifa falla sin evento ni cambio.
Mantener también el bloqueo/identidad de `venta_confirmada` en PostgreSQL y no
confundir base local del borrador con `base_version=1` del evento remoto de venta.

Refs: `affects sale/<id>` y cada `sale_item/<id>` activo en ambos modos; validar
contexto y refs. No agregar dependencia de catálogo al simple toggle.
`DriftLocalEventStore` debe incluir el nuevo tipo en su lista local: pasar solo
`delivery_status=not_required` desde comando no basta, pues el store lo podría
convertir en pending en server_sync. En server_sync se persisten refs; en
standalone no, y todo evento conserva not_required. Ningún servicio de red se
inicia en standalone; no promover historial local a pendientes.

## Precio histórico y consumo histórico separados

`price_configuration_event_id` se captura al agregar desde
`variant.lastEventId ?? variant.createdEventId`; puede ser un evento local
pendiente, nunca uno fabricado desde igualdad de importes. Incluye en el evento
de venta las dependencias de precio además de las actuales de consumo/unidad,
recursos, caja y cliente. Push espera su aceptación; base rechazada produce el
flujo de conflicto, no sustitución automática de precio después del cobro.

Al confirmar, `configuration_event_id` conserva el significado actual: evento
histórico de consumo verificado al cobrar. Puede diferir del evento de precio.
Un cambio solo de precios/costo/barcode no altera la clave de consumo y permite
cobrar al precio/costo capturado. Un cambio de receta/directo/unidad/referencia
incompatible conserva el bloqueo actual y requiere revisión.

Servidor v2 comprueba para cada línea nueva:

- Ambos eventos existen aceptados, pertenecen al producto y contienen la variante
  y configuración válidas para su momento, sin exigir que sigan vigentes hoy.
- Contra evento de precio: normal/oferta/costo y unidad/referencia de precio
  capturados coinciden; ausencia histórica de oferta se interpreta sin oferta.
- Contra evento de consumo: mismas verificaciones actuales de recurso, receta,
  modo, unidad y deltas. No reemplazar esa referencia por la de precio.
- Precio efectivo/origen se deriva de modo global y snapshots; cantidades,
  totales, pagos, dependencias e identidades coherentes.

Ventas ya confirmadas offline antes de un retiro siguen referenciando su evento
histórico y UUID originales; no rechazarlas por comparar precio o estado actual
sin considerar historia. La verificación de unidades actual aún consulta la fila
de unidad: conservar el comportamiento y ensayar casos históricos, no prometer
replay ilimitado de cambios de unidades que hoy no está acreditado.

## Ausencia, null y clientes anteriores

Usar presencia explícita por variante, sin convertir `containsKey=false` en
intención de retirar. La proyección nullable por sí sola no acredita que un
cliente conoce el campo. Extender el patrón de conocimiento monotónico de mínimos.

| Contexto | Campo ausente | null explícito | Importe |
|---|---|---|---|
| Alta/evento histórico legado | Sin oferta conocida entonces | Sin oferta | Configurar |
| Edición parcial UI/masiva/CSV | Conservar | Retirar explícitamente | Establecer |
| Snapshot completo v2 de producto | Rechazar incompleto | Sin oferta conocida | Oferta conocida |
| before/after legado, base sin conocimiento de oferta | Aceptable si demás bases válidas; conserva ausencia | Promoción explícita a conocimiento | Promoción explícita |
| Escritor legado sobre producto cuya base aceptada ya conoce oferta | Conflicto/actualización requerida, sin aplicar | Solo cliente que acredita before completo puede retirar | Requiere before completo |

El contrato nuevo declara presencia uniforme de oferta en todas las variantes
de before y after, igual que mínimo conocido. Para primera promoción desde base
legada, before puede representar ausencia como null conocido tras normalizar la
base acreditada; after incluye valor/null. Conocimiento nunca retrocede.
Evento, versión y secuencia siguen obligatorios. También proteger retiro de
variantes y borrado del producto, para evitar perder oferta mediante otro flujo.
No resolver omisión con un merge silencioso que deje el evento aceptado distinto
de la proyección: la política elegida es rechazo del escritor que no conoce.

Clientes actuales descartan campos desconocidos al parsear/re-serializar payloads:
no basta agregar una columna. Extender `fromJson/toJson`, eco, pull, replay,
preflight, revalidación, undo/restauración de bases y proyecciones en ambos lados.
Lectores/escritores antiguos no quedan certificados con oferta. Actualizar todas
las terminales antes de habilitarla; admitir eventos de ventas legadas ya cobradas
para drenar offline, sin inventar origen. El bloqueo de escritura de catálogo por
conocimiento es una protección adicional, no un sustituto de actualizar terminales.
Capacidad propuesta `offer_pricing_v2` anunciada en health una vez que receptor,
proyección y validadores estén listos; app server_sync debe requerirla antes de
habilitar escrituras nuevas. Standalone resuelve disponibilidad local sin health.

## Superficies afectadas

- Formularios: normal, oferta y costo rotulados por separado; vaciar oferta se
  traduce explícitamente a null. Cambiar normal debe revalidar N1 confirmada.
- Edición masiva: `CambioExplicito<int?>` permite conservar/establecer/retirar;
  preview, diario, base y reintento incluyen oferta. No alterar stock.
- CSV nuevo: agregar `precio_oferta` y `accion_oferta` (conservar/establecer/retirar).
  Sin columnas nuevas o acción/celda vacías = conservar en actualización, sin
  oferta en alta. Establecer requiere importe; retirar exige celda vacía y emite
  null; combinación contradictoria rechaza fila. Si solo hay importe no vacío,
  se interpreta establecer. Exportar oferta conocida como establecer+importe o
  retirar+vacío para reproducir estado; importar exportación exige revisión de
  cambios. Mantener formatos anteriores; texto `null` no es importe ni borrado.
  CSV no consolida variantes, recetas, proveedores ni códigos automáticamente.
- Conflictos: mostrar normal/oferta/costo antes, local y oficial; restaurar oferta
  y presencia exactamente, incluidas cadenas de undo y producto retirado.
- Caja: modo visible por venta y fallback normal por línea; precio efectivo común
  a búsqueda/HID/cámara/manual/báscula, botón protegido durante aplicación/cobro.
- Ticket/reimpresión: importe y precio efectivos capturados; mostrar origen oferta
  solo cuando acreditado. Sin recomputar desde catálogo; unknown no es descuento.
- Reportes: ingresos/pagos/crédito usan total cobrado y margen usa costo capturado.
  Oferta opcional no cambia cálculo ni reetiqueta historia. Si se presenta desglose,
  conservar categoría unknown y no deducirla por diferencia con normal vigente.
- Devoluciones/cancelaciones: respetar total original y regla acumulada existente
  (`cumulative(total, devuelto+cantidad,q)-cumulative(total,devuelto,q)`). Nunca
  recalcular devolución con tarifa actual; mantener recurso/movimiento histórico y
  restricciones de destino/receta. Devolver todo suma exactamente total original.

## Persistencia, arranque, restore y despliegue

No se fijan números de migración/versiones instaladas sin respaldo. En sesión 2
crear registro versionado y huella física reconocible: `schemaVersion=8` actual
es compartida por varios estados de desarrollo y no autoriza migrarlos a ciegas.

SQLite: añadir oferta nullable a variantes; modo/versión de contrato a venta;
columnas nuevas de snapshot nullable para legado y restricciones de coherencia
para v2. Preservar filas, UUID, total/costo, eventos, refs, undo, inventario,
checkpoints, dispositivo y selección. No insertar cambios de negocio durante
migración estructural ni escribir nuevos campos dentro de eventos históricos.
PostgreSQL: migración TypeORM aditiva para variante y modo/contrato en sale;
snapshot JSONB de líneas conserva formato viejo y nuevo sin backfill inventado.
Añadir límites de oferta y coherencia, incluida N1 confirmada. Receptores serializan
los nuevos campos y no los descartan antes de guardarlos. `synchronize` no sustituye
migraciones revisadas. Regenerar Drift en sesión 2, no editar `.g.dart` a mano.

Arranque debe detectar/migrar base reconocida antes de ejecutar cualquier reset.
Base desconocida se rechaza intacta, incluidos WAL/SHM. Error de migración revierte
y permite recuperación; no usar catch -> borrar. El reset de desarrollo queda
fuera del camino de datos persistentes de este alcance, en ambos modos.
Restore verifica hash, integridad/FKs y huella sobre copia de staging; migra y
revalida allí, conserva original. Solo entonces sustituye destino con procedimiento
recuperable (copia previa/renombrado y manejo de WAL con conexiones cerradas), sin
eliminar la única base válida antes de copiar. Segundo arranque y segundo restore
no duplican migraciones ni eventos.

Orden: respaldo consistente y ensayo aislado -> esquema/receptor NestJS y capacidad
-> clientes capaces de leer/conservar contrato, arranque/restore seguro en todas
las terminales -> reconciliar pendientes/versiones -> habilitar piloto -> ampliar.
Consolidación de variantes va después, con manifiesto y pasada de inventario
independientes según [[Estrategia de migracion de datos]]. Versiones mínimas
concretas se registran con los builds reales de sesiones 2–6. Reversión posterior
a uso de oferta mantiene esquema/datos y usa compensaciones de negocio; no bajar
a binarios que puedan resetear o borrar campos nuevos.

Sin respaldo real quedan pendientes: huella/versiones instaladas, candidatos,
barcodes/proveedores incompatibles, conteos/hashes de historia, saldos, WAL,
pendientes de cada terminal, tiempos y ensayo de restore. Esto no impide definir
contrato/fixtures; sí impide certificar actualización y consolidación de producción.

## Ejemplos de payload v2 para implementar

Estos JSON son fixtures de diseño, no contratos ya aceptados por HEAD. Todos
los UUID son ficticios. El producto de ejemplo no consume inventario. Los
eventos de producto 5 y 9 representan, respectivamente, captura del precio y
configuración al cobrar; deben existir en el fixture del test de integración.
La referencia de consumo es `[null]`. El costo permanece 1000.

Comando con intención durable (total previo 5000):

```json
{
  "operation_id": "00000000-0000-4000-8000-000000000001",
  "sale_id": "00000000-0000-4000-8000-000000000002",
  "pricing_mode": "offer",
  "expected_version": 3,
  "expected_draft_event_id": "00000000-0000-4000-8000-000000000006",
  "expected_total_minor": 5000
}
```

Evento local único, resultado absoluto; versión resultante 4. Cada before/after
es snapshot completo, no un parche. La revisión inicial va en el sobre y el
último evento esperado en payload. `operation_id` coincide con `event_id`.

```json
{
  "event_id": "00000000-0000-4000-8000-000000000001",
  "aggregate_type": "sale_draft",
  "aggregate_id": "00000000-0000-4000-8000-000000000002",
  "event_type": "tarifa_venta_borrador_cambiada",
  "device_id": "00000000-0000-4000-8000-000000000007",
  "user_id": "00000000-0000-4000-8000-000000000008",
  "base_version": 3,
  "base_server_sequence": null,
  "created_at_local": "2026-10-30T12:00:00-06:00",
  "delivery_status": "not_required",
  "payload": {
    "pricing_contract_version": 2,
    "expected_draft_event_id": "00000000-0000-4000-8000-000000000006",
    "before_pricing_mode": "normal",
    "after_pricing_mode": "offer",
    "before_total_minor": 5000,
    "after_total_minor": 4000,
    "lines": [
      {
        "sale_item_id": "00000000-0000-4000-8000-000000000003",
        "before": {
          "variant_id": "00000000-0000-4000-8000-000000000004",
          "consumption_configuration_key": "[null]",
          "product_name_snapshot": "Artículo por pieza",
          "variant_name_snapshot": null,
          "sale_mode_snapshot": "unit",
          "quantity": 2,
          "measured_quantity_atomic": null,
          "unit_price_minor": 2500,
          "standard_cost_minor_snapshot": 1000,
          "price_reference_quantity_atomic_snapshot": null,
          "sale_unit_code_snapshot": null,
          "sale_unit_symbol_snapshot": null,
          "sale_unit_atomic_factor_snapshot": null,
          "price_snapshot_version": 2,
          "normal_price_minor_snapshot": 2500,
          "offer_price_minor_snapshot": 2000,
          "effective_price_source": "normal",
          "price_selection": "inherit",
          "price_configuration_event_id": "00000000-0000-4000-8000-000000000005"
        },
        "after": {
          "variant_id": "00000000-0000-4000-8000-000000000004",
          "consumption_configuration_key": "[null]",
          "product_name_snapshot": "Artículo por pieza",
          "variant_name_snapshot": null,
          "sale_mode_snapshot": "unit",
          "quantity": 2,
          "measured_quantity_atomic": null,
          "unit_price_minor": 2000,
          "standard_cost_minor_snapshot": 1000,
          "price_reference_quantity_atomic_snapshot": null,
          "sale_unit_code_snapshot": null,
          "sale_unit_symbol_snapshot": null,
          "sale_unit_atomic_factor_snapshot": null,
          "price_snapshot_version": 2,
          "normal_price_minor_snapshot": 2500,
          "offer_price_minor_snapshot": 2000,
          "effective_price_source": "offer",
          "price_selection": "inherit",
          "price_configuration_event_id": "00000000-0000-4000-8000-000000000005"
        }
      }
    ]
  }
}
```

Extensión de payload `venta_confirmada`, conservando su sobre actual (aggregate
`sale`, base_version 1, sin base oficial). Aquí se muestra el payload completo
sin caja vinculada; cuando corresponde caja/cliente se agregan sus campos y
dependencias actuales sin alterarlos. No enviar eventos locales de borrador.

```json
{
  "pricing_contract_version": 2,
  "pricing_mode": "offer",
  "payment_id": "00000000-0000-4000-8000-000000000010",
  "payment_method": "cash",
  "currency": "MXN",
  "total_minor": 4000,
  "received_minor": 5000,
  "change_minor": 1000,
  "lines": [
    {
      "sale_item_id": "00000000-0000-4000-8000-000000000003",
      "product_id": "00000000-0000-4000-8000-000000000011",
      "configuration_event_id": "00000000-0000-4000-8000-000000000009",
      "snapshot": {
        "variant_id": "00000000-0000-4000-8000-000000000004",
        "consumption_configuration_key": "[null]",
        "product_name_snapshot": "Artículo por pieza",
        "variant_name_snapshot": null,
        "sale_mode_snapshot": "unit",
        "quantity": 2,
        "measured_quantity_atomic": null,
        "unit_price_minor": 2000,
        "standard_cost_minor_snapshot": 1000,
        "price_reference_quantity_atomic_snapshot": null,
        "sale_unit_code_snapshot": null,
        "sale_unit_symbol_snapshot": null,
        "sale_unit_atomic_factor_snapshot": null,
        "price_snapshot_version": 2,
        "normal_price_minor_snapshot": 2500,
        "offer_price_minor_snapshot": 2000,
        "effective_price_source": "offer",
        "price_selection": "inherit",
        "price_configuration_event_id": "00000000-0000-4000-8000-000000000005"
      },
      "consumption_mode": "none",
      "sale_unit_id": null,
      "consumptions": []
    }
  ],
  "dependency_event_ids": [
    "00000000-0000-4000-8000-000000000005",
    "00000000-0000-4000-8000-000000000009"
  ]
}
```

Producto: dentro de cada variante de `producto_creado` o de ambos estados de
`producto_actualizado`, conservar todos los campos actuales y añadir
`"offer_price_minor": 2000`; para retirar, `"offer_price_minor": null`.
Omitirlo en una intención parcial significa conservar; en un snapshot nuevo
completo es un error. El `base_event_id`, versión y secuencia existentes no
se sustituyen por la versión del contrato.
