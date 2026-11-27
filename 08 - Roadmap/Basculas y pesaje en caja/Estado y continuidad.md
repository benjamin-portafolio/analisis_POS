---
tipo: seguimiento_implementacion
estado: sesion_5_verificacion_parcial_fisica_pendiente
revision_plan: 1
actualizado: 2026-10-20
---

# Estado y continuidad: básculas y pesaje en Caja

## Punto de entrada

Leer el [[08 - Roadmap/Basculas y pesaje en caja/Plan de implementacion|plan, revisión 1]] y la [[08 - Roadmap/Basculas y pesaje en caja/Matriz de verificacion|matriz B01–B38]] antes de implementar. Este archivo registra qué se hizo realmente; el plan describe el alcance. Resultado vigente: sección «Sesión 5 — verificación y cierre parcial»; los registros anteriores conservan la historia y no sustituyen su estado final.

Proyecto: C:/Users/Benjamin/Documents/Proyects/POS/pos_flutter.
Documentación: G:/Mi unidad/Projects/POS/analisis/08 - Roadmap/Basculas y pesaje en caja.

## Estado por sesión

| Sesión | Estado real | Próximo entregable |
| --- | --- | --- |
| Planificación, 2026-10-20 | Completa | Plan, matriz y cinco guías por sesión documentados. |
| 1. Protocolo y conexión Windows | Implementada; físico parcial y suite global no verde | S5 completó silencio con USB presente; faltan formatos físicos no observados de negativo/sobrecarga/error/otra unidad. |
| 2. Configuración de básculas | Implementada; S5 verifica configuración visual, reinicio y reanudación física; renumeración/edición visual ocupada pendientes | Consumir perfiles/servicio en sesión 3; conservar límites físicos de sesiones 1–2. |
| 3. Ventana de pesaje en vivo | Implementada y probada; reutilizada por HID en sesión 4 | Conservar pendientes físicos. |
| 4. Integración con escaneo | Implementada; 431 focalizadas aprobadas/1 omisión física, análisis limpio | S5: Enter/foco/cola reales, B38, build y cierre global; cámara conserva manual. |
| 5. Verificación y cierre | Auditoría/automatización/build realizados; nativo/físico parcial, sin cierre global | Completar B21/B27/B28/B38 con HID real; B24 de venta/prueba cerrado físicamente. Mantener límites B04/B15 y suite global fuera de alcance. |

## Hechos comprobados durante la planificación

1. El usuario quiere escanear antes de pesar y observar el importe mientras agrega o retira producto. Enter o Aceptar agregan el peso elegido; no se exige que coincida exactamente con los $20 solicitados.
2. El usuario identificó su modelo como Rhino BAR-8RS y pidió un registro general de básculas semejante al de impresoras.
3. Flutter estaba en HEAD 62204fb con árbol de trabajo limpio al inspeccionar. Releer el estado antes de editar; no restablecer archivos de otras sesiones.
4. Get-PnpDevice -Class Ports -PresentOnly mostró USB-SERIAL CH340 (COM3), estado OK. No se abrió COM3 ni se confirmó su correspondencia con la Rhino.
5. La app no contiene integración de báscula ni dependencia serial declarada. Tiene ffi y un adaptador nativo de impresión Windows que sirve como referencia de encapsulación.
6. Existen SaleQuantityFormResult, validación de precio/unidad/referencia en VentaBorradorCommandService, cálculo entero y vista previa de acumulación. El peso de báscula puede reutilizarlos sin cambiar payloads ni Drift.
7. El catálogo usa gramos enteros para masa; kg = 1000 átomos y g = 1 átomo. No redondear muestras subgramo para forzarlas al modelo actual.
8. Las impresoras se guardan en un archivo local versionado por instalación. Se propone un archivo independiente de básculas y el mismo patrón de experiencia.
9. mobile_scanner 7.4.2 instalado no declara Windows entre sus plataformas. La prueba física inicial de pesaje será con HID Windows; la cámara conserva captura manual en las plataformas actuales.

Se leyeron AGENTS del proyecto y del vault, las dos guías offline-first, código de configuración/DI/lectores/cálculo/comandos y planes relacionados. Se consultaron la guía Rhino y documentación Microsoft enlazadas en el plan. Las rutas macOS históricas del vault se resolvieron al repositorio Windows facilitado por el usuario.

La consulta del estado Git del vault reportó objetos vacíos en su .git y no produjo un estado fiable; no se reparó ni modificó ese repositorio interno. La documentación se verificó por lectura directa, enlaces y archivos. El estado Git del repositorio Flutter sí pudo revisarse y se mantuvo limpio.

**Solo documentación:** no se modificó Flutter, no se instaló una biblioteca, no se abrió un puerto serial, no se pesó, no se imprimió ni se ejecutaron pruebas funcionales de esta característica. La detección de COM3 es una observación del sistema, no una certificación física.

## Criterios propuestos que debe registrar la implementación

1. Windows y Rhino BAR-8RS primero; varios perfiles y una predeterminada opcional; pesaje físico con HID y enrutamiento compartido que conserva captura manual en cámara. Otros transportes/modelos y búsqueda textual quedan fuera de la primera entrega.
2. Confirmar protocolo real, signo, unidad, delimitación, consulta/emisión, errores, cero y sobrecarga. No asumir un comando ni una bandera de estabilidad.
3. Sesión 1 midió consulta/respuesta y cadencia: se aplican intervalo objetivo 250 ms y frescura máxima 2 s. Ver evidencia y límites debajo; la caducidad sin datos se verifica con reloj/transporte controlados, no con silencio físico manteniendo USB.
4. Aceptación manual con muestra positiva, válida y reciente. Si el protocolo informa inestabilidad, resolver y registrar la política del punto 3 de comprobaciones pendientes del plan antes de cerrar la ventana de pesaje.
5. Con ninguna predeterminada, conservar captura manual; ante fallo, ofrecer alternativa manual explícita o reintento. No seleccionar otra báscula ni reusar una muestra anterior.

## Cómo retomar en otra sesión

1. Leer AGENTS del repositorio y del vault, el plan vigente, este estado y la guía de la primera sesión pendiente. Verificar las rutas reales en ese equipo.
2. Revisar working tree y commit de Flutter y del vault. Conservar cambios ajenos y verificar si otros trabajos ya modificaron los puntos de integración.
3. Revisar la matriz y evidencia existente. Distinguir implementado, automatizado verificado, físico verificado, pendiente y no aplicable; no equiparar esos estados.
4. Trabajar únicamente en la sesión elegida y sus requisitos. Si falta hardware, avanzar con contratos/dobles donde sea posible y registrar exactamente qué no pudo comprobarse.
5. Tras cambios funcionales ejecutar dart analyze y flutter test; agregar compilación Windows cuando cambie transporte nativo o en el cierre.
6. Actualizar esta continuidad, la matriz y la guía correspondiente con archivos/commit, resultados, decisiones, evidencia y siguiente paso. No marcar completa una sesión con requisitos pendientes sin explicitar el límite.

## Registro mínimo al cerrar cada sesión

Crear una entrada fechada que incluya:

- Sesión y alcance completados; decisiones aplicadas y modificaciones del plan.
- HEAD inicial/final o estado de cambios si no hubo commit; archivos relevantes.
- Dependencia/versión o backend elegido, si corresponde, con motivo y revisión nativa.
- Parámetros reales, muestras de trama y comportamiento de la báscula comprobados.
- Casos Bxx verificados y enlaces a logs/evidencia; comandos y resultados de análisis, tests y build.
- Casos físicos pendientes y motivo, sin presentarlos como aprobados por simulación.
- Punto exacto de reanudación y trabajo que ya no necesita repetirse.

Entrada de implementación del 2026-10-20 debajo. La sesión 2 puede usar los contratos; conservar explícitos los límites físicos y la suite global fallida.

## Implementación de sesión 1 — 2026-10-20

**Resultado:** contratos, parser Rhino, Win32 y sesiones implementados. Lecturas físicas de cero, 278 g y 1076 g, retirada de carga, exclusión, cierre, desconexión y recuperación comprobados. **No se declara cierre físico total ni suite general aprobada.**

Base/final: `62204fb8b231c469a31eab46c5933d4529e55c47`; cambios sin commit. El árbol Flutter comenzó limpio. Se conservaron cambios ajenos del vault; su Git sigue informando objetos vacíos, sin reparación. Las rutas Windows indicadas por el usuario sustituyen las históricas de macOS.

### Archivos y arquitectura entregados

| Ubicación en Flutter | Entrega |
| --- | --- |
| lib/application/weighing/scale_device.dart, scale_profile.dart, scale_serial_settings.dart | Destino/identidad explícitos, modelo Rhino y parámetros 9600/8N1; perfil inmutable, normalización y validación. |
| lib/application/weighing/scale_weight.dart, scale_measurement.dart, scale_failure.dart, scale_exception.dart | Cantidad exacta BigInt/gramos, unidad kg, estabilidad desconocida y errores tipados. |
| lib/application/weighing/scale_session_snapshot.dart, scale_session.dart, scale_session_service.dart | Propietario test/sale exclusivo, identidades/secuencia, reloj inyectable, frescura, consulta única, invalidación y cierre verificable. |
| lib/data/weighing/rhino_bar8rs_protocol.dart | Parser ASCII con CR, fragmentación/concatenación, límite de 64 bytes y rechazo de ruido/unidades no verificadas. |
| lib/data/weighing/windows_scale_gateway.dart, windows_scale_native.dart | SetupAPI y E/S Win32 en isolates; apertura exclusiva e identidad comprobada, cierre tras terminar E/S y CloseHandle. |
| lib/core/di/application_dependencies.dart, data_dependencies.dart, injection.dart | Registro lazy compartido, sin enumeración/apertura al construir; reinicio espera cierre y conserva la reserva si falla. |
| test/application/weighing/scale_session_service_test.dart | Servicio, reloj, exclusión, respuestas tardías, cierre/reintento y callbacks. |
| test/data/weighing/rhino_bar8rs_protocol_test.dart, windows_scale_gateway_test.dart | Parser y frontera nativa con dobles. |
| test/core/di/weighing_dependencies_test.dart, test/support/fake_scale_gateway.dart | DI en ambos modos, sin tráfico remoto y cierre antes de sustitución. |
| test/fixtures/weighing/rhino_bar8rs_2026_10_20.json | Solo tramas físicas realmente capturadas, sin inventar errores/estabilidad. |
| docs/testing/weighing_windows_verification.md | Contrato de uso, backend, pruebas, fuentes y límites. |

Se actualizaron esta continuidad, la matriz B01–B08/B37 y la guía de sesión 1. Evidencia y manifiesto completo: [[08 - Roadmap/Basculas y pesaje en caja/Evidencia/2026-10-20-sesion-1/README|registro y logs]]. No se modificaron Drift, eventos, impresoras, servidor, dependencias ni UI; no procede build_runner. La estructura de contratos queda disponible por alcance explícito para las sesiones siguientes, todavía sin pantallas consumidoras.

### Identidad, protocolo y decisiones

1. El usuario confirmó modelo BAR-8RS y retiró/reconectó el USB. El único puerto desapareció y reapareció como CH340 (COM3), `USB\VID_1A86&PID_7523\6&822DB66&0&2`, REV_8134, wch.cn 3.9.2024.9. Se registra conexión USB; no fotografía/revisión de etiqueta ni tipo exacto de conectores. El identificador depende de ubicación y no prueba un número de serie único. Producción recibe puerto/identidad del perfil y nunca fija COM3 ni detecta modelo por CH340.
2. Windows 11 Pro 10.0.26200, Flutter 3.44.4, Dart 3.12.2. Backend único: Win32 del sistema (`kernel32.dll`, `setupapi.dll`, `advapi32.dll`) con ffi 2.2.0 existente, licencia BSD de 3 cláusulas revisada. Sin nueva DLL serial ni cambio de SDK/dependencias.
3. Manual del fabricante recuperado de https://ferremobil.com/pdf/_001/21BAS016430_001.pdf, SHA-256 `7DDA262F44C53FD9FFD179C65CFB1242424663450770FCC66AD161AF4EF3E01C`: consulta P/0x50 y 9600/8N1. Solo se envió P, sin terminador añadido; no tara, cero, calibración ni exploración de otros comandos.
4. Físico: `  0.000 kg\r`, `  0.278 kg\r`, retirada → cero, y servicio Dart `  1.076 kg\r` coincidentes con los números reportados de pantalla. Sin datos espontáneos en ventanas de 1,5 s. No se asume emisión continua ni se generaliza a otras revisiones/modelos.
5. Consulta inicial con carga: 46–82 ms hasta CR. Servicio Dart: doce muestras, separaciones 249–299 ms. Se fijan objetivo 250 ms y frescura máxima 2 s, reloj monotónico e invalidación temporizada. Timeouts nativos: lectura 50 ms por slice, escritura 300 ms, recepción 700 ms, máximo 128 bytes por consulta. No son garantías metrológicas.
6. No hay bandera de estabilidad verificada: `unknown`; parser admite solo kg. Cero, negativo, fracción subgramo, overflow, ruido o unidad distinta no dejan utilizable el positivo previo. Los formatos de negativo/error/sobrecarga en tests son sintéticos, no muestras físicas.
7. Cierre por drenaje de E/S síncrona acotada y confirmación de CloseHandle, sin Future.timeout ni cancelación presumida. Físico: segundo cliente rechazado con Win32 5 (`accessDenied`, también posible ocupación), cierre durante lectura 84 ms, durante conexión, reapertura, siguiente sesión vacía, retirada USB con error 31 y CloseHandle confirmado. La reserva se conserva si el cierre falla; no hay reintento automático de consulta.

### Verificaciones y evidencia

- `dart analyze`: sin incidencias, `dart_analyze_final.txt`.
- Pruebas focalizadas de básculas/DI: **47 aprobadas**, `weighing_tests.txt`.
- `flutter test --reporter expanded`: **2528 aprobadas, 73 fallos, 23 omisiones HTTP por entorno**. Ningún fallo de básculas. Ver `flutter_test.txt` y `failed_cases.txt`. En la última corrida, 72 fallos coinciden con casos reproducidos en HEAD original; un caso de alta de proveedores falla en suite por pumpAndSettle timed out pero pasa aislado en ambas revisiones (`candidate_final_ui_case.txt`, `baseline_final_ui_case.txt`). La primera corrida tenía también 73 fallos, con un caso distinto: todos los de aquella corrida se reprodujeron en base. Ver `baseline_all_cases_comparison.json` para la diferencia final. No se corrigen flujos ajenos ni se declara verde la suite.
- `flutter build windows --debug`: **aprobada en copia aislada** del mismo HEAD más los 23 archivos de código/test/fixture entregados; hashes comparados, `build_source_hashes.json`. La app abierta y los tests bloquearon DLL en intentos del directorio habitual. Copia aislada compilada en 94,5 s, revisión final en 35,1 s, MSB8029 por ruta Temp; no se cerró ni relanzó la app del usuario. Ver `windows_build_isolated_final.txt` y `build_result.txt`.
- Capturas: `initial_capture.json`, `loaded_capture.json`, `removed_capture.json`, `native_service.txt`, `disconnect.txt`, `recovery.txt`, `device.json`, `windows.json`. Fuentes de diagnóstico se conservan solo como evidencia `.txt`, sin herramientas experimentales permanentes en el repo.

### Pendientes y punto de reanudación

1. Capturar de forma controlada los formatos reales de negativo, sobrecarga/error y unidad distinta; no simularlos como verificación física ni provocar sobrepeso para cerrar una casilla. Cero y cargas positivas ya están comprobados.
2. Comprobar silencio manteniendo USB enumerado si se dispone de una forma apropiada. Temporizador de caducidad verificado con dobles; desconexión real verificada. La aceptación y su temporizador visual pertenecen a sesión 3.
3. Revisar fallos generales Windows/fixtures en trabajo separado antes de certificar B37 global. No confundir la compilación aprobada ni 47 tests de báscula con toda la suite verde.
4. Próxima entrega: [[08 - Roadmap/Basculas y pesaje en caja/Sesiones/02 - Configuracion de basculas|sesión 2]], perfiles locales/predeterminada/prueba usando estos contratos. No repetir el parser/transporte ya comprobados salvo cambios o fallo nuevo; mantener B04/B05 físicos parciales y B07 de recorridos reales pendiente.
Cierre de revisión final: se agregó rechazo de actualización de puertos mientras hay conexión para no interrumpir al propietario entre consultas; prueba de regresión incluida en las 47 focalizadas. Suite final 2528/73/23; un fallo de UI varía entre corridas y pasa aislado en ambas revisiones. Se conservan diferencias en evidencia en vez de declarar toda la suite aprobada. Los 130 paquetes resueltos del entorno y copia coinciden; el pub get offline de copias temporales refrescó metadata de lock para meta/test_api sin cambiar la resolución real ni pubspec/lock entregados. Se retiraron los worktrees y diagnósticos temporales; fuentes de diagnóstico solo como texto de evidencia.

## Implementación de sesión 2 — 2026-10-20

**Resultado:** Configuración → Básculas implementada en ambos modos. Varios perfiles, alta/edición/quitar, predeterminada opcional explícita, actualización de puertos y prueba exclusiva. Persistencia local versionada y recuperación con conservación del original. La revisión visual manual y renumeración física permanecen pendientes; no se declara cierre global de hardware ni suite verde.

Base/final: `62204fb8b231c469a31eab46c5933d4529e55c47`, sin commit. Al comenzar ya existían los cambios de sesión 1 en DI, contratos/transporte/tests y guía; se conservaron y se extendieron únicamente donde esta sesión lo exige. Sin cambios de tablas, eventos, ventas, impresoras, servidor, dependencias ni integración nativa. No se inició sincronización ni se abrió un puerto al cargar configuración.

### Archivos y decisiones aplicadas

- `lib/application/weighing/scale_settings.dart`, `scale_settings_store.dart`, `scale_settings_exception.dart`, `scale_settings_controller.dart`: modelo/puerto/controlador local independiente de impresión. ID propio estable, COM normalizado único, alias requerido y predeterminada válida o null; alta inicial sin default y baja sin sustituto implícito. Cola de operaciones, estado publicado solo tras guardar y conservación del confirmado ante fallos.
- `lib/data/local/weighing/scale_settings_file_store.dart`: `scale_settings.json` versión 1 en soporte de instalación; ID, alias, modelo, COM, identidad y parámetros existentes. Lectura y guardado serializados; temporal/flush/reemplazo sin borrar previamente el archivo. Corrupción/versión futura bloquean sobrescritura; recuperación explícita conserva bytes originales en `.preserved-*` antes de vaciar. Error I/O ofrece recargar, sin reset automático.
- `lib/application/weighing/scale_session_service.dart`: reserva de servicio inactivo mediante `withIdleResource` mientras se escribe/recupera. La sesión conserva el perfil inmutable; escrituras durante uso/cierre devuelven Ocupada y aperturas durante escritura también. Se reutiliza el transporte y cierre verificable de sesión 1.
- `lib/presentation/pages/basculas/scale_settings_screen.dart`, `scale_profile_dialog.dart`, `scale_test_screen.dart`, `scale_failure_message.dart`: lista/formulario/prueba separados. Solo Rhino BAR-8RS; enumeración por botón explícito. Si desaparece el COM o cambia la identidad, exigir reselección y nunca elegir otro automáticamente. Prueba sin ventas, errores específicos, cierre al salir/foco/actividad/ruta, reintento de cierre fallido y reanudación explícita sin peso anterior.
- `lib/presentation/pages/pantalla_principal/sync_settings_screen.dart`: acceso junto a Impresoras, fuera del bloque servidor. Las plataformas sin transporte informan Windows y conservan los perfiles.
- `lib/core/di/application_dependencies.dart`, `data_dependencies.dart`, `injection.dart`: registro y carga de ajustes sin COM; disposición/reinicio espera la cola y libera controlador/sesión, conservando propiedad si el cierre nativo falla.
- Tests nuevos: `test/application/weighing/scale_settings_controller_test.dart`, `test/data/weighing/scale_settings_file_store_test.dart`, `test/presentation/pages/basculas/scale_settings_screen_test.dart`, `test/data/weighing/scale_configuration_hardware_test.dart` y `test/support/fake_scale_settings_store.dart`. Se extendieron `test/core/di/weighing_dependencies_test.dart`, `test/presentation/pages/pantalla_principal/menu_lateral_test.dart` y `test/support/fake_scale_gateway.dart`, conservando sus verificaciones previas. Guía del repo: `docs/testing/weighing_windows_verification.md`.

### Evidencia de configuración y límites

- `dart analyze`: sin incidencias (`dart_analyze.txt`). Focalizadas: **95 aprobadas**, 1 omisión intencional de hardware sin variables (`focused_tests.txt`). Incluyen la regresión anterior y del menú; no son 95 pruebas nuevas. B09/B11–B14 automatizados verificados. B07/B10/B15 cubren widgets, cierre pendiente/fallido, muestra tardía, foco/actividad/rutas, DI, archivos y puerto renumerado con dobles.
- Física optativa: **1 aprobada**, con ajustes temporales (`hardware_configuration.txt`). La identidad de sesión 1 sigue en CH340/COM3. Enumeración explícita, prueba real `  0.000 kg\r`/0 g/nonPositive, exclusión test/sale y bloqueo de cambios, cierre confirmado, guardar sin default implícito, elegir default y recargar. Siguiente sesión vacía y cierre durante conexión. No se creó venta ni se cambió la configuración real del usuario. No se hizo nueva comparación con el display ni verificación visual manual.
- Parser, gateway y Win32 conservan exactamente hashes de sesión 1 (`native_unchanged.json`). No cambió integración nativa, SDK ni dependencias: no se repitió compilación Windows. El build aprobado de sesión 1 no se presenta como build de esta revisión. No procede build_runner.
- Evidencia y manifiesto completo: [[08 - Roadmap/Basculas y pesaje en caja/Evidencia/2026-10-20-sesion-2/README|registro S2]]. Se actualizaron esta continuidad, la matriz, la guía 2 y la guía de verificación del repo.

### Punto exacto de reanudación

1. Sesión 3: construir la ventana de peso/importe en vivo y aceptación inmutable usando los perfiles y servicio existentes. Aún no integrar los lectores de Caja; sesión 4 conserva esa responsabilidad. No repetir parser/transporte ni rediseñar persistencia salvo fallo nuevo o cambio necesario.
2. Completar revisión manual visual de Configuración en Windows: alta→probar→guardar→predeterminada, pérdida real de foco y edición/baja ocupada. Probar renumeración/reconexión con reselección explícita. B10/B15 físicos y recorridos físicos de B07 siguen parciales; hardware real verificado a nivel de controlador/servicio.
3. Conservar pendientes físicos de S1: negativo/sobrecarga/error/unidad distinta y silencio con USB presente. Los dobles no los cierran. La identidad PnP sigue siendo por ubicación, sin serie única.
4. Conservar los fallos generales como trabajo aparte; no certificar B37 global por tener análisis limpio, foco aprobado y lectura real de báscula.

### Resultado de la suite global S2

`flutter test --reporter expanded`: **2563 aprobadas, 75 fallos y 24 omisiones**. Ningún fallo de básculas. Las 24 omisiones son las 23 HTTP anteriores más la prueba física optativa, que sí se ejecutó por separado. La suite no queda verde.

Los 73 fallos de la corrida final S1 reaparecen. Se agregan catálogo vacío de proveedores, ya reproducido en HEAD original durante S1, y restauración de mínimos (`A36/A37 standalone`), reproducido ahora en un worktree temporal del HEAD original, mismo `No element` en `_edit:226`. En total 74 fallos tienen evidencia de fallo en base. El otro, alta de proveedores desde menú, ya fallaba en la suite S1 y pasa aislado en esta revisión (`candidate_supplier_case.txt`) y en la base anterior (`../2026-10-20-sesion-1/baseline_final_ui_case.txt`). Se conserva la incertidumbre de ejecución conjunta sin atribuirla a básculas ni declarar todo aprobado.

Contraste: `baseline_comparison.json`, `failed_cases.txt`, `baseline_minimum_stock_restore.txt`. Los 129 paquetes externos de base y entorno coinciden (`baseline_packages_comparison.json`); la copia temporal fue retirada tras comprobar su ruta (`baseline_cleanup.txt`). No se cerró ni relanzó la app del usuario ni se corrigieron pruebas ajenas.


## Implementación de sesión 3 — 2026-10-20

**Resultado:** ventana/controlador probados, todavía sin acceso desde los lectores,
pendiente de sesión 4. No se habilitó en buscador ni edición. Se conservó el diálogo
manual y todos los cambios de S1–S2, sin tocar servicio, parser, transporte, DI,
Drift, payloads, servidor ni dependencias. Base/final: `62204fb8b231c469a31eab46c5933d4529e55c47`, sin commit.

### Archivos y decisiones aplicadas

- `lib/presentation/pages/caja/weighing/sale_weighing_controller.dart`: propietario
  `sale` del servicio existente; condiciones inmutables y borrador observable.
  Conversión BigInt de decimal físico a gramos enteros, comprobación del contrato,
  `InventoryQuantityCodec`, `MeasuredSalePreview` y cálculo existente. Subgramos,
  cero, negativos, errores, unidad incompatible y overflow invalidan la captura.
- `lib/presentation/pages/caja/weighing/sale_weighing_dialog.dart`: producto/variante,
  precio/referencia real, alias, peso, importe destacado y acumulación prevista.
  `watchDraft` obtiene consulta con valor inicial por diálogo; `loadManualConditions`
  relee catálogo al abrir la captura manual. No requiere APIs nativas en la UI.
- Revisión acreditada después del frame: una actualización pendiente de render
  invalida la aceptación; Enter nuevo y botón comparten captura única. Se ignora
  Enter sostenido al abrir/repetición y se congela la intención antes del cierre.
  Resultado `SaleQuantityFormResult` con peso real, `targetAmountMinor = null` y
  unidad/precio/referencia esperados; ninguna escritura desde la ventana.
- Se conserva frescura máxima 2 s y consulta objetivo 250 ms del servicio de S1,
  con reloj monotónico inyectable y temporizador que invalida aun sin nuevas tramas.
  Estabilidad `unknown`: aceptación manual de muestra positiva, representable,
  válida y reciente, con aviso visible. No se inventan estable/inestable ni un
  algoritmo a partir de pesos repetidos. No hay bandera comprobada en BAR-8RS.
- Cancelar/volver/foco/actividad/ruta/retirada externa descartan muestra y liberan.
  Una salida normal espera cierre; fallo conserva reserva y ofrece reintento.
  La aceptación ya congelada se conserva al reintentar cierre. Reanudar es explícito
  y necesita lectura nueva. Captura manual espera cierre y abre el diálogo existente
  vacío, sin trasladar cantidad de báscula; su captura por importe sigue vigente.
- Pruebas nuevas: `test/presentation/pages/caja/weighing/sale_weighing_controller_test.dart`
  (15), `sale_weighing_dialog_test.dart` (14), `sale_weighing_result_test.dart` (5).
  Cubren B16–B26/B36 en el alcance de S3: 400/430 g a $50/kg, $12/100 g,
  fracciones de centavo acumuladas, subgramos/overflow, reloj/transporte inyectados,
  teclado/render, cierres y ciclo de vida. Resultado contra comando real en SQLite
  aislada: 430 g/$21.50; cambios de precio/referencia/unidad/modo no escriben.
  La presentación del rechazo por los lectores se conserva para S4.

### Verificación y límites

`dart analyze`: sin incidencias. Regresión focalizada: **156 aprobadas, 1 omisión
intencional de hardware**; incluye básculas S1–S2, DI, captura manual y condiciones
obsoletas, no son 156 casos nuevos. B16–B20/B22/B25/B36 automatizados verificados;
B21/B24 automatizados verificados con parte física pendiente; B23 y B26 verificados
a nivel de componente/resultado, preservando integración pendiente de S4.

Evidencia: [[08 - Roadmap/Basculas y pesaje en caja/Evidencia/2026-10-20-sesion-3/README|registro S3]],
logs de análisis/regresión/suite y hashes de fuentes. No se abrió COM ni se certificó
hardware nuevo en S3. No cambió transporte nativo ni dependencias: no se repitió
build Windows. No procede build_runner. La compilación S1 no se atribuye a S3.

### Punto exacto de reanudación

1. Sesión 4: enrutar solo los lectores acordados a `SaleWeighingDialog`, pasando
   condiciones revisadas, perfil predeterminado, servicio único y las consultas
   del mismo borrador. La ventana está probada pero aún no es accesible desde ellos.
2. Mantener el único comando/evento en el coordinador, validación transaccional,
   cola/pausas, Enter sufijo y errores sin reintento automático. No habilitar pesaje
   en búsqueda ni edición, ni alterar cámara/plataformas sin transporte.
3. Conservar pendientes físicos S1–S2, Enter/foco real B21/B24, B38 y cierre global S5.
   Los fakes de S3 no cierran esas comprobaciones. No corregir fallos ajenos para
   presentar B37 como aprobado.


### Resultado final de suite global S3

`flutter test --reporter expanded`: **2598 aprobadas, 74 fallos y 24 omisiones**
(23 HTTP condicionadas por entorno y 1 prueba física optativa). **Ningún fallo de
básculas/pesaje. La suite global no está verde.** Los 74 casos fallidos coinciden
con casos fallidos de S2; no hubo casos fallidos exclusivos de esta revisión final.
Contraste por nombre de caso: `session2_comparison.json`; detalle en
`failed_cases.txt` y `flutter_test.txt` de evidencia S3. No se corrigieron flujos ajenos.

La corrida previa a la corrección final de ciclo de vida tuvo 2594 aprobadas,
76 fallos y 24 omisiones. Incluyó restore de mínimos serverSync con `No element`
en `_edit:226`, que pasó en la corrida final; no se presenta ese caso como
reproducido en HEAD original. Hay variación entre corridas, como en S1–S2.
B37 sigue sin cierre global. No se atribuye el build de S1 a esta revisión.

## Implementación de sesión 4 — 2026-10-20

Integración HID de Windows implementada, sin habilitar pesaje en buscador ni
edición. Se conservaron los cambios preexistentes S1–S3 y ajenos sobre
`62204fb8b231c469a31eab46c5933d4529e55c47`, sin commit.

### Archivos y comportamiento

- `lib/presentation/pages/caja/weighing/sale_barcode_quantity_dialog.dart`:
  decisión compartida en presentation. Condiciones consultadas del catálogo,
  unidad activa de masa kg/g, Windows con servicio y predeterminada confirmada
  llevan a la ventana existente; sin soporte/default, volumen y cámara siguen
  manual. El perfil se congela antes de esperar catálogo. Una interrupción de
  foco/actividad/ruta durante esa consulta exige Reanudar, sin abrir el puerto.
- `lib/presentation/pages/caja/barcode/physical_barcode_reader.dart` y
  `lib/presentation/pages/caja/sale_barcode_scanner_screen.dart`: usan esa
  decisión dentro de sus wrappers existentes. Cámara declara captura manual,
  conserva parada durante modal y BarcodeReadGate; sin plataforma nueva.
- `lib/presentation/pages/caja/weighing/sale_weighing_dialog.dart`: reutilizada,
  con pausa inicial para consulta interrumpida y rechazo del Enter final de un
  burst HID recibido durante pesaje. Enter sostenido/repetición, revisión de
  frame e intención única conservan las garantías S3. Cierre nativo termina
  antes de devolver intención o pasar a captura manual vacía.
- `test/presentation/pages/caja/weighing/sale_barcode_weighing_test.dart`:
  20 casos nuevos aprobados contra widgets/coordinador/comandos/SQLite reales,
  gateway/teclado/foco simulados. Kg/g, precio por 100 g, dos pesadas agrupadas
  en el mismo borrador, replay y refs de ambos modos, sufijo/cola/cierre,
  cancelación conectando, foco/consulta pendiente, ambiguo, manual y errores.
- `test/presentation/pages/caja/physical_barcode_assignment_test.dart`: conserva
  los dos casos manuales y añade aceptar/cancelar pesaje tras asignar código;
  los cuatro aprobados. Cancelar conserva barcode y comunica Código guardado.
- `docs/testing/weighing_windows_verification.md`: guía actualizada. Evidencia,
  comandos y hashes en [[08 - Roadmap/Basculas y pesaje en caja/Evidencia/2026-10-20-sesion-4/README|registro S4]].

El único guardado sigue siendo `SaleBarcodeReadCoordinator` →
`SaleQuantityFormResult.toCommand` → `VentaBorradorCommandService.agregar`.
No cambian coordinador, comandos, calculadora, payloads, Drift, refs, agrupación,
confirmación, impresoras, servidor o sincronización. El comando conserva
revalidación transaccional de precio/unidad/referencia/modo. Un fallo no
reintenta ni reutiliza el peso; el lector conserva mensajes y pausa actuales.

### Límites y reanudación para sesión 5

1. Win32_SerialPort no enumeró puertos en esta sesión; no se verificó Enter/foco
   con lector y Rhino reales. Mantener B21/B24/B27/B28 físicos y B38 pendientes.
   La automatización usa dobles, sin modificar datos/configuración del usuario.
2. Mantener pendientes físicos S1–S2: negativo/sobrecarga/error/otra unidad,
   silencio con USB enumerado, revisión visual y renumeración/reselección real.
3. S5: conectar equipo identificado, registrar/probar/elegir predeterminada y
   escanear producto de prueba hacia $20; comprobar Enter deliberado, botón,
   cancelación, desconexión, foco real y puerto reutilizable. Contrastar peso e
   importe visibles con borrador/ticket persistidos usando base aislada.
4. Parser, gateway, Win32, servicio y sesión mantienen hashes S3
   (`reused_source_comparison.json`). Sin cambios nativos/dependencias/esquema,
   no se repitió build Windows ni procede build_runner. Compilación y
   distribución de la revisión final y cierre B37/B38 corresponden a S5.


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


## Sesión 5 — verificación y cierre parcial, 2026-10-20

Revisión probada: HEAD `62204fb8b231c469a31eab46c5933d4529e55c47` más el árbol sin
commit, identificado por `source_hashes.json` y `final_tracked.diff` en evidencia
S5. Se preservaron exactamente los ocho archivos tracked ya modificados al
iniciar; también los archivos de S1–S4, salvo los cambios propios indicados aquí.
No se tocaron datos, configuración ni proceso original del usuario.

### Cambios propios

- `windows_scale_native.dart`: resolver e invocar GetLastError antes de las APIs
  que establecen su error, con getter FFI leaf. En un isolate Flutter debug frío,
  la primera resolución borraba ERROR_NO_MORE_ITEMS: enumeración fallaba con
  transportError/nativeCode 0 aunque el test Dart nativo pasara. Se reprodujo
  en ejecutable y se verificó la corrección enumerando y leyendo con el gateway
  de producción. No otra DLL, modelo ni transporte.
- Retirada de `SaleWeighingController.retry()` sin consumidor de producto; el
  test usa stop/start, como el flujo coordinado de UI.
- Dos pruebas nuevas `sale_weighing_ticket_test.dart`, una por modo: muestra
  revisada → comandos → SQLite real → acumulación 830 g/$41.50 → confirmación
  sintética → reapertura → ticket exacto. No compra ni impresión real.
- Documentación y auditoría individual B01–B38 actualizadas. Sin cambios Drift,
  esquema, paquetes, payloads, tara, calibración o sincronización.

### Automatización y build de la revisión entregada

| Verificación | Resultado final | Evidencia S5 |
| --- | --- | --- |
| dart analyze | Sin incidencias | dart_analyze_final.txt |
| flutter test --reporter expanded | 2622 aprobadas, 74 fallos, 24 omisiones, 6:44 | flutter_test_final.txt |
| flutter build windows --debug | Aprobado; última corrida 41.6 s | windows_build_final_after_cleanup.txt |
| Prueba optativa con Win32/Rhino reales | 1 aprobada; 278 g, bytes 2020302e323738206b670d | hardware_configuration_delivered.txt |
| Limpieza rg/diff | Sin diagnósticos, COM de prueba, helpers muertos ni diff con whitespace inválido | cleanup_search_final.txt, final_diff_check.txt |

Ningún fallo de básculas, pesaje o lectores. Los 74 nombres fallidos ya aparecen
en S1–S4: 73 coinciden con S4; restore de mínimos standalone ya falló en S2/S3,
y el alta UI de proveedores fallida en S4 pasó aquí. Comparación por caso en
prior_sessions_comparison.json y session4_comparison.json; no se recertificó
toda la base ni se repararon flujos ajenos. **B37 global sigue abierto.** Las 24
omisiones son 23 HTTP condicionadas por entorno y el caso físico optativo,
ejecutado después por separado. Las 433 focalizadas/1 omisión iniciales preceden
los últimos cambios; la suite final volvió a cubrir todos esos casos.

Build con main.dart normal en copia aislada para no sobrescribir DLL abiertas
de la app del usuario: `.codex-verification/weighing-s5-final`. Las 724 fuentes
y archivos de build coinciden por SHA-256 con el repositorio; mismos paquetes
efectivos. Ver final_build_source_hashes.json, final_resolved_packages_comparison
 y final_windows_bundle_files.json. Báscula usa ffi existente y APIs del sistema
kernel32/setupapi/advapi32; no necesita DLL serial adicional. Dumpbin registra
las DLL normales de Flutter/plugins/SQLite y CRT debug (MSVCP140D,
VCRUNTIME140D/VCRUNTIME140_1D/ucrtbased), presente en este equipo. No se certificó
instalación en máquina limpia, release ni instalador.

### Prueba nativa y física con datos aislados

Instancia completa `PRUEBA BASCULAS S5`, ejecutable y datos fuera del repositorio:
`.codex-verification/weighing-s5-20261020` y `weighing-s5-data`. El entrypoint
archivado como verification_main.dart.txt cambia PathProvider, semilla y título;
usa widgets, gateway, comandos y apertura AppDatabase de producción. No ejecuta
startConfiguredRuntimeServices del main original. El build de entrega anterior
sí usa main.dart normal. Ningún diagnóstico temporal quedó en producción.

Rhino BAR-8RS por CH340, COM3, 9600/8N1, wch.cn 3.9.2024.9, mismo PnP de S1.
Identidad por ubicación USB, sin serie única. Win32_SerialPort no la enumeraba
inicialmente; Get-PnpDevice/SetupAPI sí. No usar solo WMI para declarar ausencia.
La prueba nativa separada verifica exclusión prueba/venta, bloqueo de edición,
CloseHandle, guardar/default/recarga y siguiente sesión vacía.

| Recorrido real | Resultado y evidencia |
| --- | --- |
| Configuración | Enumerar COM3, elegir Rhino, probar 0.438 kg, cerrar, guardar perfil R y elegir default explícitamente. Primera alta sin default implícito. physical_production_reading.jpg, profile_default.jpg. |
| Reinicio | Cierre normal y nuevo proceso; scale_settings idéntico byte a byte, catálogo/metadatos de prueba conservados. AppDatabase y política actual de reinicio, sin borrar una base para preparar la prueba. restart_before/after.json, scale_settings_before/after_restart.json. |
| Apertura | Código 604722012947 por teclado manual + Enter; 0.438 kg/$21.90, cero líneas/eventos antes de aceptar. El Enter del código no aceptó. sale_keyboard_open y journal. |
| Botón | Retirar carga: usuario vio 0.278 kg/$13.90 y pulsó Aceptar. Al volver al chat, intención aún sin comando quedó pausada; Reanudar lector, sin reenviar código/peso, guardó exactamente 278 g/1390 centavos, un evento. button_acceptance_after_resume.json. No reintento de un comando fallido. |
| Enter separado | Usuario vio 0.422 kg/$21.10 y confirmó con Enter nuevo. Misma venta/línea: 278+422=700 g/$35.00, dos eventos. enter_accumulation_persisted.json y captura Caja. |
| Cero/cancelación | Retirar toda carga deshabilitó Aceptar; colocar carga y cancelar conservó 700 g/$35.00 y dos eventos. after_cancel.json. |
| Desconexión | Quitar USB: Aceptar bloqueado, «Se perdió la comunicación con la báscula», puerto ausente. Reconectar y recuperar explícitamente funcionó; cancelar no agregó. usb_disconnected_ui, ports_disconnected/reconnected y after_usb_recovery.json. No se registró el valor numérico de la muestra recuperada. |
| Sin respuesta | Apagar con USB presente: Aceptar bloqueado, «La báscula no respondió. Revisa la conexión». COM3 sigue presente. usb_present_no_response y ports_power_off_check.json. Sin nueva medición de latencia; cadencia S1 vigente. |
| Foco/segundo plano | Volver al chat o minimizar invalida. Usuario confirma restaurar no habilita; Reanudar recibe muestra nueva y Cancelar no agrega. Configuración→Probar lectura también recuperó después de minimizar/restaurar y Reanudar prueba. Journal y configuration_after_manual_resume.jpg (estado posterior). |
| Vista reducida | Usuario confirma peso, importe, mensajes y botones completos; cancela. Captura posterior de Caja 569×714: native_reduced_caja.jpg. Texto 2× verificado por widget vigente a 480×640; no se cambió escala global de Windows. |
| Ticket | Misma venta 6e368230-d103-4089-9e90-8734d92b7190: UI/ticket/SQLite 0.700 kg/$35.00, subtotal/total $35.00. Dos agregados y un venta_confirmada sintético, todos not_required; cero event_refs standalone. native_test_ticket_totals.jpg, native_test_ticket_persisted.json. Sin imprimir, compartir ni compra real. |

Límite de la semilla: primer intento de ticket rechazó variant_id `s5-variant`
por no ser UUID. Se archivó SQLite antes de corregir solamente identificadores
de los datos de prueba y sus referencias (fixture_uuid_correction.json).
Peso, importe, venta y número de agregados permanecieron iguales; luego se
confirmó desde UI/comando/evento de producción. No se cambió código para eludir
validación. La evidencia previa conserva los IDs originales. Este ajuste de
fixture forma parte del límite del ensayo nativo, no es una migración productiva.

El lector real no entregó texto ni en Bloc de notas según el usuario. **Todas
las aperturas físicas S5 usaron teclado manual**, aunque recorren el lector de
Caja. No certifican escaneo HID, su sufijo ni conservación de cola real. Los
intentos iniciales de reanudar Configuración registraron inactive/unfocused;
la pantalla negra correspondió al arnés diagnóstico de ruta única que se retiró.
La repetición manual final en app completa sí recuperó. No se relajó el foco.
Las capturas son estados puntuales; observaciones de interacción se atribuyen
al usuario y se contrastan con SQLite cuando corresponde.

### Estado y siguiente paso exacto

Auditoría individual A/N/F en `Evidencia/2026-10-20-sesion-5/Auditoria B01-B38.md`.
La sesión queda ejecutada con **cierre parcial**, sin compatibilidad física
completa ni plan totalmente cerrado. Pendientes:

1. Reconectar/configurar el lector hasta que escriba 604722012947 y Enter en
   Bloc de notas. Después repetir B21/B27/B28/B38 con HID real: escanear masa,
   comprobar que el sufijo no acepta, aceptar con botón y Enter en capturas
   separadas, encolar [masa,pieza] antes del modal y verificar orden/conservación
   al perder foco, cancelar y volver. No aceptar el teclado manual como sustituto.
2. B15 F: con puerto renumerado, comprobar que exige reselección explícita;
   comprobar edición/baja visual del perfil ocupado. El bloqueo de controlador
   sí tiene evidencia nativa y automatizada. B04 F: negativo/error/otra unidad
   no observados; capturar solo estados reales seguros, sin provocar sobrecarga.
3. Cámara Android/iOS/macOS: regresión automatizada del comportamiento y selección
   de plataforma ejecutada en Windows; no build ni ensayo físico en esos equipos. Si se
   exige aceptación física, ejecutar permisos, cancelación/segundo plano y
   cantidad manual en un dispositivo soportado; no ampliar transporte.
4. B37 global: tratar los 74 fallos existentes en trabajo separado y repetir
   la suite tras corregirlos. No reparar otros agregados para declarar este
   plan cerrado. Build debug local no certifica despliegue en máquina limpia.

Reutilizar parser/cálculos/contratos/regresiones vigentes; repetir solo ante
cambio, fallo o duda concreta. El bundle previo obsoleto se conservó marcado
OBSOLETO-NO-USAR; el entregable vigente es weighing-s5-final. Ensayo y datos
se conservan para reproducir pendientes. No hay commit 