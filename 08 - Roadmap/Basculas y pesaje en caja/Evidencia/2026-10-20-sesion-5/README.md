# Evidencia S5: verificación y cierre parcial

Fecha: 2026-10-20. Este índice y continuidad describen el resultado final;
los logs previos/diagnósticos se conservan como historia, no como entregable.

- Auditoría individual: [B01–B38](Auditoria%20B01-B38.md).
- Revisión final: source_hashes.json, final_tracked.diff, final_status.txt;
  preserved_initial_changes.txt acredita los ocho cambios previos conservados.
- Automatización final: dart_analyze_final.txt, flutter_test_final.txt,
  prior_sessions_comparison.json, session4_comparison.json y failed_cases.txt.
- Build final normal-main: windows_build_final_after_cleanup.txt,
  final_build_source_hashes.json (724), final_resolved_packages_comparison.json,
  final_windows_bundle_files.json y native_executable_dependencies.txt.
- Nativo físico optativo final: hardware_configuration_delivered.txt. El intento
  hardware_configuration.txt se solapó con la suite y falló por DLL bloqueada;
  la corrida final secuencial pasó. No confundir con fallo de la báscula.
- Recorrido físico: native_physical_journal.txt, profile_default.jpg,
  restart_before/after.json, scale_settings_before/after_restart.json,
  button_acceptance_after_resume.json, enter_accumulation_persisted.json,
  after_cancel.json, usb_disconnected_ui.jpg, ports_disconnected/reconnected.json,
  after_usb_recovery.json, usb_present_no_response.jpg,
  ports_power_off_check.json, before_test_ticket.json, native_reduced_caja.jpg,
  configuration_after_manual_resume.jpg. Las últimas dos capturas son estados
  posteriores; lectura/acciones de esos ensayos fueron confirmadas por usuario.
- Ticket real de la instancia aislada: native_test_ticket_totals.jpg,
  native_test_ticket_persisted.json. Limitación y trazabilidad de semilla:
  before_fixture_uuid_correction.sqlite y fixture_uuid_correction.json.
- Arnés externo: verification_main.dart.txt; compilación windows_full_harness_build.txt.
  verification_resume_diagnostic.dart.txt/resume_diagnostic.txt describen un
  diagnóstico retirado. No son producción ni una excepción al requisito de foco.
- Las corridas flutter_test.txt, flutter_test_before_cleanup.txt, focused_tests.txt,
  windows_build.txt y las demás compilaciones intermedias no sustituyen logs finales.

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
se conservan para reproducir pendientes. No hay commit ni despliegue.
