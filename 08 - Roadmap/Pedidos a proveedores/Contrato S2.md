---
tipo: contrato_implementacion
actualizado: 2026-11-19
---

# Configuración de reposición — S2

Continúa [[Contrato S1]]. Solo configuración; no habilita eventos, pantallas,
sugerencias, pedidos, recepciones ni tickets de S3–S5. No añade estructura física:
SQLite continúa en v11 y PostgreSQL requiere la migración S1 antes del despliegue.

## Producto y conservación

Cada variante incorpora `SupplierReplenishmentPatch` en el contrato tipado:
omitir conserva; null explícito retira; UUID/entero establece. El objetivo admite
0..9007199254740991. Los snapshots de lectura acreditan ambos valores físicos,
incluso null. Los eventos históricos mantienen su ausencia; no se reescriben.
Una base explícita debe coincidir con el valor vigente. Un escritor legado que
omite los dos campos conserva los valores; no acredita una retirada.
Establecer un campo requiere su valor anterior explícito en `before` para undo.
Omitirlo en `after` conserva. Las bases de producto/evento/versión/secuencia
siguen siendo obligatorias; ninguna excepción de presencia relaja esas bases.

Crear: variante sin selección → relaciones cotizadas → selección. Actualizar:
si hay intención explícita de selección, retirarla dentro de la transacción →
reemplazar relaciones → instalar selección final. Sin esa intención, no se
permite retirar la pareja elegida. Un fallo revierte todo. Undo usa el mismo
orden y las filas originales; retirar una creación/variante optimista despeja
primero su selección. Las referencias históricas de ventas se conservan.

Objetivo y proveedor no modifican mínimo, precios, cotizaciones, balances,
movimientos ni claves de consumo. Desactivar seguimiento o pasar a receta
conserva la configuración dormida. Cambiar un objetivo numérico exige vínculo
directo y unidad válida; se puede retirarlo explícitamente sin seguimiento.
No se selecciona proveedor automáticamente. Cero y null son distintos.

## Captura pública y masiva

Editor: proveedor entre las relaciones del borrador, mostrando nombre y UUID;
objetivo en la unidad real, mediante `InventoryQuantityCodec`. Vacío retira;
cero configura. Advierte si objetivo < mínimo sin corregir ninguno.
Cerrar cancela el borrador. Cambiar otro dato conserva ambos campos.

Edición masiva: nueva tarea **Reposición** en el selector existente. Cada fila
permite conservar, establecer o retirar cada campo por separado; se revisa antes
de confirmar. La reserva y el diario serializan el patch junto con recurso/unidad
del objetivo. Recuperar/reintentar mantiene la identidad y la intención; no
adopta silenciosamente un recurso o unidad nuevos. Variantes omitidas y parejas
alternativas se conservan. Los campos comerciales y la recepción compacta
mantienen sus recorridos anteriores.

## CSV versión 2

Actualización de la plantilla pública: el catálogo y la plantilla ahora exportan
16 columnas simplificadas, con proveedor por nombre y objetivo en magnitud de la
unidad de inventario; vacío conserva y `RETIRAR` retira. Se conserva retiro de
variantes. El formato se reconoce por su encabezado completo, sin `version_csv`
visible. Las reglas de v2 siguientes permanecen como contrato histórico de
lectura, junto a los demás formatos anteriores. Especificación y pruebas:
`pos_flutter/docs/testing/csv_simplificado_verificacion.md`.

El catálogo y plantilla de S2 exportaban 22 columnas: las 16 del contrato con
retiro de variantes/recurso, más las seis siguientes. Se admiten sin cambio los
formatos anteriores de 10, 12, 14 y 16 columnas, incluida `accion_oferta` legada.

| Columna | Regla |
|---|---|
| `version_csv` | `2`, obligatoria en cada fila del formato nuevo |
| `current_supplier_id` | UUID v4 del proveedor, nunca nombre |
| `accion_proveedor_actual` | Vacío/`conservar`: valor vacío; `establecer`: UUID; `retirar`: valor vacío |
| `target_stock_atomic` | Entero atómico seguro >=0, sin decimales; 0 válido |
| `unidad_objetivo_id` | UUID exacto de la unidad del recurso al establecer objetivo; no convierte unidades |
| `accion_objetivo` | Vacío/`conservar`: valor vacío; `establecer`: entero; `retirar`: valor vacío |

La representación atómica del CSV es deliberada y figura en su encabezado e
instrucciones. Ejemplos: 7 piezas = 7 + UUID de pieza; 1.5 kg = 1500 + UUID de kg;
0 kg = 0 + UUID de kg. No escribir `1.5` en `target_stock_atomic`.
[[Ejemplo CSV v2.csv]] contiene tres ejemplos de edición; sustituir los IDs y
datos comerciales por los del catálogo exportado. El proveedor del primer caso
debe estar previamente asociado. La plantilla pública sí contiene altas
importables sin depender de esos UUID de ejemplo.
El parser acredita cantidad/unidad mediante el codec, y el comando vuelve a
validar la unidad y base antes de escribir. La revisión muestra magnitudes con
su unidad, no un saldo a fijar.

Seleccionar exige pareja variante/proveedor existente con precio y fecha válidos.
El CSV no crea parejas ni inventa cotizaciones. Configurar valores nuevos exige
variante existente: usar primero el editor de proveedores si falta la relación.
Las altas anteriores siguen disponibles. Un objetivo dormido exportado sin
recurso solo puede reimportarse con el mismo valor y unidad vacía; para cambiar
su magnitud se debe recuperar seguimiento. Las filas omitidas no se modifican.
La plantilla usa acciones conservar y trae ejemplos válidos; el archivo de
notas explica cada columna y las reglas de retirada/recurso.

## Sincronización y recuperación

El receptor anuncia `supplier_replenishment_v1`. La captura pública en
server_sync exige capacidad observada del endpoint; push vuelve a comprobarla
antes de enviar valores configurados o retiradas de una configuración anterior.
Un servidor antiguo conserva los eventos pendientes. Esta comprobación reutiliza
el health y almacenamiento de capacidades existentes; no inicia red al capturar.
Standalone omite toda consulta de capacidades, usa not_required y no persiste
refs. Los comandos declaran/validan refs en ambos modos.

Preflight escaso con productos que dependen de proveedores pide pull completo
ordenado antes de aplicar; no presupone que el proveedor exista localmente.
La recuperación lógica reconoce las columnas nuevas, valida su procedencia
contra la historia tipada y conserva valores por escritores legados intermedios.
Publicación PostgreSQL, bootstrap SQLite y sustitución de origen difieren la
selección hasta instalar las parejas, dentro de la transacción. Se conservan
paquetes legados sin ambas columnas. Los documentos supplier_* siguen bloqueados
hasta tener los validadores de sesiones posteriores.

Ver [[Evidencia/sesion-2-2026-11-19/README]] para comandos, resultados y límites.
