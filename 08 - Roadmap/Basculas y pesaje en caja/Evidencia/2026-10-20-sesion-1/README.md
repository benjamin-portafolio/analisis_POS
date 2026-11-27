# Evidencia de sesión 1 — 2026-10-20

Base Flutter: 62204fb8b231c469a31eab46c5933d4529e55c47, entrega sin commit.
Repositorio: C:/Users/Benjamin/Documents/Proyects/POS/pos_flutter.
Alcance: solo contratos, parser Rhino BAR-8RS, serial Windows y sesiones/cierre.

## Físico y límites

El usuario confirmó BAR-8RS, retiró/reconectó el USB y reportó pantalla 0.278 y 1.076 en las dos cargas. La enumeración desapareció/reapareció con CH340 COM3, VID_1A86/PID_7523/REV_8134, driver wch.cn 3.9.2024.9. Identidad PnP dependiente de ubicación, sin serie única disponible. No fotografía ni revisión exacta de conectores/etiqueta.

9600/8N1 sin flujo. Único comando enviado: P/0x50 (consulta documentada), sin terminador. Respuesta ASCII con kg y CR. No tara/cero/calibración/precios. No se recibieron datos durante ventanas de 1,5 s sin consulta.

- initial_capture.json: cinco consultas de cero; elapsedMs incluye espera final de silencio de unos 100 ms.
- loaded_capture.json: doce respuestas 0.278 kg, 46–82 ms hasta CR, y silencio después de dejar de consultar.
- removed_capture.json: retirada → 0.000 kg.
- native_service.txt: backend Dart/Win32; 1.076 kg, segundo cliente rechazado (Win32 5), cierre durante lectura (84 ms), conexión/cierre/reapertura, exclusión test/sale, doce muestras 249–299 ms y sesión nueva vacía.
- disconnect.txt: retirada USB con lectura positiva previa → error Win32 31, peso invalidado, CloseHandle true y propietario liberado. No reintento de consulta.
- absent.txt: puerto solicitado ausente (COM999, ningún destino de ese nombre) → deviceNotFound. En la primera retirada COM3 también se observó enumeración vacía y deviceNotFound; el diagnóstico inicial tuvo un error de quoting del wrapper tras retornar por el carácter & del identificador y no se usa como prueba automatizada aprobada.
- identity_mismatch.txt: COM3 presente con identidad distinta solicitada → deviceChanged; ninguna apertura por alias/nombre CH340.
- recovery.txt: después de reconectar, ocho lecturas cero y CloseHandle confirmado.
- device.json / windows.json: datos reales del sistema y controlador.
- native_check.dart.txt / recovery_probe.dart.txt: fuentes temporales del diagnóstico archivadas como texto. Para reproducir, copiar a .dart_tool del repo y pasar un puerto elegido explícitamente. No son herramientas permanentes ni autoexploran otros dispositivos.

Se admite solo kg y estabilidad unknown. No se observaron formatos físicos de negativo/sobrecarga/error ni otra unidad. Tampoco se comprobó silencio manteniendo USB presente: caducidad sin datos se verifica con reloj/transporte controlados. B04/B05 permanecen parciales. No se certifica calibración, variante universal BAR-8RS ni venta completa.

## Automatizado y compilación

- dart_analyze_final.txt: sin incidencias, exit 0. El primer análisis detectó dos llaves faltantes de estilo en un test; corregidas.
- weighing_tests.txt: 47 aprobadas, exit 0. Protocolo, exactitud, ruido/buffer, servicio/temporizador, exclusión/cierre, callbacks y DI sin tráfico remoto en ambos modos. No abren COM real.
- flutter_test.txt: 2528 aprobadas, 73 fallos, 23 omisiones HTTP por variables de entorno. failed_cases.txt enumera los fallos; ninguno es de básculas.
- baseline_test.txt: reproducción inicial en HEAD original de fixtures macOS ausentes y limpieza SQLite bloqueada en Windows (50 aprobadas/3 fallos).
- baseline_failed_files.txt y baseline_failed_files_test.txt: los 13 archivos con fallos, ejecutados en worktree de HEAD original; 117 aprobadas/72 fallos. baseline_comparison.json identifica el caso adicional de edición medida de proveedores; remaining_ui_case.txt y baseline_remaining_ui_case.txt reproducen ese mismo pumpAndSettle timed out aisladamente en ambas revisiones. En la corrida final cambió un caso: 72 coinciden con los fallos reproducidos en base, mientras alta de proveedores falla en suite pero pasa aislado en candidato y base (candidate_final_ui_case.txt, baseline_final_ui_case.txt). baseline_all_cases_comparison.json conserva esta diferencia; no se atribuye ese caso intermitente al transporte ni se declara suite verde.
- windows_build.txt / windows_build_verbose.txt / windows_build_final.txt: intentos en directorio habitual con DLL bloqueadas por pruebas y app del usuario ya abierta. No se cerró ni relanzó esa app.
- windows_build_isolated.txt / windows_build_isolated_final.txt: flutter build windows --debug aprobado, exit 0, 94,5 s inicial y 35,1 s final; avisos MSB8029 por compilar en Temp. Código idéntico en copia aislada; build_source_hashes.json compara los 23 archivos de código/tests/fixture y build_result.txt registra hash binario. windows_bundle_files.json enumera el bundle resultante; ninguna DLL serial añadida.
- modified_files.txt: cambios de Flutter entregados; también se actualizaron continuidad, matriz y guía 1 del vault.

Solo dependencias existentes. Backend propio Win32, ffi 2.2.0 (BSD 3-clause, licencia instalada revisada), kernel32/setupapi/advapi32 del sistema. Consulta objetivo 250 ms, frescura 2 s; COMMTIMEOUTS lectura 50 ms por slice, escritura 300 ms, recepción 700 ms y buffer de consulta 128 bytes. Parser 64 bytes. Se drena E/S real antes de CloseHandle; ninguna liberación mediante Future.timeout.

## Fuentes y reanudación

Manual Rhino del fabricante, copia recuperada:
https://ferremobil.com/pdf/_001/21BAS016430_001.pdf
SHA-256 7DDA262F44C53FD9FFD179C65CFB1242424663450770FCC66AD161AF4EF3E01C.
El enlace de manual en la web actual del fabricante redirige a autenticación SharePoint. El comando P y 9600/8N1 están documentados; el formato de respuesta procede de las capturas físicas.

Microsoft COMMTIMEOUTS:
https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-commtimeouts
Apertura exclusiva:
https://learn.microsoft.com/en-us/windows/win32/devio/communications-resource-handles
Cancelación no equivale a terminación:
https://learn.microsoft.com/en-us/windows/win32/fileio/canceling-pending-i-o-operations

No se cambió Drift/eventos/impresoras/servidor/SDK, no se inició sync y no se abrió la app para probar ni se preparó una base productiva. Las nuevas pruebas usan dobles y temporales.

Siguiente: sesión 2, configuración local y prueba con estos contratos, preservando los pendientes F y la suite general no aprobada. Detalles en docs/testing/weighing_windows_verification.md del repo, continuidad y guía 1. No repetir el backend sin cambios o un fallo concreto.

Revisión final: la enumeración pública devuelve busy si hay handle abierto; no ocupa el gateway entre consultas ni interrumpe al propietario activo. Regresión automatizada añadida (47 focalizadas). Se repiten análisis, suite completa y compilación de la copia con esos mismos archivos. Los logs *_before_refresh_guard y el primer build aislado conservan la ejecución previa; el resultado final está en flutter_test.txt, dart_analyze_final.txt y windows_build_isolated_final.txt.

Cierre final: análisis sin incidencias; 47 focalizadas aprobadas; suite final 2528 aprobadas / 73 fallos / 23 omisiones. Hay variación de un caso UI entre corridas; pasa aislado en ambas revisiones, y 72 fallos finales coinciden con fallos reproducidos en base. Build final aprobado en 35,1 s con código comparado por SHA-256. resolved_packages_comparison.json comprueba los mismos 130 paquetes efectivos: pub get offline solo refrescó metadata de meta/test_api en lock temporal, no cambió pubspec/lock entregados ni la resolución efectiva. Se retiraron worktrees, scripts de .dart_tool y descarga/capturas duplicadas de Temp; quedan fuentes .txt y logs de evidencia. App del usuario conservada abierta. Sin commit.