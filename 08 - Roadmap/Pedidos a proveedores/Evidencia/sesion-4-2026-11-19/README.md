# Evidencia S4 — 19–20 de noviembre de 2026

Contrato: [[../../Contrato S4]]. Seguimiento: [[../../Estado y continuidad]].
Alcance implementado: núcleo de recepción/cierre e integración SQLite/remota.
Las pantallas públicas de recepción, historial completo y tickets son S5;
las pruebas físicas/rendimiento integral y cierre de entrega corresponden a S6.

## Inspección y preservación

Se leyeron AGENTS de análisis/Flutter/NestJS, plan, continuidad, matriz, contratos
y evidencia S1–S3 y flujo/checklist offline de Flutter. Se contrastaron contratos,
DDL, adaptadores, comandos, handlers y pruebas existentes: S3 estaba implementada,
pero recepción/cierre solo tenían contratos/tablas, sin efectos. Se resolvió como
prerrequisito la recuperación lógica de estas familias antes de acreditar su uso.

HEAD Flutter `4328a5fb19ff29590ed75f96bb1d2e09ed945ded`; NestJS
`a1e05f32fb0d73ab69c7abee387316a1d8b9a6d3`. Los cambios S1–S3 ya estaban sin
commit al iniciar y se conservaron, junto al trabajo ajeno del vault. No hubo
commits, resets, despliegue, migración operativa ni cambios sobre bases de terminal.

`*-hashes-iniciales.json` identifica el contenido al iniciar S4. Los manifiestos
`*-cambios-S4.json` distinguen modificaciones de archivos previos y nuevos de S4:
**33 Flutter y 12 NestJS; cero archivos iniciales ausentes**. `*-rutas-S4.txt`
enumera esos archivos y `fuentes/` conserva sus versiones finales. Los patches
`*-antes-S4.patch` y `*-estado-final-acumulado.patch` son diffs rastreados acumulados,
no deltas exclusivos S4 y no incluyen por sí solos los archivos no rastreados.
Los hashes y copias de fuentes sí incluyen estos últimos. La documentación del
vault modificada es Contrato S4, Estado y continuidad, Matriz de aceptación,
referencia de ejecución en Plan de implementación y esta evidencia.

## Cambios y decisiones

- Comandos `ConfirmSupplierReceiptCommand`, `SupplierReceiptInputLine` y
  `CloseSupplierOrderCommand` sobre SupplierOrderCommandService. Captura valida
  cero/positivo, IDs y límite antes de omitir ceros; payload v1 mantiene partidas
  estrictamente positivas y rechaza una recepción vacía. Sin cambio de formato S1.
- Identidad de partida recibida igual a movement_id en su propia tabla, estable
  y sin modificar wire/DDL. Snapshots históricos por referencia al pedido congelado;
  precio real/importe propios. Acknowledgment de exceso retenido en el evento.
- Un evento/transacción para recibo, partidas, movimientos stock_receipt, deltas
  de balances y base/estado del pedido. Reutiliza libro mayor y constraints de
  inventario; como venta, balance cambia y versión de configuración del recurso
  permanece. No genera además eventos de entrada, ni cambia precios/costo/cotización.
- Locks/bases serializan operaciones del pedido; locks de recepción/balance y
  catálogo protegido en PostgreSQL. Se validan actividad, vínculo, recurso,
  unidad/dimensión/factor/referencia; no se redirige el movimiento al recurso nuevo.
- Parcial conserva remanente; siguiente recepción lo agota. Cierre exige acreditar
  todo el faltante de un partial y no toca stock. Cancelar sigue reservado a pedidos
  sin recepciones; recibido/cerrado no se vuelve a recibir ni se edita/borrar recibo.
- Hash SHA-256 sobre JSON canónico ordenado del contrato, idéntico en ambos motores.
  Reintentos consultan intención/resultados persistidos antes de exigir base nueva.
  Identidad con contenido distinto rechaza; replay anterior a sucesores no duplica.
- Integración por registro común S3, refs, dependencias, preflight, request individual,
  push/pull ordenado, echo y cleaner/revalidación inversos. Capacidad nueva
  supplier_receipts_v1 por endpoint reutiliza health/gates existentes.
- Rechazo retira la operación perdedora completa y resta solo su delta vigente.
  No restituye un balance antiguo sobre ventas/sucesores. Cierre dependiente se
  restaura primero; los intentos fallidos siguen observables con motivo y no se
  ofrecen como copia a borrador de compra. La revisión pública de recepción es S5.
- Recuperación añade tablas/columnas/claves lógicas, contratos, dependencias,
  referencias, procedencia, validadores contra historia/movimientos, publicación,
  bootstrap, comparación y binder. El validador detecta recibo adulterado.
  El antiguo fixture físico S1 sigue inadmisible por procedencia inconsistente,
  ahora por el validador semántico, no por un bloqueo global de toda recepción.
- Standalone conserva not_required/cero event_refs y omite capacidades/red;
  no promueve historia a pendiente. Server_sync acredita aceptación por evento,
  separado de aplicación optimista local. Backup físico conserva ambos modos.

## Ejecuciones finales acreditadas

No sumar suites superpuestas. Un guard/filtro que omite casos no los aprueba.

| Ejecución | Resultado | Log |
|---|---|---|
| dart analyze | Sin incidencias | logs/analyze-final.log |
| Flutter enfocado: proveedores, contratos, capacidades, restore, recuperación y UI S3 | 151 aprobadas, sin omisiones | logs/flutter-feature-final.log |
| SIGKILL antes/después de COMMIT | 2 aprobadas, incluidas en las 151 | logs/crash-both-phases.log y feature-final |
| Backup/restore con recepción real, standalone/server_sync | 2 aprobadas, incluidas en las 151 | feature-final; supplier_receipt_backup_test.dart |
| HTTP/PostgreSQL real: recepción + regresión de pedidos/rechazo S3 | 3 aprobadas, sin omisiones | logs/flutter-http-final.log |
| PostgreSQL real: recepción, parcial/cierre, carrera, fallos y 50 partidas | 4 aprobadas | logs/postgres-final.log |
| Recuperación comercial HTTP/PG → bootstrap Flutter → reexportación/publicación → bootstrap/binder | 1 aprobada; 63 fuera del filtro | logs/recovery-http-final.log y logs/pos-recovery-commercial-flutter.log |
| npm run build | Aprobado | logs/nest-build-final.log |
| NestJS ordinario | 609 aprobadas, 401 omitidas por guards | logs/nest-suite-final.log |
| Flutter global | 3474 aprobadas, 40 omitidas, 1 fallo previo | logs/flutter-global.log |
| ER --check | Coincide con ambas capturas conservadas | logs/er-check.log |
| git diff --check | Flutter limpio; NestJS conserva avisos CRLF previos en app.module/recovery-schema; archivos S4 rastreados limpios | logs/*-diff-check*.log |

El check acumulado de NestJS señala whitespace de CRLF en app.module.ts y
recovery-schema.ts, archivos cuyo hash no cambió en S4. Se preservaron; el check
limitado a rutas S4 rastreadas queda limpio.

La global se inició antes de ampliar SIGKILL a before_commit y del último guard
explícito de procedencia al restaurar un saldo sin movimientos. Después se
aprobaron las 151 sobre el código final, analyze y HTTP/PG/recuperación finales.
No se presenta una global verde ni se oculta la diferencia temporal.

## Casos concretos y límites

SQLite usa archivos privados reales en ambos modos para reapertura/idempotencia,
recepción/saldo/estado, refs y backup/restore por staging. SIGKILL mata el proceso
de pruebas del worker sin cerrar SQLite: antes de COMMIT no persiste recepción;
después de COMMIT hay una sola. En ambos casos reabrir y reintentar usa IDs originales.
Se ejercitan piezas y medidos, precio cero/real, exceso explícito, ceros, inactivos,
vínculo retirado y factor/dimensión cambiados. Dos llamadas simultáneas con el mismo
comando de 50 partidas producen una sola aplicación.

En **ambos motores**, una avería provocada al insertar la segunda partida revierte
la primera y todos los efectos del evento. Las pruebas preservan constraints;
un fixture inicial que pretendía compartir un recurso entre variantes fue corregido
para usar recursos distintos, conforme al índice único existente. No se relajó DDL
para satisfacer el ensayo. Los logs de iteración no son aprobaciones.

HTTP emplea SyncController/SyncService y handlers reales contra PostgreSQL, no
simula aceptaciones/rechazos. Dos terminales reciben 3 sobre la misma base:
una gana, otra queda en conflicto y retira el conjunto perdedor; luego se recibe
1 y se completa. También acredita el caso exacto **3 → pedido 4 → venta real 2 →
una recepción 4 = 5**, con una tercera terminal por replay. El rechazo de una
recepción con cierre dependiente conserva una venta real posterior, restaura el
pedido confirmado y elimina recibo/movimientos perdedores. Se reabre el archivo
y se recuperan resultados persistidos sin duplicar. La auditoría final compara
filas completas de pedidos/partidas, recepciones/partidas, movimientos y balances
entre terminal reabierta y terminal reconstruida; también compara pendientes.

La recuperación comercial redacta una historia nueva por receptores ordinarios,
incluidas ventas/crédito/caja, pedido confirmado, recepción 3 y cierre 1. El ensayo
verifica en Flutter IDs, cantidades, precio/importe y faltante cerrado, vuelve a
exportar y publicar, y verifica bootstrap/binder. No es importación de historia
standalone; no se cambian sus estados para hacerla sincronizable.

La primera regresión HTTP conjunta corrió archivos en paralelo sobre un servidor
compartido: S3 comparaba todo el stock mientras S4 vendía, por lo que falló su
snapshot global. Los casos finales usan `--concurrency=1`; mantienen la concurrencia
real de clientes dentro del caso y Promise.all en PostgreSQL. Ver log de iteración.

La global conserva el fallo conocido de Caja: `physical_barcode_assignment_test`,
«segundo plano conserva asignación y exige reanudar antes de agregar», línea 756,
dos partidas frente a una esperada. S1 lo reprodujo en HEAD original, y S2/S3 lo
registran. No se modificó Caja ni su expectativa para ocultarlo. Avisos de Drift
sobre varias bases corresponden a terminales aisladas con executors/archivos distintos.

No se acredita interfaz pública de recepción/revisión de exceso, historial completo,
tickets, rendimiento integral, tablet/teléfono/impresora físicos ni restore de un
respaldo operativo real. P16/P19 visual y P30/P31 son S5; P34/P35 y cierre integral
siguen en S6. No hay cambios físicos adicionales a S1: capturas SQLite/PG conservadas,
SQLite v11; instalación operativa PG mantiene su estado pendiente previamente
acreditado. --check no equivale a consultar/migrar un servidor operativo.

## Reproducción

Desde Flutter:

```sh
dart analyze
flutter test test/application/commands/proveedores test/application/sync/supplier_order_contract_test.dart test/application/sync/supplier_replenishment_availability_test.dart test/data/local/drift/supplier_order_restore_test.dart test/data/local/drift/supplier_receipt_backup_test.dart test/data/local/recovery test/application/recovery test/presentation/pages/gestion_inventario/pedidos
POS_SUPPLIER_SYNC_URL=<URL-privada> flutter test --concurrency=1 test/integration/supplier_receipts_server_test.dart test/integration/supplier_orders_server_test.dart test/integration/supplier_order_rejection_test.dart
flutter test
```

Servidor HTTP: `test/support/supplier-orders-server.ts`, con DATABASE_HOST=127.0.0.1,
DATABASE_PORT=55494, DATABASE_USER=supplier_s4, DATABASE_NAME=pos_nest_test_supplier_s4
y POS_PHASE3_URL_FILE apuntando a archivo privado. Se arranca con `npx ts-node`.
Crea schema seg_phase3_http_* privado, aplica S1 solo allí y lo elimina al salir.
No carga .env. Clúster creado para S4: `/tmp/pos-s4/pg`, solo loopback y trust local.

Desde NestJS sobre estos clústeres **exclusivamente sintéticos**:

```sh
npm run build
npm test -- --runInBand
RUN_SUPPLIER_RECEIPTS_PG=1 DATABASE_HOST=127.0.0.1 DATABASE_PORT=55494 DATABASE_NAME=pos_nest_test_supplier_s4 npm test -- --runInBand src/sync/supplier-receipt.postgres.spec.ts
RUN_RECOVERY_S4_POSTGRES=1 POS_SUPPLIER_S2=1 POS_SUPPLIER_S3=1 POS_SUPPLIER_S4=1 POS_RECOVERY_PG_DIRECTORY=/tmp/pos-s4/recovery/pg DATABASE_HOST=127.0.0.1 DATABASE_PORT=55484 DATABASE_NAME=pos_nest_test_recovery_s4 npm test -- --runInBand src/recovery/recovery-import.postgres.spec.ts -t 'complete authored commercial baseline'
```

PostgreSQL de recepción crea/elimina schema supplier_s4_* por proceso. Recuperación
usa clúster propio `/tmp/pos-s4/recovery/pg`, usuario recovery_test y base de ensayo
pos_nest_test_recovery_s4; el test exige identidad/directorio antes de recrear su
schema de ensayo. No reutilizar una base operativa para satisfacer estos guards.

Desde el vault: `python3 tools/er/generar.py --fecha 2026-11-19 --check`.
La fecha conserva las capturas físicas acreditadas; S4 no cambia estructura.

Al apagar, PostgreSQL interrumpió la eliminación asíncrona del schema HTTP; se
reinició únicamente el clúster propio para eliminar explícitamente ese schema
y volver a detenerlo. El error de cierre del log no corresponde a las pruebas,
que ya habían concluido aprobadas. Ver logs/http-schema-cleanup.log.

El estado final y la detención de los clústeres/harness propios se registran en
`entorno-y-limpieza.json`. El punto exacto de S5 está en [[../../Estado y continuidad]].
