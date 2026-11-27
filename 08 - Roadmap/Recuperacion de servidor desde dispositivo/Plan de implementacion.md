---
tipo: plan_implementacion
estado: s6_aislada_verificada_cierre_operativo_incompleto
actualizado: 2026-11-10
---

# Recuperación de servidor desde dispositivo

## Estado de ejecución al 2026-11-10

S6 ejecutada con fixtures: [[Informe S6]], [[Matriz de aceptacion S6]],
[[Guia operativa S6]] y [[Estado y continuidad]]. El núcleo y ensayo A/B/C por arnés
están verificados; quedan alta operativa instalada de C, subcasos R05/R35 y
aprovisionamiento inicial de negocio. R37/datos reales pendiente. No se declara
funcionalidad completa ni recuperación productiva. [[Cierre tecnico S4-S5]] y las
secciones parciales inferiores conservan sus fotografías históricas.

## Objetivo y alcance

Recuperar un servidor vacío a partir de los datos disponibles en un dispositivo
Flutter previamente sincronizado en `server_sync`. El mismo recorrido permite
crear un entorno de pruebas con una copia de esos datos. La entrada propuesta
es «Recuperar servidor desde este dispositivo» en la configuración de inicio.

Este documento es un plan, no una implementación ni un contrato ya aprobado.
Ejecutar en seis sesiones consecutivas; pueden agruparse en una conversación
larga si se mantienen las salidas y verificaciones de cada sesión.
Continuidad: [[Guia de sesiones]] y [[Estado y continuidad]].

Primera versión propuesta:

- Un servidor destino vacío y un dispositivo de origen por recuperación.
- Captura consistente e inmutable del origen; la exportación no cambia eventos
  a `pending` ni modifica la base original.
- Recuperación explícita con validación, carga por lotes, reintentos y publicación
  atómica del resultado validado.
- Conservación de identidades de negocio y trazabilidad del rescate.
- Verificación desde una instalación vacía y operación posterior de sincronización.
- Informe de cobertura y exclusiones; no prometer equivalencia con producción.

Fuera de esta versión: respaldos periódicos PostgreSQL, descarga de esos
respaldos, mezcla de varios dispositivos, importación a un servidor con datos,
conversión de `standalone` y reconciliación automática de dispositivos antiguos
con pendientes. No borrar ni marcar entregados esos pendientes.

## Hechos observados en el código al preparar el plan

Referencias Flutter: `/Users/benjamin/Projects/POS/pos_flutter`.
Referencias NestJS: `/Users/benjamin/Library/CloudStorage/GoogleDrive-benjamin94833@gmail.com/My Drive/Projects/POS/pos-nest`.

| Referencia | Implicación |
| --- | --- |
| `src/sync/sync.service.ts`, `getLatestServerSequence` | Health calcula el máximo de eventos `SYNCED`; 0 no descarta eventos rechazados, conflictos o proyecciones existentes. |
| `lib/data/local/drift/drift_synced_event_store.dart` | Los eventos recibidos no preservan en `local_sequence` la secuencia original del emisor; SQLite asigna su orden de inserción. |
| `lib/application/sync/sync_push_service.dart` | El envío normal toma el dispositivo del primer evento del lote. No es un importador de historia de varios emisores. |
| `src/sync/sync.service.ts`, `validateBaseEvent` | El servidor valida que el dispositivo del request coincida con el del evento. |
| `lib/main.dart` y `presentation/onboarding/first_run_setup_screen.dart` | La pantalla inicial depende de `setupCompleted`; un dispositivo con datos necesita un acceso explícito sin reiniciar su configuración. |
| `lib/data/local/drift/tables/sync_checkpoints.dart` | Los checkpoints actuales no incluyen identidad/generación de servidor. Hay que diseñar la detección de cambio antes de reutilizar cursores. |
| `src/app.module.ts` | `synchronize` y `migrationsRun` están desactivados; cualquier esquema nuevo exige migración explícita. |

Revalidar estos hechos al iniciar la implementación. El esquema y los contratos
instalados en el dispositivo real pueden diferir de los repositorios.

## Reglas del diseño

1. **Vacío lo determina el servidor.** La secuencia 0 es un filtro preliminar.
   Validar todas las tablas de negocio, eventos, referencias y conflictos bajo
   exclusión mutua con las escrituras normales. Enumerar explícitamente las
   tablas técnicas o catálogos semilla permitidos y sus valores admitidos.
2. **Destino autorizado.** Definir habilitación administrativa explícita para
   recuperar y credencial/token acotado a la operación; no exponer una carga
   masiva sin control solo porque el servidor esté vacío.
3. **No se usa la cola normal para importar.** El protocolo de recuperación es
   separado de push/preflight y no altera el estado del origen.
4. **Captura consistente.** Usar snapshot SQLite validado, incluyendo el tratamiento
   correcto de WAL; no copiar a ciegas el archivo abierto. Las escrituras posteriores
   al corte no entran al paquete. Al activar el servidor, comprobar si existen
   cambios posteriores y resolverlos sin perderlos.
5. **No confundir confirmado con aplicado.** Una proyección local puede incluir
   pendientes. La primera versión propuesta bloquea la creación de un paquete
   importable cuando hay pendientes, fallos de aplicación o conflictos sin resolver.
   Permite diagnóstico y preservación del respaldo. No requiere que el servidor
   perdido esté disponible para declarar recuperable un corte histórico.
6. **Cobertura explícita.** Registrar último pull completo conocido, fechas,
   versiones, tipos de evento, cantidades e inconsistencias. No considerar un
   salto de secuencia prueba de pérdida: pueden faltar números de eventos que
   no se distribuyen por pull. Distinguir cobertura comprobada de desconocida.
7. **Compatibilidad de lectura futura.** Importar tablas no basta: una app vacía
   debe poder obtener el estado por el protocolo elegido. Si el estado se importa
   como base inicial, diseñar su distribución y transición al historial nuevo.
8. **Aislar generaciones.** Identificar instalación/generación del servidor y
   verificarla antes de push, pull, preflight, reporte de conflictos y WebSocket.
   Una discrepancia detiene la sincronización sin borrar datos locales.
9. **Clientes anteriores.** La generación no protege a clientes que no la conocen.
   Definir rechazo de clientes incompatibles en el servidor recuperado o un
   aislamiento de acceso verificable; nunca confiar solo en actualizar la UI.
10. **Reglas por modo.** `standalone` conserva `not_required`, no genera
    `event_refs` y no ejecuta red de sync. Su importación exige otro contrato.

## Sesión 1 — Contrato y prueba de viabilidad

Inventariar tablas SQLite/PostgreSQL, eventos, versiones, semillas y datos que
solo existen en un lado. Cubrir catálogo, proveedores, clientes, ventas y pagos,
créditos/abonos, inventario/recetas, ajustes y conciliaciones, movimientos
financieros, cajas, bases de saldo, borradores y cotizaciones. Clasificar cada
elemento como recuperable, derivable, local excluido o no disponible.

Resolver la estrategia antes del motor:

- Reproducción histórica: exige acreditar historia suficiente, contratos
  compatibles y reglas de referencias/secuencias; no usar el push habitual.
- Base inicial: candidata preferida para rescate si la historia no es suficiente,
  pero requiere contrato de bootstrap para clientes vacíos, trazabilidad y
  reglas para operaciones futuras que dependan de eventos anteriores.
- No combinar ambas sobre las mismas proyecciones si duplica efectos.

Diseñar con fixtures un ejemplo completo: venta, pago/abono, ajuste y existencias;
documentar cómo un cliente vacío lo obtiene y cómo realiza una operación nueva.
No inventar eventos históricos para llenar huecos. Si una entidad esencial no es
recuperable, bloquear activación y describir el alcance real del rescate.

Definir entrada desde configuración inicial y reentrada desde un dispositivo ya
configurado; servicio para acceder al snapshot sin activar sync normal hacia el
destino. Definir la política de pendientes propuesta, paquetes y compatibilidad.

**Salida:** contrato funcional y de datos, estrategia elegida con evidencia,
matriz de aceptación, mapa de archivos/migraciones y decisiones pendientes.
No iniciar el motor con decisiones estructurales sin resolver.

## Resultado de S1 (2026-11-08)

Contrato técnico y evidencia en [[Contrato S1]], [[Inventario y mapeo S1]],
[[Aceptacion y mapa S1]] y [[Viabilidad y verificaciones S1]]. Estrategia elegida:
base inicial con evidencia histórica original, sin replay, y bootstrap obligatorio
para clientes vacíos. Los accesos inicial y desde dispositivo configurado ya son
alcance confirmado por el pedido de ejecución. Las políticas de corte limpio y
exclusiones locales quedaron confirmadas expresamente al iniciar S2 (2026-11-08);
el cierre previo de S1 las había dejado pendientes.
El cierre y los requisitos para continuar están en [[Estado y continuidad]].
Al cierre de S1 no se había iniciado S2 ni implementado motor/pantalla.
Implementación posterior de S2 y evidencia: [[Contrato S2]] y [[Verificacion S2]].

## Sesión 2 — Protocolo y protección del destino

Implementar identidad/generación, capacidad de recuperación y estado durable.
Nombres orientativos de operaciones: consultar elegibilidad, iniciar, subir lote,
consultar progreso, validar, finalizar y abortar. Fijar DTOs en el contrato.

Estados propuestos: `receiving → validating → ready_to_commit → completed`,
con estados explícitos de fallo y aborto. Definir transiciones e idempotencia.

Reservar la recuperación y verificar vacío en una operación protegida frente
a otros procesos del servidor y writers de sync. Todas las rutas que escriban
negocio deben respetar esa protección, incluido reporte de conflictos.
Bloquear lecturas de negocio sobre datos parciales y notificaciones prematuras.

Persistir recepción en staging durable. Lotes identificados por paquete,
índice y checksum; repetir el mismo lote es inocuo, otro contenido con el mismo
índice se rechaza. Límites de tamaño, formato y acceso acotados. Una caída no
libera silenciosamente un destino incompleto para uso normal.

**Salida:** migraciones explícitas, API probada en PostgreSQL aislado; carreras
inicio/push e inicio/inicio verificadas. Servidor antiguo se informa incompatible.

## Sesión 3 — Captura y paquete Flutter

Implementar servicios de aplicación/exportación y adaptadores Drift según el
contrato. Reutilizar snapshot/validación existentes cuando sean adecuados,
sin reutilizar un restore destructivo sobre el origen.

Manifest versionado: identificador del paquete, fecha del corte, origen y
generación si se conocen, versiones de esquema/contrato, checkpoint completo,
inventario por entidad y tipo de evento, exclusiones y checksums. No incluir
credenciales, configuración privada de endpoints ni secretos del dispositivo.

Diagnosticar pendientes, rechazados, conflictos, fallos de aplicación y cambios
posteriores al corte. Un origen legado sin generación debe identificarse como
tal, sin inventarle una. Mantener disponible la base original si falla la captura.
Probar tamaño representativo y memoria acotada con lectura por lotes.

**Salida:** paquete determinista respecto al snapshot y validación de integridad;
pruebas de conservación y del diagnóstico de un origen no admisible.

## Resultado de S3

Captura, diagnóstico y paquete implementados en Flutter; formato/huellas y
compatibilidad concretados en [[Contrato S3]]. Pruebas y límites en
[[Verificacion S3]], continuidad actual en [[Estado y continuidad]]. S3 completa
para ese alcance, sin avanzar al motor ni a la UI. La incertidumbre del último
pull se representa con null y aviso; no se fabrica fecha ni generación.

## Sesión 4 — Motor de importación y activación

Transformar el paquete en staging según la estrategia cerrada en S1. Validar
identidades, relaciones, invariantes y tipos/versiones; rechazar incompatibles.
Reconstruir lo derivable sin aplicar dos veces efectos de dinero o mercancía.
Fijar reglas de `event_id`, referencias, versiones, secuencias y sus generadores.

Comparar cantidades e identidades, importes exactos, créditos/asignaciones,
existencias y cierres/saldos contra el corte esperado. Un checksum de transporte
no reemplaza estas verificaciones de negocio.

Publicar el resultado completo mediante transacción o mecanismo equivalente
acordado, con generación y marcación durable de finalización en la misma unidad
atómica. Consultar el resultado si se pierde la respuesta; repetir finalización
no duplica datos. Un fallo previo no deja negocio parcialmente operativo.

**Salida:** recuperación y bootstrap de cliente vacío verificados por integración,
incluyendo interrupciones, reintentos y primeras operaciones posteriores.

## Sesión 5 — Pantalla y vinculación del dispositivo

Integrar «Recuperar servidor desde este dispositivo» en el flujo de configuración
y un acceso de reentrada para instalaciones con datos. No resetear `setupCompleted`
ni exigir eliminar datos para llegar a esa pantalla.

Recorrido: seleccionar destino → comprobar compatibilidad/elegibilidad → revisar
corte, alcance y exclusiones → confirmar destino y recuperación → transferir con
progreso/reanudación → validar → mostrar resultado → vincular explícitamente.
Confirmación funcional dentro de la app, no autorización adicional al desarrollo.

Mantener endpoint productivo y credenciales separados de la sesión de recuperación.
No arrancar el monitor normal mientras se prueba el destino. Ante reinicio de app,
reanudar o consultar estado por identificador durable; no iniciar otro paquete.

No reutilizar cursores/referencias sin validación. Preferir rebootstrap controlado
en base local de staging conservando el respaldo original; si aparecieron cambios
posteriores al corte, impedir sustitución y preservar los cambios para tratamiento
explícito. Clientes antiguos con pendientes se conservan y quedan detenidos hasta
un procedimiento compatible, fuera de la mezcla automática de esta versión.

**Salida:** recorrido UI completo, origen preservado, generación comprobada y
ausencia de sincronización accidental con cualquiera de los endpoints.

## Avance parcial histórico S5 (2026-11-09)

La verificación previa confirmó S4 incompleta. Se documentó su impacto y solo se
implementaron accesos, diagnóstico y comprobación informativa de destino, con
pausa de red operativa. Transferencia/vinculación permanecen sin habilitar ni
acreditar. Detalles y límites: [[Verificacion S5]] y [[Estado y continuidad]].
No altera la salida exigida de S5 ni permite comenzar S6.

## Sesión 6 — Ensayo integral y procedimiento

Ejecutar matriz completa con fixtures y luego una copia consistente de datos
reales si está disponible. Registrar versión instalada, tamaños, tiempos,
invariantes antes/después y límites; fixtures no acreditan respaldo productivo.

Ensayo: origen A → servidor B vacío → dispositivo C vacío → comparar estado →
crear operaciones en B/C → sincronizar → comprobar convergencia e invariantes.
Incluir operaciones sobre ventas e inventario recuperados, para verificar bases
históricas y no solo altas nuevas. Intentar conectar un cliente con generación
anterior y un cliente legado incompatible. Verificar que no alteren el rescate.

Documentar preparación del servidor, habilitación administrativa, recuperación,
consulta/reanudación tras caída, aborto antes de publicar, vinculación y tratamiento
de otros dispositivos. Después de publicar, no ofrecer un aborto que borre
operaciones nuevas; una nueva restauración requiere procedimiento separado.

**Salida:** informe de ensayo, guía operativa, cobertura y límites pendientes.
No desplegar ni operar sobre producción por el solo hecho de ejecutar este plan.

## Matriz mínima de aceptación

| Caso | Resultado esperado |
| --- | --- |
| Health 0 con proyecciones, rechazados o conflictos | Recuperación rechazada por destino no vacío. |
| Servidor vacío con semillas técnicas admitidas | Elegible bajo reglas explícitas. |
| Push concurrente o dos recuperaciones | Solo un escritor válido; sin mezcla de datos. |
| Servidor incompatible o recuperación no autorizada | Rechazo sin modificar origen/destino. |
| Origen standalone | Sin health/push/pull/preflight/WebSocket; importación no disponible. |
| Origen con pendientes, fallos o conflictos no resueltos | Diagnóstico y bloqueo según contrato V1; datos conservados. |
| Historia incompleta, contrato desconocido o dependencia ausente | Sin activación silenciosa ni datos inventados. |
| Paquete/lote corrupto o sustituido | Rechazo verificable; sin negocio parcial. |
| Repetición de lote/finalización | Sin duplicación; contenido distinto se rechaza. |
| Corte de red, reinicio de app/servidor, respuesta final perdida | Estado durable consultable y recuperación coherente. |
| Falla durante publicación o aborto previo | Todo o nada en negocio; staging controlado. |
| Nuevo cliente vacío | Obtiene estado completo y puede operar sobre registros recuperados. |
| Cambio de generación o cliente legado | Sync detenida/rechazada; pendientes preservados. |
| Cambios locales después del corte | No se pierden al vincular; sustitución bloqueada si es necesario. |
| Volumen representativo | Transferencia por lotes y mediciones de tiempo/memoria. |

## Verificación y cierre por sesión

- Leer AGENTS.md aplicables; inspeccionar cambios locales y conservar trabajo ajeno.
- Tras cambios funcionales Flutter: `dart analyze` y `flutter test`. Si cambia
  Drift: `dart run build_runner build`, migraciones y ensayos de conservación.
- NestJS: build, pruebas dirigidas y regresión apropiada; usar PostgreSQL real
  aislado para locks, transacciones, migraciones y recuperación tras caída.
- Registrar comandos y resultados reales, incluyendo fallos preexistentes y
  pruebas omitidas. No declarar verde lo que no se ejecutó.
- Actualizar [[Estado y continuidad]] con archivos, decisiones, evidencia y
  siguiente paso. Si una sesión queda incompleta, retomarla antes de su dependiente.

## Decisiones de producto para cerrar en S1

1. Confirmar V1 restringida a `server_sync`, destino vacío y un origen sin pendientes
   ni conflictos no resueltos; rescate parcial o mezcla quedarían para otro alcance.
2. **Cerrada por el pedido de S1:** acceso desde configuración inicial y desde
   dispositivo ya configurado, sin reiniciar la instalación.
3. Acordar exclusiones visibles, especialmente borradores/cotizaciones locales,
   y si alguna es indispensable para considerar útil el rescate.

Las decisiones técnicas rutinarias se resuelven con el código y la evidencia;
no presentar estas propuestas como requisitos ya aceptados por el usuario.

## Auditoría de continuidad S4–S5

[[Auditoria S4-S5]] registra correcciones y ampliación parcial de inventario y
hechos financieros sin caja. S4 no está cerrada y S5 mantiene preparación parcial.
Se conserva íntegramente la salida exigida de ambas sesiones; no se inició S6.
