---
tipo: plan_implementacion
estado: contrato_cerrado_sesion_1
actualizado: 2026-10-31
---

# Precio de oferta por variante

## Estado de implementación — 2026-10-31

S2–S5 implementadas; S6 verificó regresión integral automatizada, conservación con
fixtures, nueve HTTP reales de ensayo y revisión visual. **Piloto pendiente**:
usuario no dispone aún de datos ni dispositivos de producción; faltan respaldo,
esquema/versiones instalados, hardware y release inmutable. 3249 Flutter aprobadas/
27 omitidas y 812 Nest/PostgreSQL aprobadas no sustituyen esas puertas.
Véanse [[Estado y continuidad]], [[Matriz de aceptacion]],
[[Evidencia/sesion-6-2026-10-31/Verificacion sesion 6]] y
[[Procedimiento de despliegue piloto y recuperacion]]. No se desplegó ni consolidó.
Prevalece el contrato cerrado sobre las propuestas históricas siguientes.

## Resultado de sesión 1

Diseño contrastado de nuevo con Flutter/NestJS el 2026-10-30. El detalle
implementable está en [[Contrato funcional y de eventos]], los resultados
esperados en [[Matriz de aceptacion]] y los archivos/dependencias en
[[Mapa de cambios y dependencias]]. Esos documentos precisan las propuestas de
este plan. El usuario aceptó explícitamente N1–N4 el 2026-10-30 y se
incorporaron al contrato y matriz. Sesión 1 cerrada. Véase
[[Estado y continuidad]] antes de iniciar sesión 2.

El botón genera un evento local de borrador; la confirmación remota transporta
snapshots y referencias históricas independientes de precio y consumo. La
compatibilidad elegida impide retroceder el conocimiento de oferta en snapshots
completos y rechaza escritores antiguos sobre bases que ya conocen el campo.
No se implementó funcionalidad ni se abrió una base real.

## Alcance y decisiones

Se solicita un precio de oferta opcional por variante, un botón en Caja para
aplicarlo a toda la venta y una migración del catálogo que actualmente representa
dos precios como dos variantes con recetas sobre el mismo recurso.
El usuario confirmó que producción opera en `server_sync`.

Este documento es un plan sustentado en lectura de código. No implementa la
funcionalidad ni certifica su funcionamiento. La migración de registros se
describe en [[Estrategia de migracion de datos]].

Para ejecutarlo en otras conversaciones, seguir [[Guia de sesiones]] y mantener
[[Estado y continuidad]] actualizado al terminar cada sesión.

**Aclaración del modelo actual:** `standard_cost_minor` es costo estándar;
`sale_price_minor` es precio de venta. La oferta será un tercer importe, pero
el segundo precio de venta. No cambiar el costo por activar una oferta.

El usuario confirmó que el botón debe afectar toda la venta abierta y los
productos agregados después; sin oferta configurada se conserva precio normal.
También confirmó N1–N4: oferta <= normal, confirmación del recálculo con líneas,
restauración del normal capturado y conservación de cantidad física.

## Contrato de catálogo

| Campo | Significado |
|---|---|
| `sale_price_minor` | Precio normal, obligatorio, positivo |
| `standard_cost_minor` | Costo estándar opcional; cero es costo conocido |
| `offer_price_minor` | Precio de oferta opcional, entero positivo en unidad monetaria menor |

`null` significa sin oferta; no equivale a cero. Usar el mismo rango seguro
de importes actual: hasta 9007199254740991, con validación adicional de totales.
Para venta medida, normal y oferta corresponden a la misma cantidad de
referencia y unidad. Mantener los cálculos enteros y el redondeo actual.

Regla confirmada N1: oferta menor o igual al precio normal. Validarla en
comandos, receptores y restricciones de datos, incluida la edición posterior
del precio normal.

El editor de variante permitirá establecer, cambiar y quitar oferta. La edición
masiva debe distinguir conservar / establecer importe / retirar explícitamente.
CSV, formularios existentes y comandos antiguos no deben vaciarla por omisión.
Revisar todas las rutas de escritura de snapshots completos de producto,
incluidas asignación de barcode y edición de proveedores.

## Comportamiento acordado en Caja

1. Botón «Precio de oferta» por venta abierta, con estado visible y persistido.
   Inicia desactivado en una venta nueva; cambiar de pestaña recupera el estado
   de esa venta, sin contaminar otras ventas o terminales.
2. Activarlo aplica oferta a las líneas elegibles ya capturadas y a las nuevas.
   Sin oferta configurada se conserva normal y se muestra esa condición. No
   modificar los precios del catálogo al pulsar el botón.
3. Presentar cuántas líneas cambian y el nuevo total antes de aceptar el cambio
   sobre una venta con líneas, tanto al activar como al desactivar. En venta
   vacía el cambio es inmediato. Cobro y cambio de tarifa compiten usando la
   misma revisión esperada del borrador: solo uno puede ganar.
4. Desactivarlo restaura la alternativa normal capturada para esas líneas;
   no consulta silenciosamente un precio normal más reciente. Una actualización
   deliberada de precios del borrador debe ser una acción aparte.
5. Cada línea captura precio normal y oferta conocidos, precio efectivamente
   aplicado y origen efectivo (`normal`, `offer`; legado `unknown` cuando no
   sea demostrable). Guardar también la elección heredada de la venta para
   que un producto sin oferta no quede marcado falsamente como vendido en oferta.
6. Cambios posteriores de catálogo no reescriben ventas ni borradores en forma
   silenciosa. Al agregar otra unidad, agrupar solo si coinciden las condiciones
   capturadas; precios, origen o versiones distintos pueden requerir otra línea.
7. Para venta medida capturada por importe, activar oferta conserva la cantidad
   física y recalcula el importe; mostrar el efecto. No aumentar automáticamente
   el peso para conservar el importe original. Cantidades nuevas calculadas por
   importe sí usarán el precio efectivo y sus condiciones esperadas.
8. Una venta confirmada, sus pagos, ticket histórico y devoluciones conservan
   el precio realmente cobrado. Una devolución usa la línea original y nunca
   el precio de oferta vigente al devolver.

Dejar preparada la selección por línea: elección `inherit | normal | offer`,
con `inherit` como comportamiento del botón global. La interfaz de excepciones
por producto queda para una segunda entrega. Resolver entonces si una
selección forzada sin oferta se rechaza o vuelve a normal; no habilitarla ahora.

## Eventos, compatibilidad y sincronización

- Extender contratos tipados de producto creado/actualizado, snapshots
  `before/after`, comparación de bases, proyecciones, repositorios, restauración
  de conflictos y validadores. El campo participa en concurrencia del producto.
- Diferenciar campo ausente por cliente antiguo de `null` explícito. Lectura
  histórica ausente: sin oferta conocida en ese evento; escritura antigua:
  no puede borrar una oferta que no sabe representar. Versionar contrato o
  bloquear versiones antiguas escritoras después de habilitar oferta; la
  estrategia exacta debe cerrarse y probarse antes de desplegar.
- Actualizar receptores y consumidores de ventas para transportar los snapshots
  nuevos y el origen de tarifa; no deducirlo solo de igualdad de importes.
  Para líneas históricas sin ese dato usar `unknown`, sin reescribir eventos.
- Introducir un comando de cambio de tarifa del borrador con revisión esperada.
  Persistir elección y cambio de todas las líneas en una transacción y una
  unidad de aplicación idempotente. Diseñar el contrato según el flujo actual
  de borradores; evitar una secuencia de cambios por línea que pueda quedar
  aplicada a medias tras cierre o fallo. No extender sincronización de borradores
  a otras terminales si el flujo vigente no la contempla.
- Mantener declaraciones/validación de `LocalEventRef` en ambos modos. Solo
  `server_sync` persiste `event_refs`; `standalone` aplica eventos con
  `delivery_status = not_required`, sin push/pull/preflight/health/WebSocket.
- El servidor actualmente valida el consumo de venta contra el evento histórico
  de configuración. Conservar ese comportamiento; definir cómo se vinculan las
  condiciones de precio capturadas si su versión difiere de la configuración de
  consumo al confirmar. No agregar una comparación ingenua con precio vigente.

## Esquema de producción y despliegue

La política de desarrollo permite recrear SQLite por incompatibilidad. En este
trabajo el usuario pide conservar producción; por tanto el plan requiere una
vía explícita de actualización no destructiva, que prevalece para este alcance.

1. Inspeccionar esquema y versión reales del respaldo antes de fijar el camino
   de actualización. HEAD de Flutter declara `schemaVersion = 8`, pero el código
   también comprueba columnas, tablas e índices; la versión sola no basta.
2. Preparar migración aditiva de SQLite y PostgreSQL con oferta inicialmente
   `null`, más campos de borrador/snapshots necesarios. Preservar UUID, eventos,
   saldos, pagos, configuración, secuencias y metadatos de sincronización.
3. Coordinar migración con comprobación de arranque, política de reset y restore:
   una base antigua reconocida se migra; una desconocida falla conservando el
   archivo. Nunca pasar por eliminación de base en producción.
4. Desplegar esquema/receptor compatible del servidor antes de habilitar clientes
   que escriban oferta. Actualizar todas las terminales escritoras. Ensayar pull
   desde cero, replay histórico y conflicto con lectores/escritores antiguos.
5. Habilitar oferta en un piloto, verificar cobros y restauración de respaldo;
   después ejecutar la consolidación del catálogo por lotes.

## Fases implementables

| Fase | Resultado y condición de salida |
|---|---|
| 1. Contrato | Resolver reglas de oferta, botón, snapshots, legado y versiones mínimas; fixtures comunes |
| 2. Actualización segura | Ensayo sobre copia real, migraciones aditivas, arranque y restore sin pérdida |
| 3. Catálogo | Modelo, comandos, eventos, Drift, NestJS, conflictos, edición individual/masiva y CSV compatibles |
| 4. Caja | Tarifa persistida por venta, botón global, snapshots y cobro consistente |
| 5. Regresión | Matriz de abajo y evidencia en copia/entorno de ensayo; piloto antes de migración masiva |
| Posterior | Selector por línea/producto; no es requisito para consolidar los duplicados actuales |

## Matriz mínima de aceptación

| Caso | Resultado esperado |
|---|---|
| Oferta ausente, cero, negativa, fuera de rango | Ausente válido; otros rechazados sin escritura parcial |
| Oferta y costo cero conocido | Oferta positiva; costo cero permanece cero |
| Activar/desactivar con mezcla de elegibles | Precio efectivo y total correctos; reversibilidad de tarifa |
| Reinicio, pestañas y venta nueva | Estado recuperado por venta; nueva venta inicia normal |
| Fallo/reintento durante cambio global | Todo o nada; reintento no duplica ni deja líneas mezcladas |
| Cobro concurrente al botón | Revisión esperada evita cobrar total anterior con líneas nuevas |
| Mismo producto normal/oferta | No se mezcla si difieren condiciones efectivas o procedencia |
| Peso/importe, HID, cámara, búsqueda y edición | Usan precio efectivo; cantidad y redondeo coherentes |
| Cambio de catálogo con borrador abierto | Conserva condiciones capturadas; revisión explícita cuando corresponda |
| Ticket, reportes, margen, crédito, transferencia y efectivo | Total cobrado y costo histórico conservados |
| Devolución de venta antigua y venta con oferta | Importe y recurso originales, sin consultar tarifa actual |
| Conflicto de producto y cliente antiguo | Restauración incluye oferta; omisión no la borra |
| Backup antiguo reconocido y esquema desconocido | Migración segura o rechazo conservando archivo, nunca reset |
| `server_sync` y regresión `standalone` | Convergencia remota y reglas de referencias por modo |

Ejecutar generación Drift, `dart analyze`, `flutter test` y pruebas pertinentes
NestJS/PostgreSQL durante implementación. En esta planificación no se ejecutaron.

## Código revisado el 2026-10-30

Flutter HEAD `58c188a`; NestJS HEAD `ff2de14`. Son referencias de HEAD; volver
a inspeccionar el árbol al implementar y cotejar versión instalada en producción.

Rutas relativas a `/Users/benjamin/Projects/POS/pos_flutter`:

- `lib/data/local/drift/tables/product_variants.dart`: precio normal, costo y enlace directo único.
- `lib/data/local/drift/tables/sale_items.dart` y `lib/application/sync/payloads/sale_item_snapshot.dart`: snapshots y agrupación por condiciones.
- `lib/application/commands/ventas/venta_borrador_command_service.dart`: captura normal y conversión por importe.
- `lib/application/commands/ventas/venta_command_service.dart`: confirmación, revisión y consumo histórico.
- `lib/application/sync/payloads/producto_creado_payload.dart` y `producto_actualizado_payload.dart`: contratos y comparación de bases.
- `lib/application/edicion_masiva/operacion_edicion_masiva.dart` y `lib/application/import/articulo_csv_contract.dart`: formatos que requieren extensión.
- `lib/data/local/drift/app_database.dart`, `current_database_schema.dart`, `development_database_reset.dart`: versión y política de compatibilidad.

Rutas relativas al proyecto `pos-nest` indicado en AGENTS.md:

- `src/entities/product-variant.entity.ts`: campos y restricciones actuales.
- `src/sync/producto-event.handler.ts`: actualización del agregado y conservación de variantes retiradas.
- `src/sync/venta-event.handler.ts`: validación contra configuración histórica.


## Avance de sesión 4 — 2026-10-31

Motor del borrador, captura v2, cambio global y cobro/historial verificados en ensayo.
Véase [[Evidencia/sesion-4-2026-10-31/Verificacion sesion 4]] y [[Estado y continuidad]].
El botón/preview visual pertenece a S5. No se habilitó producción ni consolidación;
las puertas de respaldo/versiones reales/hardware/piloto permanecen posteriores.
