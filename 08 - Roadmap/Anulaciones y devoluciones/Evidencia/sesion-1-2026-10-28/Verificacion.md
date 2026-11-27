# Verificación de sesión 1 — 2026-10-28

Plataforma: macOS arm64. Flutter 3.41.6, Dart 3.11.4, Node v26.0.0,
npm 11.12.1. Flutter HEAD `c4ebcf53da117e90f87b727bfaba3623368805dd`;
NestJS HEAD `01776a8ea654fd94c8f4d6774165a87629221233`.
Sin despliegue, servicio remoto nuevo ni acceso a base de uso.

| Comando (desde raíz del proyecto correspondiente) | Resultado real |
| --- | --- |
| `dart analyze` | exit 0, No issues found |
| `flutter test test/application/sync/payloads/sale_adjustment_contract_test.dart` | exit 0, **127 pasadas**, sin omisiones |
| `flutter test` | exit 1, **2865 pasadas, 26 omitidas, 3 fallidas**; incluye la versión de 124 pruebas contractuales antes de las últimas ampliaciones focalizadas |
| `npm run build` | exit 0 |
| `npm test -- --runInBand sale-adjustment-contract.spec.ts` | exit 0, **127 pasadas**, sin omisiones |
| `npm test -- --runInBand` | exit 0, **490 pasadas, 224 omitidas**, 23 suites pasadas/28 omitidas |
| `flutter test --no-pub test/presentation/pages/caja/caja_screen_test.dart test/presentation/pages/caja/weighing/sale_barcode_weighing_test.dart` sobre copia limpia de HEAD | exit 1, **31 pasadas, los mismos 3 fallos** |

Las 26 omisiones Flutter corresponden a integración HTTP sin arnés configurado
y pruebas Windows fuera de esa plataforma; las de NestJS son las integraciones
PostgreSQL opt-in. No se presentan como verificadas. No hay tablas Drift nuevas:
`build_runner` no corresponde. Formato aplicado solo a archivos nuevos.
Los avisos de estilo propios de las primeras ejecuciones se corrigieron; el
análisis final adjunto está limpio. Los contratos finales se verificaron con
las 127 pruebas focalizadas; no se atribuye a una suite global anterior una
cobertura de las últimas ampliaciones.

## Fallos previos reproducidos

1. `test/presentation/pages/caja/caja_screen_test.dart`, caso
   «caja muestra líneas, cantidades e importes y deja acciones pendientes
   deshabilitadas»: espera dos textos `$109.00`, encuentra uno (línea 33).
2. `test/presentation/pages/caja/weighing/sale_barcode_weighing_test.dart`,
   «search weighs and accumulates in persisted draft, grams=false»: finder de
   Card encuentra cinco widgets, no uno (línea 186 del test; llamada desde línea 133).
3. Mismo archivo y fallo para `grams=true`.

Se exportó `git archive HEAD` de Flutter a una carpeta temporal fuera del
workspace y se ejecutaron esos dos archivos sin ninguno de los nuevos contratos.
Para la comparación final se copiaron `pubspec.lock` y `.dart_tool/package_config.json`
del checkout original y se usó `--no-pub`: misma resolución de paquetes y rootUri
relativa a la copia limpia. El primer pub get offline de preparación había
ajustado dos dependencias del test; esa resolución fue reemplazada antes de la
comparación final. `flutter-baseline.log` contiene la ejecución final equivalente.
No se modificaron estos tests/UI ni se corrigieron flujos ajenos al alcance.

## Fixtures y límites

SHA-256 de las **tres copias idénticas** de v1.json:
`494a26a085fa980dfeeb4e6279c4cb9b1a5007f99f65a0c4170f164ec77252e2`.

54 ajustes (17 válidos, 37 inválidos) × 2 modos = 108 casos;
6 aritméticos, 3 FIFO, 5 conciliaciones, digest y 4 pruebas adicionales de
identidad, normalización/familia, compuerta y causalidad = 127 por lenguaje.
Refs exactas esperadas en todos los ajustes válidos. Cobertura de forma,
revisión e históricos, no de persistencia o transacciones.

No se ejecutaron UI de las acciones nuevas, SQLite/PG de ajustes, HTTP de estas
familias, carreras, cortes físicos ni impresión. Es trabajo de sesiones 2–10.
Ver `Contrato tecnico.md` y `Estado y continuidad.md` para reglas y continuidad.
