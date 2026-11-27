# Evidencia S3 — 2026-11-19

Contrato: [[../../Contrato S3]]. Seguimiento: [[../../Estado y continuidad]].
Alcance: sugerencias, borradores, confirmación/cancelación y sincronización de
pedidos sin modificar inventario. No incluye recepción funcional, cierre de
faltantes, tickets, compartir, impresión ni instalación operativa.

## Inspección y conservación

Se leyeron AGENTS de los tres proyectos, plan, estado/matriz, contratos S1/S2,
evidencia previa y flujo/checklist offline de Flutter. Se verificaron parsers,
tablas, repositorios y mecanismos reales antes de habilitar escritores.
S1/S2 estaban presentes como cambios sin commit; se conservaron. Se resolvió
el bloqueo de recuperación lógica de pedidos, que era un prerrequisito real.
No se relajó el bloqueo de las familias de recepción.

HEAD Flutter `4328a5fb19ff29590ed75f96bb1d2e09ed945ded`, NestJS
`a1e05f32fb0d73ab69c7abee387316a1d8b9a6d3`. `archivos-S3.json` enumera cambios
respecto de los hashes iniciales, identifica archivos introducidos en S3 y
acredita cero archivos iniciales ausentes. `*-antes-S3.patch` son diffs rastreados
iniciales; `*-estado-final-acumulado.patch` siguen siendo acumulados S1+S2+S3 y
no incluyen archivos no rastreados. Los repositorios indicados son la fuente de
los archivos nuevos; las rutas/hashes permiten identificarlos sin atribuir cambios
previos a esta sesión. No hubo commits, resets ni despliegue.

## Cambios acreditados

- Cálculo observable: dos consultas agrupadas; referencias/unidades, actividad,
  vínculo directo y receta; saldo negativo/null/cero, precios por referencia,
  pendientes abiertos de todos los proveedores y faltantes cerrados excluidos.
- Comandos tipados con identidades estables; transacción local y servidor con
  locks/bases; cabecera/partidas atómicas, snapshots, reintento, cancelación sin
  recepciones y rechazo de reutilizar identidades históricas.
- Interfaz con preparación/revisión, cantidades/precios/notas, quitar/agregar
  variantes asociadas, borradores guardados, filtros y navegación. Recorrido
  desde Inventario, proveedor e informe probado; sin botones de futuras sesiones.
- Capacidad supplier_orders_v1, refs/dependencias, preflight/pull ordenado,
  push de pedidos individual, echo/replay, revalidación y undo inverso. Rechazos
  auditables con recuperación explícita en otro borrador, sin sobrescribir ganador.
- Solapamiento visible después de conocer dos pedidos abiertos de una variante;
  ningún documento se cancela o corrige automáticamente.
- Recuperación lógica ampliada solo para pedidos: esquema lógico/claves,
  parsers, validación semántica, referencias/procedencia, publicación, bootstrap,
  comparación y binder. Snapshot adulterado se rechaza.
- Modo standalone conserva not_required, cero event_refs y ninguna consulta de
  capacidades o servicio remoto. Server_sync mantiene eventos y refs ordinarios.
- Se reutiliza DDL S1, SQLite v11 y migraciones previas sin nuevos cambios físicos.
  ER --check aprobado contra capturas conservadas; no se ejecutaron migraciones
  sobre instalaciones operativas para documentarlas.

## Ejecuciones finales

No sumar pruebas de ejecuciones superpuestas.

| Ejecución | Resultado | Log |
|---|---|---|
| dart analyze | Sin incidencias | logs/analyze-final.log |
| Flutter: comandos/invariantes S3, UI/navegación, contratos y recuperación | 105 aprobadas | logs/flutter-feature-final.log |
| UI: 320/1024 px, texto 1.5, cantidades/precio cero/notas, volver/recuperar/confirmar | 2 aprobadas; incluidas en las 105 | logs/flutter-ui-final.log |
| Navegación pública por Inventario, proveedor e informe | 1 aprobada; incluida en las 105 | logs/flutter-navigation.log |
| Flutter HTTP/PostgreSQL real: dos clientes + rechazo/recuperación | 2 aprobadas, sin omisiones | logs/flutter-http-final.log |
| PostgreSQL real S3: atomicidad/documentos, duplicados/snapshots, concurrencia, rechazo | 3 aprobadas | logs/postgres-final.log |
| Recuperación comercial HTTP/PG con pedidos → Flutter → reexportar/publicar → bootstrap/binder | 1 aprobada; 63 casos fuera del filtro | logs/recovery-http-final.log y logs/pos-recovery-commercial-flutter.log |
| NestJS build | Aprobado | logs/nest-build-final.log |
| NestJS suite ordinaria | 609 aprobadas; 397 omitidas por guards | logs/nest-suite-final.log |
| Flutter global | 3454 aprobadas, 38 omitidas, 1 fallo previo | logs/flutter-global.log |
| ER --check | Coincide con ambas capturas | logs/er-check.log |

Comando de las 105: `flutter test test/application/commands/proveedores/supplier_order_local_test.dart test/application/commands/proveedores/supplier_order_invariants_test.dart test/presentation/pages/gestion_inventario/pedidos test/application/sync/supplier_order_contract_test.dart test/data/local/recovery test/application/recovery`.

HTTP: `POS_SUPPLIER_SYNC_URL=<URL aislado> flutter test test/integration/supplier_orders_server_test.dart test/integration/supplier_order_rejection_test.dart`.
El servidor es `test/support/supplier-orders-server.ts`, SyncController/SyncService
y handlers reales. Clúster propio `/tmp/pos-s3/pg`, loopback 55493, usuario
sintético supplier_s3, base pos_nest_test_supplier_s3; esquema temporal por proceso.
El harness ejecuta la migración S1 únicamente en ese ensayo. No carga .env.

PostgreSQL S3: `RUN_SUPPLIER_ORDERS_PG=1 DATABASE_HOST=127.0.0.1 DATABASE_PORT=55493 DATABASE_NAME=pos_nest_test_supplier_s3 npm test -- --runInBand src/sync/supplier-order.postgres.spec.ts`.
Cada suite crea/elimina solo su esquema sintético. Comparación antes/después de
filas de inventory_balances e inventory_movements acredita cero cambios S3 en PG.
Los casos SQLite comparan también todas las filas persistidas en disco en ambos
modos y reabren los archivos antes de confirmar/reintentar.

Recuperación: clúster propio `/tmp/pos-s3/recovery-pg`, loopback 55484, usuario
recovery_test y base exclusivamente de ensayo pos_nest_test_recovery_s4.
Comando: `RUN_RECOVERY_S4_POSTGRES=1 POS_SUPPLIER_S2=1 POS_SUPPLIER_S3=1 POS_RECOVERY_PG_DIRECTORY=/tmp/pos-s3/recovery-pg DATABASE_HOST=127.0.0.1 DATABASE_PORT=55484 DATABASE_NAME=pos_nest_test_recovery_s4 npm test -- --runInBand src/recovery/recovery-import.postgres.spec.ts -t 'complete authored commercial baseline'`.
Se añade un pedido mediante el receptor ordinario al fixture comercial; Flutter
verifica identidad, estado confirmado y cantidad del pedido descargado, y vuelve
a exportarlo. El ensayo conserva ventas/crédito/caja de la regresión existente.

## Casos nuevos concretos y límites

Las 12 pruebas de pedidos incluidas en las 105 son seis de persistencia/cálculo,
tres de invariantes, dos de UI y una de navegación. Verifican 3/7→4; confirmado
reduce a cero; borrador no reserva; archivo/reapertura; reintento sin duplicar;
cancelación; proveedores alternativos y cambio de selección; snapshots;
negativos/>=objetivo/cero/null; medidos; inactivos/receta/sin seguimiento;
faltantes cerrados; prohibición de cancelar con recepción ya existente;
precio desconocido y rollback del evento/documento al fallar la proyección.
UI prueba además precio cero, edición de cantidad y notas. Los fixtures de
recepción S1 en estas pruebas no son un flujo de recepción ni crean movimientos.

HTTP usa tres terminales/replay, dos cancelaciones sobre la misma base y dos
pedidos independientes emitidos offline; se comprueba convergencia y aviso de
solapamiento. El segundo caso fuerza un sobre rechazable por el servidor real:
revierte confirmación dependiente y borrador en orden inverso, conserva los eventos,
reabre SQLite y recupera la intención con IDs nuevos antes de sincronizarla.
No se simulan aceptación, conflicto o rechazo remotos.

La primera iteración de UI reveló que la cantidad sugerida en trailing comprimía
el texto en teléfono; se pasó al cuerpo con unidades. Se corrigieron esperas de
layout del ensayo y se comprobó conservación al volver con una captura modificada.
La primera recuperación real detectó claves faltantes en el esquema lógico de
bootstrap: se añadieron y la ida/vuelta final quedó aprobada. Fallos de compilación
intermedios se corrigieron antes de las ejecuciones acreditadas finales.

La suite global mantiene el fallo de Caja ya documentado en S1/S2:
physical_barcode_assignment_test, «segundo plano conserva asignación y exige
reanudar antes de agregar», línea 756, dos SaleDraftItem frente a uno esperado.
No se modificó ese flujo ni se declara regresión global verde. Esa corrida precede
las últimas pruebas de navegación/rechazo y el ajuste de consulta de
solapamientos/configuración; después pasaron las 105 enfocadas y los dos HTTP.
Los avisos Drift de varias bases corresponden a instancias aisladas del ensayo;
no se compartió QueryExecutor entre terminales.

No hay hardware físico ni ensayo sobre respaldo operativo real. Rendimiento
integral/máximo de UI/ticket y recepción funcional siguen en sus sesiones.
El punto exacto de S4 está en Estado y continuidad: reutilizar base/snapshots S3,
implementar recepción/cierre como eventos atómicos, integrar deltas/undo y ampliar
validación de recuperación de esas familias antes de habilitar sus escritores.

Al cerrar se detuvieron el harness HTTP y ambos clústeres de ensayo propios; se
conservaron sus directorios privados en /tmp/pos-s3. El PostgreSQL operativo y
las bases del usuario permanecieron fuera de estos ensayos.
