# Evidencia S5 — preparación parcial (2026-11-09)

S5 no está completa; dependencia S4 comercial sin resolver. Alcance y límites en
`../../Verificacion S5.md`. No se inició S6 ni se operó con datos productivos.

## Resultados definitivos

| Verificación | Resultado | Log |
| --- | --- | --- |
| dart analyze | Sin incidencias | `analyze-final-guard.log` |
| Toda recuperación local + widgets nuevos + compuerta | 55 pasaron | `directed-final-guard.log` |
| Widgets nuevos, ambos accesos/modos | 7 pasaron; incluidas en la anterior | `directed-final-guard.log` |
| Suite global Flutter | 3318 pasaron / 36 omitidas | `flutter-full-verified.log` |
| npm run build | Pasó | `nest-build.log` |
| Contratos NestJS | 1 suite / 19 pruebas pasaron | `nest-contract.log` |
| git diff --check | Pasó en Flutter/NestJS | Verificación de comando; sin salida |

La suite global terminó antes de dos ajustes finales: precisión textual sobre
preferencias externas (permanecen en la instalación, datos SQLite en la captura)
y bloqueo del acceso mientras se guarda configuración/sincroniza en su pantalla
anterior. Se añadió un widget test del guardado en curso. Después se repitieron
analyze y **55 pruebas dirigidas** sobre el código de entrega. No se repitió la
global tras esos ajustes; sus 3318 aprobadas corresponden al árbol anterior.

Las cifras se solapan; hay 25 pruebas nuevas en cuatro archivos. No sumar la
corrida dirigida a la global. No hubo nuevas tablas/migraciones: no build_runner.
No se ejecutó PG nuevo, Nest HTTP nuevo, TLS real, pruebas manuales de instalación,
energía/hardware, reinicio de esta pantalla o vinculación/publicación.

## Evidencia de conservación

`estado-inicial.json`: HEAD y hashes de archivos que ya tenían cambios al iniciar.
`archivos.json`: hashes anterior/posterior de los 17 archivos Flutter de esta sesión.
Para archivos previamente limpios la preimagen es HEAD; para los dos DI se usan
los bytes de S4 ya presentes. `flutter-s5.patch` es solo el delta S5.
`conservacion.json`: 54 archivos Flutter previos conservados, dos DI ampliados;
37 archivos NestJS previos conservados. No se limpiaron cambios ajenos ni se hizo commit.

## Logs intermedios, no aprobados como cierre

- `analyze-first.log`, `analyze-second.log`: lints de llaves corregidos.
- `directed-first.log`: 18 nuevas pruebas iniciales pasaron, antes de añadir widgets.
- `widgets-first.log`: campo fuera del viewport en el ensayo.
- `widgets-second.log`: selector Scrollable ambiguo tras introducir campos.
- `widgets-third.log`: 4 widgets pasaron antes de ampliar ambos modos.
- `directed-final.log`: 52 pasaron / 2 fallaron por fixture que aún fijaba server_sync
  en los casos llamados standalone. Se corrigió el fixture, no la regla del producto.
- `flutter-full.log`: primera corrida global interrumpida expresamente para corregir
  los tests propios detectados; no se presenta como corrida completada o verde.
- `analyze-final.log` es verde intermedio; los finales son `analyze-final-guard.log` y `directed-final-guard.log`.

Los tests de origen usan SQLite/Drift/comandos y archivos temporales reales;
el inspector incluye HTTP loopback Dart real. Los widgets usan dobles de servicios,
monitor y socket. No equivalen a recuperación integral ni a despliegue instalado.
