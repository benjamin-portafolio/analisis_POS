---
tipo: evidencia_verificacion
sesion: 3
estado: criterios_s3_verificados
---

# Verificación S3

Implementación y formato: [[Contrato S3]]. S1 y S2 se contrastaron con sus
contratos, matriz, continuidad y código real antes de implementar. S1 eligió base
inicial con evidencia, sin replay; las dos decisiones de producto ya estaban
confirmadas en S2. S2 conserva 501 para validate/finalize. No se implementó S4/S5.

Flutter inició limpio en `d95f0c29119d0f754bc8c0795b70324dc292d42f`. NestJS inició
con los cambios S2 sin commit, en `cd94513a144ed8acbbf15196b502bfe097f977f6`.
S3 amplía allí el inventario wire y la representación null del checkpoint en
`recovery-schema.ts`, `recovery-contract.ts` y `recovery-contract.spec.ts`. La comparación SHA-256 con
Evidencia/S2 acredita conservación de los demás archivos S2; ver inventario final.
No hubo commits, despliegues ni apertura de una base productiva. Todos los datos,
workers, archivos y fallos inyectados son fixtures de directorios temporales propios.

## Comandos reales

Desde Flutter:

```sh
dart run build_runner build
dart analyze
flutter test
flutter test --reporter expanded
POS_RECOVERY_PACKAGE_FIXTURE=/tmp/pos-recovery-s3-wire-fixture POS_RECOVERY_METRICS=/tmp/pos-recovery-s3-metrics-complete.json flutter test --concurrency 2 --reporter expanded
flutter test --no-pub --concurrency 1 test/data/local/recovery --reporter expanded
flutter test --no-pub test/data/local/recovery test/presentation/pages/gestion_inventario/articulos/product_supplier_ui_flow_test.dart --reporter expanded
git diff --check
```

Hubo varias ejecuciones dirigidas intermedias, conservadas por nombre en Evidencia/S3.
`recovery_migration_test` usa fixtures v9 construidos desde DDL v8 acreditado más
las columnas/triggers de oferta. Ejecuta v9→v10 en ambos estados not_required/pending,
conserva todas las filas previas, prueba revisión/rollback y segunda apertura.
La suite previa de oferta verifica además v8→v10, muerte durante migración, restore
staging y conservación de archivo/WAL/SHM desconocidos.

La prueba de interrupción arranca de verdad otro `flutter test` sobre
`test/support/recovery_export_crash_worker.dart`, con directorio fixture explícito.
Mata con SIGKILL el PID del motor que notificó estar escribiendo un lote, espera
la salida del comando hijo, comprueba origen por hash lógico de todas las tablas,
integridad y paquete válido, reabre la captura y regenera idéntico digest. Retira
solo el staging identificado del proceso terminado. No mata servicios ajenos.

Desde NestJS:

```sh
npm run build
npm test -- --runInBand src/recovery/recovery-contract.spec.ts
node -r ts-node/register  # script de evidencia S3: parseManifest y validateChunk
```

El último script usa los bytes reales del paquete Flutter sintético guardado por
la prueba, y contrasta también los dos nombres nuevos de sidecar. El script y el
resultado quedan en evidencia; no es HTTP/PG ni validación semántica S4.
No se repitió PostgreSQL S2 porque no se cambió su DDL, locks, autorización ni
persistencia/transacciones de recepción. El parser añade checkpoint nullable; sus
reglas se prueban con cursor/fecha ausentes, fecha sin cursor y H insuficiente. Se verificó build/contratos del receptor actualizado.

## Resultados y fallos conservados

- Generación Drift final: **pasó**, log build-runner-final; esquema físico v10
  reconocido tanto fresco como migrado. No se eliminó ninguna base instalada.
- Primer análisis: dos getters incorrectos de ConfirmedSaleLine y un print del
  probe. Se corrigieron los getters desde snapshot/posición de la línea y se retiró
  el print. Hubo avisos de braces y una aserción null innecesaria durante edición.
- Primer probe de v10 falló por declarar PRIMARY KEY tanto en customConstraint
  como en Drift. Se retiró la duplicación; probe/migraciones posteriores pasaron.
  Esa primera salida fue de herramienta, sin log autónomo; se conserva la causa
  aquí sin presentarla como intento verde.
- Primera comparación con S2: **invalid_manifest**. cut_at contenía microsegundos
  de DateTime.now y S2 exige tres decimales; se truncó explícitamente a ms y el
  parser real aceptó después el manifest y todos sus chunks.
- Primera suite global: **3246 pasaron, 35 fallaron, 36 omitidas**. Treinta y cuatro
  comparaciones incluían el contador técnico entre tablas que debían permanecer
  iguales pese a ejecutar escrituras; una prueba llamaba newer-version a v10,
  ahora versión válida. Se separó la fotografía de negocio del control técnico
  en esos helpers y se cambió ese fixture a v11. Las pruebas nuevas verifican
  explícitamente que la revisión avance y revierta en rollback. No se eliminaron
  comparaciones de eventos, referencias, checkpoints ni proyecciones de negocio.
- Segunda suite global: **3282 pasaron, 36 omitidas**. Era el árbol de ese momento;
  después se ampliaron pruebas y comprobaciones S3.
- Repetición amplia posterior: **3285 pasaron, 1 falló, 36 omitidas** por
  pumpAndSettle timed out en `product_supplier_ui_flow_test`, al seleccionar/
  guardar/reabrir proveedor. La suite de ese archivo pasó al repetirla dirigida
  junto con recuperación (30 pruebas totales en esa ejecución). No se cambió
  código de esa UI ni su temporización para ocultar el fallo.
- Al mejorar el cierre del worker de SIGKILL hubo una edición incorrecta del
  finally del harness: analyze detectó errores de sintaxis y una ejecución amplia
  intermedia encontró error de carga de ese test; se interrumpió con SIGINT el
  proceso de pruebas propio tras confirmar el defecto, sin declarar completados
  los tests restantes de esa ejecución. Se reescribió el harness con
  helper separado de lectura SQLite y cierre del PID únicamente mientras pertenece
  al proceso hijo vivo. Las pruebas dirigidas posteriores son el resultado vigente.
- Build NestJS y contratos: **pasaron**; 15 pruebas iniciales y **19** en la
  ampliación final de checkpoint nullable. Receptor real acepta los
  bytes del paquete; los sidecars se validaron solo a nivel de transporte S2.

Resultados de cierre:

- `dart analyze`: **No issues found!** (`analyze-final-green-result.log`).
- Suite global con `flutter test --concurrency 2 --reporter expanded`:
  **3288 pasaron / 36 omitidas**, sin fallos (`flutter-test-release.log`).
- Después de los últimos ajustes locales de caja exacta, refs canónicas,
  dependencias de líneas confirmadas y checkpoint nullable, se repitió **toda la
  suite S3 sobre el código final: 27 pruebas pasaron** (`directed-verified-delivery.log`),
  junto con analyze y 19 contratos/build NestJS. No se suman al total global:
  comparten pruebas, y ese total corresponde al árbol de la ejecución amplia.
- `git diff --check` pasó en ambos proyectos.
- Parser real S2 acepta manifest/chunks Flutter y el checkpoint desconocido;
  prueba de transporte, sin afirmar una publicación ni validación S4.

Medición final dirigida (`metrics-verified-delivery.json`): **20001 eventos y 20001
proveedores**, snapshot **9539584 bytes**, contenido NDJSON **22291065 bytes**,
**65 chunks**; captura **150 ms**, captura/diagnóstico/exportación/verificación
**4743 ms**. RSS inicial **274710528**, pico muestreado **326713344**, aumento
**52002816 bytes**. La corrida amplia midió otros tiempos/RSS bajo carga paralela;
se conservan todas las mediciones, no se elige una como máximo de memoria garantizado.

**S3 completa para captura/diagnóstico/paquete**, con los límites indicados.
La validación de negocio del receptor y la publicación siguen pendientes S4.

## Cobertura de aceptación

| Caso | Evidencia S3 / frontera |
| --- | --- |
| R10 | Snapshot/diagnóstico standalone, HttpOverrides que prohíbe crear un cliente HTTP; eventos not_required y refs del origen conservados. No integra todavía ambos accesos UI S5. |
| R11 | WAL real, transacción Drift en curso y writer SQLite en otro isolate modificando proyección/checkpoint en el mismo commit; copia contiene un solo corte y exporta esa copia. |
| R12 | Huella v10 fresca/migrada; conservación/rechazo de desconocidos en suite de migraciones; fecha/contrato/agregado/rango incompatible diagnosticados. |
| R13 | Pending/failed/shared not_required, dependencia ausente, reserva masiva/intención sin evento y payload con token extra: bloqueos, conservación del snapshot y origen. |
| R14 | Rechazo histórico sin efectos es aviso/evidencia separada; test real de conciliación entregada comprueba efectos únicos, rama perdedora separada y procedencia del saldo; alterar delta falla. El harness de conciliación no es un paquete completo admisible: carece de algunos creadores/saldo inicial acreditado, como en S1. |
| R15 | Dependencias tipadas y FK; mapper verifica confirmación/línea/consumo histórico. Validación comercial completa sigue en S4. |
| R16 | Sin checkpoint conocido: null/null, aviso y paquete candidato sin inventar fecha ni contactar al servidor perdido; S2 acepta null y conserva restricción H. Checkpoint full_pull 12 y preflight 99: fecha/pull permanecen 12, H 99, sin declarar pérdida por huecos. Secuencias duplicadas bloquean. |
| R18–R19 | Conjunto canónico de refs repetidas conserva originales; totales NUMERIC de caja >2^53 se conservan exactos y espacio con identificación vacía se rechaza. Hash/tamaño/canonicalidad/LF/PK ordenada/extra/ruta/digest; fila >4 MiB diagnosticada, paquete alterado rechazado, no truncado. Validación tipada servidor sigue S4. |
| R20 | SIGKILL real durante escritura local, snapshot y paquete previo intactos; regeneración idéntica desde el corte. La recepción durable PG está acreditada por S2, no por esta prueba local. |
| R32 | Escrituras posteriores de datos/checkpoints y cambio de identidad/dataset se detectan. Misma revisión reinstalada con contenido distinto también se detecta por nueva captura/hash. Vinculación atómica/UI pendiente S5. |
| R36 | 20001 eventos + 20001 proveedores, 65 chunks, mediciones de archivos/tiempo/RSS. No equivale a una base real con esa cantidad de ventas/cierres/FIFO ni al límite de 100 GiB. |

## Límites explícitos

- Sin datos productivos ni respaldo real de dispositivo instalado: R37 pendiente.
- Sin motor, publicación PostgreSQL, bootstrap, bindings emitidos, UI ni ensayo
  A→B→C. No se usan handlers ni push normal para importar. No se inició S4.
- Coverage global desconocida; el exportador no acredita que el dispositivo tenga
  todas las operaciones del servidor perdido. `dependency_closure=unchecked`
  reserva la comprobación autoritativa de clausura/negocio a S4.
- El ensayo de volumen mide el proceso Flutter de pruebas con VM/fixture, RSS cada
  10 ms; no es máximo exacto de heap ni ensayo de todos los móviles. Cancelación y
  falta de espacio se inyectaron sobre escrituras de archivos reales; no se llenó
  una partición del usuario. Sí hubo SIGKILL real del worker aislado.
- No se ensayó pérdida eléctrica, flush de directorio tras rename ni dispositivo
  físico. No hay reanudación a mitad de una línea; se regenera desde snapshot.
- Un staging de proceso muerto se conserva hasta identificar su propiedad; no hay
  barrido automático de carpetas ajenas. La prueba retira solo el suyo conocido.
- La revisión/snapshot comprueba cambios a un instante. S5 deberá excluir nuevas
  escrituras durante la decisión final de sustitución y preservar cambios detectados.
- Las omisiones de las suites HTTP/PG sujetas a flags se registran como omitidas,
  no como verificadas aquí. Las advertencias Drift de múltiples AppDatabase se
  conservaron en logs; fixtures usan archivos/conexiones propios, sin compartir executor.
