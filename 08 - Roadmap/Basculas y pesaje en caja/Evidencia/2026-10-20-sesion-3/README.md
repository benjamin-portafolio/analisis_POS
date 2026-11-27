# Evidencia S3 — ventana de pesaje en vivo, 2026-10-20

Base/final: `62204fb8b231c469a31eab46c5933d4529e55c47`, entrega sin commit.
Conserva los cambios de S1–S2 y los ajenos. Solo añade ventana/controlador,
pruebas y documentación. No modifica transporte, perfiles/servicio, DI,
SaleQuantityDialog, Drift, payloads, servidor ni dependencias.

**Ventana probada, todavía sin acceso desde los lectores, pendiente de sesión 4.**
No se habilita en buscador ni edición. No se abrió hardware ni se certifican
Enter/foco Windows reales, estabilidad física o compatibilidad metrológica.

## Comandos y fuentes probadas

```text
dart analyze
flutter test test/presentation/pages/caja/weighing test/application/weighing test/data/weighing test/core/di/weighing_dependencies_test.dart test/presentation/pages/basculas test/presentation/pages/articulos/sale_quantity_dialog_test.dart test/presentation/pages/articulos/measured_sale_stale_conditions_test.dart --reporter expanded
flutter test --reporter expanded
```

- `dart_analyze.txt`: sin incidencias en la revisión final.
- `focused_tests.txt`: 156 aprobadas, 1 omisión intencional de hardware.
  Son 34 pruebas nuevas (15 controlador, 14 widget, 5 comando/SQLite) más
  regresión previa. B16–B26/B36 cubiertos en el alcance de componente.
- `source_hashes.json`: hashes SHA-256 de los dos archivos de producto y tres
  de prueba de esta sesión, rutas relativas al repositorio Flutter.
- `reused_source_hashes.json`: hashes del parser/gateway/Win32 y servicio/sesión
  reutilizados. `native_unchanged.json` contrasta parser/gateway/Win32 con S2:
  idénticos. No se repitió build Windows y no procede build_runner.
- `flutter_test_before_lifecycle_race_fix.txt`: corrida anterior a la última
  corrección/repetición, 2594 aprobadas, 76 fallos, 24 omisiones. No es la
  certificación de la revisión final. Se repitió la suite tras cerrar el caso
  de pérdida de foco durante reintento. Un intento simultáneo de focalizadas
  encontró sqlite3.dll en uso; la ejecución focalizada final fue secuencial.

## Decisiones y cobertura

1. Estabilidad desconocida real del protocolo observado. Aviso visible y
   aceptación manual de lectura positiva, válida, representable y reciente.
   No se inventa estable/inestable ni se deriva estabilidad de pesos iguales.
2. Reloj monotónico/transporte inyectables del servicio S1, consulta objetivo
   250 ms y frescura 2 s. Temporizador invalida aun sin nuevas tramas; también
   se verifica el reloj al aceptar, antes del siguiente callback.
3. Decimal BigInt → gramos enteros → codec/unidad del producto. Calculadora y
   vista previa existentes para importe y acumulación. 400/430 g a $50/kg,
   $12/100 g y acumulación de fracciones de centavo. No double, ceil de peso
   físico ni reconstrucción desde el dinero mostrado; subgramos/overflow se
   rechazan. Cero/negativo/error/unidad incompatible invalidan el positivo.
4. El frame acredita revisión presentada. Enter sostenido al abrir/repetición,
   doble clic y actualización pendiente no aceptan una muestra nueva oculta.
   Resultado congelado con measuredQuantity real, targetAmountMinor null y
   condiciones esperadas; retirar carga durante cierre no cambia la intención.
5. Foco, actividad, ruta y cierre descartan la muestra y liberan. Reanudar
   exige lectura nueva; interrupción durante reintento cancela la reanudación
   pendiente aunque el foco regrese antes del cierre. Cierre fallido conserva
   reserva y aceptación congelada. Cancelar/retirar widget funciona durante
   apertura/lectura pendientes, sin entregar respuesta tardía al siguiente.
6. Captura manual espera cierre y relee condiciones. La fábrica watchDraft
   obtiene un observable con su valor inicial para cada diálogo. No traslada
   cantidad física implícita. Se conservan reglas manuales por cantidad/importe.
7. La ventana no escribe. Cinco pruebas del resultado contra comando/SQLite
   verifican 430 g/$21.50 y rechazos sin escritura por precio, referencia,
   unidad o modo obsoletos. El manejo visible desde lectores corresponde a S4.
8. 480×640 y texto 2× sin overflow; peso, importe, error y acciones accesibles.
   Semantics liveRegion en importe/error y teclado deliberado cubiertos.

## Pendientes

1. S4: integración de lectores acordados, sin ampliar buscador/edición; cola,
   pausas, Enter sufijo, resultado del comando y errores sin reintento automático.
2. B21/B24 físicos y pendientes físicos S1–S2/B38. Los dobles no los cierran.
3. Cierre global B37/S5 y compilación/verificación física de la revisión integrada.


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
