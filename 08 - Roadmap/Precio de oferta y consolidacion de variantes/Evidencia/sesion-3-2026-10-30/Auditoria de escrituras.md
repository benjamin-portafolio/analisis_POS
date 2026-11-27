# Auditoría de escrituras de oferta — sesión 3

Se buscó en `lib/`, excluyendo generados: `ProductoCreadoVariante.create`,
`ProductoCreadoPayload.create/simple`, `ProductVariantsCompanion`,
`insertarVariante`, `actualizarVariante`, reconstrucción y respaldos. No se abrió
ninguna base de producción. Rutas relativas a Flutter.

| Ruta | Conservación y validación | Evidencia ejecutada |
|---|---|---|
| Alta de producto simple/avanzada | `crear_articulo_variante_command.dart` expresa CambioExplicito; alta nueva declara todas las ofertas, incluso null; normal/oferta/costo separados | `offer_catalog_test.dart`, pruebas anteriores de alta/formularios |
| Edición individual completa | `_actualizarArticulo` promueve solo ante intención explícita; `_buildVariantPayloads` relee por variant_id, conserva valor/presencia; factory revalida N1 | Alta/cambio/retirada, normal por debajo, no-op y copia de formulario; ambos modos |
| Formulario simple y alternancia avanzada | `ArticuloFormVarianteResult.copyWith` y construcción simple retienen intención y valor leído; no convierten vacío ajeno en retirada | `offer_editor_test.dart`, regresión de formularios existente |
| Asignación/reemplazo barcode | Copia `v.offerPriceMinor` y `v.knowsOfferPrice`; las demás variantes se reutilizan | Prueba local con oferta 12.34; suite barcode existente; conflicto HTTP en otra variante |
| Proveedores/precios informados | `_aplicarCambioComercial` conserva oferta al editar costo/pareja; `withKnownSuppliers` ya la copiaba en S2 | Prueba con proveedor real del fixture, precio informado 250, costo 300 y oferta 1500 |
| Recetas/seguimiento/mínimo | Normalización y builders conservan oferta por ID; `withKnownMinimumStock` S2 ya copia presencia y valor | Receta cambia de 1 a 2 solo en fixture, oferta permanece 1500; edición de mínimo conserva 1234; inventario intacto |
| Edición masiva y recepción | `CambioVarianteMasiva.oferta` y builder solo superponen intención explícita; entrada ausente no genera movimiento | Revisión, ejecución, resultado sin entradas, stock intacto; trigger SQL aborta UPDATE y revierte evento/undo/refs/proyección/diario; reintento mismo resultado |
| Diario/reanudación | `offer_minor` ausente=conservar, null=retirar, entero=establecer; IDs estables y bases originales | Reapertura real SQLite antes/después de aplicar; intención/resultado idénticos; no duplicación |
| CSV anterior de 10/12 columnas | Omisión conserva oferta en actualizaciones; alta queda sin oferta; IDs/pertenencia/variantes omitidas/base exigidos como antes | Importación real antigua con precio normal cambiado y oferta 1500 conservada; regresión de identidad y lotes |
| CSV nuevo de 14 columnas | Acción e importe explícitos; vacío no es cero/retirada; N1 valida también oferta conservada; revisión muestra antes/después | Matriz de 15 combinaciones válidas/contradictorias por modo, importación/retirada/no-op reales y C43 en disco |
| Otros importadores | Búsqueda de escritores no encontró otro importador de snapshots de producto fuera del servicio CSV/lotes; exportación PDF solo lee | Búsqueda y regresión completa; no se atribuye escritura a lectores |
| Snapshots/contratos tipados | S2 ya serializa oferta y presencia uniforme, compara estado y base y rechaza escritor antiguo | Pruebas S2 reejecutadas dentro de suite Flutter y 93 casos Nest/PostgreSQL |
| Aplicación de eventos / eco / replay | Handlers decodifican contratos tipados; store asigna `Value(offer)` explícito en actualización; no merge oculto de escritor viejo | HTTP con dos SQLite y terminal nueva, null conocido después de retirada, metadatos/versiones convergentes |
| Rechazo / conflictos / undo | Respaldo usa filas completas y `toCompanion(false)` para null; el evento base conserva conocimiento; cadenas se restauran inversamente y undo tardío respeta sucesor | Rechazo HTTP de before manipulado, cadena local, reapertura, oficial posterior y undo tardío; borrado antiguo rechazado restaura presencia/valor |
| DAO de producto | Escrituras auxiliares solo modifican active, trazabilidad, orden/nombre/vínculo transitorios; no incluyen oferta. Insert/update de valores completos solo pasan por el store | Inspección de todas las referencias a ProductVariantsCompanion; tests de proyección/undo, retirada y esquema |
| Caja y lectores de venta | `VariantePorCodigoBarras`/condiciones medidas y comandos de venta siguen usando normal; no se añadió selección de tarifa | Regresión de Caja; motor/snapshots de nuevas capturas comerciales quedan en S4 |
| Compatibilidad | Política local inyectada en DI y composición interna del diario; push comprueba capacidad antes de producto v2 | Capacidad por endpoint, persistencia offline, revocación y standalone sin lectura; HTTP con health filtrado y pendientes intactos |

Las comparaciones de fotos de tablas comprueban que editar solo oferta no cambia
costo, recursos, receta, balances ni movimientos. La prueba que edita receta o
mínimo lo hace únicamente para comprobar conservación de oferta en esa ruta,
sobre datos sintéticos. No consolida variantes ni traslada existencias.

No hay nuevo esquema, migración ni edición manual de `.g.dart` en S3. Se reutiliza
SQLite 9 y la recepción de S2. La inspección y los 93 casos pertinentes no
revelaron incompatibilidad que requiriera modificar NestJS. La UI nueva usa los
mismos comandos y conserva errores/bases; ningún widget escribe directo en Drift.
