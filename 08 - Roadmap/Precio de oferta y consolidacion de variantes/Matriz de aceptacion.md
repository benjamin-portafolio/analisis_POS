---
tipo: matriz_aceptacion
estado: verificada_en_ensayo_sesion_6_piloto_pendiente
actualizado: 2026-10-31
---

# Matriz de aceptación — precio de oferta

La tabla especifica los resultados esperados. La evidencia parcial ejecutada
de S2/S3 se registra abajo; no convierte todos los casos en aprobados. Lectura
de código y ejemplos JSON no equivalen a pruebas funcionales. N1–N4 remiten
a decisiones confirmadas por el usuario el 2026-10-30 en
[[Contrato funcional y de eventos]]. Los resultados esperados ya las incorporan;
cada sesión registrará
prueba/fixture, resultado y evidencia, sin convertir expectativas en resultados.
F = Flutter; N = NestJS; BD = bases aisladas. R = respaldo real requerido para
certificar producción (no necesario para empezar pruebas sintéticas).

| ID | Caso / estímulo | Resultado esperado | Sesión / entorno |
|---|---|---|---|
| A01 | Oferta null/ausente en alta legada | Sin oferta; normal/costo intactos | 2–3 F/N |
| A02 | Oferta 0, negativa, fracción, bool, string JSON o > máximo | Rechazo sin escritura parcial | 2–3 F/N |
| A03 | Normal 1, oferta 1, costo 0; costo null | Ambos costos conservan significado; oferta igual mantiene origen offer | 2–4 F/N |
| A04 | Oferta > normal; bajar normal por debajo de oferta | N1 confirmada: rechazar ambos sin escritura parcial | 2–3 F/N |
| A05 | Importes individuales válidos, producto/suma fuera de rango | Rechazar línea/venta completa; sin overflow JS/double | 2–4 F/N |
| A06 | Activar venta vacía, reiniciar, agregar producto | Cabecera/mode persistidos; nuevo elegible usa oferta | 4–5 F |
| A07 | Venta nueva y cambio de pestaña/usuario | Nueva inicia normal; cada venta recupera su estado propio | 4–5 F |
| A08 | 2 piezas a 2500, oferta 2000, costo 1000 | Activar total 5000->4000; costo unitario sigue 1000 | 4 F/N |
| A09 | Venta mixta, un producto sin oferta | Solo elegibles cambian; fallback normal queda origen normal | 4–5 F |
| A10 | Normal=oferta, activar | Mismo total, origen offer, revisión cambia; no inferir modo del total | 4 F |
| A11 | Desactivar tras cambio de catálogo | N3: normal capturado y costo original; no catálogo actual | 4 F |
| A12 | Vista previa y cancelación | N2: preview refleja revisión; cancelar no escribe; confirmar obsoleto rechaza | 4–5 F |
| A13 | Catálogo cambia mientras borrador está abierto | Líneas anteriores intactas; nuevas capturan nueva versión/precios | 3–4 F |
| A14 | Retirar oferta tras captura, después activar | Línea conserva oferta capturada; nueva línea usa normal | 4 F |
| A15 | Agregar mismo producto con condiciones iguales/distintas | Iguales suman; distinto origen, precios, versión o consumo abre otra línea | 4 F |
| A16 | Alternar con líneas que podrían fusionarse | IDs/orden/cantidad conservados; sin fusión ni centavos redistribuidos | 4 F |
| A17 | 700 g a 5000/kg, oferta 4000/kg | N4: 700 g, 3500->2800; mismo consumo físico | 4 F/N |
| A18 | Capturar importe 1000 con oferta 4000/kg; desactivar | 250 g y 1000; N4 al desactivar 250 g y 1250 | 4 F |
| A19 | Objetivo 100, precio 300/ref 10 | 4 átomos, cobro 120; UI muestra resultado real | 4 F |
| A20 | Medio centavo y menos de medio por línea medida | Half-up; total cero permitido por medida; crédito sigue exigiendo >0 | 4 F/N |
| A21 | Medida con precisión no representable, ambas entradas o modo incompatible | Rechazo sin captura; reglas de unidad/átomos vigentes | 4–5 F |
| A22 | Cambiar modo/pestaña/precio/unidad durante diálogo HID/cámara/manual/báscula | Condiciones esperadas obsoletas rechazan; no cambia venta destino | 4–5 F |
| A23 | Fallar al escribir cualquier línea del cambio global | Rollback de evento, refs, modo, líneas, revisión y total | 4 SQLite |
| A24 | Timeout/reintento con mismo operation_id aplicado | Mismo resultado/event_id; no duplica ni reevalúa base obsoleta | 4 SQLite |
| A25 | Mismo operation_id con otra intención | Rechazo; no reinterpretar identidad | 4 SQLite |
| A26 | Reaplicar después de otra edición/cobro/limpieza | No reabre, no resucita ni sobrescribe estado posterior | 4 SQLite |
| A27 | Cobro y tarifa compiten con misma revisión | Solo uno gana; perdedor falla sin efectos; pago exige total actual | 4 SQLite |
| A28 | Línea añadida/eliminada mientras preview abierto | Revisión/conjunto cambia; no aplicación parcial | 4 F |
| A29 | Borrador previo sin snapshots nuevos | Valores intactos y origen unknown; cobro vigente permitido, toggle global bloqueado | 2/4 F |
| A30 | Venta histórica ausente y venta mixta legado/v2 | No inventar origen; JSON round-trip conserva v2 y campos viejos | 2/4 F/N |
| A31 | Consumo igual; cambia precio/costo/barcode de catálogo | Cobro conserva captura; precio y consumo pueden referir eventos distintos | 4 F/N |
| A32 | Cambia receta/directo/unidad/referencia antes de cobro | Bloqueo de borrador conservado, revisión humana sin cobro parcial | 4 F |
| A33 | Evento de precio inválido/ajeno/no aceptado o precio/origen manipulado | Espera dependencia o conflicto/rechazo según etapa; no comparación con precio vigente | 2/4 F/N |
| A34 | Venta cobrada offline llega tras retirar variante | Eventos históricos válidos permiten recepción; mismo UUID/total/recurso | 2/6 N/BD, R |
| A35 | Editor cambia barcode/proveedor/receta/stock mínimo | Oferta y conocimiento conservados en snapshot y bases | 3 F/N |
| A36 | Masiva conservar/establecer/retirar; fallo/reintento | Intención exacta, diario e idempotencia; stock intacto | 3 F/N |
| A37 | CSV viejo y nuevo: vacío, establecer, retirar, contradicción | Viejo/vacío conserva; null solo explícito vía acción; inválido rechaza fila | 3 F |
| A38 | Cliente antiguo escribe sobre base con oferta conocida | Conflicto sin borrar oferta, incluidos retiro/borrado de producto | 2–3 F/N |
| A39 | Promoción ausencia->null conocido y después escritor antiguo | Promoción sin cambio comercial; no retroceso de conocimiento | 2–3 F/N |
| A40 | Conflicto, undo en cadena, eco y replay desde cero | Oficial/oferta/presencia exactas; sin desaparición ni resurrectar retirados | 2–3/6 F/N |
| A41 | Ticket/reimpresión, efectivo/transferencia/crédito | Precio/total/pago realmente cobrados; caja y saldo consistentes | 4–6 F/N |
| A42 | Reporte margen/ventas de antes y después | Costo histórico intacto; ingresos según cobro; unknown no se atribuye a oferta | 4–6 F |
| A43 | Devoluciones parciales sucesivas con redondeo | Diferencias acumuladas; suma total original, costo/recurso históricos | 4–6 F/N |
| A44 | Devolución antigua y cancelación; tarifa vigente distinta | Ignora tarifa actual; conserva límites y destinos receta/directo | 4–6 F/N |
| A45 | SQLite conocida antigua, segunda apertura | Migración una vez, sin pérdida ni reset ni eventos de negocio nuevos | 2/6 BD, R |
| A46 | SQLite versión 8 con distinta huella; esquema desconocido | Reconocer solo huellas soportadas; desconocida intacta incluidos WAL/SHM | 2/6 BD, R |
| A47 | Error/interrupción de migración/restore | Rollback o recuperación verificable; conserva original y última base válida | 2/6 BD |
| A48 | Restore viejo reconocido/corrupto/hash incorrecto | Migra staging válido; corrupto/incompatible rechaza sin borrar destino | 2/6 BD, R |
| A49 | PostgreSQL upgrade/segunda ejecución y replay | IDs, ventas, pagos, eventos, stock y checkpoints anteriores conservados | 2/6 BD, R |
| A50 | Server_sync dos terminales y cliente nuevo desde cero | Oferta/snapshots convergen por eventos; borradores permanecen locales | 3–6 F/N/BD |
| A51 | Standalone comandos/push/pull/health/preflight/WS | Refs declaradas/validadas; cero filas event_refs; not_required; ninguna red | 2–6 F |
| A52 | Store del nuevo evento local en server_sync | not_required incluso tras reapertura; no push; refs sí persistidas | 4 F |
| A53 | Servidor sin offer_pricing_v2 y terminal antigua | Cliente nuevo no habilita oferta; antiguas fuera del piloto hasta actualizar | 2/5–6 F/N |
| A54 | Consolidación posterior de duplicados | Solo manifiesto aceptado; retiros lógicos, historia y saldos intactos | Fuera de sesiones 1–6; R |

## Condición de salida por evidencia

Sesión 1 cerrada: contrato/matriz/mapa y decisiones N1–N4 aceptadas e
incorporadas. Sesiones 2–5 ejecutan casos propios con fixtures y BD de ensayo.
Sesión 6 cruza todos los resultados, hardware y respaldo real. No se declara
compatibilidad de producción con solo HEAD o una migración sintética verde.


## Evidencia parcial de sesión 2 — 2026-10-30

Véase [[Evidencia/sesion-2-2026-10-30/Verificacion sesion 2]]. A01–A05, A30,
A33–A34 y A38–A40 tienen cobertura de receptor/contratos/proyecciones dentro de
sesión 2; las superficies UI/comandos posteriores de esos casos siguen pendientes.
A45–A49 se probaron con esquemas/fixtures acreditados, incluida conservación,
segunda apertura, WAL, muerte tras ALTER, restore y rechazo no destructivo;
**no** con el esquema instalado real. A51 conserva regresiones por modo; A53
anuncia capacidad del receptor, con gating de escrituras a completar en sesión 3.
Esto no marca A01–A53 globalmente aprobados ni certifica producción. Los casos de
borrador/tarifa/UI, dos terminales y hardware conservan sus sesiones previstas.


## Evidencia de sesión 3 — 2026-10-30

Véase [[Evidencia/sesion-3-2026-10-30/Verificacion sesion 3]] y su auditoría.
A01–A04 tienen cobertura adicional de comandos/UI/CSV; A03/A05 aún requieren
los casos del motor de venta S4. A35–A37 están verificados para catálogo con
conservación, revisión, rollback SQL y reintento/reapertura del diario. A38–A40
se acreditan en catálogo mediante receptor, preflight, rechazo/borrado antiguo,
undo en cadena, sucesor y replay HTTP. A50 se verificó **solo para catálogo**:
dos terminales SQLite independientes y terminal nueva, no dispositivos físicos.
A51 conserva reglas de refs/modo y regresión; A53 agrega política de captura por
endpoint y bloqueo de push sin capacidad. No certifica terminales instaladas ni
piloto. A13 conserva su parte de nuevas capturas/borrador para S4. A06–A34 de
venta/tarifa, A41–A44 y A52 mantienen las etapas previstas. A45–A49 conservan
límites de S2 y respaldo real. A54 no se ejecutó.


## Evidencia de sesión 4 — 2026-10-31

[[Evidencia/sesion-4-2026-10-31/Verificacion sesion 4]] registra comandos y bases
reales de ensayo: A03/A05 y A06–A11/A13–A20/A23–A31/A33/A41–A44/A52 reciben
cobertura del motor, contratos, cobro, lectores y ajustes. A12/A22/A28 prueban preview
sin escritura y guardas obsoletas en servicios/coordinador; presentación y confirmación
visual N2 pertenecen a S5. A07 se prueba por identidad/pestañas y reapertura SQLite;
no equivale a dispositivo físico. A21/A32 conservan además regresiones vigentes de
precisión/consumo en suite completa. A30 conserva unknown legado y venta mixta.

A50 se amplía a ventas confirmadas: HTTP Flutter→NestJS/PostgreSQL→pull/replay en
bases SQLite independientes, conservando precio histórico distinto del evento de
consumo; no se sincronizan borradores. A51 mantiene regresión por modos y A52 evento
local not_required/refs según modo; sin habilitar red standalone. A41–A44 incluyen
cash/transfer/credit local y recepción PostgreSQL, ticket/reportes con snapshot,
devolución/anulación histórica HTTP con catálogo distinto y tests de redondeo vigentes.
No se imprimió ni se acreditó hardware real. A45–A49 se reejecutan en fixtures de la
suite y mantienen límites de S2/respaldo real. A53 conserva bloqueo de capacidad y
su UX/piloto sigue en S5–S6. A54 permanece fuera de alcance.

Resultados finales: 3218 Flutter aprobadas/27 omitidas (8 HTTP de oferta ejecutadas),
132 pertinentes PostgreSQL/NestJS y 527 unitarias NestJS. Esto no marca la matriz
completa como aceptada para producción ni sustituye S5/S6.


## Evidencia de sesión 5 — 2026-10-31

A06–A07/A09/A12/A17–A18/A22/A27–A29 y UX de A53 reciben cobertura adicional
mediante botón/preview/etiquetas/capturas/pago reales sobre SQLite aislada. A10/A11
se revisan también en UI; los snapshots, cálculos y guardas se reutilizan de S4.
Se ejecutan búsqueda, HID/cámara simulados, edición, peso/importe, asignación/alta
desde Caja y pesaje con gateway fake; ticket visual con total efectivo $64.00.

**3238 aprobadas / 35 omitidas, sin fallos**, analyze limpio, 20 pruebas nuevas de UI y 35 del conjunto
ampliado de asignación/alta/pesaje. No sumar conjuntos solapados. 23 PNG en tres
tamaños, errores y texto 160 %. Las integraciones HTTP omitidas no se declaran
aprobadas de nuevo. Ver [[Evidencia/sesion-5-2026-10-31/Verificacion sesion 5]].

Esto acredita ensayo automatizado y revisión visual, no compatibilidad física ni
aceptación para producción. Siguen pendientes dispositivos, impresión física,
respaldo/esquema/versiones instaladas y piloto. S5 no tiene cierre integral físico;
S6 debe integrar esos pendientes. A54 permanece fuera del alcance.


## Resultado por caso — sesión 6 (2026-10-31)

**Piloto pendiente.** Usuario confirma que no dispone de datos ni dispositivos de
producción. “Ensayo aprobado” abajo significa automatizado con fixtures; no
aceptación física/comercial. Se conservaron resultados esperados originales.
Véase [[Evidencia/sesion-6-2026-10-31/Verificacion sesion 6]] y `resultados.md`.

Fuentes de prueba (rutas relativas a sus proyectos; todas ejecutadas de nuevo S6):

- **C** Flutter `test/application/commands/articulos/offer_catalog_test.dart`.
- **B** Flutter `test/application/commands/articulos/offer_bulk_rollback_test.dart`.
- **D** Flutter `test/application/commands/ventas/offer_draft_pricing_test.dart`.
- **U** Flutter `test/presentation/pages/caja/offer_pricing_ui_test.dart`, `ui-visual-final.log` y PNG.
- **K** Flutter `test/application/sync/offer_pricing_contract_test.dart`.
- **M** Flutter `test/data/local/drift/offer_pricing_migration_test.dart`, `migration-final2.log`.
- **G** Flutter `test/domain/ventas/measured_sale_calculator_test.dart`.
- **H** Flutter `test/integration/offer_catalog_server_test.dart`, nueve casos HTTP reales en `offer-http-s6.log` y suite final.
- **N** NestJS `src/sync/{producto-event.handler,venta-event.handler,sale-adjustments}.postgres.spec.ts`, `src/sync/payloads/offer-pricing-contract.spec.ts` y `src/migrations/1793404800000-AddOfferPricing.postgres.spec.ts`, incluidos en `nest-postgres-final2.log`.
- **F** Regresión Flutter `flutter-final.log`: `test/application/commands/ventas/venta_borrador_command_service_test.dart`, pruebas de confirmación/ajustes en esa carpeta; `test/data/local/import/articulo_import_csv_test.dart`, importación/lotes; `test/core/di/proveedor_dependencies_test.dart`, `test/data/local/drift/drift_local_event_store_test.dart`; `test/application/sync/offer_pricing_availability_test.dart`; pruebas de precisión/diálogos en `test/presentation/pages/articulos/`, lectores/asignación/pesaje en `test/presentation/pages/caja/` e informes en `test/presentation/pages/informes/models/sales_reports_calculator_test.dart`.

Las claves localizan la prueba y el log; no representan conteos adicionales.
La suite final incluye H habilitado; otras integraciones omitidas quedan excluidas.

| ID | Estado S6 | Pruebas | Evidencia concreta / límite |
|---|---|---|---|
| A01 | Ensayo aprobado | C/K/N | Legado ausente y null; normal/costo intactos |
| A02 | Ensayo aprobado | K/N/M | Tipos/rango inválidos rechazados |
| A03 | Ensayo aprobado | C/D/N | Costo 0/null y normal=oferta con origen explícito |
| A04 | Ensayo aprobado | C/N/M | N1 también al bajar normal |
| A05 | Ensayo aprobado | D/K/N | Overflow de línea/venta y rollback |
| A06 | Ensayo aprobado; dispositivo pendiente | D/U | Vacía durable, agregado posterior, reapertura |
| A07 | Ensayo aprobado; dispositivo pendiente | D/U | Pestañas/identidad, reinicio y nueva normal |
| A08 | Ensayo aprobado | D/N | 2 piezas 5000→4000; costo capturado |
| A09 | Ensayo aprobado | D/U | Mezcla, fallback normal sin etiqueta falsa |
| A10 | Ensayo aprobado | D/U | Igual total cambia origen/revisión |
| A11 | Ensayo aprobado | D/U | Normal capturado tras cambio de catálogo |
| A12 | Ensayo aprobado | D/U | Preview/cancelar sin escritura y base obsoleta |
| A13 | Ensayo aprobado | C/D/H | Precio anterior/nuevo, agrupación y eventos separados |
| A14 | Ensayo aprobado | D | Retirada de oferta no reescribe captura anterior |
| A15 | Ensayo aprobado | D/H | sameConditions agrupa solo capturas iguales |
| A16 | Ensayo aprobado | D | Cambio global conserva IDs/orden/cantidad |
| A17 | Ensayo aprobado; dispositivo pendiente | D/U/N | 700g, 3500→2800, cantidad física constante |
| A18 | Ensayo aprobado; dispositivo pendiente | D/U | Importe1000→250g; desactivar1250 |
| A19 | Ensayo aprobado; dispositivo pendiente | D | Ceil 4 átomos/120; diálogo cantidad de regresión |
| A20 | Ensayo aprobado | D/N/G | Half-up, cero medido y restricciones de pago |
| A21 | Ensayo aprobado; dispositivo pendiente | G/F | Precisión/unidad/entradas incompatibles rechazadas |
| A22 | Ensayo aprobado; dispositivo pendiente | U/F | Diálogos obsoletos rechazan; entradas simuladas |
| A23 | Ensayo aprobado | D | Triggers abortan líneas/cabecera/marcador/refs, todo revierte |
| A24 | Ensayo aprobado | D/U/H | Misma identidad tras respuesta perdida/reapertura |
| A25 | Ensayo aprobado | D | Identidad repetida con intención distinta rechaza |
| A26 | Ensayo aprobado | D | Retry/replay tras cobro/limpieza no reabre |
| A27 | Ensayo aprobado | D/U | Carrera ambos órdenes y pago obsoleto |
| A28 | Ensayo aprobado | D/U | Revisión obsoleta al cambiar conjunto, rollback completo |
| A29 | Ensayo aprobado | D/U/M | Legado unknown conserva importes y bloquea toggle |
| A30 | Ensayo aprobado | K/N/D | Legado/mixto round-trip sin inventar snapshots |
| A31 | Ensayo aprobado | D/H/N | Precio/costo capturados; evento consumo independiente |
| A32 | Ensayo aprobado | F | Regresión de confirmación y consumo incompatible |
| A33 | Ensayo aprobado | K/N | Precio/evento/dependencias manipulados rechazados |
| A34 | Ensayo aprobado | H/N | S6 HTTP: venta500, variante retirada, replay/saldo5 |
| A35 | Ensayo aprobado | C/F | Barcode/proveedor/costo/receta/mínimo conservan oferta |
| A36 | Ensayo aprobado | C/B | Masiva/diario, aborto SQL, reapertura/retry |
| A37 | Ensayo aprobado | C/F | CSV anterior y nuevo, conservar/retirar/contradicciones |
| A38 | Ensayo aprobado | H/N/K | Escritor/borrado antiguo sobre base conocida rechazados |
| A39 | Ensayo aprobado | H/N/K | Null conocido no retrocede a ausencia |
| A40 | Ensayo aprobado | H/K | Undo cadena/perdedor, sucesor, eco y nueva terminal |
| A41 | Ensayo aprobado; dispositivo pendiente | D/U/N/F | Cash/transfer/credit y ticket efectivo; impresión pendiente |
| A42 | Ensayo aprobado | D/F | Ingreso/margen/costo histórico sin reclasificar unknown |
| A43 | Ensayo aprobado | D/N/F | Devolución acumulada y redondeo original |
| A44 | Ensayo aprobado | D/N/F | Anulación/legado ignoran catálogo actual |
| A45 | Fixture aprobada; respaldo real pendiente | M | Arranque AppDatabase directo, dos aperturas, todas columnas previas |
| A46 | Fixture aprobada; respaldo real pendiente | M | Huella desconocida principal/WAL/SHM conservados |
| A47 | Fixture aprobada; corte eléctrico físico no ensayado | M | Abortar ALTER/muerte hijo/recuperación diario |
| A48 | Fixture aprobada; respaldo real pendiente | M | Restore staging, hash origen intacto y destino conservado |
| A49 | Fixture aprobada; respaldo real pendiente | N | runMigrations/segunda/up repetido, 14 tablas con crédito poblado |
| A50 | Ensayo aprobado; terminales instaladas pendientes | H | Dos terminales independientes y nueva desde cero, sin borradores remotos |
| A51 | Ensayo aprobado | D/C/F | Refs validadas ambos modos, DI sin HTTP/WS en standalone |
| A52 | Ensayo aprobado | D/F | Tarifa local not_required; refs solo server_sync y reabre sin push |
| A53 | Ensayo aprobado; versiones reales pendientes | H/U/F | Capacidad por endpoint, no push sin soporte; rollout instalado pendiente |
| A54 | No ejecutado / excluido | — | Fuera de alcance; consolidación posterior con manifiesto |
