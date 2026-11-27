# Auditoría B01–B38, sesión 5

2026-10-20. Base 62204fb8b231c469a31eab46c5933d4529e55c47, cambios sin commit.
A = automatizado; N = ejecutable/Win32 real; F = interacción/equipo físico.
No se cierra un requisito F usando un fake ni un build. Rutas relativas a Flutter.
Evidencia anterior válida: README/logs de S1–S4; contraste de hashes en
reused_sources_comparison.json. La suite final S5 vuelve a ejecutar las pruebas
existentes y las dos nuevas de ticket. No se modifican las reglas de negocio.

| ID | Revisión y evidencia vigente | Resultado/límite S5 |
| --- | --- | --- |
| B01 | S1/device.json + S5/hardware_availability.json | Mismo CH340/COM3 e identidad PnP. Modelo confirmado por usuario en S1; ubicación USB no es serie única. |
| B02 | S1 capturas/fixture; S5 physical_production_reading.jpg | N/F recibe 0.438 kg; consulta P y kg/CR conservados. Nueva comparación numérica con display físico sin confirmar. |
| B03 | rhino_bar8rs_protocol_test.dart | A vigente: fragmentos, concatenación, ruido y límites. Parser sin cambios. |
| B04 | protocolo/servicio/controlador, S1 físico cero | A vigente; negativo/error/sobrecarga/otra unidad físicos pendientes. No provocar sobrepeso para comprobarlos. |
| B05 | scale_session_service_test.dart, dialog_test | A caducidad/temporizador vigentes; cadencia física S1 conservada. F S5 apagar con USB presente bloquea Aceptar y muestra falta de respuesta; COM3 sigue enumerado. usb_present_no_response y ports_power_off_check.json. Sin nueva medición de latencia. |
| B06 | windows_scale_gateway_test.dart, S1 disconnect/absent/recovery | A vigente. S5 corrige primer GetLastError del isolate debug; app compilada enumera/lee. F desconexión USB invalida y bloquea Aceptar; reconexión y recuperación explícita verificadas, cancelación conserva dos eventos. usb_disconnected_ui, ports_reconnected y after_usb_recovery.json. |
| B07 | servicio/DI/ventanas + hardware_configuration_delivered.txt | A/N/F: exclusión y CloseHandle con Rhino real; hardware_configuration_delivered.txt. F final: venta y Probar lectura recuperan explícitamente tras minimizar/restaurar, con muestra nueva; usuario confirma. Diagnóstico inicial sustituido por app completa. |
| B08 | gateway/DI tests | A vigente; DI sin enum/COM y sin APIs Windows en plataforma no soportada. |
| B09 | menu_lateral_test + DI | A vigente en ambos modos. N acceso Configuración→Básculas observado. |
| B10 | scale_settings_screen_test + physical_production_reading.jpg + profile_default.jpg | N/F enumerar, elegir modelo/COM, probar, cerrar, guardar perfil R y elegir default en app completa. Cero ventas/eventos en SQLite de prueba. |
| B11 | settings_controller/file_store/screen tests | A normalización/requeridos/destino duplicado/modelo/parámetros vigentes. |
| B12 | file_store/DI tests + restart_before/after.json | A/N reinicio real de proceso: catálogo/metadatos de prueba iguales y scale_settings bytes idénticos. AppDatabase usa política actual, sin borrar ni migrar para preparar prueba. |
| B13 | settings tests + scale_settings_before/after_restart.json | A y N elección explícita de R conservada después del reinicio. Primera alta seguía sin default. |
| B14 | scale_settings_file_store_test.dart | A corrupción, versión, I/O y recuperación explícita conservan original. |
| B15 | settings/gateway tests, S2 bloqueo con hardware | A vigente. Renumeración física y edición/baja visual ocupada pendientes. |
| B16 | controller/dialog/integración | A vigente: muestra nueva por captura y reintento. |
| B17 | controller/dialog + nuevo ticket test | A 400 g/$20 y 430 g/$21.50 a $50/kg. F carga inicial 438 g/$21.90, retiro a 278 g/$13.90 y segunda pesada 422 g/$21.10; cero bloquea Aceptar. Valores reportados por usuario y contrastados con SQLite. Entrada de código por teclado manual. |
| B18 | controller/dialog + integración g | A 150 g/$18 a $12/100 g vigente; no precio por kg supuesto. |
| B19 | protocolo/controller/result | A BigInt, subgramos, overflow, reloj al aceptar vigentes. |
| B20 | protocolo/dialog | A unknown y confirmación manual; N aviso visible. No se infiere estabilidad. |
| B21 | dialog/integración HID | A Enter deliberado/doble envío vigentes. N/F teclado: Enter del código abre sin agregar; nueva pulsación acepta 422 g/$21.10. Sufijo HID físico pendiente por lector sin entrada. |
| B22 | dialog/controller | A frame mostrado y captura inmutable durante cierre vigentes. |
| B23 | dialog/integración | A cancelación/cierre sin escrituras vigente. F retirada bloquea Aceptar; cancelar conserva 700 g/$35.00 y dos eventos. after_cancel.json y after_cancel_ui.jpg. |
| B24 | lifecycle tests, resume_diagnostic.txt | A vigente. F final: chat/minimizar invalida, restaurar mantiene bloqueo y reanudar exige muestra nueva. Usuario confirma también recuperación de Probar lectura en Configuración. Journal y configuration_after_manual_resume.jpg (estado posterior); pantalla negra inicial fue arnés de ruta única retirado. |
| B25 | controller + sale_weighing_ticket_test.dart | A acumulación/redondeo y 830 g/$41.50 persistidos/ticket. N/F dos capturas separadas 278+422=700 g/$35.00, misma línea y dos eventos. enter_accumulation_persisted.json. |
| B26 | result/integración + comando SQLite | A rechazo de condiciones obsoletas sin escritura vigente. |
| B27 | sale_barcode_weighing_test.dart | A Windows HID masa y sufijo vigente. F lector pendiente: usuario informa que tampoco entrega texto en Bloc de notas. No atribuirlo a Caja ni certificar HID. |
| B28 | integración/physical_barcode_reader_test | A cola previa/cierre/foco vigentes. Cola HID real pendiente por lector sin entrada. |
| B29 | scanner/gate/router tests | A cámara conserva manual y permisos/pausa/plataformas existentes. No cámara Windows ni nuevo transporte; sin prueba física Android/iOS/macOS en este equipo. |
| B30 | router/integración/manual | A sin default/no Windows/fallo/reintento/manual explícita vigentes. |
| B31 | manual/measured_sale_flow/scanner tests | A piezas, volumen, búsqueda y edición vigentes; únicos accesos nuevos lectores. |
| B32 | physical_barcode_assignment_test/integración | A ambigüedad/asignación/cancelación con código conservado vigentes. |
| B33 | integración, eventos/SQLite reales | A único comando/evento por aceptar. N/F dos aceptaciones producen exactamente dos eventos; lecturas/cancelación/desconexión/recuperación sin aceptaciones no agregan eventos. |
| B34 | integración/DI ambos modos | A refs/proyección/replay/not_required/standalone sin sync vigentes. |
| B35 | integración y asignación | A error sin reintento/reutilización vigente. |
| B36 | sale_weighing_dialog_test.dart | A 480×640 y texto 2×, teclado/semántica sin overflow vigente. F usuario confirma peso, importe, mensajes y botones completos en ventana reducida; captura posterior de Caja 569×714 en native_reduced_caja.jpg. Texto ampliado verificado por widget, sin cambiar ajustes globales de Windows. |
| B37 | dart_analyze_final, flutter_test_final, windows_build_final_after_cleanup | Análisis limpio; 2622 aprobadas/74 fallos/24 omisiones. Build aprobado y fuentes/bundle SHA-256. Suite no verde: requisito global abierto. |
| B38 | ticket_tests + suite final + registros físicos S5 | Parcial F: Rhino real alta/prueba/default/reinicio; código por teclado manual. 438 g/$21.90 abre sin aceptar; botón acepta 278 g/$13.90 y Enter nuevo 422 g/$21.10. SQLite/Caja: misma línea 700 g/$35.00, dos agregados. Cero/cancelación/desconexión/silencio USB/recuperación/foco/segundo plano verificados. Ticket nativo 0.700 kg/$35.00 tras corregir UUID de semilla aislada, sin alterar peso/importe, y confirmación sintética. A ticket reabierto ambos modos. Escaneo/sufijo/cola HID reales pendientes; no certificación física completa. |

La ventana usa muestra positiva, representable, fresca y presentada. No se
agregan modelos, transportes, tara, calibración, cambios de esquema ni sync.
El ensayo de ticket usa únicamente SQLite temporal: no compra ni impresión real.


