---
tipo: matriz_aceptacion
estado: en_curso
actualizado: 2026-11-20
---

# Matriz de aceptación: pedidos a proveedores

S1–S6 tienen resultados por alcance abajo. S6 fue ejecutada; el cierre integral
permanece incompleto según su tabla final. Las pruebas de interfaz no sustituyen
SQLite/PostgreSQL reales ni hardware.

| ID | Caso / resultado exigido | Sesión |
|---|---|---|
| P01 | Migración de huellas acreditadas preserva catálogo, stock, eventos y ventas en ambos modos | 1 |
| P02 | Base desconocida rechazada conservando archivo/sidecars; restore migra staging seguro | 1 |
| P03 | FK/pertenencia proveedor-variante consistente al crear, reemplazar relaciones y retirar selección | 1–2 |
| P04 | Contratos diferencian ausencia/null/valor y rechazan tipos/rangos inválidos; unidades e importes exactos | 1 |
| P05 | Cada cambio de estructura tiene capturas/notas/ER y --check; instalado se distingue del pendiente | 1–6 |
| P06 | Editor configura objetivo/proveedor sin alterar mínimos, saldos, precios ni alternativos | 2 |
| P07 | Otras ediciones, barcode, CSV legado y escritores antiguos no borran los campos nuevos | 2 |
| P08 | Edición masiva/CSV nuevo conservan, establecen o borran explícitamente; nombres duplicados no confunden IDs | 2 |
| P09 | CSV exportar/importar conserva valores; errores de proveedor/relación/unidad detectados antes de guardar | 2 |
| P10 | Saldo 3 y objetivo 7 => 4; saldo >= objetivo => 0; negativos, cero, null y medidos correctos | 3 |
| P11 | Excluir inactivos, recetas y sin seguimiento; mostrar configuración incompleta | 3 |
| P12 | Restar pendientes confirmados/parciales de todos los proveedores; no restar borradores ni cerrados | 3–4 |
| P13 | Editar/reabrir borrador conserva intención; confirmar congela pedido y total, sin modificar stock | 3 |
| P14 | Cambio posterior de proveedor/nombre/cotización no modifica documentos confirmados | 3 |
| P15 | Confirmación/cancelación concurrentes usan bases y rechazan obsoletas; conflicto visible | 3 |
| P16 | Recepción conforme precarga todo lo pendiente y conserva pedido original | 4–5 |
| P17 | Recepción 3 de pedido 4 deja 1 pendiente; recibir después 1 termina sin duplicar | 4 |
| P18 | Cero recibido no genera movimiento; todo cero no confirma recepción vacía | 4 |
| P19 | Exceso recibido exige revisión; nuevo precio cambia importe recibido, no pedido ni precios del catálogo | 4–5 |
| P20 | Cerrar faltantes/cancelar libera pendiente sin alterar stock ya recibido | 4 |
| P21 | Saldo 3, pedir 4, vender 2, recibir 4 => 5; nunca sustituir saldo por objetivo | 4 |
| P22 | Fallo de una partida revierte recepción completa, movimientos, balances y estado local/remoto | 4 |
| P23 | Doble toque, cierre abrupto, reentrega y replay no duplican; identidad con otra intención se rechaza | 4 |
| P24 | Dos clientes reciben sobre misma base: conflicto explícito, sin duplicar parcial ni perder stock | 4–6 |
| P25 | Cambios de recurso/unidad/actividad bloquean recepción; no redirigir al recurso nuevo | 4 |
| P26 | Rechazo remoto y restauración tardía conservan ventas/sucesores; resolver toda la operación | 4–6 |
| P27 | Standalone declara/valida refs, usa not_required, cero event_refs y cero actividad remota | 2–6 |
| P28 | Server_sync: dependencias, preflight, push, pull, rechazo, reapertura y convergencia de dos clientes | 3–6 |
| P29 | Navegación pública y accesos convergen al mismo flujo; filtros no pierden borradores | 3–5 |
| P30 | Pedido y recepción tienen tickets propios con snapshots e importes correctos; compartir no prueba entrega | 5 |
| P31 | Reimpresión/compartir repetidos no mutan negocio ni inventario; errores permiten reintento | 5 |
| P32 | Backup/restore, bootstrap/replay y recuperación aplicable conservan documentos y vínculos | 6 |
| P33 | Máximo de partidas, listados sin consultas por fila, payload/ticket y uso medido dentro de presupuesto | 6 |
| P34 | Tablet/teléfono: teclado, scroll, texto ampliado, red ausente, cierre/reapertura y recepción real | 6 |
| P35 | Impresora disponible: ticket legible y reintento; registrar plataforma/perfil o pendiente físico | 6 |
| P36 | Analyze/builds y regresión pertinente aprobados; registrar fallos previos y casos omitidos | 6 |
| P37 | Dos pedidos distintos offline solapados quedan visibles al sincronizar; no falsa exclusividad global | 3–6 |

## Condición de cierre

P01–P33 y P36–P37 requieren evidencia automatizada/manual según el caso.
P34–P35 requieren hardware; sin él, registrar validación física pendiente y
limitar expresamente el alcance del cierre. No marcar un caso aprobado por
contar con la implementación o un build. Adjuntar evidencias a esta carpeta.


## Resultados de sesión 1 — 2026-11-19

Evidencia común: [[Evidencia/sesion-1-2026-11-19/README]]. Contrato:
[[Contrato S1]]. Ningún resultado acredita despliegue en terminal/servidor operativo.

| ID | Estado y límite | Evidencia real |
|---|---|---|
| P01 | Aprobado S1 sobre fixtures acreditados; respaldo operativo real no ensayado | SQLite v8/v9/v10 en ambos modos, 8 casos; PostgreSQL previo aislado, comparación de todas las filas |
| P02 | Aprobado S1 | 69 enfocadas: desconocida/sidecars/WAL, rollback/cierre abrupto, restore legado y v11 mediante staging; PG incompatible revierte |
| P03 | Aprobado integridad/orden S1; integración de edición explícita S2 pendiente | Triggers SQLite, FK compuesta PG, creación y reemplazo DAO/handler reales; fallo revierte y carrera bloquea |
| P04 | Aprobado contratos S1; incorporación a escritores S2–S4 pendiente | 43 fixtures idénticos en ambos runtimes, 50/51, UTF-8, enteros/unidades/precios/null/overflow/redondeo; parser HTTP real |
| P05 | Aprobado S1 | Drift generado, SQLite 43 tablas v11, PG operativo 44 tablas sin adiciones S1; notas/ER de código pendiente, --check y render Obsidian |
| P27 | Solo conservación migración/restore acreditada; comandos nuevos todavía ausentes | not_required y cero refs standalone permanecen; no se habilitó transporte nuevo |
| P32 | Parcial: backup/restore físico aprobado; recuperación lógica de datos nuevos bloqueada explícitamente | supplier_order_restore_test.dart; falta protocolo/validadores/ida-vuelta antes de escritores S2/S3/S4 |
| P33 | Límite contractual/HTTP acreditado; rendimiento UI/listados/ticket pendiente | 50 partidas / 80 KiB payload / parser vigente 100 KiB; prueba de sobre HTTP |
| P36 | Parcial | Analyze y Nest build aprobados, 69 enfocadas + 600 Nest + 12 PG aprobadas; Flutter global 3427/36 omitidas/2 fallos con límites documentados |

P06–P26, P28–P31, P34–P35 y P37 siguen pendientes; P27/P32/P33/P36
no se marcan aprobados integralmente. No hay recepción funcional implementada.




## Resultados de sesión 2 — 2026-11-19

Contrato: [[Contrato S2]]. Evidencia/logs:
[[Evidencia/sesion-2-2026-11-19/README]]. No acredita instalación operativa.

| ID | Estado y límite | Evidencia real S2 |
|---|---|---|
| P03 | Aprobado en alcance configuración | SQLite: selección, reemplazo explícito, retirada legada rechazada, undo de pareja/variante/creación. PG: migración real, reemplazo por handler y FK; HTTP con selección/retirada |
| P06 | Aprobado automatizado | Editor a 320/1024 px, kg/codec, inválidos, cero/null, advertencia de mínimo, cancelación y guardar sin cambios; comandos no alteran mínimos, saldos, movimientos ni alternativos |
| P07 | Aprobado | Snapshots/comercial/barcode/proveedores/receta/seguimiento/CSV legado; escritor antiguo omite y conserva; base explícita falsa se rechaza. Reapertura física y rechazo remoto preservan configuración |
| P08 | Aprobado | Tarea Reposición y recorrido público cancelar → revisar → guardar; borrador, diario serializado, recuperación/reintento, bases obsoletas y variantes omitidas. Proveedor por UUID; nombres iguales no crean relaciones |
| P09 | Aprobado | V2 exportar/revisar/importar/reexportar sin cambios, piezas y kg; acciones explícitas, unidad incorrecta y proveedor sin pareja detectados antes de guardar. Plantilla/notas de 22 columnas y ejemplos |
| P27 | Aprobado S2; flujos futuros pendientes | SQLite ambos modos: not_required/cero refs standalone; dependencias declaradas/validadas; capacidad standalone no lee endpoint ni red. Server_sync con refs, HTTP/preflight/pull real |
| P28 | Parcial general; aprobado para configuración S2 | Dos terminales HTTP/PG convergen, eco/replay y rechazo real restauran objetivo/proveedor. S3/S4 deben acreditar pedidos y recepciones |
| P32 | Configuración S2 aprobada; documentos pendientes | Restore físico ambos modos; recuperación lógica real con campos configurados, publicación/bootstrap/ida-vuelta/binder. Documentos nuevos siguen bloqueados por falta de validadores comerciales |
| P05 | Sin estructura adicional S2 | ER --check aprobado contra capturas S1 conservadas; no se migró un servidor operativo ni se presentaron ensayos como instalación |
| P36 | Parcial global, sin cierre general | Analyze/build/Nest y regresión pertinente acreditados. Flutter global final: 3443 aprobadas, 37 omitidas, 1 fallo previo de asignación/segundo plano, línea 756; error transitorio de compilación corregido y revalidado |

P10–P26, P29–P31, P33–P35 y P37 mantienen el alcance pendiente de S3–S6.
La configuración no acredita atomicidad de recepción, sugerencias ni tickets.


## Resultados de sesión 3 — 2026-11-19

Contrato: [[Contrato S3]]. Logs y alcance:
[[Evidencia/sesion-3-2026-11-19/README]]. Ensayos aislados; no instalación operativa.

| ID | Estado y límite | Evidencia real S3 |
|---|---|---|
| P05 | Sin cambios físicos adicionales; check aprobado | Se reutilizan tablas/migraciones S1; ER coincide con capturas conservadas |
| P10 | Aprobado S3 automatizado | SQLite en disco ambos modos; 3/7→4, >=objetivo, negativo/cero/null; producto medido con unidad comercial distinta y referencia atómica |
| P11 | Aprobado S3 automatizado | Producto/variante/proveedor/recurso inactivos, receta y sin seguimiento excluidos; consulta observable de configuración y acceso al editor |
| P12 | Aprobado alcance S3; recepción funcional en S4 | Confirmado resta, borrador no; pendientes entre proveedores al cambiar selección, cancelado/cerrado y faltante cerrado no reservan; agregado de recepciones definido, sin acreditar todavía el escritor S4 |
| P13 | Aprobado S3 | Borrador en archivo, cerrar/reabrir, reintento, notas/navegación/filtro, cantidades/precio cero en UI, snapshots confirmados; comparación persistida de balances y movimientos local/PG |
| P14 | Aprobado S3 | Renombrar proveedor y cambiar cotización conserva documento; contratos y replay/recuperación mantienen nombres, unidades, referencia, cantidad e importe congelados |
| P15 | Aprobado S3 | Confirmaciones concurrentes PG: una aceptación/un conflicto; cancelaciones de dos clientes HTTP, base obsoleta, ganador/replay y motivo visible; recuperación en otro borrador con IDs nuevos |
| P27 | Aprobado alcance S3; S4 pendiente | Ambos modos con refs declaradas; standalone not_required/cero filas event_refs; servicios remotos conservan gates y capacidad omitida en local; no promoción de historia |
| P28 | Aprobado alcance pedidos S3; recepciones futuras pendientes | Dos integraciones HTTP/PG reales: preflight/base/catálogo, push/pull, eco, rechazo con undo inverso de dependientes, reapertura y replay a otra terminal; recuperación explícita |
| P29 | Aprobado alcance S3; pantallas S5 pendientes | Widget de navegación abre mismo módulo desde Inventario/proveedor/informe; 320/1024 y texto 1.5, filtro y vuelta guardan borrador, edición y revisión/confirmación |
| P32 | Pedidos S3 acreditados; recepción/S6 pendientes | Integración real publicación→bootstrap Flutter→reexportación→publicación/bootstrap/binder con pedido confirmado; validador semántico rechaza snapshot adulterado; bloqueo conservado para recepción |
| P33 | Parcial | Dos consultas agrupadas de sugerencias sin consulta por fila; límites 50/80 KiB S1 y push de pedido individual; no medición integral de rendimiento/ticket S6 |
| P36 | Parcial por fallo previo y hardware | Analyze y Nest build verdes, 105 enfocadas, 2 HTTP, 3 PG y recuperación aprobadas; global Flutter 3454/38 omitidas/1 fallo previo de lector; Nest 609/397 omitidas |
| P37 | Aprobado alcance S3; regresión S6 pendiente | Dos clientes confirman pedidos independientes offline; tras sincronizar ambos permanecen y muestran advertencia por variante con pendiente común, sin exclusividad ni cancelación automática |

P16–P26, P30–P31 y validaciones físicas P34–P35 no se acreditan en S3.
Las cabeceras sintéticas de recepción en SQLite solo prueban que S3 impide cancelar
un pedido con recepciones; no son evidencia del flujo de recepción de S4.


## Resultados de sesión 4 — 19–20 de noviembre de 2026

Contrato: [[Contrato S4]]. Fuentes, comandos y logs:
[[Evidencia/sesion-4-2026-11-19/README]]. Ensayos aislados, sin instalación operativa.

| ID | Estado y límite | Evidencia real S4 |
|---|---|---|
| P05 | Sin estructura adicional S4; check aprobado | SQLite v11/tablas y migración PG S1 conservadas; ER coincide con capturas previas, no se presenta ensayo como instalación |
| P12 | Aprobado núcleo S3/S4 | Recepción real 3/4 deja 1 pendiente, remanente lo agota; cierre elimina pendiente y no altera stock; consulta conserva agregación entre proveedores S3 |
| P16 | Aprobado contrato/aplicación del núcleo; precarga/pantalla S5 pendiente | Recepción de 4 conserva documento pedido y entra por cantidad real; caso HTTP exacto acreditado. No hay botón público «Llegó conforme» |
| P17 | Aprobado automatizado núcleo | SQLite ambos modos, PG y HTTP: 3 de 4 → partial/1 pendiente; luego 1 → received, dos documentos/movimientos sin duplicados |
| P18 | Aprobado núcleo | Captura tipada omite cero; todo cero rechaza antes del evento; parser/PG rechaza recepción cero, ninguna entrada cero |
| P19 | Aprobado validación/aplicación; revisión visual S5 pendiente | Exceso sin intención falla; explícito acepta, precio real/cero solo en recibo, pedido/cotización/precios catálogo intactos. Acknowledgment conservado en evento |
| P20 | Aprobado núcleo | Cierre exacto de parcial conserva recibido/cerrado y libera pendiente sin movimientos; no recibe después; cancelación conserva regla sin recepciones S3 |
| P21 | Aprobado | HTTP/PG con venta real: saldo 3 → pedido 4 → venta 2 → una recepción 4 = 5. Parciales y ventas posteriores también convergen |
| P22 | Aprobado SQLite/PG | 50 partidas; fallo provocado en segunda partida revierte primera, cabecera/hijos/movimientos/balances/evento/estado; reintento original aplica una vez |
| P23 | Aprobado núcleo | Dos llamadas simultáneas SQLite, reintentos/duplicado PG, replay antiguo tras otra recepción, identidad distinta rechazada, reapertura; SIGKILL antes/después COMMIT recupera cero o una aplicación |
| P24 | Aprobado núcleo; recorrido público S5/S6 pendiente | Promise.all PostgreSQL sobre una base acepta una y crea un conflicto; dos terminales HTTP retiran perdedora y convergen sin duplicar |
| P25 | Aprobado núcleo | SQLite bloquea producto/variante/proveedor/recurso/unidad inactivos, vínculo retirado y factor/dimensión cambiados. PG bloquea recurso/actividad/factor sin efectos; no redirige |
| P26 | Aprobado núcleo; resolución pública S5 pendiente | Rechazo HTTP de recepción con cierre dependiente restaura inversa completa y conserva venta física posterior; stock converge. Inversa por delta conserva también saldo negativo y sucesores independientes |
| P27 | Aprobado alcance S4 | Recepciones standalone en disco/restauración conservan not_required/cero event_refs; refs declaradas/validadas por almacén común. Gate standalone no consulta capacidades/red; sin nuevos servicios remotos |
| P28 | Aprobado alcance núcleo S3/S4 | Tres HTTP finales: recepción y regresiones S3, preflight/dependencias/push/pull/eco, rechazo/cadena, reapertura y tercera terminal/replay convergen |
| P29 | Conservar aprobado S3; pantalla recepción/historial S5 pendiente | Regresión de pedidos incluida; intentos de recepción/cierre fallidos observables con motivo, sin ofrecer copia como borrador de compra |
| P32 | Recepciones S4 acreditadas; cierre integral S6 pendiente | Backup/restore staging real con recepción parcial en ambos modos; recuperación comercial publicación→bootstrap Flutter→reexportar→publicación/bootstrap/binder con parcial+cierre. Snapshot adulterado PG rechaza |
| P33 | Parcial | Máximo contractual 50 aplicado local/PG, fallo segunda partida y payload S1 dentro del parser; rendimiento integral/UI/tickets S6 no medido |
| P36 | Parcial global | Analyze/build y 151 enfocadas/3 HTTP/4 PG/recuperación aprobados. Nest 609/401 omitidas; global Flutter 3474/40 omitidas/1 fallo previo del lector, sin corrección ni cierre global |

No sumar suites superpuestas. P16/P19 visual y P30/P31 siguen en S5; hardware
P34/P35 y cierre integral S6 permanecen pendientes. Un caso omitido por guard/filtro
no está aprobado. No se usaron migraciones operativas ni resets para estas pruebas.


## Resultados de sesión 5 — 20 de noviembre de 2026

Contrato: [[Contrato S5]]. Fuentes, logs y revisión visual:
[[Evidencia/sesion-5-2026-11-20/README]]. Pruebas aisladas; no instalación operativa.

| ID | Estado y límite | Evidencia real S5 |
|---|---|---|
| P05 | Sin estructura adicional; check aprobado | SQLite v11/DDL S1 intactos; capturas acreditadas conservadas, no se presentan como instalación nueva |
| P14 | Aprobado documental S5 | Ticket del pedido y recepción conservan nombres/precios/cantidades tras renombrar catálogo y recibir después; pedido original comparado antes/después |
| P16 | Aprobado recorrido público automatizado | Llegó conforme precarga 4 pendientes/precio congelado y abre revisión; sin entrada antes de confirmar; 320/1024, ambos modos y texto 1.5; documento original inmutable |
| P17 | Aprobado también desde UI | Recepción 3/4 deja 1 y próxima conformidad precarga 1; dos recibos y saldo final 7 desde 3, sin duplicación |
| P18 | Aprobado también desde UI | Todo cero no confirma; en mixto kg/piezas la partida cero no aparece en el recibo ni genera movimiento |
| P19 | Aprobado revisión/aplicación pública automatizada y PNG revisados | Exceso sin aceptación bloquea, checkbox explícito acepta 5/4; precio cero/12.50/10 y desconocido conservan pedido/catálogo; kg/piezas y referencia monetaria identificados |
| P20 | Aprobado también desde UI | Diálogo muestra remanente 1 que deja de esperarse; cancelar diálogo no cambia; confirmar cierre no cambia saldo; cancelación de otro pedido sin recepción conserva historial |
| P22/P23 | Núcleo S4 revalidado; UI S5 acreditada | 204 enfocadas incluyen rollback/SIGKILL/idempotencia; doble toque y error después de COMMIT desde UI conservan una recepción y resultado original; reapertura de archivo ambos modos |
| P24/P26 | UI de intención/conflicto aprobada en simulación de transporte; núcleo HTTP/PG revalidado | Estado conflict inyectado + inversa real retiran recibo/saldo, muestran causa y permiten nueva captura sin reenviar; 3 HTTP reales conservan carrera/rechazo/ventas/replay; recorrido público con servidor real integral S6 |
| P27 | Aprobado alcance S5 | Recepción pública standalone persiste not_required/cero event_refs; comandos declaran refs por ruta común; 204 enfocadas mantienen gates/capacidad/red local sin nuevos transportes |
| P28 | Revalidado núcleo HTTP/PG; verificación integral S6 pendiente | 3 integraciones reales aprobadas; UI diferencia pending/not_required/delivered/conflict/rejected; ticket pendiente lo indica e invalidación bloquea envíos |
| P29 | Aprobado S5 automatizado | Accesos Inventario/proveedor/informe conservan mismo módulo; pendientes/historial→detalle; borrador S3 conserva filtro/navegación; revisión de recepción conserva texto y salida exige descarte explícito, sin prometer borrador persistido |
| P30 | Aprobado documental/visual automatizado | Tickets propios congelados, precio/unidad/referencia/importe, estimado/real/acumulado causal; PNG completos de piezas/kg/nombres largos; estado local/remoto; no acredita entrega |
| P31 | Aprobado aplicación con gateways/selectores falsos; físico pendiente | Generación y selector con error/reintento/cancelación, dos reimpresiones del mismo documento, bytes fijados y conteos/eventos/saldo intactos; rechazo observable bloquea compartir/impresión nuevos |
| P33 | Pendiente integral S6 | Sin medición nueva de rendimiento/máximo ticket en S5; límites/pruebas núcleo previos conservados |
| P34 | Parcial automatizado, físico pendiente S6 | 320/1024, texto 1.5, scroll, nombres largos, foco/teclado simulados, SQLite disco/reapertura; no terminal física |
| P35 | Pendiente físico S6 | Encoders/gateways/perfiles existentes probados con fakes; sin impresora ni papel real |
| P36 | Parcial | Analyze/enfocadas/UI/HTTP aprobados; global final 3488 aprobadas/40 omitidas/2 fallos (lector conocido y timeout del editor, 7 aisladas aprobadas). No hubo build nuevo ni cierre global/hardware |

No sumar suites superpuestas. P30/P31 aprobados en aplicación no significan entrega
al proveedor o impresión física. No se acredita persistencia de captura de recepción
sin confirmar; la salida informa descarte. No se usaron resets ni migraciones operativas.


## Resultado individual S6 — 20 de noviembre de 2026

Auditoría contra código y ejecuciones nuevas: [[Evidencia/sesion-6-2026-11-20/README]].
Guía: [[Guia de uso y entrega]]. “Aprobado” queda limitado al entorno aislado
y automatizado descrito; no acredita despliegue ni entrega física. Las rutas de
prueba se resuelven en Flutter, y los logs en evidencia S6; el inventario detallado
está en [auditoria-P01-P37.json](Evidencia/sesion-6-2026-11-20/auditoria-P01-P37.json).

| ID | Estado S6 | Resultado acreditado y límite | Código y evidencia |
|---|---|---|---|
| P01 | Aprobado aislado | Migración v8/v9/v10 a v11 conserva columnas previas en ambos modos; no respaldo operativo. | `offer_pricing_schema.dart; recognized_schema_v*.dart`; supplier_order_schema_test.dart; postgres-migration.log ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P02 | Aprobado aislado | Desconocida/sidecars conservados; staging, huella, integridad/FK y reapertura. | `database_restore_service.dart; safe_database_replacement.dart`; supplier_order_schema_test.dart; supplier_order_restore_test.dart ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P03 | Aprobado | Selección pertenece a pareja; reemplazo/retirada transaccionales en SQLite y PG. | `producto_dao.dart; producto-event.handler.ts; CreateSupplierOrders`; supplier_replenishment_local_test.dart; postgres-migration.log; configuration-http.log ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P04 | Aprobado | Ausencia/null/valor, tipos/rangos, exactitud monetaria y límites 50/51 y UTF-8. | `supplier_order_json.dart; payloads/supplier-*`; supplier_order_contract_test.dart; nest-global.log ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P05 | Aprobado documental | Exportación SQLite S6 idéntica byte a byte a captura S1; notas corregidas, ER regenerado/check. PG operativo no consultado S6. | `app_database.dart; migrations/1795046400000; tools/er`; comparacion-er.json; sqlite-schema.log; er-check.log ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P06 | Aprobado automatizado | Editor 320/1024, configuración por comando y receptor real sin cambios de stock/precios/mínimos. | `variant_editor_screen.dart; producto_command_service.dart`; supplier_replenishment_ui_test.dart; configuration-http.log ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P07 | Aprobado | Snapshots/escritores legados, barcode, catálogo y undo conservan campos; omisión no borra. | `supplier_replenishment_patch.dart; producto_actualizado_payload.dart`; supplier_replenishment_local_test.dart; configuration-http.log ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P08 | Aprobado | Reposición masiva, diario/reintento/acciones explícitas y UUID ante nombres iguales. | `capturar_reposicion_masiva.dart; articulo_import_csv.dart`; supplier_replenishment_bulk_test.dart; supplier_replenishment_task_test.dart ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P09 | Aprobado | CSV v2 exportar/importar/reexportar; unidad/pareja/UUID inválidos rechazan antes de aplicar. | `articulo_csv_contract.dart; articulo_catalog_csv.dart`; supplier_replenishment_local_test.dart; flutter-global-final.log (CSV) ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P10 | Aprobado | Fórmula 3/7→4, >=objetivo, negativos/cero/null y medidos. | `drift_supplier_order_store.dart: candidates`; supplier_order_local_test.dart; supplier_order_invariants_test.dart ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P11 | Aprobado | Actividad, receta, vínculo/seguimiento y configuración incompleta. | `drift_supplier_order_store.dart; drift_supplier_order_repository.dart`; supplier_order_local_test.dart ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P12 | Aprobado | Pendientes agregados de todos los proveedores; recepción/cierre y borradores no reservan incorrectamente. | `drift_supplier_order_store.dart: candidates`; supplier_order_local_test.dart; supplier_receipt_local_test.dart; flutter-http-final.log ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P13 | Aprobado | Borrador en archivo y navegación pública guardan notas/intención; confirmación sin stock. | `supplier_order_editor_screen.dart; supplier_order_command_service.dart`; supplier_orders_ui_test.dart; supplier_orders_public_server_test.dart; postgres-orders.log ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P14 | Aprobado | Proveedor/nombres/cotizaciones posteriores no reescriben snapshots ni acumulado causal del ticket. | `supplier_document_ticket.dart; SupplierOrderLine`; supplier_order_local_test.dart; supplier_documents_test.dart ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P15 | Aprobado | Bases/locks de confirmación/cancelación: una aceptación y conflicto explícito. | `supplier-order-event.handler.ts; supplier_order_event_handler.dart`; postgres-orders.log; supplier_orders_server_test.dart ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P16 | Aprobado automatizado | Conforme precarga remanente, exige revisión/confirmación; conserva pedido original. | `supplier_receipt_screen.dart`; supplier_receipts_ui_test.dart (ambos modos/anchos) ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P17 | Aprobado | Parcial 3/4 deja 1; segunda recepción agota; documentos únicos. | `drift_supplier_order_store.dart: receive`; supplier_receipt_local_test.dart; supplier_receipts_ui_test.dart; flutter-http-final.log ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P18 | Aprobado | Cero omitido; todo cero/recepción vacía rechazados, sin movimiento cero. | `confirm_supplier_receipt_command.dart; supplier_receipt_line.dart`; supplier_receipt_local_test.dart; supplier_receipts_ui_test.dart ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P19 | Aprobado automatizado | Exceso requiere aceptación; precio cero/real/desconocido no muta pedido ni venta/costo/cotización. | `supplier_receipt_screen.dart; supplier-receipt-effects.ts`; supplier_receipts_ui_test.dart; supplier_receipt_local_test.dart; postgres-receipts.log ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P20 | Aprobado | Cerrar parcial/cancelar sin recibos libera pendiente sin entrada ni reversión del stock recibido. | `supplier_order_detail_screen.dart; closeRemainder`; supplier_receipt_local_test.dart; supplier_receipts_ui_test.dart; postgres-receipts.log ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P21 | Aprobado | 3 → pedido 4 → venta real 2 → recepción 4 = 5, persistido y convergente. | `supplier-receipt-effects.ts; drift_supplier_order_store.dart`; supplier_receipts_server_test.dart / flutter-http-final.log ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P22 | Aprobado | Fallo de segunda partida revierte evento y todos los efectos en SQLite/PG. | `DriftLocalEventStore; SyncService; receipt effects`; supplier_receipt_local_test.dart; postgres-receipts.log ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P23 | Aprobado | Doble toque/reintento/reentrega/replay/SIGKILL; otra intención con misma identidad rechazada. Restore reintenta sin duplicar. | `supplier_intent.dart; _alreadyApplied; receiptApplied`; supplier_receipt_crash_test.dart; supplier_receipt_local_test.dart; supplier_receipt_backup_test.dart; postgres-receipts.log ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P24 | Aprobado automatizado real | Dos archivos SQLite reciben sobre misma base; conflicto remoto real mostrado en UI; revisión nueva y convergencia. | `SyncService; supplier_order_detail_screen.dart`; supplier_orders_public_server_test.dart; supplier_receipts_server_test.dart; postgres-receipts.log ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P25 | Aprobado | Actividad/recurso/unidad/dimensión/factor modificados bloquean sin redirección. | `supplier_order_event_handler.dart; supplier-order-event.handler.ts`; supplier_receipt_local_test.dart; postgres-receipts.log ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P26 | Aprobado automatizado real | Inversa completa por delta conserva venta posterior y sucesores; UI revisa intención del rechazo real. | `drift_supplier_order_store.dart: restore; sync.service.ts`; supplier_receipts_server_test.dart; supplier_orders_public_server_test.dart; supplier_receipt_local_test.dart ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P27 | Aprobado automatizado | Refs declaradas/validadas; standalone not_required/cero event_refs; gate bloquea health/push/pull/preflight/WS; no promoción. | `DriftLocalEventStore; SyncNetworkGate; SupplierReplenishmentAvailability`; supplier_receipt_local_test.dart; supplier_receipt_backup_test.dart; sync_network_gate_test.dart; product_suppliers_transport_safety_test.dart ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P28 | Aprobado aislado | Preflight/dependencias/push/pull/eco, rechazo, reapertura, replay a tercera terminal y convergencia real. | `sync_preflight_service.dart; sync_push_service.dart; sync_pull_service.dart`; flutter-http-final.log; configuration-http.log ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P29 | Aprobado automatizado | Tres accesos al módulo; filtro/borrador conservados; detalle/historial/recuperación pública. | `inventory_management_screen.dart; proveedor_form_screen.dart; remaining_stock_screen.dart`; supplier_order_navigation_test.dart; supplier_orders_ui_test.dart; supplier_orders_public_server_test.dart ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P30 | Aprobado aplicación | Dos tickets congelados correctos, cantidades/unidades/precios/acumulado; PNG reales. Entrega externa no acreditada. | `SupplierDocumentTicket; TicketImageGenerator`; supplier_documents_test.dart; performance-final.log; visual/*.png ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P31 | Aprobado aplicación | Compartir/reimprimir/error/reintento/cancelación con gateways falsos no cambia documentos/eventos/stock; físico P35. | `SupplierDocumentScreen; TicketPrintAction`; supplier_documents_test.dart; flutter-focused-final.log (printing) ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P32 | Aprobado aislado | Restore staging y reintento en ambos modos conserva catálogo/configuración/venta/caja/eventos/docs/stock; recuperación real parcial+cierre/bootstrap/binder. Sin respaldo operativo disponible. | `DriftDatabaseRestoreService; RecoveryPublicationService; SqliteBaselineBootstrapInstaller`; supplier_receipt_backup_test.dart; recovery-http.log; recovery-commercial-flutter.log; flutter-http-final.log ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P33 | Parcial | 50 partidas y 1000 variantes medidos; 2 SELECT sugerencias/1 listado, PNG ~33 mil px/116 MB RGBA. No presupuesto aprobado ni memoria/transporte físico de terminal. | `drift_supplier_order_store.dart; TicketImageGenerator`; performance.json; performance-final.log; supplier_order_delivery_test.dart; nest-global.log (HTTP parser) ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P34 | Parcial | 320/1024 y texto 1.5, foco/scroll/cierre/reapertura/offline automatizados; teléfono/tablet físicos no ejecutados. | `supplier_receipt_screen.dart; supplier_order_editor_screen.dart`; flutter-focused-final.log; logs/devices.log; capturas S5 ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P35 | No ejecutado físico | Cola Brother_DCP_T530DW detectada en macOS; gateway POS solo Windows o Bluetooth Android, macOS unsupported. Sin papel/legibilidad/reintento físicos observables. | `printer_gateway_factory.dart; AndroidBluetoothPrinterGateway`; logs/printers.log; flutter-focused-final.log acredita solo fakes ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P36 | Parcial | Analyze/builds y regresión pertinente ejecutados; resultado global final y fallos previos detallados en README. No convertir omisiones en aprobación. | `repositorios Flutter/NestJS y sus suites`; analyze-final.log; flutter-global-final.log; flutter-build-macos.log; flutter-build-apk.log; nest-global.log; nest-build.log ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |
| P37 | Aprobado | Dos pedidos distintos offline conservados; advertencia de solapamiento después de sync sin exclusividad global. | `watchOrders/overlapping; SupplierOrdersScreen`; supplier_orders_server_test.dart / flutter-http-final.log ([evidencia S6](Evidencia/sesion-6-2026-11-20/README.md)) |

La entrega integral permanece **incompleta**: P33/P34/P35/P36 no están aprobados
completos. No se abre una séptima sesión. Los pendientes físicos se conservan en
S6; tampoco se acredita respaldo operativo ni instalación productiva.
