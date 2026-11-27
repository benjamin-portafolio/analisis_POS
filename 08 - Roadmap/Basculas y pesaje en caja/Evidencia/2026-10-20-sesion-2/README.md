# Evidencia de sesión 2 — Configuración de básculas

Fecha local: 2026-10-20, America/Mexico_City. Proyecto: `C:/Users/Benjamin/Documents/Proyects/POS/pos_flutter`. HEAD inicial/final: `62204fb8b231c469a31eab46c5933d4529e55c47`; sin commit. Se conservaron los cambios sin commit de sesión 1. Las rutas de código de esta carpeta son relativas al proyecto.

## Resultados reales

| Comando / comprobación | Resultado | Evidencia |
| --- | --- | --- |
| `dart analyze` | Sin incidencias | [dart_analyze.txt](dart_analyze.txt) |
| `flutter test test/application/weighing test/data/weighing test/core/di/weighing_dependencies_test.dart test/presentation/pages/basculas test/presentation/pages/pantalla_principal/menu_lateral_test.dart --reporter expanded` | 95 aprobadas, 1 omisión física intencional. Incluye regresión S1 y menú existente; no son 95 pruebas nuevas. | [focused_tests.txt](focused_tests.txt) |
| `flutter test test/data/weighing/scale_configuration_hardware_test.dart --reporter expanded`, con SCALE_TEST_PORT y SCALE_TEST_SYSTEM_ID explícitos | 1 aprobada, hardware real y ajustes temporales | [hardware_configuration.txt](hardware_configuration.txt) |
| `flutter test --reporter expanded` | 2563 aprobadas, 75 fallos, 24 omisiones; ningún fallo de básculas | [flutter_test.txt](flutter_test.txt), [failed_cases.txt](failed_cases.txt) |
| Comparación de fallos | 74 con evidencia en HEAD original; caso restante ya fallaba en suite S1 y pasa aislado en ambas revisiones | [baseline_comparison.json](baseline_comparison.json) |
| `flutter test test/presentation/pages/informes/minimum_stock_restore_test.dart --plain-name standalone --reporter expanded` en HEAD original temporal | Mismo fallo `No element` en `_edit:226` observado en suite candidata | [baseline_minimum_stock_restore.txt](baseline_minimum_stock_restore.txt) |
| Caso de alta de proveedores desde menú, aislado en candidata | 1 aprobado; en base ya pasó aislado en sesión 1 | [candidate_supplier_case.txt](candidate_supplier_case.txt), [base S1](../2026-10-20-sesion-1/baseline_final_ui_case.txt) |
| Transporte/parser/frontera Win32 | SHA-256 idénticos a código compilado en S1; sin nueva dependencia/integración nativa. No se repitió build Windows ni se atribuye el build S1 a esta revisión. | [native_unchanged.json](native_unchanged.json) |
| Dependencias de copia base | Mismos 129 paquetes externos; pub get offline solo en copia | [baseline_packages_comparison.json](baseline_packages_comparison.json), [baseline_pub_get.txt](baseline_pub_get.txt) |

B09/B11–B14 automatizados verificados. B07/B10/B15 tienen automatización de UI/servicio/archivo y comprobación física de servicio/controladores; las partes manuales descritas debajo permanecen abiertas. No procede build_runner: no cambió Drift. No hay nuevos eventos ni cambios en negocio, ventas, impresoras o servidor.

## Lectura física y alcance exacto

Se comprobó mediante Get-PnpDevice que sigue presente USB-SERIAL CH340 (COM3), `USB\VID_1A86&PID_7523\6&822DB66&0&2`, identidad vinculada a Rhino BAR-8RS por el usuario en sesión 1. La prueba optativa recibe estos dos valores explícitos por entorno; producción no fija COM3 ni deduce el modelo del CH340.

El test usa el gateway/servicio/controlador/store de producción y un directorio temporal, sin modificar `scale_settings.json` real del usuario ni SQLite. Enumeración → perfil de prueba → apertura → `P` → bytes reales `2020302e303030206b670d` (`  0.000 kg\r`, 0 g, no positivo) → exclusión frente a otra sesión y mutaciones → cierre nativo confirmado → guardar sin default implícito → elegir default → reload → nueva sesión vacía → cierre durante conexión. Los detalles y JSON persistido se imprimen en el log físico. Se eliminó el directorio temporal al terminar.

El recorrido visible del formulario/lista/prueba se verificó con widgets y dobles; la prueba física automatizada cubre los controladores/servicio. No hubo revisión manual de la UI ni nueva comparación con el display físico. No es una calibración. No se envió tara, cero ni otro comando fuera de consulta de peso.

## Suite general y contraste

Los 73 fallos finales S1 reaparecen. Se suman catálogo vacío de proveedores, que ya falló en base durante S1, y restore de mínimos, reproducido ahora en el HEAD original. Los logs base anteriores (`../2026-10-20-sesion-1/baseline*.txt`) más la nueva reproducción contrastan 74 fallos. Alta de proveedores falla en ejecución conjunta y pasa aislada en candidata actual y base S1. No se afirma suite verde ni se modifican esos flujos.

La base se ejecutó en un worktree temporal; [baseline_path.txt](baseline_path.txt) identifica el directorio de aquella corrida, ya retirado ([baseline_cleanup.txt](baseline_cleanup.txt)). No se cerró ni relanzó la app abierta del usuario.

## Manifiesto y pendientes

[working_tree_files.txt](working_tree_files.txt) y [source_hashes.json](source_hashes.json) incluyen el conjunto final de archivos cambiados/no seguidos, tanto S1 conservada como S2. La guía 2 y la continuidad enumeran los archivos propios de esta entrega. Los logs de verificación corresponden al código final; los cambios posteriores son documentación.

1. Pendiente revisión manual en Windows de alta→probar→guardar→predeterminada, foco real y edición/eliminación ocupada; renumeración/desconexión/reconexión con reselección explícita. B10/B15 físicos y recorridos reales de B07 quedan parciales.
2. B04/B05 físicos de S1 siguen pendientes para negativo/sobrecarga/error/unidad distinta y silencio con USB presente. No se cerraron con simulación.
3. Siguiente: sesión 3, ventana con peso/importe, frescura y aceptación inmutable. Los lectores de Caja se integrarán en S4. B37 global sigue sin aprobar.
