# Verificación real de sesión 2 — revisión 3

Fecha: 2026-10-28. Plataforma: macOS 27.0.1 (26A434), arm64;
Flutter 3.41.6 (db50e20168), Dart 3.11.4. Directorio de ejecución:
`/Users/benjamin/Projects/POS/pos_flutter`.

Todas las nuevas pruebas de persistencia usan `Directory.systemTemp` y
`NativeDatabase(File(.../test.sqlite))`, con limpieza al terminar. No se abrió,
reinició ni restauró la base del usuario. El caso de reinicio usa el mismo
helper que `_resetDatabaseOnStartup`, siempre con ruta temporal explícita.

| Comando / punto de control | Resultado real | Evidencia |
| --- | --- | --- |
| `dart run build_runner build` | exit 0, generación final sin warnings | [Drift](drift-build.log) |
| 2A inicial: esquema, FK, lectura reactiva, rollback e idempotencia | 1 pasada, exit 0, antes de implementar comandos | [2A](checkpoint-2A.log) |
| 2B antes de ampliar devoluciones | 49 pasadas, exit 0 | [2B](checkpoint-2B.log) |
| 2C primer cierre | 24 pasadas, exit 0 | [2C](checkpoint-2C.log) |
| `dart analyze` final | limpio, exit 0 | [Análisis](dart-analyze.log) |
| Flutter focal final (cinco archivos indicados abajo) | 211 pasadas, exit 0 | [Focal](flutter-focal.log) |
| `flutter test --no-pub` global final | `02:42 +2949 ~26 -3: Some tests failed.`, exit 1 | [Suite](flutter-suite.log) |
| `git diff --check` | limpio, exit 0 | comprobado al cierre |

La resolución local de Flutter usó `meta 1.17.0` y `test_api 0.7.10` según el
SDK instalado. Se restauró `pubspec.lock` al contenido inicial (meta 1.18.0 y
test_api 0.7.11), evitando incorporar esa variación del entorno al proyecto;
las ejecuciones finales usan `--no-pub` con la resolución local indicada.

Focal final:

```sh
flutter test --no-pub \
  test/data/local/drift/inventory_schema_migration_test.dart \
  test/data/local/drift/sale_adjustment_schema_test.dart \
  test/application/commands/ventas/sale_adjustment_void_test.dart \
  test/application/commands/ventas/sale_adjustment_return_test.dart \
  test/application/sync/payloads/sale_adjustment_contract_test.dart
```

La suite global inicial detectó dos incompatibilidades propias en fixtures que
abrían esquemas 5/6 mediante `forTesting`, saltándose la política de reinicio.
Se corrigieron para comprobar detección/recreación con el helper de arranque;
no se agregó ni modificó una migración `onUpgrade` ni `schemaVersion` (8).
Los casos siguen probando varios movimientos por evento, reason nullable y
constraints de motivos. La prueba histórica 4→8 existente sigue pasando.
La suite final solo falla en los tres casos ya acreditados en sesión 1:

- Conteo `$109.00` en `caja_screen_test.dart`.
- Finder `Card` ambiguo en `sale_barcode_weighing_test.dart`, grams=false y true.

No se modificaron esos tests ni pantallas. Las 26 omisiones no se presentan como
aprobaciones. Tras la suite final se estrechó la detección de columnas del nuevo
esquema y se repitieron el análisis y las 211 focales, ambos verdes.

## Cobertura local acreditada

| Casos | Prueba y evidencia |
| --- | --- |
| A01–A02 | Efectivo neto y corrección no recibida; naturaleza en settlement y cajón out, original conservado |
| A03–A04 | Anulación de crédito, cargo neto cero; dos deudas y abono 1500: FIFO reasignado y 500 a favor; originales intactos |
| A05–A06 | Transferencia con referencia sin cajón; consumos directos/receta históricos exactos, incluidos consumos redondeados cero |
| A07 | Inexistente, borrador, anulación previa y devolución previa; duplicate antes de exigir base antigua |
| A08–A10 | Piezas/medidos y varias operaciones; 33/34/33 cierra 100; estado parcial/total y remanentes reactivos |
| A11–A12 | Cantidad válida con incremento cero; cero/negativo/exceso/línea ajena/manipulación rechazados sin efectos comerciales |
| A13–A16 | Balance y origen de cada restitución; destinos mixtos con acumulado recuperable separado; no reintegrable/untracked sin segundo descuento; recetas sin recuperar ingredientes; catálogo inactivo y precio/configuración distintos |
| A17 | Crédito parcial y total sucesivo con abonos, FIFO persistido sobre netos y saldo a favor, sin efectivo ficticio |
| A21–A22 (núcleo local) | Cruce real de medianoche con offset y milisegundos congelados; costo histórico recuperado/null; informes pendientes de sesión 4 |
| A23–A24 | Caja habilitada sin apertura/cerrada bloquea; deshabilitada documenta sin cajón; corte anterior idéntico y compensación actual incluida en un nuevo cierre |
| A25–A27 | Retry idéntico y colisiones operationId/eventId; reinicio antes y después de commit; dos ejecuciones simultáneas y dos formularios distintos, una revisión ganadora |
| A28 | Triggers SQLite AFTER INSERT/UPDATE en cabecera, líneas, inventario, balance, caja, reducción y asignación FIFO; snapshot completo igual tras fallo y reintento único |
| A29 (compuerta temporal) | Servicios de anulación/devolución y handler bloquean server_sync antes de escribir; standalone not_required y cero event_refs; contratos validan refs en ambos modos |
| A30 (parcial) | Reapertura de archivo con intención fallida y con documento aplicado; suite de regresión global ejecutada; backup/restore con ajustes y aceptación integral pendientes de sesión 5 |

Los logs contractuales reutilizan los fixtures v1 sin alterarlos: 127 pruebas
Dart incluidas en las 211 focales. El SHA-256 del JSON sigue siendo
`494a26a085fa980dfeeb4e6279c4cb9b1a5007f99f65a0c4170f164ec77252e2`.
No se reimplementaron las reglas ni se repitió la sesión 1 en TypeScript.

## Decisiones y límites

- Cabecera usa CommonFields; líneas/reducciones/diario son libros sin active ni
  versión propia y documentan la excepción. FK al pago original y cliente;
  inventario conserva movimiento origen y caja tiene origen exclusivo de ajuste.
- El diario guarda sobre canónico y estados standalone en una transacción previa
  a aplicar. Una intención fallida queda recuperable por operationId; **no** es
  evento pendiente ni se reenvía automáticamente. El rollback comercial elimina
  evento/documento/líneas/stock/caja/reducción/FIFO, conservando solo la intención.
- Operación/evento y fecha se reutilizan; los milisegundos autoritativos salen del
  payload histórico porque el DateTime de Drift para events guarda segundos.
- Cargo original y abonos no se editan. Repositorio de cuenta y reconstrucción
  FIFO usan el neto; no hay pago nuevo ni devolución automática del saldo a favor.
- `SaleAdjustmentRepository` ofrece lectura conjunta. La UI sigue con su lectura
  actual hasta sesión 4. En standalone local y oficial coinciden; overlays e
  incidencias server_sync siguen pendientes. No confundir esa igualdad con
  implementación de conflictos distribuidos.
- No hay nuevas pantallas, transporte, NestJS, migraciones PostgreSQL ni ejecución
  bancaria. No se certifican hardware/UI ni A18–A20/S02–S20 por estas pruebas.

Siguiente paso: sesión 3 **Servidor y sincronización**, 3A y después 3B,
conservar compuerta temporal hasta la verificación integral de sesión 5.
