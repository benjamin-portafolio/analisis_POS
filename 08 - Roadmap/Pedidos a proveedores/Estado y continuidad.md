---
tipo: seguimiento_implementacion
estado: en_curso
actualizado: 2026-11-20
---

# Estado y continuidad: pedidos a proveedores

Plan vigente: [[Plan de implementacion|Revisión 1, seis sesiones]].
Contratos: [[Contrato S1]], [[Contrato S2]], [[Contrato S3]], [[Contrato S4]] y [[Contrato S5]]. Resultados: [[Matriz de aceptacion]].
Evidencia: [[Evidencia/sesion-1-2026-11-19/README]] y
[[Evidencia/sesion-2-2026-11-19/README]] y
[[Evidencia/sesion-3-2026-11-19/README]] y
[[Evidencia/sesion-4-2026-11-19/README]] y
[[Evidencia/sesion-5-2026-11-20/README]] y
[[Evidencia/sesion-6-2026-11-20/README]].

| Sesión | Alcance | Estado |
|---|---|---|
| 1 | Contratos, modelo y migraciones seguras; ER | Implementada y verificada en alcance S1; límites abajo |
| 2 | Configuración de reposición y carga masiva | Implementada y verificada en alcance S2; regresión global limitada abajo |
| 3 | Sugerencias, borradores y pedidos | Implementada y verificada en alcance S3; límites abajo |
| 4 | Recepción atómica, parciales y conflictos | Núcleo implementado y verificado en alcance S4; límites abajo |
| 5 | Recepción pública, historial y tickets | Implementada y verificada en alcance S5; límites abajo |
| 6 | Verificación integral y preparación de entrega | Ejecutada; aceptación integral incompleta (P33/P34/P35/P36) |

## Cambios de S1

Se inspeccionaron AGENTS y los flujos reales de migración, snapshots, eventos y
recuperación de ambos proyectos. Flutter HEAD 4328a5f, NestJS a1e05f3, limpios al
iniciar; el vault ya tenía cambios ajenos que se conservaron. No hay commit ni
migración operativa realizada por esta sesión.

Flutter: dos columnas en `product_variants`; cuatro tablas `supplier_*` con
CommonFields en cabeceras, FK/índices/constraints y generados Drift. Versión 11
sobre versión real 10; registro por huellas completas de creación y migración,
acepta v8/v9/v10 acreditadas. `offer_pricing_schema.dart` amplía la transacción
segura vigente sin reset; restore usa el staging/diario existentes.
`ProductoDao.reemplazarProveedoresVariante` protege/preserva selección al
reemplazar relaciones. Nuevos parsers tipados y patch de presencia; enum de
estados y redondeo existente del POS compartido. Sin escritor nuevo.

NestJS: entidades y `CreateSupplierOrders1795046400000`, registrada con
migrationsRun=false; FK compuesta diferible + triggers de pertenencia, relaciones
de documentos, índices/rangos y downgrade protegido. Requiere transacción y
rechaza recuperación activa. El handler vigente de producto preserva selección
al reemplazar hijos. La migración histórica de recuperación congela su inventario
anterior; la nueva extiende gates y actualiza huella. Sin handlers nuevos.

Contratos: cinco eventos v1 documentados, UUID estables, bases del pedido,
snapshots, recepción positiva separada, cierre de faltantes, 50 partidas/80 KiB,
precios desconocidos vs cero y redondeo exacto. Fixtures idénticos en los tres
proyectos. Confirmar pedido no toca inventario; la aplicación de recepción
como evento/transacción única queda especificada para S4, todavía sin flujo.

## Verificación acreditada

- Drift generado, `dart analyze` sin incidencias.
- 69 pruebas Flutter enfocadas aprobadas: contratos, migración de huellas,
  conservación en ambos modos, unknown/WAL/SHM, interrupción, staging y documentos.
- 600 pruebas NestJS aprobadas; integraciones generales omitidas según guards.
- 12 pruebas PostgreSQL reales aprobadas en clúster temporal propio, incluida
  conservación, rollback, recuperación activa, FK/rangos, carrera con locks,
  reemplazo por handler real y downgrade. No contra servidor operativo.
- Parser HTTP real acepta un evento de 50 partidas; límite UTF-8 probado.
- Flutter global: 3427 aprobadas, 36 omitidas y 2 fallos. El lector falla también
  en exportación del HEAD original (línea 756, dos botones frente a uno esperado).
  Hubo timeout de editor de proveedores; pasó en la primera suite y aislado.
  No se declara regresión global verde ni se cambió UI ajena para ocultarlo.
- ER regenerado, --check aprobado y render observado en Obsidian. Captura SQLite
  43 tablas v11; PostgreSQL operativo 44 tablas, metadatos renovados con triggers.
  El esquema nuevo PG está ensayado en aislamiento y pendiente de instalación;
  también sigue pendiente CreateConnectionAttempts en el catálogo operativo.

## Límites de S1 (histórico; S2 actualiza configuración abajo)

No hay pantallas, sugerencias, carga masiva, comandos ni handlers de pedidos o
recepciones. No están probadas atomicidad/idempotencia de recepción funcional,
conflictos, rechazo remoto, ticket, hardware ni recuperación lógica de documentos.
Las FK y parsers no sustituyen esas pruebas. P32/P36 no están aprobados completos.

Backup/restore físico preserva columnas y documentos. La recuperación lógica v1
es cerrada: reconoce huellas físicas v11 sin nuevos datos de negocio, y bloquea
explícitamente nuevas selecciones/objetivos/documentos antes de perderlos por el
mapper. Ampliar protocolo/validadores/inversa antes de habilitar cada escritor.
No afirmar que ese bloqueo es recuperación funcional. No hubo ensayo sobre
respaldo real de terminal ni despliegue; no se tocaron bases operativas.

## Punto histórico para iniciar sesión 2 (resuelto en S2)

1. Releer los tres AGENTS, este estado, contrato y matriz; preservar el diff S1
   presente en ambos repositorios. No volver a fijar versiones a las del plan.
2. Extender creación/edición/snapshots/before/undo/conflictos de producto usando
   SupplierReplenishmentPatch y presencia por campo. Receptor compatible primero;
   omisión legada conserva, null retira, no convertir desconocidos en cero.
3. Resolver explícitamente selección al reemplazar proveedores con el orden
   transaccional probado; no retirar silenciosamente al elegido. La relación
   exige precio y fecha válidos; no inventar cotización para importar.
4. Antes de habilitar configuración pública, ampliar recuperación lógica de
   estos dos campos y probar exportación/bootstrap/ida-vuelta sin perderlos.
   El bloqueo actual es deliberado. Documentos/eventos de pedidos esperan S3/S4.
5. Integrar editor, edición masiva y CSV versionado; conservar mínimo, alternativos,
   stock y datos de escritores anteriores. Ejecutar P06–P09, P27 y backup/restore.
6. No aplicar migraciones operativas como parte de S2 sin solicitud de despliegue.
   Si cambia estructura, actualizar capturas/notas/ER y --check en esa sesión.

## Decisiones que se deben preservar

Confirmar pedido no cambia stock; recibir suma al saldo vigente. Pedido y
recepción son documentos distintos con snapshots. Los pendientes de todos los
proveedores reducen sugerencias; borradores no reservan. Una recepción será un
evento atómico, con IDs estables, bases y reconciliación que no borra ventas.
Standalone declara/valida refs pero no las persiste, usa not_required y cero
actividad remota. Migración/restauración no promueve historia a pendiente.


## Cambios de S2 (estado al cierre de S2)

Se comprobó S1 en código y ensayos antes de habilitar campos. Se preservó su diff
sin commit en Flutter y NestJS; también los cambios ajenos del vault. HEAD siguen
4328a5f y a1e05f3. No hubo despliegue, reset ni migración de una base operativa.

Flutter/NestJS incorporan `SupplierReplenishmentPatch` al producto y conservan
presencia en todas las copias de snapshots, before/after, comercial, barcode,
proveedores, recetas, seguimiento y CSV legado. La base explícita se coteja;
omisión legada conserva. La proyección aplica selección después de las parejas.
Undo, limpieza de creaciones/variantes optimistas y sustitución de origen usan
el orden necesario para no romper pertenencia. Target/proveedor no generan
balances ni movimientos. Desactivar seguimiento conserva configuración dormida.

Editor: proveedor asociado y objetivo con unidad/codec; null/cero distintos,
advertencia objetivo < mínimo y selección explícita. Edición masiva: tarea
**Reposición**, con acciones independientes, borrador/revisión, bases, recurso y
unidad capturados, diario y reintentos. CSV v2 de 22 columnas, plantilla/notas y
[[Ejemplo CSV v2.csv]], con UUID y acciones conservar/establecer/retirar. Se
conservan los formatos previos. No crea relaciones ni inventa cotizaciones.

Se resolvió el prerrequisito de recuperación de configuración: columnas lógicas,
parsers cerrados, historia con escritores legados, publicación, bootstrap y binder
conservan los campos. El bloqueo histórico S1 de configuración queda sustituido
por este soporte probado. El bloqueo de **documentos** supplier_* sigue vigente.
Preflight escaso con dependencias de proveedor pide pull ordenado; capacidad
`supplier_replenishment_v1` protege captura/push frente a receptor antiguo.
Standalone no consulta capacidades ni servicios remotos y mantiene not_required
sin event_refs. No se promueve historia local a sincronización pendiente.

No hay cambios estructurales adicionales: SQLite v11 y migración S1 pendientes
según instalación; ER --check coincide con las capturas conservadas. Las pruebas
PostgreSQL aplican migraciones solo en clústeres de ensayo propios.

## Verificación y límites S2

Resultados completos y logs en [[Evidencia/sesion-2-2026-11-19/README]]. Analyze
sin incidencias, build y suite Nest aprobados; SQLite en disco en ambos modos,
UI, edición masiva/CSV, undo/restauración y HTTP/PostgreSQL reales verificados.
La recuperación ensaya configuración por baseline comercial → PostgreSQL →
Flutter → nueva exportación → publicación/bootstrap y revinculación del origen.

La última suite global Flutter terminó con **3443 aprobadas, 37 omitidas y un
fallo previo del lector**; no se declara verde. En una iteración anterior hubo un error
transitorio de compilación del diálogo, corregido y revalidado (widget_test y
pruebas nuevas), y el fallo de segundo plano del lector/asignación en línea 756.
Este último también falla aislado; S1 ya acreditó el mismo fallo en HEAD original.
No se modificó Caja para ocultarlo. La regresión pertinente posterior y los casos
nuevos se registran por separado; no sumar ejecuciones con pruebas superpuestas.
No hay validación física de tablet/impresora ni respaldo operativo real: siguen
en el alcance de verificación de S6. Pedidos/recepciones/tickets no se habilitaron.

## Punto histórico para iniciar sesión 3 (resuelto en S3)

1. Releer AGENTS, [[Contrato S1]], [[Contrato S2]], matriz y evidencia S2. Conservar
   los cambios existentes de las dos sesiones y el vault. No renumerar esquema ni
   migrar instalaciones operativas por documentación. Desplegar receptor/esquema
   compatible antes de usar la app; la capacidad impide enviar a un receptor viejo.
2. Consumir configuración y saldo desde repositorios: cálculo observable
   `max(0, objetivo − saldo vigente − pendiente de recibir)`, pendientes de todas
   las relaciones/proveedores. Aplicar actividad, vínculo directo y reglas de
   exclusión; configuración dormida sigue guardada. No generar movimientos.
3. Integrar comandos, referencias, handlers local/remoto y navegación de
   sugerencias/borradores/confirmación/cancelación de pedido usando los parsers y
   tablas S1. Serializar por base del pedido. Confirmar congela snapshots/precios;
   borrador no reserva. No implementar recepción o tickets anticipadamente.
4. Ampliar recuperación semántica de documentos antes de habilitar esos escritores:
   S2 solo acredita configuración de variante. Incorporar bootstrap/replay de
   pedidos y su conflicto sin relajar el bloqueo de familias no validadas.
5. Ejecutar P10–P15 y casos de sincronización aplicables, 50 partidas/80 KiB y
   compatibilidad del transporte. Mantener P32/P36 y límites físicos explícitos.


## Cambios de S3 y estado vigente

Contrato vigente adicional: [[Contrato S3]]. Evidencia:
[[Evidencia/sesion-3-2026-11-19/README]]. Se verificaron S1/S2 en código,
SQLite y HTTP/PostgreSQL reales; se preservaron sus cambios sin commit y los
cambios ajenos del vault. HEAD siguen `4328a5f` y `a1e05f3`.

Sugerencias observables con dos consultas agrupadas, saldo vigente y pendientes
de todos los proveedores; actividad, seguimiento directo, recetas, unidades,
null/cero y configuración incompleta. Preparación por proveedor actual;
borradores persistidos, edición de cantidades/precios/notas, quitar/agregar
variantes elegibles del mismo proveedor, revisión de base y confirmación con
snapshots. Cancelación sin recepciones libera pendiente y conserva historia.
Pedido/partidas/evento comparten transacción y base; IDs estables, reintentos e
identidades históricas. Ninguna operación S3 escribe balances o movimientos.

Módulo público desde Inventario, proveedor e informe: sugerencias/borradores,
pendientes e historial, incluidas cancelaciones. Filtros y navegación conservan
el borrador. La UI no publica recepción, compartir o impresión. Los intentos
rechazados/conflictivos son visibles y pueden copiarse explícitamente a otro
borrador con IDs nuevos para revisión; el ganador oficial se conserva.

Handlers Flutter/NestJS, refs, capacidad supplier_orders_v1, espera de bases y
catálogo, preflight/pull ordenados, push individual de pedidos, echo, replay,
revalidación y undo inverso están integrados. Dos clientes convergen; una base
consumida entra en conflicto. Dos pedidos distintos pueden solaparse: se advierte
al conocerlos sin cancelarlos automáticamente ni prometer exclusividad offline.
Standalone mantiene not_required, cero event_refs y ninguna llamada remota.

Se resolvió el prerrequisito de recuperación **de pedidos**: contrato lógico,
parsers, claves, validación semántica, procedencia/referencias, publicación,
bootstrap y binder. La ida/vuelta real conserva un pedido confirmado y su snapshot.
El bloqueo anterior se mantiene únicamente para recepciones hasta S4.
No hay cambios de estructura adicionales: SQLite v11 y migración PG S1 conservadas;
ER --check coincide. No hubo despliegue ni migración/reset de bases operativas.

## Verificación y límites S3

- Analyze sin incidencias; build NestJS aprobado. Suite NestJS: 609 aprobadas,
  397 omitidas por guards; tres PostgreSQL S3 reales aprobadas aparte.
- 105 pruebas Flutter enfocadas aprobadas (incluyen contratos, recuperación y
  12 casos de pedidos/UI/navegación). No sumar suites superpuestas.
- Dos integraciones HTTP/PostgreSQL reales aprobadas: dos clientes, preflight,
  push/pull, eco/replay, reapertura, conflicto, rechazo y undo de dependientes,
  recuperación explícita y solapamiento. Comparación persistida de stock intacto.
- Recuperación comercial HTTP/PG → Flutter → nueva exportación/publicación →
  bootstrap/binder aprobada con pedido confirmado real. 63 casos fuera del filtro
  no se marcan aprobados. El validador rechaza snapshots adulterados.
- UI a 320/1024 px y texto 1.5: editar cantidades/precio cero/notas, navegar,
  recuperar y confirmar; los tres accesos públicos probados.
- Flutter global: **3454 aprobadas, 38 omitidas, un fallo previo del lector**:
  physical_barcode_assignment_test, «segundo plano conserva asignación y exige
  reanudar antes de agregar», dos líneas frente a una esperada. S1/S2 ya lo
  acreditaron también en el HEAD original. No se modificó Caja para ocultarlo.
  Después se añadieron pruebas de navegación/rechazo y se afinó la consulta de
  solapamientos/configuración: revalidación enfocada y HTTP registradas aparte.
- No hay prueba física de tablet/teléfono/impresora ni despliegue. No se acredita
  recepción, cierre de faltantes funcional o tickets con estas pruebas S3.
  P32/P33/P34/P35/P36 siguen parciales según su alcance S4–S6.

## Punto de partida utilizado en sesión 4 (histórico)

1. Leer AGENTS, [[Contrato S1]], [[Contrato S2]], [[Contrato S3]], esta continuidad,
   matriz y evidencia S3. Preservar los diffs acumulados de los tres proyectos.
   No renumerar esquema ni migrar instalaciones operativas por documentación.
2. Reutilizar las bases/versiones/locks del pedido, snapshots y pendientes S3.
   Implementar supplier_receipt_confirmed y supplier_order_closed con sus
   contratos S1. Hoy esos eventos no están habilitados; las familias de recepción
   permanecen bloqueadas en recuperación lógica.
3. Recepción debe ser un evento/transacción indivisible de documento, partidas,
   movimientos y deltas al saldo vigente; no crear además eventos de entrada
   independientes. ID estable de recepción/movimientos e intent_hash contractual.
4. Validar actividad, vínculo exacto recurso/unidad/dimensión/factor y cantidades;
   cero se omite, exceso requiere revisión explícita. Parcial conserva pendiente;
   cierre libera remanente sin stock. Con recepciones no se cancela el pedido.
5. Integrar refs, dependencias, preflight/push/pull/replay, rechazo/undo y recuperación
   semántica de recepciones sin restaurar balances absolutos ni borrar ventas.
   Preservar el comportamiento standalone y la advertencia de solapamiento.
6. Ejecutar P16–P28 aplicables con SQLite y HTTP/PG reales, concurrencia y caso
   3 + pedido 4 − venta 2 + recepción 4 = 5. Los fixtures S3 con cabeceras de
   recepción solo prueban la prohibición de cancelar, no recepción funcional.
   Si cambia estructura, capturas/notas/ER y --check en esa misma sesión.


## Resultado S4 — 19–20 de noviembre de 2026

Contrato: [[Contrato S4]]. Evidencia reproducible, fuentes y logs:
[[Evidencia/sesion-4-2026-11-19/README]]. Se verificó código y evidencia S1–S3;
los comandos/handlers de pedidos existían y los escritores de recepción no.
Se preservaron cambios previos: 33 archivos Flutter y 12 NestJS modificados o
nuevos respecto de los hashes iniciales S4; cero archivos iniciales ausentes.

Recepción/cierre están habilitados en el núcleo y transporte existentes, con
comandos tipados, identidades estables y hash canónico. Cero se filtra al capturar;
todo cero rechaza. Un único evento/transacción aplica documento, movimientos
stock_receipt, incrementos al saldo vigente y estado del pedido. Parciales,
remanente posterior, exceso explícito/precio real documental y cierre exacto de
faltantes conservan lo pedido, lo recibido y lo cerrado por separado.

Base/locks del pedido serializan recepciones; vínculo, actividad y unidades se
cotejan sin redirigir recursos. Idempotencia cubre doble ejecución simultánea,
reentrega, replay anterior a sucesores y SIGKILL antes/después del COMMIT. Rechazo
remoto restaura cadena recepción→cierre en orden inverso y resta solo el delta
perdedor, conservando ventas reales posteriores. Fallos siguen visibles con motivo;
no se ofrecen como recuperación de borrador cuando la operación es recepción/cierre.

Se resolvió el prerrequisito pendiente de recuperación de recepciones: esquema
lógico cerrado, parsers/dependencias, referencias, validación semántica contra
historia/movimientos, publicación/bootstrap/comparación/binder. Ida/vuelta comercial
real con parcial y cierre aprobada. Standalone conserva not_required, cero refs
persistidos y ninguna actividad remota; server_sync usa supplier_receipts_v1.
No se promueve historia standalone a pendiente.

Verificación final: analyze sin incidencias; build NestJS aprobado; 151 enfocadas
Flutter y 3 HTTP reales aprobadas; 4 PostgreSQL reales aprobadas; recuperación
comercial aprobada (63 casos fuera del filtro); NestJS ordinario 609 aprobadas y
401 omitidas por guards. Global Flutter: 3474 aprobadas, 40 omitidas y 1 fallo
previo de lector/segundo plano, ya reproducido contra HEAD original en S1.
La corrida global precede la ampliación del SIGKILL a antes del COMMIT y el último
guard de procedencia de undo; ambas rutas se verificaron después en las 151.
No se presenta como regresión global verde ni como corrección del lector.

Sin cambios físicos adicionales: SQLite v11 y DDL/migración S1 intactos; ER --check
coincide con las capturas conservadas. No se migraron instalaciones operativas,
no se usaron resets, no hubo despliegue ni prueba con hardware o respaldo real de
una terminal. P16/P19 UI, tickets, rendimiento integral y hardware quedan en S5/S6;
no bloquean el alcance de núcleo S4 ni se marcan aprobados por estas pruebas.

## Punto de entrada histórico de sesión 5 (ejecutado abajo)

1. Leer AGENTS, contratos S1–S4 y evidencia S4; conservar el árbol acumulado y
   usar `*-cambios-S4.json`/`fuentes/` para distinguir esta sesión. No migrar bases
   operativas ni alterar contratos/identidades al introducir la interfaz.
2. Construir lectura de recepciones/historial mediante modelos y repositorio de
   dominio. Snapshots provienen del pedido congelado; precio/importes reales,
   movimientos y estado de entrega provienen de recepción y evento conservados.
   Mostrar por partida pedido/recibido/faltante cerrado/pendiente, sin sumar dimensiones.
3. Precargar todo el pendiente y precio del pedido; permitir «Llegó conforme» y
   excepciones. Conservar IDs de intento/movimientos antes de confirmar; enviar
   `ConfirmSupplierReceiptCommand.capture` a `SupplierOrderCommandService.receive`.
   Cero se omite y todo cero rechaza; no inventar precio cero si el pedido no tiene
   cotización. Renovar previsión/saldo no cambia las cantidades capturadas.
4. Revisión explícita de excesos; usar `CloseSupplierOrderCommand` para acreditar
   todo el remanente de un partial. Cancelación solo sin recepciones. Mostrar
   aplicación local pendiente, aceptación, conflicto/rechazo y motivo. Una recepción
   fallida no se recupera como borrador de compra; una nueva intención requiere
   revisar base/identidades explícitamente, sin editar documentos aceptados.
5. Integrar historial/detalle y dos TicketDocument sobre snapshots: pedido e
   importe estimado, esta recepción e importe real y acumulado. Vista previa,
   compartir/reimprimir no mutan inventario ni prueban entrega física. Reutilizar
   perfiles/drivers de impresión existentes.
6. Probar recorrido público, cierre/reapertura de captura y reintento sin duplicar,
   anchos teléfono/tablet/texto ampliado, modos y conflictos. Registrar hardware
   ausente como pendiente. No atribuir P16/P19 UI o P30/P31 a las pruebas del núcleo.


## Sesión 5 — Recepción pública, historial y tickets (2026-11-20)

Contrato: [[Contrato S5]]. Evidencia y fuentes finales:
[[Evidencia/sesion-5-2026-11-20/README]]. Se preservaron los cambios acumulados
S1–S4 y ajenos: 15 archivos Flutter modificados/nuevos, cero NestJS y cero archivos
iniciales eliminados. Sin cambios de esquema, migraciones operativas ni resets.

El recorrido público ya conecta pendientes/historial con detalle observable,
recepción precargada, «Llegó conforme» → revisión → confirmación explícita,
excepciones, cero/excesos/precios reales, parciales, otra recepción y cierre de
faltantes. El detalle conserva snapshots, cantidades e importes por documento.
Confirmar, doble toque y reintentar respuesta interrumpida usan una misma identidad;
reabrir consulta el resultado existente, no lo vuelve a ejecutar.

Se verificó el núcleo S4 en código y ejecución; único prerrequisito nuevo: cotejar
la base revisada de catálogo/saldo dentro de la transacción del command service.
Evita la carrera lectura→confirmación conservando la captura para otra revisión.
El payload/handler S4, referencias por modo y transporte permanecen compatibles.
La intención rechazada se conserva en evento y puede abrir explícitamente otra
captura sobre la base vigente, sin reenviar el rechazo ni copiar reconocimiento
de excesos. Los intentos no se convierten en borradores de compra.

La captura de recepción no confirmada vive en la ruta; salir exige descartar y
advierte que cerrar/reabrir la app no la recupera. Volver desde revisión conserva
texto. No se promete persistencia de ese formulario. Los documentos confirmados
sí quedan en SQLite y se recuperan por repositorio al reabrir.

Pedido y recibo tienen TicketDocument propios y vista previa PNG, compartir e
impresión por los perfiles/gateways existentes. Documento seleccionado e imagen
permanecen fijos durante la acción. El ticket distingue estimado, real y acumulado
causal hasta ese recibo, con estado local/remoto. Una invalidación observable del
recibo bloquea nuevos envíos; compartir/cancelar/reimprimir no modifica negocio
ni prueba entrega al proveedor.

Acreditado: analyze sin incidencias; 16 pruebas públicas/documentales (ambos modos,
320/1024 px y texto 1.5, SQLite en disco/reapertura, mixtos kg/piezas, foco/teclado
simulados, errores/doble toque/conflicto); 204 enfocadas de núcleo/recuperación/
impresión; 3 HTTP/PG reales y 7 del editor de proveedores aislado. No sumar suites
superpuestas. ER --check y diff Flutter limpios. Las capturas visuales reales se
abrieron y revisaron; no equivalen a pruebas físicas.

La regresión global y sus límites se registran en la evidencia S5, incluida la
primera ejecución 3487 aprobadas/40 omitidas/2 fallos (lector conocido y timeout
del editor, cuyo archivo aislado pasa 7). No se cambia Caja/editor ajeno para
ocultarlos ni se presenta una global verde. La ejecución final sobre fuentes
congeladas termina con 3488 aprobadas/40 omitidas/los mismos 2 fallos; queda
registrada por separado. P36 no está cerrado.

## Punto exacto para iniciar sesión 6

1. Leer AGENTS, contratos S1–S5, matriz y evidencia S5. Usar manifiestos y fuentes
   para distinguir los cambios sin commit; conservar árboles actuales. No migrar
   bases operativas ni promover historia standalone.
2. Ejecutar la matriz integral con código congelado: migraciones por huella,
   restore de archivos aislados, recuperación/bootstrap/replay, dos clientes,
   cadena de recepción/cierre/conflicto y navegación/tickets completos. La prueba
   de conflicto visual S5 simula transporte y usa la inversa real; ampliar el
   recorrido público con transporte real no se acredita solo por esa simulación.
3. Medir P33: máximo 50 partidas, consultas/listados, memoria/tiempo y generación
   de ticket/payload. S5 usa un detalle transaccional sin escrituras desde UI;
   no acredita todavía un presupuesto de rendimiento.
4. Resolver o aislar con evidencia las fallas de regresión global; repetir analyze,
   builds y suites pertinentes. No atribuir aprobación a casos omitidos por guard.
   Las 7 pruebas aisladas del editor no hacen verde la global fallida.
5. Probar sin red/reconexión y en teléfono/tablet disponibles: teclado/foco reales,
   scroll/texto ampliado, interrupción/reapertura y recepción física. P34 no queda
   aprobado por las capturas ni el teclado simulado. Sin hardware, registrar límite
   explícito dentro de S6, sin inventar otra sesión.
6. Probar impresora/perfil/plataforma disponibles y selector real de compartir:
   papel legible, error/reintento/reimpresión sin negocio. Gateways falsos S5 no
   acreditan P35 ni entrega por WhatsApp.
7. Cerrar documentación/guía y secuencia respaldo → receptor/esquema compatibles →
   app compatible → verificación. Desplegar solo si se solicita. Sin cambios físicos
   nuevos se conservan capturas; cualquier cambio estructural nuevo debe actualizar
   ER/capturas/notas y --check en la misma sesión.


## Resultado S6 — 20 de noviembre de 2026

Verificación ejecutada: [[Evidencia/sesion-6-2026-11-20/README]]. Entrega preparada
en [[Guia de uso y entrega]]. La sección final de [[Matriz de aceptacion]] y
[la auditoría individual](Evidencia/sesion-6-2026-11-20/auditoria-P01-P37.json)
registran **cada P01–P37** contra código y ejecuciones nuevas; no se heredan
aprobaciones solo de la continuidad. Los resultados históricos anteriores
conservan su fecha y no sustituyen este corte final.

HEAD Flutter 4328a5fb19ff29590ed75f96bb1d2e09ed945ded y NestJS
a1e05f32fb0d73ab69c7abee387316a1d8b9a6d3. Se preservan cambios S1–S5 y ajenos
del vault. S6 cambia cinco archivos Flutter (dos tests nuevos, dos ampliados/
corregidos y documentación), cero NestJS y cero archivos iniciales ausentes.
No se cambia esquema, migración ni generado Drift. No hubo commits ni despliegue.

Se corrigió el timeout de la prueba del editor dando tiempo real al I/O SQLite
bajo el reloj simulado, sin cambiar UI ni expectativas de negocio. La global
final pasa ese editor. Restore ahora conserva venta/caja/catálogo/configuración
y recepción y prueba reintento de la identidad original tras staging/reapertura
en ambos modos. El nuevo widget HTTP recorre preparación/edición/reapertura/
confirmación y recepción concurrente con conflicto real visible y nueva intención;
dos SQLite convergen. El núcleo remoto mantiene venta intermedia, rechazo tardío,
sucesores, comparación de filas, preflight/push/pull y replay a cliente vacío.

Resultados: analyze sin incidencias; **252 enfocadas**, **4 HTTP** y **1 HTTP de
configuración** aprobadas; PostgreSQL **12 migración + 3 pedidos + 4 recepción**
aprobadas en suites distintas. Recuperación comercial real con parcial+cierre,
ventas/caja, publicación/bootstrap/reexportación/binder aprobada; 63 casos fuera
del filtro no se aprueban. Nest build aprobado; suite 609 aprobadas/401 omitidas.
Flutter macOS debug aprobado. Android arm64 debug aprobado; intento multiarquitectura no acreditado por
fallo de descarga de artefactos armv7/x86_64 (reintento interrumpido, no aprobado).

Flutter global final: **3490 aprobadas, 41 omitidas y un fallo** de lector/
segundo plano, línea 756, dos SaleDraftItem frente a uno. S1 ya lo reprodujo
contra HEAD original; S6 conserva esa evidencia y no modifica Caja. Primera
global S6: 3488/40 omitidas/2 fallos, incluido el timeout de editor ya corregido.
No se declara suite global verde. Las omisiones remotas se ejecutan aparte según
los guards y filtros documentados; no se convierten todas en aprobadas.

1.000 variantes/50 partidas: sugerencias 64,001 ms/2 SELECT, listado 5,584 ms/
1 SELECT, preparar 137,946 ms, confirmar 105,259 ms, recibir 129,476 ms. Payload
39.856 bytes; ticket de recepción 880×33028, ~5,4 MB PNG/~116 MB RGBA; generación
2156,489 ms y máximo RSS del proceso ~614 MB. Es una observación local, sin
presupuesto aprobado ni acreditación de memoria/transporte en terminales. P33 parcial.

P34 parcial automatizado (320/1024, texto 1.5, foco/scroll/offline/reapertura);
sin teléfono/tablet físicos. P35 físico no ejecutado: se detecta cola Brother de
macOS, pero la app POS solo soporta Windows o Bluetooth Android y macOS devuelve
unsupported; no se observa papel ni reintento real. No se atribuye hardware a
widgets, PNG, builds o fakes.

SQLite S6 exportado: v11/43 tablas, idéntico byte a byte a captura acreditada S1.
ER regenerado/check después de corregir descripción desfasada de recuperación
en notas; PG operativo no consultado ni migrado. Captura del schema HTTP sintético
se conserva aparte y no reemplaza la operativa. Se detuvieron los cuatro clústeres
de ensayo y se acreditó eliminar el schema HTTP antes de apagar.

**Aceptación integral incompleta**, con P33/P34/P35/P36 parciales o no ejecutados
según matriz. La guía de uso, respaldo, orden receptor/esquema antes de escritores,
comprobaciones posteriores y recuperación está preparada. No se recibió respaldo
operativo ni se promete downgrade seguro. También se conserva el límite existente
de aprovisionamiento/enrolamiento productivo del proyecto de recuperación.
No se abre una séptima sesión; los pendientes quedan explícitos dentro de S6.

### Corte individual de aceptación S6

El detalle de código, aserciones y límites se conserva en la matriz/auditoría
anteriormente enlazadas; estos son los resultados individuales de este corte.

| ID | Estado | Evidencia S6 |
|---|---|---|
| P01 | Aprobado aislado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-focused-final.log) |
| P02 | Aprobado aislado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-focused-final.log) |
| P03 | Aprobado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/postgres-migration.log) |
| P04 | Aprobado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/nest-global.log) |
| P05 | Aprobado documental | [Evidencia](Evidencia/sesion-6-2026-11-20/comparacion-er.json) |
| P06 | Aprobado automatizado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/configuration-http.log) |
| P07 | Aprobado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/configuration-http.log) |
| P08 | Aprobado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-focused-final.log) |
| P09 | Aprobado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-focused-final.log) |
| P10 | Aprobado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-focused-final.log) |
| P11 | Aprobado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-focused-final.log) |
| P12 | Aprobado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-focused-final.log) |
| P13 | Aprobado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-focused-final.log) |
| P14 | Aprobado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-focused-final.log) |
| P15 | Aprobado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/postgres-orders.log) |
| P16 | Aprobado automatizado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-focused-final.log) |
| P17 | Aprobado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-focused-final.log) |
| P18 | Aprobado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-focused-final.log) |
| P19 | Aprobado automatizado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-focused-final.log) |
| P20 | Aprobado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-focused-final.log) |
| P21 | Aprobado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-http-final.log) |
| P22 | Aprobado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/postgres-receipts.log) |
| P23 | Aprobado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-focused-final.log) |
| P24 | Aprobado automatizado real | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-http-final.log) |
| P25 | Aprobado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-focused-final.log) |
| P26 | Aprobado automatizado real | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-http-final.log) |
| P27 | Aprobado automatizado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-focused-final.log) |
| P28 | Aprobado aislado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-http-final.log) |
| P29 | Aprobado automatizado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-focused-final.log) |
| P30 | Aprobado aplicación | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-focused-final.log) |
| P31 | Aprobado aplicación | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-focused-final.log) |
| P32 | Aprobado aislado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/recovery-http.log) |
| P33 | Parcial | [Evidencia](Evidencia/sesion-6-2026-11-20/performance.json) |
| P34 | Parcial | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/devices.log) |
| P35 | No ejecutado físico | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/printers.log) |
| P36 | Parcial | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-global-final.log) |
| P37 | Aprobado | [Evidencia](Evidencia/sesion-6-2026-11-20/logs/flutter-http-final.log) |


## Ajuste de interfaz — eliminar borradores (2026-11-23)

Se agrega la papelera en cada borrador del listado y se reemplaza «Cancelar
pedido» por «Eliminar borrador» dentro del editor. Ambas entradas comparten
confirmación y usan el comando/evento de cancelación ya existente, con la revisión
observada antes del diálogo. El pedido queda cancelado en Historial; se conservan
el documento y la auditoría. El editor vuelve al listado después del éxito.
Cancelar el diálogo o fallar conserva la captura. Las acciones se bloquean
mientras termina la operación. No hay cambios de esquema, migraciones ni servidor.

Validación en `/Users/benjamin/Projects/POS/pos_flutter`:

- `dart analyze`: sin incidencias.
- `flutter test test/presentation/pages/gestion_inventario/pedidos test/application/commands/proveedores/supplier_order_local_test.dart test/application/commands/proveedores/supplier_order_invariants_test.dart`: 37 aprobadas.
- Nuevo `supplier_order_draft_deletion_test.dart`: listado y editor en ambos
  modos, descarte del diálogo, preservación del otro borrador e inventario,
  historial, evento y referencias por modo; confirmación concurrente del pedido
  rechaza eliminar una revisión obsoleta.

La verificación de esta tarea es focalizada; no se repitió la suite global ni
se ejecutó una prueba contra servidor real para este ajuste de interfaz.
