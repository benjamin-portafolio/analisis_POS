# Evidencia S2 — 2026-11-19

Contrato: [[../../Contrato S2]]. Estado: [[../../Estado y continuidad]].
Alcance: configuración por variante, masiva y CSV; conservación de producto y
recuperación. Sin sugerencias, comandos/handlers de pedidos/recepción ni tickets.

## Base acreditada y preservación

Se leyeron AGENTS de los tres proyectos, flujo/checklist offline, plan, estado,
matriz, contrato y evidencia S1. Se verificaron tablas/huellas/parsers y las rutas
reales. Se conservó el diff S1 y el trabajo ajeno del vault. HEAD Flutter
`4328a5fb19ff29590ed75f96bb1d2e09ed945ded`, NestJS
`a1e05f32fb0d73ab69c7abee387316a1d8b9a6d3`. Sin commits ni despliegue.

Los archivos `*-antes-S2.patch` registran el diff **rastreado** inicial;
`*-estado-final.patch` y `archivos-finales.json` son estado **acumulado S1+S2**,
no deltas exclusivos S2. El manifiesto incluye hashes de los archivos cambiados
y no rastreados. El código fuente de referencia sigue siendo cada repositorio.

S1 tenía esquema y parsers, pero no escritores y bloqueaba recuperación de
configuración. S2 resolvió ese prerrequisito con contrato/validación/mapeos y
ensayo real antes de acreditar los escritores. Se mantiene el bloqueo de
familias supplier_* sin validadores de negocio. No se relajó para habilitar pedidos.

## Cambios y contratos

- Patch tipado por variante en Dart/TypeScript; omisión conserva, null retira.
  Snapshots completos, comercial, barcode, proveedores, receta, seguimiento y
  CSV legado conservan datos. Bases/evento/versión/secuencia continúan vigentes.
- Selección después de parejas dentro de la transacción; rechazo de retirar la
  pareja elegida sin decisión explícita. Undo y limpieza de variantes/creaciones
  optimistas despejan selección antes de borrar/restaurar y la instalan al final.
- Editor con proveedor asociado, nombre/UUID y objetivo en unidad real; codec,
  cero/null, mínimo independiente, advertencia y conservación dormida.
- Nueva tarea masiva Reposición: acciones independientes, revisión y diario,
  reintento con identidad original, recurso/unidad capturados y bases obsoletas.
  Se conserva la altura/recorrido de las tareas comerciales/recepción existentes.
- CSV v2 de 22 columnas; formatos previos compatibles; proveedor por UUID,
  relación/precio/fecha existentes, unidad exacta, errores antes de guardar,
  plantilla/notas y ejemplo. Objetivo atómico explícito en CSV; presentación con
  unidades en revisión. Se acredita exportar → importar → exportar sin cambios.
- `supplier_replenishment_v1`: capacidad por endpoint para captura/push; no red en
  captura ni lecturas de capacidades standalone. Preflight escaso con producto y
  dependencias de proveedores pide pull ordenado para no aplicar sin contexto.
- Recuperación: columnas lógicas, shapes cerrados y procedencia histórica; omisión
  en un escritor intermedio conserva. Publicación PG, bootstrap SQLite y binder
  difieren selección hasta instalar relaciones. Paquetes legados sin ambas
  columnas siguen admitidos. Respaldo físico mantiene los campos en ambos modos.

## Ejecuciones acreditadas

No sumar cifras de suites superpuestas.

| Ejecución | Resultado | Log |
|---|---|---|
| `dart analyze` | Sin incidencias | logs/analyze-final.log |
| Flutter: siete archivos de S2/restore/widget | 18 aprobadas | logs/flutter-s2-final.log |
| Configuración local tras añadir caso de nombres iguales | 8 aprobadas | logs/flutter-local-final.log |
| Regresión pertinente de comandos, sync, CSV, persistencia, recuperación y UI | 1395 aprobadas, sin fallos | logs/flutter-regression-verified.log |
| Edición masiva, accesibilidad, diario y capacidad | 102 aprobadas | logs/flutter-mass-final.log |
| Nueva tarea: cancelar → revisar → guardar | 1 aprobada | logs/flutter-mass-task-final.log |
| HTTP/PG nuevo: dos terminales, proveedor, medidos, cero, rechazo y stock intacto | 1 aprobada | logs/flutter-http-final.log |
| HTTP/PG: nuevo caso + seis regresiones de producto/mínimos | 7 aprobadas | logs/flutter-http-regression.log |
| `npm run build` | Aprobado | logs/nest-build-final.log |
| `npm test -- --runInBand` | 609 aprobadas; 394 omitidas por guards de integración | logs/nest-suite-final.log |
| Migración S1 PostgreSQL real + handler con sustitución explícita | 12 aprobadas | logs/postgres-final.log |
| Recuperación comercial real: publicación/bootstrap/ida-vuelta/binder, configuración activa | 1 integración aprobada; 63 casos fuera del filtro | logs/recovery-http-final.log |
| Flutter global final, código estable | 3443 aprobadas, 37 omitidas, 1 fallo previo de lector | logs/flutter-global-frozen.log |
| ER `--check` | Coincide con capturas S1 | logs/er-check.log |

Los 18 casos incluyen reapertura SQLite en disco en standalone/server_sync,
cero/null y medidas, entradas inválidas, no-op, base obsoleta, parejas, undo de
selección/variante/creación, conservación dormida, CSV legado/barcode, UUID con
nombres iguales y pareja faltante, unidades erróneas, reserva/reintento masivo,
cancelación y captura pública a 320/1024 px, disponibilidad por endpoint y restore.
Cambiar configuración compara balances/movimientos antes/después: no genera stock.

El ensayo HTTP usa Nest/SyncController y PostgreSQL reales, sin simular aceptación
ni rechazo. Incluye preflight/push/pull, eco, reconstrucción, dos terminales y
rechazo conservando selección/objetivo. La regresión HTTP omite del filtro el caso
antiguo de venta en efectivo que no abre caja en su fixture; no se acredita ese
caso como aprobado. No equivale a probar todos los servidores/plataformas.

Recuperación: se amplió el fixture comercial con proveedor actual y objetivo,
se aplicaron migraciones reales S1 y se verificó publicación atómica, descarga
bootstrap a Flutter, asociación y objetivo explícitos, nueva exportación física
v11, nueva publicación, revinculación/binder y ensayos de interrupción existentes.
La sustitución de origen también debe despejar/restaurar la selección; el ensayo
lo detectó y se corrigió. No es validación de documentos de pedidos.

## Regresión global y correcciones

La primera corrida global durante integración tuvo 3393 aprobadas, 37 omitidas,
42 fallos: expectativas antiguas de snapshots/CSV/lecturas y geometría de UI,
además del fallo previo del lector. Se corrigieron contratos/expectativas y
se cambió el acceso masivo a una tarea propia, preservando los recorridos
existentes y los blancos táctiles de 48 px. El nuevo diálogo tiene controlador
propiedad de su State; no se dispone mientras se anima el cierre.

Una corrida posterior durante la corrección de tipos tuvo 3442 aprobadas,
37 omitidas y 2 fallos: compilación transitoria de widget_test y asignación de
barcode/segundo plano. La compilación se corrigió; widget_test y toda la regresión
pertinente pasan. Se conserva ese log como iteración, no como regresión verde.
La última corrida con código estable terminó con **3443 aprobadas, 37 omitidas y
1 fallo**, exclusivamente el caso previo de asignación/segundo plano del lector.
No tuvo errores de compilación ni fallos nuevos. Ver logs/flutter-global-frozen.log.

El fallo de `physical_barcode_assignment_test.dart`, «segundo plano conserva
asignación y exige reanudar antes de agregar», línea 756, también falla aislado:
`logs/flutter-assignment-isolated.log`. S1 ya reprodujo exactamente ese caso en
una exportación de HEAD original 4328a5f:
[[../../Evidencia/sesion-1-2026-11-19/flutter-lector-baseline-4328a5f.log]].
No se alteraron Caja, la expectativa del lector ni código ajeno para ocultarlo.

## Entornos, esquema y límites

Solo clústeres nuevos propios, trust en loopback y nombres de ensayo:

- PostgreSQL S2: 127.0.0.1:55491, usuario supplier_s1,
  base pos_nest_test_supplier_s1; schemas UUID del test de migración y
  seg_phase3_http_* para HTTP. El servidor de ensayo es
  `test/support/supplier-replenishment-server.ts`; aplica S1 en su schema privado.
- Recuperación: 127.0.0.1:55484, usuario recovery_test,
  base pos_nest_test_recovery_s4, data_directory /tmp/pos-recovery-s4-pg.
  El test exige esa identidad antes de reemplazar su schema de ensayo.
- SQLite: archivos temporales privados o memoria. Ninguna base de terminal,
  sidecar o respaldo operativo existente fue borrado, reiniciado o migrado.

No hay estructura adicional S2. SQLite permanece v11, capturas S1 conservadas,
PG operativo no consultado/migrado en S2; la migración S1 sigue pendiente en las
instalaciones descritas en S1. El ER no requiere regeneración por cambios de filas
u orden de aplicación. No se cambió el esquema para satisfacer una documentación.

Sin tablet, teléfono, impresora física ni respaldo real de una terminal. P34/P35
continúan para S6. Sin sugerencias, documentos ni tickets de sesiones posteriores.
P32 documentos y P36 global no se declaran completos.

## Reproducción

Desde Flutter: `dart analyze`, `flutter test --no-pub` y los archivos
supplier_replenishment_* de commands/sync/presentation. La selección exacta de la
regresión y cada nombre de test constan en los logs. Para HTTP arrancar el servidor
privado y exportar POS_MINIMUM_SYNC_URL/POS_MINIMUM_PG_SCHEMA junto a DATABASE_*
de ensayo; ejecutar `test/integration/minimum_stock_server_test.dart` con
`--name '^(?!A24/A27/A32/A33 HTTP).*'`.

Desde NestJS, con los clústeres de ensayo anteriores:

```sh
npm run build
npm test -- --runInBand
RUN_POSTGRES_INTEGRATION=1 DATABASE_HOST=127.0.0.1 DATABASE_PORT=55491 DATABASE_NAME=pos_nest_test_supplier_s1 npm test -- --runInBand CreateSupplierOrders
RUN_RECOVERY_S4_POSTGRES=1 POS_SUPPLIER_S2=1 DATABASE_HOST=127.0.0.1 DATABASE_PORT=55484 DATABASE_USER=recovery_test DATABASE_NAME=pos_nest_test_recovery_s4 npm test -- --runInBand recovery-import.postgres --testNamePattern='complete authored commercial baseline'
```

No reutilizar una base operativa para satisfacer los guards. La limpieza de los
clústeres propios se documenta en entorno-y-limpieza.json. El punto exacto de S3
está en [[../../Estado y continuidad]].
