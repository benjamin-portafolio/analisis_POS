---
tipo: sesion_implementacion
estado: implementada_con_verificacion_fisica_parcial
sesion: 1
revision_plan: 1
actualizado: 2026-10-20
---

# Sesión 1: protocolo y conexión Windows

## Instrucción para retomar

Implementa la sesión 1 del [[08 - Roadmap/Basculas y pesaje en caja/Plan de implementacion|plan vigente]]. Antes, lee el [[08 - Roadmap/Basculas y pesaje en caja/Estado y continuidad|estado]], la [[08 - Roadmap/Basculas y pesaje en caja/Matriz de verificacion|matriz]] y los AGENTS aplicables. Proyecto: C:/Users/Benjamin/Documents/Proyects/POS/pos_flutter. Conserva cambios ajenos y verifica rutas/HEAD actuales.

## Entrega

1. Releer las guías offline-first del proyecto. Inspeccionar Flutter/Dart, dependencias, transporte FFI de impresión y estado del árbol. No cambiar negocio, eventos, Drift, impresoras ni servidor.
2. Enumerar puertos sin abrirlos automáticamente. COM3/CH340 fue una observación del 2026-10-20; comprobar el destino real de la Rhino sin fijarlo en código. Registrar modelo/variante/cable/controlador e identificadores disponibles.
3. Comprobar el protocolo antes de escribir su parser definitivo: parámetros seriales, si requiere consulta, bytes de petición de peso, terminadores, decimales, unidad, signo, cero, error y sobrecarga. Usar solo operaciones de lectura de peso documentadas; no enviar tara, cero o calibración. La guía 9600/8N1 es un candidato, no evidencia física.
4. Seleccionar un único backend Windows tras revisar código/versión/licencia, enumeración, respuesta a desconexión, timeouts nativos, cierre y distribución. Puede ser una biblioteca serial que cumpla o Win32 encapsulado. No actualizar SDK ni instalar alternativas descartadas.
5. Crear los contratos mínimos de application/weighing y sus resultados/errores en Dart puro. Implementar transporte/parser en data/weighing. Modelo, puerto y parámetros se reciben por perfil; no se deducen solo del nombre CH340.
6. Implementar ScaleSessionService compartido con propiedad exclusiva entre venta y prueba. Cada apertura identifica sesión; descartar muestras/callbacks de sesiones previas. Una consulta pendiente como máximo, buffer acotado y sin trabajo bloqueante en UI.
7. Garantizar cierre de E/S y handle antes de reutilizar el recurso. Un Future.timeout no prueba cancelación nativa. Cubrir cierre mientras conecta/lee, puerto ocupado y desconexión.
8. Si hay equipo, registrar bytes/pesos reales al poner y retirar carga, medir cadencia y fijar intervalo/frescura justificados. Guardar fixtures del protocolo y evidencia fechada. Evitar dejar herramientas de diagnóstico experimentales permanentes sin uso.

## Verificación

Cubrir B01–B08 con las partes físicas que estén disponibles. Tests significativos: fragmentación/concatenación/ruido, formatos erróneos, unidades/signos, overflow, callbacks tardíos, una sola sesión, una consulta pendiente, cancelación y plataforma no soportada. Inyectar reloj y transporte para los casos deterministas.

Ejecutar dart analyze, flutter test y flutter build windows --debug cuando el transporte nativo esté implementado. Documentar DLL/artefactos requeridos, si los hay; no basta que funcionen solo en el entorno del autor.

## Criterio de salida y corte de sesión

Contratos, parser y transporte con pruebas y cierre comprobable. Para declarar BAR-8RS físicamente compatible, aportar una lectura real del modelo conectado y parámetros/tramas verificados. Si falta hardware, avanzar con contratos y dobles, distinguir lo probado y dejar ese cierre físico pendiente; no construir compatibilidad a partir de una trama inventada.

Actualizar continuidad y B01–B08 con backend/versión elegidos, archivos/commit, valores de frecuencia/frescura, capacidades reales de estabilidad y resultados. La sesión 2 puede construir perfiles con los contratos terminados; la entrega final sigue requiriendo lectura real.

## Registro de implementación — 2026-10-20

Entrega de código completada; **verificación física parcial y suite general no verde**. Base/final `62204fb8b231c469a31eab46c5933d4529e55c47`, sin commit. Ver [[08 - Roadmap/Basculas y pesaje en caja/Estado y continuidad|continuidad]] y [[08 - Roadmap/Basculas y pesaje en caja/Evidencia/2026-10-20-sesion-1/README|evidencia con logs/manifiesto]].

### Archivos modificados

- Nuevos contratos en `lib/application/weighing`: scale_device.dart, scale_profile.dart, scale_serial_settings.dart, scale_weight.dart, scale_measurement.dart, scale_failure.dart, scale_exception.dart, scale_gateway.dart, scale_session_snapshot.dart, scale_session.dart y scale_session_service.dart.
- Adaptador en `lib/data/weighing`: rhino_bar8rs_protocol.dart, windows_scale_gateway.dart y windows_scale_native.dart.
- Registro/liberación compartida en `lib/core/di`: data_dependencies.dart, application_dependencies.dart e injection.dart.
- Tests en test/application/weighing, test/data/weighing y test/core/di/weighing_dependencies_test.dart; doble test/support/fake_scale_gateway.dart y fixture test/fixtures/weighing/rhino_bar8rs_2026_10_20.json.
- Guía del repo docs/testing/weighing_windows_verification.md. En el vault: continuidad, matriz, esta guía y evidencia fechada. Listado completo: modified_files.txt de evidencia.

### Decisiones aplicadas

1. Win32 encapsulado con ffi 2.2.0 existente (BSD de 3 cláusulas), Windows 11 10.0.26200. DLL del sistema kernel32/setupapi/advapi32; ninguna nueva dependencia o DLL de báscula. No se cambió SDK, Drift, eventos, impresoras, servidor ni UI.
2. Enumeración SetupAPI explícita sin abrir COM. Perfil inmutable con modelo, puerto, identidad PnP y parámetros. Se rechaza identidad cambiada/puerto ausente y no se busca otro destino automáticamente. La identidad CH340 disponible depende de ubicación, sin serie USB única.
3. Puerto relacionado físicamente con BAR-8RS mediante retirada/reconexión del USB por el usuario. Modelo confirmado; COM3, VID_1A86/PID_7523/REV_8134, driver wch.cn 3.9.2024.9 observados. No fijados en producción. Conectores/revisión de etiqueta no fotografiados.
4. Manual Rhino recuperado: https://ferremobil.com/pdf/_001/21BAS016430_001.pdf (hash/fuentes en guía del repo). Solo consulta documentada P/0x50. 9600/8N1, sin flujo, DTR ni RTS. No tara/cero/calibración ni comandos de tanteo. No asumir emisión continua.
5. Tramas capturadas: dos espacios + 0.000/0.278/1.076 + espacio + kg + CR. Cero tras retirar carga. Sin datos espontáneos en ventanas de 1,5 s. Parser acotado de 64 bytes, unidades explícitas (solo kg), BigInt y gramos exactos; sin double ni reglas de importes.
6. Estabilidad desconocida: la trama no incluye bandera verificada. No inferirla del valor repetido. Negativo/error/sobrecarga/unidad distinta se rechazan en tests sintéticos; formatos reales todavía pendientes.
7. Intervalo objetivo 250 ms; muestras del servicio separadas 249–299 ms, respuestas iniciales con carga 46–82 ms. Frescura máxima 2 s con reloj monotónico inyectable y temporizador que invalida sin nueva trama. La ventana/aceptación se implementan en sesión 3.
8. E/S en worker isolates: una sola consulta pendiente, lectura nativa 50 ms por slice, escritura 300 ms, recepción 700 ms y máximo 128 bytes por operación. Cierre espera finalización de E/S y confirmación de CloseHandle, sin Future.timeout ni cancelación presumida. Cierre fallido retiene propietario y bloquea DI hasta reintentar cierre.

### Resultados reales

| Verificación | Resultado y evidencia |
| --- | --- |
| B01/B02 | Destino real y consulta/respuesta comprobados; pantalla reportada 0.278 y 1.076 coincide con gramos interpretados. initial_capture, loaded_capture, removed_capture, native_service y fixture. |
| B03/B08 | A verificadas: fragmentación/concatenación/ruido/buffer; plataforma no soportada no llama APIs Windows, construcción/DI no inicia lectura. |
| B04 | A verificada y cero/retirada F verificados; demás formatos físicos pendientes. |
| B05 | Cadencia F medida, frescura A con reloj/transporte controlados. Pendiente silencio con USB presente y aceptación visual S3. |
| B06/B07, alcance servicio | F ocupado con Win32 5, desconexión con error 31, CloseHandle confirmado, reapertura y nueva sesión sin peso. Cierre durante lectura 84 ms y conexión comprobado; A cubre fallo de cierre, callbacks tardíos, consulta única y DI. Recorridos de prueba/venta UI todavía no implementados. |
| dart analyze | Sin incidencias: dart_analyze_final.txt. |
| Pruebas focalizadas | 47 aprobadas: weighing_tests.txt. |
| flutter test completo | 2528 aprobadas, 73 fallos, 23 omisiones HTTP por entorno; sin fallo de básculas. 72 casos finales coinciden con fallos reproducidos en HEAD original; un caso de alta UI varía entre corridas y pasa aislado en ambas revisiones. Diferencia explícita en baseline_all_cases_comparison.json y logs *_final_ui_case.txt. No se declara suite verde. |
| flutter build windows --debug | Aprobada en copia aislada del mismo código (23 archivos comparados por SHA-256), 35,1 s en revisión final (94,5 s en la primera compilación). Warnings MSB8029 por ruta Temp. La app abierta bloqueó DLL del directorio habitual; se conservó abierta. Ver windows_build_isolated_final, build_source_hashes y build_result. |
| Limpieza y alcance | Sin cambios de tablas, negocio, eventos, impresoras ni servidor; build_runner no procede. Diagnósticos temporales se conservan solo como texto de evidencia. |

### Corte y siguiente paso

1. La sesión 2 puede construir archivo de perfiles, predeterminada y prueba usando los contratos y el servicio singleton, sin repetir ni reemplazar este backend. No abre puertos al cargar ajustes.
2. Mantener explícitos B04 y B05 físicos parciales: capturar negativo/error/sobrecarga/unidad distinta de manera apropiada, sin provocar sobrepeso ni confundir muestras sintéticas con evidencia. Probar silencio con USB presente cuando sea posible.
3. No declarar B37 global aprobado: los fallos de Windows/fixtures se documentan y requieren un trabajo separado. No ampliar esta sesión con correcciones de ventas, impresoras o persistencia.
4. Al implementar ventanas en sesiones 2–3, esperar close(), gestionar foco/rutas y conservar la muestra visible antes de aceptar. Todavía no existe pantalla de configuración ni integración con ventas.