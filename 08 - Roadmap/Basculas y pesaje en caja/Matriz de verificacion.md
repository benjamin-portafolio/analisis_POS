---
tipo: matriz_verificacion
estado: verificacion_parcial_sesion_5
revision_plan: 1
actualizado: 2026-10-20
---

# Matriz de verificación: básculas y pesaje en Caja

Aplicar junto con el [[08 - Roadmap/Basculas y pesaje en caja/Plan de implementacion|plan]] y actualizar el [[08 - Roadmap/Basculas y pesaje en caja/Estado y continuidad|estado]]. Todos los casos están **pendientes** al crear este documento. La columna de estado se actualiza con evidencia, fecha y revisión/commit.

A = prueba automatizada; F = comprobación física; A+F = requiere ambas. Una prueba A con transporte simulado no cierra la parte F. Marcar no aplicable solo con motivo y sin ocultar un requisito funcional.

| ID | Sesión | Tipo | Caso y resultado esperado | Estado / evidencia |
| --- | --- | --- | --- | --- |
| B01 | 1 | F | Identificar puerto que corresponde a la Rhino BAR-8RS; registrar cable/controlador y parámetros reales, sin fijar COM3 en código. | F verificado 2026-10-20: retirada/reconexión vincula CH340/COM3 con BAR-8RS confirmada por usuario; 9600/8N1, wch.cn 3.9.2024.9. Identidad PnP por ubicación, sin serie única. Ver evidencia S1. |
| B02 | 1 | A+F | Consulta o emisión comprobada; recibir peso/unidad correctos al poner y retirar producto. Registrar bytes y delimitación. | A+F verificado S1: P/0x50 → ASCII kg + CR; cero, 0.278 kg, retirada a cero y servicio Dart 1.076 kg. Sin emisión en ventanas de 1,5 s. fixture/capturas/native_service.txt. |
| B03 | 1 | A | Parser admite fragmentación y varias tramas juntas, limita buffer/ruido y no publica fragmentos como pesos. | A verificado S1: fragmentación en cada posición/byte, concatenación, CR/LF, ruido binario y 100000 bytes; buffer 64 y descarte de trama completa. 47 pruebas focalizadas aprobadas. |
| B04 | 1 | A+F | Cero, signo negativo, sobrecarga/error y unidad desconocida invalidan la muestra; no queda aceptable la positiva anterior. | Parcial S1: A verificado; F cero y retirada verificados. Negativo/sobrecarga/error/unidad desconocida solo rechazos sintéticos, pendientes de captura física. |
| B05 | 1, 3 | A+F | Medir cadencia/frescura. Al dejar de responder, deshabilitar aceptación por tiempo aunque no llegue otra trama. | S5: A caducidad/temporizador vigentes; cadencia física S1 conservada. F S5 apagar con USB presente bloquea Aceptar y muestra falta de respuesta; COM3 sigue enumerado. usb_present_no_response y ports_power_off_check.json. Sin nueva medición de latencia. Ver auditoría/evidencia S5. |
| B06 | 1 | A+F | Puerto ocupado/ausente, configuración inválida y desconexión se informan sin bloqueo de UI ni fuga de recurso. | S5: A vigente. S5 corrige primer GetLastError del isolate debug; app compilada enumera/lee. F desconexión USB invalida y bloquea Aceptar; reconexión y recuperación explícita verificadas, cancelación conserva dos eventos. usb_disconnected_ui, ports_reconnected y after_usb_recovery.json. Ver auditoría/evidencia S5. |
| B07 | 1, 2 | A+F | Prueba y venta no abren sesiones simultáneas; liberar solo tras cierre nativo. Callbacks viejos no llegan al siguiente propietario. | S5: A/N/F: exclusión y CloseHandle con Rhino real; hardware_configuration_delivered.txt. F final: venta y Probar lectura recuperan explícitamente tras minimizar/restaurar, con muestra nueva; usuario confirma. Diagnóstico inicial sustituido por app completa. Ver auditoría/evidencia S5. |
| B08 | 1 | A | Plataforma sin soporte no carga APIs Windows ni abre puertos; construir servicios/DI no inicia lectura. | A verificado S1: plataforma no soportada llama cero APIs nativas; construcción lazy de gateway/servicio/DI no abre ni enumera, ambos modos sin tráfico remoto. |
| B09 | 2 | A | Básculas accesible desde Configuración en standalone y server_sync; no activar servicios remotos por abrirla. | A verificado S2: menú en ambos modos; servicios remotos falsos fallan si se invocan, DI con cero HTTP y cero aperturas/enumeración al cargar. menu_lateral_test/weighing_dependencies_test, focused_tests.txt. |
| B10 | 2 | A+F | Enumerar/actualizar puertos, elegir modelo/puerto, probar y guardar un perfil; abrir la prueba no crea venta. | S5 N/F: app completa de prueba enumera COM3 identificado, elige Rhino, prueba 0.438 kg, cierra, guarda R y elige default. Sin ventas/eventos. physical_production_reading.jpg, profile_default.jpg, restart_before.json. A vigente. |
| B11 | 2 | A | Normalizar alias/destino; rechazar obligatorios vacíos, duplicado del mismo destino y modelo no soportado. | A verificado S2: trim, COM mayúsculas, requeridos, id/destino duplicados, parámetros inválidos y modelo desconocido en JSON; formulario ofrece un modelo. scale_settings_controller/file_store/screen_test. |
| B12 | 2 | A | Guardar varios perfiles y recargar al reiniciar. Primera alta no selecciona predeterminada implícitamente. | S5 A/N: nuevo proceso conserva scale_settings byte por byte y catálogo/metadatos de prueba, con apertura AppDatabase y política actual de reinicio. No se borró base del usuario ni se preparó mediante reset. restart_before/after.json y scale_settings_before/after_restart.json. |
| B13 | 2 | A | Elegir, cambiar y quitar predeterminada; quitar su perfil deja selección vacía y no elige otro. | S5 A vigente; N selección explícita R y persistencia al reiniciar. Alta inicial sin default observada; quitar/cambiar conservan tests previos. profile_default y archivos restart. |
| B14 | 2 | A | Archivo corrupto, versión desconocida, error de lectura/escritura: conservar estado confirmado y original hasta recuperación explícita. | A verificado S2: corrupción al cargar/después de cargar, versión futura, UTF8, error I/O, reemplazo y recuperación bloqueados en Windows. Confirmado conservado; original/archivo preservado sin borrado previo; recuperación con confirmación y copia byte a byte. focused_tests.txt. |
| B15 | 2 | A+F | Editar/quitar perfil en uso no cambia el destino de una pesada; un puerto renumerado no se reasigna silenciosamente. | Parcial S2: A sesión inmutable, Ocupada durante uso/cierre/escritura y COM renumerado exige reselección en widget; identidad nativa S1 conservada. F controlador bloquea mutaciones con Rhino abierta. Renumeración física y edición visual ocupada pendientes. focused_tests/hardware_configuration.txt. |
| B16 | 3 | A | Cada ventana empieza esperando muestra nueva; nunca muestra como válida la de prueba, producto o sesión anterior. | A verificado S3: sesión nueva vacía y reintento sin muestra heredada; regresión de exclusión/callbacks S1–S2. Evidencia S3, controller_test/dialog_test. |
| B17 | 3 | A | $50/kg: 400 g → $20.00; 430 g → $21.50; retirar producto actualiza importe. Sin conversión por objetivo. | S5: A 400 g/$20 y 430 g/$21.50 a $50/kg. F carga inicial 438 g/$21.90, retiro a 278 g/$13.90 y segunda pesada 422 g/$21.10; cero bloquea Aceptar. Valores reportados por usuario y contrastados con SQLite. Entrada de código por teclado manual. Ver auditoría/evidencia S5. |
| B18 | 3 | A | Producto en g, lectura en kg y precio por referencia distinta: $12/100 g con 150 g → $18.00. | A verificado S3: lectura kg convertida a g; $12/100 g, 150 g → $18.00. Cantidad y condiciones esperadas en resultado. Evidencia S3. |
| B19 | 3 | A | Decimal exacto, overflow y peso subgramo no representable: rechazo claro, sin double ni redondeo de cantidad física. | A verificado S3: BigInt/codec, cero/negativo, error/unidad incompatible, subgramo y overflow de peso/importe; reloj al aceptar y caducidad visible sin otra trama. Evidencia S3. |
| B20 | 3 | A | Estabilidad estable/inestable/desconocida según protocolo; aplicar política documentada, sin inventar banderas. | A verificado S3: protocolo observado solo unknown, aviso visible y aceptación manual válida/positiva/representable/reciente. No se inventan estados estable/inestable ni estabilidad por repetición. Evidencia S3. |
| B21 | 3, 4 | A+F | Enter nuevo y Aceptar confirman la muestra y el importe visibles una sola vez. Repetición de tecla y doble clic no duplican. | S5: A Enter deliberado/doble envío vigentes. N/F teclado: Enter del código abre sin agregar; nueva pulsación acepta 422 g/$21.10. Sufijo HID físico pendiente por lector sin entrada. Ver auditoría/evidencia S5. |
| B22 | 3 | A | Una trama nueva antes del siguiente frame o después de aceptar no altera la cantidad aceptada ni guarda un importe no mostrado. | A verificado S3: acción del frame anterior rechaza actualización pendiente; muestra presentada congelada, retirada a cero durante cierre no cambia resultado. Evidencia S3. |
| B23 | 3, 4 | A | Cancelar/cerrar no agrega producto; libera puerto y suscripciones incluso con conexión/lectura pendiente. | S5: A cancelación/cierre sin escrituras vigente. F retirada bloquea Aceptar; cancelar conserva 700 g/$35.00 y dos eventos. after_cancel.json y after_cancel_ui.jpg. Ver auditoría/evidencia S5. |
| B24 | 3, 4 | A+F | Pérdida de foco, segundo plano o ruta ajena invalida peso; reanudación explícita requiere muestra fresca. | S5: A vigente. F final: chat/minimizar invalida, restaurar mantiene bloqueo y reanudar exige muestra nueva. Usuario confirma también recuperación de Probar lectura en Configuración. Journal y configuration_after_manual_resume.jpg (estado posterior); pantalla negra inicial fue arnés de ruta única retirado. Ver auditoría/evidencia S5. |
| B25 | 3 | A | Acumulación previa se muestra y recalcula por las condiciones existentes y redondeo sobre la línea, sin sumar redondeos individuales. | S5: A acumulación/redondeo y 830 g/$41.50 persistidos/ticket. N/F dos capturas separadas 278+422=700 g/$35.00, misma línea y dos eventos. enter_accumulation_persisted.json. Ver auditoría/evidencia S5. |
| B26 | 3, 4 | A | Precio/unidad/referencia/modo cambiados rechazan intención obsoleta sin escritura; requieren revisión visible. | A verificado S4: HID + comando/SQLite reales rechazan precio, referencia, unidad y modo obsoletos sin eventos, liberan sesión e informan fallo sin reintento. Se conserva contrato S3. integration_tests, evidencia S4. |
| B27 | 4 | A+F | Lector físico: escanear masa abre pesaje; Enter sufijo del código no lo acepta. Enter deliberado agrega a la misma venta. | S5: A Windows HID masa y sufijo vigente. F lector pendiente: usuario informa que tampoco entrega texto en Bloc de notas. No atribuirlo a Caja ni certificar HID. Ver auditoría/evidencia S5. |
| B28 | 4 | A+F | Cola HID previa se conserva, no admite códigos durante pesaje y restaura foco/pausa conforme al lector actual. | S5: A cola previa/cierre/foco vigentes. Cola HID real pendiente por lector sin entrada. Ver auditoría/evidencia S5. |
| B29 | 4 | A | Cámara conserva captura manual en sus plataformas actuales, pausa durante modal y BarcodeReadGate/selección/retirada. El enrutamiento no añade soporte cámara Windows ni declara una combinación física cámara+báscula aún no disponible. | A verificado S4: decisión compartida declara cámara manual aun con default configurado; regresión completa de scanner/gate/selección/retirada/permisos y pausa aprobada. Sin soporte Windows ni plataforma nueva. focused_tests, evidencia S4. |
| B30 | 4 | A | Sin predeterminada/plataforma no soportada: diálogo manual actual; fallo de conexión: alternativa manual explícita con sesión cerrada. | A verificado S4: sin default o transporte → manual; error de conexión ofrece Reintentar, Captura manual y Cancelar. Reintento explícito abre sesión nueva; manual vacía solo después del cierre. integration_tests, evidencia S4. |
| B31 | 4 | A | Piezas, volumen, buscador textual y edición posterior mantienen flujo actual; báscula solo en accesos acordados. | A verificado S4: piezas/volumen sin apertura de báscula; regresiones de búsqueda textual, edición/cobro/cantidad y venta medida aprobadas. Únicos llamadores del nuevo router son HID/cámara; buscador y edición sin pesaje. Evidencia S4. |
| B32 | 4 | A | Código ambiguo elige variante antes de pesar. Desconocido conserva asignación solo en HID; cancelar pesaje no deshace barcode ya guardado. | A verificado S4: ambigüedad resuelta antes de conectar; asignación sigue solo en HID. 750 g aceptados o cancelados tras guardar barcode conservan el mismo borrador/código/mensaje. Cuatro recorridos de asignación medida aprobados. Evidencia S4. |
| B33 | 4 | A | Un solo comando/evento por aceptación; cancelar o leer repetidamente no escribe. Payload de venta conserva formato actual. | S5: A único comando/evento por aceptar. N/F dos aceptaciones producen exactamente dos eventos; lecturas/cancelación/desconexión/recuperación sin aceptaciones no agregan eventos. Ver auditoría/evidencia S5. |
| B34 | 4, 5 | A | Ambos modos conservan refs, proyección e idempotencia; event_refs solo en server_sync; evento de borrador not_required. Standalone sin tráfico de sync. | A verificado S4: ambos modos con comando/evento/proyección/replay reales; not_required y refs solo server_sync. Regresión DI conserva ausencia de sync en standalone. Sin cambios a contratos ni sync. focused_tests/integration_tests, evidencia S4; conservar cierre S5. |
| B35 | 4, 5 | A | Error al agregar no dispara reintento automático ni reutilización del peso; retorno/mensajes respetan el flujo actual. | A verificado S4: fallo al agregar o condiciones obsoletas libera sesión, informa error y no reintenta/reutiliza peso. Regresión de cola, asignación con código conservado y errores SQLite aprobada. Evidencia S4; cierre global S5 pendiente. |
| B36 | 3, 5 | A | Ventana legible con pantalla reducida, teclado y texto ampliado; peso, importe, error y acciones accesibles. | S5: A 480×640 y texto 2×, teclado/semántica sin overflow vigente. F usuario confirma peso, importe, mensajes y botones completos en ventana reducida; captura posterior de Caja 569×714 en native_reduced_caja.jpg. Texto ampliado verificado por widget, sin cambiar ajustes globales de Windows. Ver auditoría/evidencia S5. |
| B37 | 5 | A | dart analyze, flutter test y flutter build windows --debug pasan en la revisión entregada; no imports/dependencias/helpers muertos. | S5: análisis final limpio; suite final 2622 aprobadas/74 fallos/24 omisiones; ningún fallo de pesaje. Fallos presentes en S1–S4, con variación de un caso frente a S4. Build final aprobado, fuentes/bundle SHA-256 y DLL auditadas. Limpieza de retry sin consumidor. B37 global sigue abierto por suite no verde. Evidencia S5. |
| B38 | 5 | F | Registrar Rhino, probar, elegir predeterminada, escanear croquetas, acercarse a $20, retirar/agregar y confirmar; repetir y cancelar otra pesada. Caja/ticket muestran cantidades e importes persistidos correctos y el puerto queda reutilizable. | S5: Parcial F: Rhino real alta/prueba/default/reinicio; código por teclado manual. 438 g/$21.90 abre sin aceptar; botón acepta 278 g/$13.90 y Enter nuevo 422 g/$21.10. SQLite/Caja: misma línea 700 g/$35.00, dos agregados. Cero/cancelación/desconexión/silencio USB/recuperación/foco/segundo plano verificados. Ticket nativo 0.700 kg/$35.00 tras corregir UUID de semilla aislada, sin alterar peso/importe, y confirmación sintética. A ticket reabierto ambos modos. Escaneo/sufijo/cola HID reales pendientes; no certificación física completa. Ver auditoría/evidencia S5. |

## Evidencia física mínima

Registrar modelo/variante, SO, puerto e identificadores disponibles, cable/controlador, parámetros, frecuencia de consulta/recepción, muestra cruda y peso interpretado. Distinguir peso mostrado por la báscula y peso interpretado por la app. La prueba funcional no es una calibración metrológica.

En B38 registrar precio/referencia del producto, peso e importe visibles antes de aceptar y cantidad/importe finalmente persistidos. Probar Enter y botón en pesadas separadas; incluir al menos una cancelación y una desconexión. No exigir una compra real ni modificar inventario productivo para demostrar el flujo.

## Cierre

Añadir a cada fila resultado real, enlace a evidencia y límite pendiente. Un build correcto o un fake no cierra la compatibilidad física de BAR-8RS. Si falta hardware, conservar casos F pendientes y documentar un punto de reanudación; no declararlos aprobados.

## Registro de sesión 1, 2026-10-20

B01–B08 actualizados según resultados reales, sin cerrar B04/B05 físicos ni recorridos UI futuros. Código sobre HEAD 62204fb, sin commit. Fuentes/archivos/decisiones en continuidad y guía 1; [[08 - Roadmap/Basculas y pesaje en caja/Evidencia/2026-10-20-sesion-1/README|evidencia S1 y logs]]. B09–B36/B38 conservan su estado pendiente. B37 registra el resultado de esta revisión, no el cierre de la sesión 5.

## Registro de sesión 2, 2026-10-20

B09/B11–B14 automatizados aprobados. B07/B10/B15 automatizados y prueba física de controladores/servicio comprobados; revisión manual de UI, foco real y renumeración física pendientes. B04/B05 físicos no cambian. B16–B36/B38 pertenecen a sesiones posteriores. La ventana de pesaje y ventas siguen sin implementar.

95 focalizadas aprobadas, 1 omisión intencional; hardware optativo ejecutado aparte, 1 aprobado. `flutter test --reporter expanded`: 2563 aprobadas, 75 fallos, 24 omisiones (23 HTTP previas y la prueba física optativa). Los 73 fallos de la última corrida S1 reaparecen; se suman catálogo vacío de proveedores, ya reproducido en el HEAD original durante S1, y restore de mínimos, reproducido ahora en copia temporal de `62204fb`. 74 fallos contrastados con base; alta de proveedores falla en suite y pasa aislada en esta revisión y en la base de S1. Ver `baseline_comparison.json`, `baseline_minimum_stock_restore.txt` y `candidate_supplier_case.txt`. No hay fallo nuevo de básculas ni afirmación de suite global verde.

[[08 - Roadmap/Basculas y pesaje en caja/Evidencia/2026-10-20-sesion-2/README|Evidencia S2]], continuidad y guía 2 contienen archivos, comandos, bytes reales, hashes y siguientes pasos. Entrega sin commit sobre `62204fb`; conserva los cambios de S1. No se repitió build Windows porque transporte, integración nativa y dependencias no cambiaron.

## Registro de sesión 3, 2026-10-20

B16–B26/B36 actualizados para el componente probado. La ventana/controlador viven
separados en `lib/presentation/pages/caja/weighing/` y no escriben comandos/eventos.
**La ventana está probada pero todavía sin acceso desde los lectores, pendiente de
sesión 4.** Buscador, edición y SaleQuantityDialog manual mantienen su flujo.

Estabilidad unknown del protocolo real: confirmación manual con lectura positiva,
válida, representable y reciente; sin inferencia de estabilidad. Temporizador y reloj
monotónico del servicio conservan frescura 2 s/consulta objetivo 250 ms. B21/B24
físicos, pendientes S1–S2 y B38 no se cierran con simulación. No cambian B27–B35.

Análisis, comandos, resultados globales y límites en
[[08 - Roadmap/Basculas y pesaje en caja/Evidencia/2026-10-20-sesion-3/README|evidencia S3]],
continuidad, guía 3 y `docs/testing/weighing_windows_verification.md`. Sin cambios
nativos/esquema/dependencias, no se repitió build Windows ni procede build_runner.

Suite global final S3: **2598 aprobadas, 74 fallos, 24 omisiones**; los 74 fallos coinciden con S2, ninguno de básculas/pesaje. No se declara B37 aprobado. Ver `session2_comparison.json` y `flutter_test.txt`, evidencia S3. La corrida previa tuvo 76 fallos; restore de mínimos serverSync falló allí y pasó en la final, sin contraste de ese caso con HEAD original.

## Regresión focalizada final S4

`dart analyze`: sin incidencias. Comando focalizado de evidencia: **431 aprobadas,
1 omisión intencional de hardware sin variables**; incluye las 20 nuevas de
integración y las 2 nuevas de asignación pesada, no son 431 tests nuevos.
B21/B23–B24/B26–B35 automatizados verificados; componentes S1–S3 y lectores,
asignación, cámara/gate, coordinador, captura manual y ventas medidas aprobados.
La prueba física optativa no se ejecutó: no hubo COM enumerado. B21/B24/B27/B28
físicos, B38 y límites previos siguen pendientes. Evidencia S4/focused_tests.txt.


## Resultado global final S4

`flutter test --reporter expanded`: **2620 aprobadas, 74 fallos, 24 omisiones**
en 5:28 (23 HTTP condicionadas por entorno y 1 prueba física optativa sin
variables). **Ningún fallo de básculas, pesaje o lectores. La suite no está verde.**

73 fallos coinciden con S3. El otro es catálogo vacío de proveedores
(`supplier_local_acceptance_test.dart`), ya fallido en S2 y contrastado con HEAD
original según continuidad S1–S2. Restore de mínimos standalone, fallido en S3,
pasa en esta corrida. No hay casos fallidos exclusivos frente a la unión de
las corridas finales S1–S3. Esto acredita la comparación por nombre de caso;
no se vuelve a certificar cada fallo en HEAD durante S4 ni se corrigen flujos
ajenos. Detalle: `prior_sessions_comparison.json`, `failed_cases.txt` y
`flutter_test.txt` en evidencia S4.

Análisis final sin incidencias y regresión focalizada **431 aprobadas/1 omisión**.
Los 20 casos nuevos de integración y 2 de asignación de pesaje están incluidos
ahí y en la suite completa, sin sumarlos otra vez. `git diff --check` sin errores.
Las corridas parciales de diagnóstico no son resultados finales; los tres logs
iniciales de preparación de tests quedan en `diagnosticos/` solo como contexto.

Sesión 4 queda implementada y verificada automáticamente en su alcance. Para
sesión 5 permanecen: prueba física de Enter/foco/cola y B38 con Rhino y lector,
los límites físicos S1–S2, compilación/distribución de la revisión entregada y
cierre global B37. La compilación S1 no se atribuye a esta revisión. No se cerró
ni relanzó la app del usuario ni se modificaron sus datos o configuración.


## Auditoría S5, 2026-10-20

B01–B38 auditados individualmente con separación A/N/F en
[[08 - Roadmap/Basculas y pesaje en caja/Evidencia/2026-10-20-sesion-5/Auditoria B01-B38|auditoría S5]].
Análisis limpio y build final aprobado. Suite 2622 aprobadas/74 fallos/24 omisiones,
ningún fallo de pesaje ni caso fallido nuevo frente a la unión S1–S4; B37 abierto.
Rhino real, teclado manual: 278 g/$13.90 por botón +422 g/$21.10 por Enter nuevo
=700 g/$35.00 en Caja/SQLite/ticket de prueba. Configuración/reinicio/cancelación,
desconexión/silencio/recuperación, foco/segundo plano y vista reducida verificados.
Ticket tras corrección de UUID de semilla aislada, sin alterar pesos/importes.
HID/sufijo/cola físicos pendientes por lector sin entrada en Bloc de notas;
B15 F y formatos B04 no observados mantienen límites. Continuidad y README S5
contienen pasos exactos y evidencia; no cierre completo ni compatibilidad total.
