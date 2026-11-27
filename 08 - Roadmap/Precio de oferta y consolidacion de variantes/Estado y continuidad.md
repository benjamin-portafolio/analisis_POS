---
tipo: continuidad
estado: sesion_6_verificada_en_ensayo_piloto_pendiente
actualizado: 2026-10-31
---

# Estado y continuidad — precio de oferta

## Punto de reanudación

**Sesión 6 verificada en ensayo automatizado; piloto de producción pendiente.**
Usuario confirmó que por ahora no dispone de datos ni dispositivos de producción.
No se recibió respaldo real ni se acreditaron versiones/esquemas instalados,
hardware o binarios finales. No declarar preparada para piloto ni producción.

Resultado final S6: **3249 Flutter aprobadas / 27 omitidas**, nueve HTTP de oferta
incluidas, **812 NestJS/PostgreSQL aprobadas**, analyze y generación Drift correctos,
generado sin cambios y 23 PNG. Tres archivos de pruebas ampliados; no fue necesario
cambiar código productivo. Se preservó todo el delta S2–S5 y cambios ajenos.

Leer [[Evidencia/sesion-6-2026-10-31/Verificacion sesion 6]],
[[Matriz de aceptacion]] (resultado individual A01–A54),
[[Procedimiento de despliegue piloto y recuperacion]] y `resultados.md` en evidencia.
Siguiente: recibir respaldo consistente y builds/versiones por terminal/servidor,
ensayar su esquema físico/restore real y hardware; fijar commits/binarios de
entrega, repetir sobre ellos y aceptar las puertas del procedimiento antes de
habilitar un piloto. La consolidación y selección por producto siguen posteriores.

## Decisiones confirmadas por el usuario

1. Producción funciona en `server_sync`.
2. Oferta opcional por variante, además de precio normal y costo estándar.
3. Botón global para venta abierta y productos agregados después; sin oferta
   configurada conservar normal.
4. Activar oferta no cambia costo estándar.
5. Conservar datos de producción, historial y existencias.
6. Selección individual por producto se analizará posteriormente.

## Reglas adicionales confirmadas

El usuario aceptó las cuatro recomendaciones el 2026-10-30; son decisiones
confirmadas y no deben volver a consultarse:

1. **N1:** oferta <= normal, incluida edición posterior de normal.
2. **N2:** vista previa y confirmación del recálculo al activar/desactivar con
   líneas; cambio inmediato sobre venta vacía.
3. **N3:** al desactivar restaurar normal capturado, sin refrescar catálogo.
4. **N4:** conservar cantidad física en líneas por peso/importe y recalcular total.

Contrato y matriz incorporan las cuatro decisiones, incluidos A04, A11–A12
y A17–A18. No quedan reglas de negocio pendientes para cerrar la sesión 1.
Las decisiones de consolidación por registros reales y selección individual
pertenecen a etapas posteriores.

## Decisiones técnicas resueltas en el diseño

- Evento tipado `tarifa_venta_borrador_cambiada`, agregado `sale_draft`, local y
  not_required en ambos modos. Añadirlo a la lista local del store para que
  server_sync no lo transforme en pendiente por error.
- Una transacción para evento, refs, modo, todas las líneas, revisión y total;
  operation_id estable igual a event_id, consulta del resultado antes de exigir
  base, revisión exacta compartida con cobro y ninguna aplicación parcial.
- Snapshots v2 normal/oferta/efectivo/origen, selección inherit y evento histórico
  de precio; clave/evento de consumo conservan su significado separado.
- Catálogo posterior no reescribe capturas; agrupar por todas las condiciones,
  sin fusionar líneas al alternar. Nuevas capturas reciben condiciones actuales.
- Legado unknown sin reconstrucción especulativa: conservar precio/costo/total;
  bloquear toggle completo si hay líneas sin alternativas acreditadas y ofrecer
  terminar con captura existente o recapturar explícitamente.
- Oferta ausente conserva en intenciones parciales; null retira. Snapshot v2
  completo declara todas las ofertas. Conocimiento monotónico y rechazo de
  escritor antiguo sobre base conocida; no merge oculto en el evento aceptado.
- Capacidad propuesta offer_pricing_v2, receptor primero y todas las terminales
  actualizadas antes de activar uso comercial; ventas offline legadas se drenan.
- SQLite aditiva con huella física y ruta versionada; arranque/restore coordinados
  sin reset. PostgreSQL aditivo y JSONB compatible, eventos anteriores intactos.
- Conservar redondeo half-up por línea, ceil de cantidad por importe y devolución
  acumulada del total original; no cambiar consumo por seleccionar tarifa.
- Refs declaradas/validadas en ambos modos; persistencia solo server_sync.
  Standalone sin push/pull/preflight/health/WS ni conversión de eventos locales.

Estas son resoluciones técnicas para implementar, no certificación de código.
Conservar el recurso de inventario y separar la consolidación de precios de la
conversión a directo sigue siendo recomendación para un manifiesto posterior.

## Avance

| Sesión | Estado | Evidencia |
|---|---|---|
| 1. Contrato | Cerrada; N1–N4 confirmadas e incorporadas | Contrato, matriz A01–A54, mapa y ejemplos JSON |
| 2. Esquemas y servidor | Implementada y verificada en fixtures; producción sin certificar | Evidencia S2; 41 casos Flutter específicos, 93 NestJS/PostgreSQL; defecto financiero previo separado |
| 3. Catálogo Flutter | Cerrada en ensayo aislado; sin despliegue | Evidencia S3: catálogo, UI, CSV/masiva, auditoría y 6 HTTP reales |
| 4. Borrador y cobro | Cerrada en ensayo aislado; sin despliegue | Evidencia S4: motor, capturas, rollback/retry/carrera, cobro/historial, 8 HTTP y 132 PostgreSQL |
| 5. Interfaz Caja | Implementada y verificada automáticamente; validación física pendiente, sin cierre integral | Evidencia S5: botón/preview, errores, capturas, persistencia y ticket; 23 PNG |
| 6. Verificación integral | Verificada en ensayo; sin cierre de producción/piloto | Evidencia S6: 3249 Flutter/27 omitidas, 812 Nest/PG, matriz individual, arranque/restore/créditos, HTTP tardía y procedimiento; respaldo/hardware/release pendientes |

## Registro de sesión 1 — 2026-10-30

**Alcance:** solo análisis y documentación. Se leyeron AGENTS aplicables de
análisis y ambos repositorios, los cuatro documentos solicitados y fuentes
actuales de precio, borrador, cobro, payloads, proyecciones, compatibilidad,
inventario histórico, ajustes, CSV, masiva, arranque y respaldo.

**Versiones inspeccionadas:** Flutter
`58c188a8ef6147800f26fb5f8d9973f1102f5efb`, árbol limpio al leer; NestJS
`ff2de1471c1e711db087e4914a54b4ebb114e5bd` con cambios ajenos conservados en
app.module, entidades y nueva migración de comentarios de ajustes. No se
modificaron fuentes Flutter/NestJS ni se creó commit desde esta sesión.
En la revisión final, NestJS había avanzado por actividad externa a
`b99481021535e39707db7d086c54716950ea324f` y quedó limpio. Ese commit incorpora
la alineación de metadatos/migración ya observada; no cambia los handlers ni
payloads de precio/consumo aquí analizados. Revalidar HEAD al retomar.

**Archivos escritos en este directorio:**

- `Contrato funcional y de eventos.md` (nuevo).
- `Matriz de aceptacion.md` (nuevo).
- `Mapa de cambios y dependencias.md` (nuevo).
- `Plan de precio de oferta.md` (enlaces/estado de sesión 1).
- `Guia de sesiones.md` (enlaces/estado de sesión 1).
- `Estrategia de migracion de datos.md` (dependencia contractual).
- `Estado y continuidad.md` (este registro).

El roadmap ya figuraba sin seguimiento en Git antes de esta sesión. Se conservan
.DS_Store, workspace Obsidian, mapa del vault, otros roadmaps y outputs ajenos.

**Verificación efectuada:** inspección estática con rg/cat/sed y estado Git;
comprobación documental de JSON, identidades, totales y enlaces internos. Evidencia
reproducible en ejemplos del contrato, fuentes de su tabla y matriz de aceptación.
Comprobación documental terminada: 3 bloques JSON parseables, UUID y dependencias
coherentes, totales 5000->4000 y cambio 1000, 54 IDs únicos A01–A54, enlaces
internos y rutas explícitas existentes (salvo tres nuevos archivos previstos).
Se comprobaron con enteros los seis ejemplos aritméticos de venta medida.
Estas verificaciones son documentales; no prueban la implementación futura.
No se ejecutaron dart analyze, flutter test, generación Drift, pruebas NestJS,
PostgreSQL, migración, pruebas físicas ni ensayo con respaldo: no hubo cambios
funcionales y esas pruebas corresponden a las sesiones de implementación.

**Riesgos existentes encontrados:** arranque elimina SQLite incompatible salvo
protección de restore; restore exige esquema actual y elimina destino antes de
copiar; parsers actuales no conservan los campos nuevos; falta registro local
para el nuevo evento y falta validación de precio histórico separada del consumo.
Son brechas del alcance futuro, no fallos de pruebas ejecutadas en esta sesión.
No se comprobó estado global de suites ni se atribuyen fallos anteriores nuevos.

**Pendientes que necesitan respaldo real:** huella/versiones instaladas,
integridad y WAL, inventario de terminales y pendientes, conteos/hashes de ventas,
pagos, créditos, eventos y saldos, candidatos y ambigüedades de consolidación,
ensayo/tiempos de actualización y restore. Ninguna base real se abrió con la app.

## Cierre tras confirmación — 2026-10-30

El usuario respondió «acepto las 4». Se promovieron N1–N4 de recomendaciones a
reglas confirmadas en los siete documentos del roadmap y se cerró sesión 1.
Se revisaron referencias y estados para quitar condiciones ya resueltas. La
matriz continúa especificada, no ejecutada; la aceptación del contrato no es
prueba de implementación. Solo se modificó documentación, sin cambios en
Flutter/NestJS, bases, migraciones ni producción. Sesión 2 no iniciada.

## Inicio concreto de sesión 2

1. Leer contrato y matriz con N1–N4 ya confirmadas; no volver a consultarlas.
2. Volver a leer AGENTS y estados de trabajo de F/N; conservar cambios ajenos.
3. Convertir ejemplos en fixtures compartidos de contrato v2/legado/presencia.
4. Fijar huellas SQLite soportadas y versión destino, migración aditiva y pruebas
   de arranque/restore sin eliminación; desconocidos conservados. Si no hay base
   real, usar fixtures y dejar pendiente la certificación de producción.
5. Implementar receptor/esquema PostgreSQL, contratos/proyecciones de oferta y
   precios históricos separados del consumo, bloqueo de escritor antiguo y
   capacidad. Regenerar Drift y comprobar escenarios de sesión 2 del mapa/matriz.
6. Registrar resultados realmente ejecutados. No activar oferta, desplegar ni
   consolidar variantes en sesión 2.

La implementación y el piloto no se declaran listos por completar documentos o
pruebas sintéticas. La consolidación masiva sigue su estrategia independiente.


## Registro de sesión 2 — 2026-10-30

Se contrastó la sesión 1 real: contrato/matriz cerrados y N1–N4 confirmadas;
no había código de oferta. Flutter avanzó a `084b10c`, NestJS permaneció en
`b994810`. Ambos repositorios estaban limpios. Se conservaron los cambios ajenos
del análisis. No hubo commits, despliegue, producción ni consolidación.

Decisiones técnicas cerradas: destino SQLite 9, solo huella completa v8 capturada
acreditada para upgrade, desconocidos conservados; migración aditiva y transaccional
previa a Drift; restore con staging, hash/integridad/FKs y diario recuperable;
downgrade PG protegido; conocimiento de oferta monotónico por evento aceptado y
respaldo exacto; eventos históricos intactos. La política de conservación nueva
sustituye el reset de desarrollo en AGENTS/arquitectura/checklist de Flutter.

Código principal: tablas Drift de variantes/ventas/líneas y generado, registro
`recognized_schema_v8.dart`, `offer_pricing_schema.dart`, AppDatabase/detección,
wrapper seguro del reset anterior, restore y `safe_database_replacement.dart`;
contratos/proyecciones/DAO/undo mínimos de producto y venta. NestJS: entidades,
migración `1793404800000-AddOfferPricing`, registro, payloads, handlers/bases,
validación de precio histórico independiente y capacidad. Fixtures compartidos
`contracts/offer_pricing/v2.json` y pruebas nuevas; tests antiguos de reset
actualizados a rechazo conservando datos, sin ocultar fallos de negocio.
Inventario completo/diffs en la evidencia S2 por repositorio.

Verificación: Drift generado, dart analyze limpio, 3125 Flutter correctas/27
omitidas en suite completa, 41 específicas finales incluidas WAL y muerte real
tras ALTER, 527 unitarias NestJS correctas, 93 específicas PostgreSQL/NestJS
correctas. Suite PG amplia: 806 correctas y 1 fallo financiero intermitente previo
entre 807; reproducido en el código inicial controlando el orden del test, sin
modificar el flujo financiero productivo. Compilación TypeScript productiva en
salida temporal correcta; 49 diagnósticos de specs idénticos al baseline.

No se certifica un esquema instalado en producción ni cualquier versión 8. La
huella instalada, conservación con respaldo real, tiempos/tamaño/WAL, inventario
de terminales y prueba integral siguen pendientes. Los 27 HTTP/integraciones
optativos Flutter no ejecutados no se presentan como pruebas entre terminales.
El catálogo actual aún no constituye un escritor comercial completo de oferta.

**Inicio de sesión 3:** leer evidencia S2 y contrato; completar modelos/comandos y
formularios de catálogo, CSV/masiva, barcode/proveedores y snapshots; conservar
presencia y ofertas en toda intención, undo y conflictos. Requerir capacidad de
receptor para escrituras nuevas en server_sync; standalone sin red. Verificar con
dos terminales aisladas. No rehacer migraciones a ciegas, no habilitar aún el botón
ni consolidar; si aparece respaldo real de otra huella, registrar y ensayar su ruta.


## Registro de sesión 3 — 2026-10-30

Sesiones anteriores contrastadas con fuentes, fixtures y evidencia; sus cambios
sin commit se preservaron. HEAD Flutter `084b10c`, NestJS `b994810`, sin nuevos
commits. Esquema 9 y receptor S2 reutilizados; NestJS no cambió durante S3.
No quedaron dependencias que impidieran catálogo en ensayo. Respaldo instalado,
hardware y preparación de producción siguen pendientes.

Oferta editable con intención explícita; conservación en barcode, proveedores,
receta/seguimiento/mínimo, formulario sencillo/avanzado, CSV/masiva y undo. Masiva
incorpora tarea «Precio de oferta», preview y diario/reanudación en disco. CSV
nuevo añade precio_oferta/accion_oferta; anteriores conservan oferta. Importes
exactos sin redondeo silencioso según contrato. Capacidad por endpoint en DI y
composición del diario; push también comprueba offer_pricing_v2. Standalone sin
red ni event_refs, con declaraciones/validación y not_required conservados.

Pruebas: dart analyze limpio; 3147 Flutter correctas/33 omitidas en suite
completa; 2 casos adicionales de rollback SQL masivo correctos; 6 HTTP reales
con terminales SQLite aisladas, replay, conflictos/rechazo/restauración, falta de
capacidad y respuesta perdida/reintento; 93 NestJS/PostgreSQL pertinentes
correctas. Los 24 casos nuevos de catálogo/UI/capacidad están incluidos en la
suite global; no sumarlos otra vez. No se generó Drift porque S3 no modifica
esquema. No se repitió la suite PG financiera amplia ni se resolvió su defecto
intermitente anterior. Logs y límites exactos en evidencia S3.

Archivos y delta exacto: [[Evidencia/sesion-3-2026-10-30/Verificacion sesion 3]],
`flutter-archivos.txt`, `archivos-sesion3.json` y `flutter-session3.patch` en esa
carpeta. Documento operativo Flutter: `docs/offer_pricing_catalog.md`.
Los primeros fallos introducidos o expectativas anteriores se corrigieron; no
se presentaron como preexistentes. Caja, stock y datos reales no se cambiaron.

**Inicio concreto S4:** leer contrato y matriz; inspeccionar árboles sin descartar
S2/S3 sin commit; implementar snapshots comerciales/captura v2 y resolver común,
modo durable de venta, comando/evento local global atómico e idempotente,
revisión compartida con cobro, líneas legadas y dependencia histórica de precio
separada de consumo. Usar normal capturado al desactivar y conservar cantidades
físicas. Verificar carreras/rollback/reintentos sin conectar aún el botón de S5.
No consolidar, desplegar ni abrir respaldo real con ruta no acreditada.


## Registro de sesión 4 — 2026-10-31

Se contrastaron S1–S3 contra código/evidencia antes de implementar. Se conservaron
los árboles sucios S2/S3 y cambios ajenos. HEAD Flutter `084b10c`, NestJS `b994810`;
sin commits nuevos. Contrato N1–N4 sin cambios de negocio.

Implementación: resolver común, comando/payload/handler local de tarifa,
lookup durable de operationId y marcador transaccional en events, familia local y
DI, snapshots v2 en captura/cotización, conservación de modo en ediciones,
guardas de diálogo y condiciones para búsqueda/HID/cámara/báscula/importe,
confirmación con dependencias de precio y consumo separadas, lectores de historial
con unknown legado. Ticket/reportes/ajustes conservan cálculos históricos vigentes.
NestJS solo requirió ampliar pruebas del receptor previo, no producción ni esquema.

Verificación final: generación Drift correcta y generado idéntico al inicio de S4,
dart analyze sin incidencias, **3218 Flutter correctas/27 omitidas**, 8 HTTP de oferta
ejecutadas con servidor real de ensayo (incluidas en la suite completa), 527 unitarias
NestJS y **132 pertinentes NestJS/PostgreSQL correctas**, build TypeScript productivo
correcto y diff-check limpio. Fallos iniciales de fixtures/propagación y construcción
de tests S4 corregidos; no se presentaron como preexistentes. No se reevaluó globalmente
el defecto financiero intermitente documentado en S2. Evidencia, logs, inventarios y
diffs incrementales completos en [[Evidencia/sesion-4-2026-10-31/Verificacion sesion 4]].

Cluster/harness de ensayo detenidos. No se tocó producción ni se certificó respaldo,
versiones instaladas, hardware físico o piloto. Sesión 4 cerrada en ensayo; no equivale
a habilitación comercial. **Inicio S5:** botón/estado por pestaña, presentación y
confirmación del preview N2 con misma intención durable, avisos de legado/capacidad,
rechazo visible de guardas y revisión completa a cobro; reutilizar el motor probado.
No añadir selección individual, consolidación, sincronización de borradores ni despliegue.


## Registro de sesión 5 — 2026-10-31

Botón conectado al command/preview S4, con UUID estable al reintentar, estado
persistido, confirmación solo con líneas, cancelación sin escritura, revisión
anterior/nueva, fallback normal y origen acreditado por línea. Comparte barrera
de acciones/HID y recupera lectura persistida ante error. Desactivar conserva
normal capturado. No incorpora selector por producto ni refresco de catálogo.

Pago lleva `expectedVersion` además de evento y total. Un rechazo de revisión
señalado por `SaleDraftChangedException` vuelve a Caja con mensaje y estado actual;
no amplía lógica financiera. Mensaje de receptor incompatible usa texto de negocio.
Rutas de captura existentes ya usaban el resolver S4; se amplían pruebas reales de
UI/SQLite para búsqueda, HID/cámara simulados, piezas, peso/importe, cantidades,
asignación/alta desde Caja y báscula fake. Ticket usa lo efectivamente cobrado.

Archivos Flutter de esta sesión (9):

- `lib/presentation/pages/caja/caja_screen.dart`
- `lib/presentation/pages/caja/sale_pricing_review_dialog.dart` (nuevo)
- `lib/presentation/pages/caja/payment_method_screen.dart`
- `lib/application/commands/ventas/sale_draft_changed_exception.dart` (nuevo)
- `lib/application/commands/ventas/venta_command_service.dart` (clasifica rechazo existente)
- `lib/application/sync/offer_pricing_availability.dart` (mensaje)
- `test/presentation/pages/caja/offer_pricing_ui_test.dart` (nuevo, 20 casos)
- `test/presentation/pages/caja/physical_barcode_assignment_test.dart` (8 casos adicionales)
- `docs/offer_pricing_drafts.md`

Resultados: **3238 aprobadas / 35 omitidas, sin fallos**, analyze limpio, 20 UI focalizadas y 35 de
asignación/alta/pesaje aprobadas; 71 de motor/Caja/pestañas al inicio. Los conjuntos
se solapan. Se revisaron 23 PNG a 360×740, 800×1280, 1280×800, errores 420×950 y
texto 160 %. Cambios de texto y ajustes de tests durante desarrollo se documentan
sin ocultar pasadas fallidas/interrumpidas. Sin cambios de esquema: no se genera Drift.
No se modificó NestJS ni se ejecutaron nuevas pruebas PostgreSQL/HTTP. Sin commits.

No se abrió instalación/base real ni se conectó una identidad copiada al servidor.
Hardware de entrada/impresión y actualización sobre respaldo real siguen pendientes;
no se declara compatibilidad física ni cierre integral S5 por fakes. S6 inicia con
esta validación física y regresión/ensayo de actualización. La evidencia contiene
logs, PNG, inventario con hashes y patch incremental contra el inicio de S5.


## Registro de sesión 6 — 2026-10-31

S1–S5 contrastadas con contrato, código y evidencia; S5 conserva su límite físico.
Se registró baseline/hash/estado en `Evidencia/sesion-6-2026-10-31`, sin tocar
cambios ajenos. HEAD Flutter `084b10cd5a7d31a068ae0215472d12ef4114478c`, NestJS
`b99481021535e39707db7d086c54716950ea324f`; sin nuevos commits. Esos HEAD no
incluyen los cambios sin commit: `release-sources.json`, patches finales y paquetes
de fuentes modificadas identifican el candidato ensayado. No es release firmado.

Archivos de código cambiados S6 (solo pruebas):

- Flutter `test/data/local/drift/offer_pricing_migration_test.dart`: fixture de
  crédito/abono/asignación, arranque real sin preparar a mano, dos aperturas,
  desconocido intacto y comparación completa de restore.
- Flutter `test/integration/offer_catalog_server_test.dart`: cobro offline con
  oferta, retiro en A, recepción tardía B, duplicado, nueva C/replay y saldo.
- NestJS `src/migrations/1793404800000-AddOfferPricing.postgres.spec.ts`: clientes,
  créditos, abonos/asignaciones poblados conservados en upgrade/rollback/repetición.

Línea base: Flutter 3238/35 omitidas, analyze limpio, unitarias Nest 527/285
omitidas. Final: Flutter 3249/27 omitidas (9 HTTP incluidas), 812 Nest/PostgreSQL
sin omisiones, build TypeScript productivo y diff-check correctos. Drift generado
con hash idéntico al inicial. Migración focalizada 11 y UI 20/23 PNG se solapan
con las globales; no sumar. Hardware sigue simulado, no aceptación física.

Incidencias: primer PG amplio falló 17 casos por nombre de BD incorrecto (exigen
pos_cash_test_*); suite repetida completa dos veces pasó 812. Nuevo test de
rechazo esperaba cleanup exitoso; Drift propaga el error de opener al cerrar,
expectativa corregida sin cambiar arranque. No son fallos previos de negocio.
El financiero concurrente documentado en S2 no se reprodujo en esta pasada; no se
arregló ni se declara resuelto. No se volvió a certificar tsc global de specs.

Usuario confirmó ausencia de datos/dispositivos de producción; solo fixtures.
Se ensayó conservación SQLite/PG poblados, arranque, restore, segunda apertura,
fallos/rechazo y HTTP con identidades de ensayo. No reset ni base real conectada.
Cluster nuevo independiente 55459/harness propios detenidos; se conserva sin tocar
un entorno temporal que ya estaba activo al iniciar. Logs de aislamiento adjuntos.

Se entrega además `aplicar-oferta.cjs` para consulta y aplicación transaccional
explícita de la migración nueva: ensayado en schema HTTP sintético, primera
aplicación una migración, segunda vacía. Requiere precheck/entorno del procedimiento.

Documentos escritos/actualizados: informe S6, resultados, matriz por caso,
procedimiento de despliegue/piloto/recuperación, esta continuidad, guía y plan.
A54 no ejecutado. Dictamen explícito: **pendiente para piloto**, por respaldo y
esquema/versiones reales, hardware y release/binarios inmutables sin acreditar.
No desplegar, consolidar ni sincronizar borradores como siguiente paso implícito.
