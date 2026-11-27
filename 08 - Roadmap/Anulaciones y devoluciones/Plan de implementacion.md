---
tipo: plan_implementacion
estado: completado_habilitado_con_fallos_previos_ajenos
revision: 3
actualizado: 2026-10-29
---

# Anulaciones por error y devoluciones desde Hoy

Sesiones 1–5 completadas. A01–A30/S01–S20 acreditados automáticamente y ambos
modos habilitados con controles reales de compatibilidad. Suite Flutter global:
2983 aprobadas/27 omitidas/3 fallos previos ajenos; no se declara verde.
[Evidencia final](Evidencia/sesion-5-2026-10-29/Verificacion.md). Sin despliegue;
impresión, banco, compartir real y tablet física no certificados.

## Objetivo

Agregar a cada venta de Hoy las acciones «Anular por error» y «Registrar
devolución». Conservar venta, ticket y eventos originales y registrar documentos
compensatorios que actualicen existencias, caja, cuenta del cliente e informes.
El resultado debe sobrevivir al reinicio y los reintentos sin duplicar efectos.

Lecturas canónicas de este plan:

- [[08 - Roadmap/Anulaciones y devoluciones/Contrato funcional|Contrato funcional y reglas propuestas]].
- [[08 - Roadmap/Anulaciones y devoluciones/Matriz de aceptacion|Matriz A01–A30 y S01–S20]].
- [[08 - Roadmap/Anulaciones y devoluciones/Estado y continuidad|Estado y continuidad]].

## Alcance y modalidad de entrega

El alcance completo incluye **standalone y server_sync**, en Flutter y NestJS,
con cinco sesiones secuenciales. La revisión 3 agrupa las diez sesiones de la
revisión 2 sin reducir alcance, pruebas ni criterios de aceptación. La sesión 1
conserva su alcance y entregables; no repetir trabajo ya verificado al retomarla.

| Sesión vigente | Contenido | Equivalencia con revisión 2 |
| --- | --- | --- |
| 1. Contratos, reglas y fixtures | Contratos comunes de ambos modos | 1 |
| 2. Persistencia y operaciones locales | SQLite, lectura, anulación y devoluciones | 2–4 |
| 3. Servidor y sincronización | PostgreSQL, NestJS y entrega Flutter | 7–8 |
| 4. Interfaz e incidencias | Hoy, formularios, comprobantes, informes y conciliación | 5 y 9 |
| 5. Verificación integral | Pruebas locales/distribuidas y habilitación | 6 y 10 |

La compuerta temporal se mantuvo durante las sesiones 1–4 y se retiró en sesión
5 después de acreditar integración, conflictos y conciliación. Las acciones
funcionan offline en ambos modos: server_sync exige capacidad compatible
previamente conocida por endpoint y conserva pending/refs hasta aceptación;
standalone conserva not_required y no produce referencias ni actividad remota.
Los detalles siguientes conservan el orden y criterios del plan implementado.

Consultar también [[08 - Roadmap/Anulaciones y devoluciones/Modo servidor|diseño y sesiones del modo servidor]].

Incluye efectivo, transferencia y crédito; productos por pieza y medidos;
devoluciones parciales sucesivas; ticket de operación; Hoy e informes de ventas,
beneficio, caja y cuenta del cliente afectados. Desde Hoy solo se seleccionan
ventas del día, pero los servicios y documentos admiten una venta anterior
consultada por los accesos existentes. No crear un historial general nuevo.

Sin borrado físico de ventas, edición de tickets originales, autorización por
roles nueva, pagos bancarios automáticos, intercambio de productos, devolución
de saldos a favor de crédito ni anulación de devoluciones en esta revisión.
Si hay una corrección posterior no soportada, mostrar el límite; no borrar eventos.

## Base comprobada en código el 2026-10-28

| Punto | Implicación para implementar |
| --- | --- |
| `TodaySalesScreen` observa `ConfirmedSaleRepository` y abre `SaleReceiptScreen` | Agregar menú por venta y reutilizar detalle/ticket |
| `SaleStatus` contiene borrador, descartada y confirmada | Descartada corresponde al borrador; no reutilizarla para una anulación cobrada |
| `ConfirmedSaleRepositoryImpl` reconstruye documentos desde `venta_confirmada` | Cambiar la lectura para combinar documento original y ajustes; cambiar solo `sales.status` no actualizaría Hoy |
| `VentaCommandService` congela importes, consumo directo/receta y movimientos | Compensar el snapshot histórico, sin usar precios o recetas actuales |
| `DriftConfirmedSaleStore` escribe venta, pago/deuda y consumos | Los ajustes necesitan atomicidad equivalente sobre todas sus proyecciones |
| `InventoryMovements` conserva originales y admite vínculo de reversión | Revisar constraints para soportar parciales sin permitir compensaciones excesivas |
| `CashMovements` exige exactamente uno de tres orígenes existentes | Incorporar origen de ajuste/reembolso sin inventar un segundo pago de venta |
| `DriftCustomerCreditStore.rebuild` deriva asignaciones FIFO de cargos y abonos | Incorporar reducciones del cargo sin editar la deuda original ni fabricar abonos |
| `SalesReportsCalculator` suma solo confirmaciones originales | Adaptar ventas, métodos y beneficio a ajustes, con una regla temporal común |
| `DriftLocalEventStore` convierte familias desconocidas a pending en server_sync | Bloquear temporalmente hasta integrar receptor y entrega; luego usar pending normal en server_sync |

En NestJS se inspeccionaron `VentaEventHandler`, `SyncService`,
`CustomerCreditProjector`, `CashOperationPayload` y entidades de venta/caja.
Venta serializa por sale_id con advisory lock; crédito bloquea primero la
cuenta; preflight consulta EventRefEntity; caja envuelve la operación origen.
Los nuevos handlers deben respetar estas rutas y orden de locks. El plan de
servidor detalla los cambios. Estas observaciones no equivalen a pruebas de las
funcionalidades nuevas.

## Sesiones de implementación

### 1. Contratos, reglas y fixtures

Leer AGENTS del proyecto y las guías `docs/architecture/offline_feature_flow.md`
y `docs/templates/new_offline_feature_checklist.md`. Revalidar working tree y
conservar cambios previos. Convertir las reglas propuestas del contrato en
payloads tipados Dart/TypeScript, comandos, modelos de lectura y fixtures
compartidos calculados a mano. Fijar desde aquí las bases, dependencias y
resultados de entrega del modo servidor descritos en Modo servidor.md.

Definir identidad estable de operación/evento, versión esperada por venta,
dependencia de confirmación y ajuste anterior, referencias completas y tipos de
movimientos. Proponer `venta_anulada` y `devolucion_venta_registrada`, con una
historia de ajustes serializada por venta. Fijar fecha de negocio y reglas de
redondeo, receta, crédito, dinero no recibido y caja cerrada antes de handlers.

Entregable: contrato técnico y fixtures de anulación, retorno parcial medido,
receta, crédito con abonos y operación después del corte. Pruebas de contratos y
cálculos. Ninguna acción visible habilitada todavía.

### 2. Persistencia y operaciones locales

#### A. Esquema, persistencia y lectura conjunta

Crear cabecera y líneas de ajustes con identidad, tipo, venta origen, fecha,
motivo, autor/dispositivo, importes y cantidades; destino de mercancía y
liquidación; trazabilidad a pago, crédito, movimientos originales y eventos.
Agregar las relaciones necesarias para caja y crédito. Usar `CommonFields`
cuando corresponda; documentar excepciones de libros inmutables.

Preparar DAOs, puertos de proyección, repositorios reactivos, registro y DI.
Proyectar estado comercial derivado (vigente, anulada, devolución parcial/total),
manteniendo entrega/conflicto separados. Garantizar unicidad por operación y
una sola anulación por venta; controlar acumulados parciales en transacción.

Mantener `schemaVersion`, actualizar detección de esquema y
`_resetDatabaseOnStartup` según AGENTS; no resetear una base de uso para probar.
Regenerar Drift. Verificar esquema, lectura reactiva, rollback e idempotencia
con SQLite temporal. Los comandos siguen sin exponerse a usuarios.

Punto de verificación 2A: esquema regenerado y lectura/rollback/idempotencia
comprobados antes de pasar a los comandos.

#### B. Anulación integral por error

Implementar comando, handler idempotente y transacción de anulación. Releer
confirmación, estado y revisión esperada. Revertir consumos exactos, registrar
compensación del cobro o reducción del crédito y conservar originales. La
compensación de caja pertenece a la sesión abierta actual, sin reabrir cortes.

Rechazar venta inexistente, borrador, previamente anulada o con devoluciones.
Un reintento idéntico devuelve el resultado existente antes de validar bases
antiguas; mismo ID con otro contenido se rechaza. Incluir bloqueo de modo en el
servicio y pruebas de fallos entre escrituras. Entregable: flujo invocable por
servicio con efectos coherentes, A01–A07 y casos transversales aplicables.

Punto de verificación 2B: anulación completa con pruebas focalizadas aprobadas.

#### C. Devolución parcial y total

Implementar selección de líneas/cantidades pendientes y liquidación. Usar
centavos y cantidades atómicas; importe acumulado proporcional y diferencia
para que devolver todo cierre exactamente el total original. El mismo criterio
limita la restitución de consumos históricos cuando sea admisible.

Soportar varias devoluciones con nuevos IDs, revisión esperada y límites
acumulados. Reingresar solo existencias recuperables; registrar mercancía no
reintegrable sin un descuento adicional si ya salió en la venta. Aplicar la
política de recetas y crédito del contrato. Validar A08–A17 y transversales.
Entregable: comandos atómicos sin duplicados ni sobredevoluciones.

Punto de verificación 2C: A01–A17 y transversales aplicables, con servicios
locales completos antes de iniciar la integración del servidor.

### 3. Servidor y sincronización

Ejecutar en orden los bloques 3A y 3B de
[[08 - Roadmap/Anulaciones y devoluciones/Modo servidor|Modo servidor]]:

- 3A: migraciones PostgreSQL, entidades, receptor NestJS, locks por venta/cuenta,
  caja y FIFO. Salida: pruebas reales de persistencia, rollback y carreras.
- 3B: referencias, dependencias, preflight/push/pull, ACK/eco y reconstrucción
  Flutter. Salida: dos clientes convergen en operaciones aceptadas sin duplicados.

Preparar los contratos y puertos para incidencias que consume la sesión 4.
El flujo de conciliación y su interfaz se completan en esa sesión; no habilitar
para usuarios una sincronización que todavía carece de ese recorrido.

### 4. Interfaz e incidencias

#### A. Hoy, formularios, tickets e informes

Agregar menú ⋮ en cada venta y las mismas acciones en su detalle cuando sea
accesible. Formularios separados por responsabilidad; no concentrar todo en
`TodaySalesScreen`. Mostrar consecuencias antes de confirmar: mercancía,
importe, caja, ajuste de deuda y eventual saldo a favor. Motivo obligatorio.

Bloquear doble toque, conservar captura tras error y navegar al comprobante
solo después del commit. Mostrar historial y distintivos sin ocultar ventas.
Conservar recibo original; generar documento de anulación/devolución vinculado,
reutilizando impresión/compartir existentes cuando estén disponibles.

Actualizar Hoy, filtros por método, informes de ventas/beneficio, cuenta del
cliente y caja con fuentes comunes. Mostrar ajustes del día aunque la venta
original sea anterior, sin agregar esas ventas al conteo de ventas de hoy.
Verificar UI, fechas, reinicio y navegación; A18–A24.

Punto de verificación 4A: recorrido visual local completo y cálculos de informes
coherentes, con A18–A24 y regresiones focalizadas aplicables.

#### B. Conflictos y conciliación explícita

Ejecutar el bloque 4B de
[[08 - Roadmap/Anulaciones y devoluciones/Modo servidor|Modo servidor]].
Conservar efectos reales y evidencia, separar estado oficial de incidencias y
completar consulta/resolución explícita con contrato, persistencia, receptor y UI.
Salida: ganador oficial visible, perdedor auditable y conciliación idempotente,
sin reembolso/reingreso automático ni alteración de cortes cerrados. Verificar
S16–S17 y propagación a dependientes antes de pasar a aceptación integral.

### 5. Verificación integral y habilitación

#### A. Verificación local

Ejecutar matriz completa con SQLite real temporal; inyección de fallo y
reintentos, venta/ajuste antes y después de medianoche, catálogo desactivado o
cambiado, reinicio, respaldo/restauración y regresiones de cobrar, abonos,
cotizaciones, recetas, granel y cierre de caja. Inspeccionar UI en tablet o
emulación con ancho de tablet. Pruebas físicas de impresión se registran aparte
si se exige certificarlas; generar PNG no acredita impresora física.

Después de cambios funcionales ejecutar `dart analyze` y `flutter test` según
AGENTS; después de esquema `dart run build_runner build`. Registrar resultado,
fallos previos separados, plataforma, comandos y evidencia por caso. Limpiar
imports, helpers y estructuras sin uso. No declarar cierre con errores propios
sin resolver ni convertir comprobaciones parciales en pruebas completas.

#### B. Verificación distribuida y habilitación

Ejecutar el bloque 5B de
[[08 - Roadmap/Anulaciones y devoluciones/Modo servidor|Modo servidor]] con HTTP
real, dos SQLite independientes y PostgreSQL aislado. Comprobar compatibilidad,
concurrencia, incidencias/resoluciones, reinicio, restore y replay.

Cierre requerido: A01–A30 y S01–S20 verificados, con evidencia y límites reales.
Retirar el bloqueo temporal de server_sync solo después de esos resultados y
verificar las acciones desde UI en ambos modos. Standalone conserva
not_required, sin event_refs ni servicios remotos. No convertir historial
standalone en pendientes al cambiar de modo.

## Continuidad dentro de una sesión

Cada bloque conserva sus pruebas y criterio de salida. Si una sesión necesita
más de una conversación, registrar el bloque alcanzado (por ejemplo, 2B o 3A),
los resultados obtenidos y el siguiente paso concreto. Reanudar desde allí sin
repetir trabajo acreditado ni marcar la sesión completa antes de cerrar todos
sus bloques. Agrupar sesiones no elimina verificaciones intermedias.

## Prompt de reanudación

```text
Implementa la siguiente sesión pendiente del plan revisión 3 de Anulaciones y
devoluciones. Flutter: /Users/benjamin/Projects/POS/pos_flutter.
NestJS: /Users/benjamin/Library/CloudStorage/GoogleDrive-benjamin94833@gmail.com/My Drive/Projects/POS/pos-nest.
Documentación:
/Users/benjamin/Library/CloudStorage/GoogleDrive-benjamin94833@gmail.com/My Drive/Projects/POS/analisis /08 - Roadmap/Anulaciones y devoluciones/
Lee Plan de implementacion.md, Contrato funcional.md, Matriz de aceptacion.md,
Estado y continuidad.md, Modo servidor.md, AGENTS y guías offline de los proyectos. Conserva cambios
existentes. Implementa la sesión en orden y registra pruebas y siguiente paso.
Alcance completo standalone y server_sync, sesiones 1–5. Mantener el bloqueo
temporal de server_sync hasta cerrar integración y verificación distribuida. Conservar originales, atomicidad, IDs estables,
redondeos históricos, crédito FIFO y cortes inmutables. No habilitar UI parcial.
```
