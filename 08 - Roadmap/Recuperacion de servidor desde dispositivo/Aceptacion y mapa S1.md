---
tipo: matriz_y_mapa
sesion: 1
actualizado: 2026-11-08
---

# Aceptación y mapa de implementación — S1

Contrato normativo de diseño: [[Contrato S1]] e [[Inventario y mapeo S1]].
`Diseño` en la matriz significa prueba futura, no caso aprobado por ejecución.
`Parcial S1` significa evidencia de un componente existente, sin acreditar el
protocolo de recuperación. En S1 no se avanzó a S2. La ejecución posterior y cobertura parcial de cada caso
se registran en [[Verificacion S2]]; la matriz original conserva su valor histórico.

## Matriz de aceptación

| ID | Preparación / acción | Resultado exigido | Evidencia actual / sesión de verificación |
| --- | --- | --- | --- |
| R01 | Health 0 + fila de venta, saldo cero o inactiva | No vacío, IDs/conteos explicables, sin reserva | Diseño; S2 PG |
| R02 | Health 0 + evento rejected/conflict o participantes sin evento synced | Rechazo; comprobar todas las tablas | Diseño; S2 PG |
| R03 | Solo 5 unidades exactas + migraciones/control admitidos | Elegible; extra/alterada/inactiva no admitida bloquea | Seed leído; S2 PG |
| R04 | Tabla de negocio nueva no clasificada | Bloqueo por huella/catálogo desconocido | Diseño; S2 |
| R05 | Push previo en curso vs inicio de recuperación | Si push gana: no vacío; si reserva gana: push 423; nunca mezcla | Diseño; S2 dos conexiones PG |
| R06 | Dos inicios/dos procesos con mismo u otro paquete | Mismo ID/digest devuelve intento; otro 409; único propietario | Diseño; S2 PG |
| R07 | Conflicts/report, jobs o seed durante recuperación | Todos obedecen control; no escritura lateral | Diseño; S2 rutas + permisos operativos |
| R08 | Token ausente, vencido, de otro servidor/digest u operación | 401/403 antes de mutación; renovar no libera recuperación | Diseño; S2 |
| R09 | Destino antiguo sin capacidades/huella | Incompatible; no fallback a push ni cambio de endpoint normal | Diseño; S2/S5 |
| R10 | Origen standalone invoca ambos accesos | Diagnóstico local; cero health/push/pull/preflight/WS y sin refs persistidas | Reglas locales contrastadas; S3/S5 prueba de red; tests S1 observan refs vacías en standalone |
| R11 | Snapshot con escritura en WAL durante captura | Archivo íntegro de un instante; manifest/checkpoint leídos de copia | Parcial S1: snapshot/restore existente; S3 concurrencia WAL específica |
| R12 | DDL desconocido, fecha o contrato no admitido | Archivo preservado, diagnóstico, sin reset | Lectura de mecanismo seguro; S3 fixtures DDL |
| R13 | Pending, failed, incidente sin resolver o intención reservada | Bajo propuesta V1: respaldo/diagnóstico sí, publicación no | Política producto pendiente; S3/S4 |
| R14 | Rechazo histórico resuelto y efectos físicos reconocidos | Solo si clausura acreditada, sin insertar perdedor como documento oficial | Diseño; S4 conciliación de ramas |
| R15 | Venta sin evento de confirmación, config/precio o consumo original | Error con ruta de dependencia; ninguna activación parcial | Dependencias verificadas por lectura; S4 pruebas negativas |
| R16 | Salto de secuencias oficiales pero grafo completo | No declarar pérdida por el salto; H válido y cobertura global desconocida | Diseño; S3/S4 |
| R17 | Lote repetido con mismos bytes | Ack idempotente sin filas duplicadas | Diseño; S2/S4 |
| R18 | Mismo índice con otro contenido, hash corrupto, PK duplicada, chunk extra | 409/422, staging no publicable | Diseño; S2/S4 |
| R19 | Tamaño/filas/ruta/versión fuera de límite | Rechazo acotado sin descompresión/ruta libre, sin truncar | Diseño; S2/S3 |
| R20 | Caída durante chunk o validación y reinicio | Solo ack durable cuenta; progreso consultable; modo recovering persiste | Diseño; S2/S4 |
| R21 | Fallo durante inserción de negocio/finalización | Rollback de filas/dataset; no parcial visible; generador puede tener huecos | Diseño; S4 PG con fallos inyectados |
| R22 | Commit exitoso, respuesta perdida, finalize repetido | Mismo recibo y generación; no handlers históricos ni doble dinero/stock | Diseño; S4 |
| R23 | Aborto antes/después de completed | Antes limpia/controla staging y deja vacío; después 409 sin borrar nuevas operaciones | Diseño; S2/S4 |
| R24 | C vacío descarga baseline y pierde conexión entre páginas | Mismo dataset/digest, SQLite staging, reanuda sin mezcla de páginas vivas | Parcial S1: carga directa real en SQLite; S4 HTTP/PG |
| R25 | B recibe eventos mientras C descarga | C instala H y luego pull >H; mismos eventos ≤H nunca se aplican | Diseño; S4 integración |
| R26 | C devuelve venta recuperada con ajuste previo | Revisión/base/eventos/consumo exactos, original intacto, stock una sola vez | Parcial S1: ensayo medido + regresión; S4 PG/sync |
| R27 | C recibe abono nuevo sobre cliente/crédito recuperados | Dependencia alta cliente, deuda original, FIFO/netos/saldo a favor correctos | Parcial S1: ensayo SQLite con abono y crédito; S4 PG/sync |
| R28 | Crédito con devolución y conciliación, notas positivas/negativas | Reconstrucción FIFO y asignaciones de notas equivalentes, sin doble efecto | Parsers existentes verificados; S4 PG y C, no ensayado integralmente |
| R29 | Nueva venta sobre catálogo/receta/oferta recuperados | Eventos de precio/configuración consultables; stock nuevo y convergencia | Lectura de validateHistory/validatePriceHistory; S4 |
| R30 | C opera con caja habilitada y sesiones históricas de A | Abre caja propia; conserva cierres y fondo históricos; no hereda caja abierta A | Diseño; S4/S5 |
| R31 | Baseline bancario negativo y transferencias a ambos lados de as_of_ms | Preservar signo y frontera; no sumar ingresos dos veces | Lectura de tablas; S4 |
| R32 | A cambia una fila/entrega/checkpoint después del corte | Revisión difiere: impedir sustitución al vincular, conservar cambios/respaldo | Diseño; S3/S5 |
| R33 | Cambio de generación bajo misma URL; cliente antiguo sin headers | 409 o 426 en backend antes de mutación, WS rechazado, pendientes intactos | Diseño; S2/S5 |
| R34 | Cliente declara generación pero no tiene binding/bootstrap | Sin sync de negocio; credencial de enrolamiento no basta para push | Diseño; S2/S4 |
| R35 | Reinicio durante publicación SQLite de C/A | Diario recuperable y descriptor/checkpoints de una sola generación | Mecanismo existente leído; S4/S5 |
| R36 | Volumen representativo + fila muy grande | Memoria acotada, límites/tiempos registrados; no afirmar capacidad sin medir | Diseño; S3/S6 |
| R37 | Copia real de dispositivo instalado | Huella real, cobertura y comparación A→B→C documentadas | Pendiente S6; fixtures no sustituyen respaldo real |

## Archivos actuales que gobiernan el contrato

Los paths siguientes son relativos a las raíces indicadas en [[Inventario y mapeo S1]].
No se modificaron estos archivos en S1. Antes de editar comparar con cambios ajenos
registrados; Flutter y NestJS tenían trabajo en curso sobre baja de inventario.

| Área | Flutter actual | NestJS actual / implicación |
| --- | --- | --- |
| Esquemas | `lib/data/local/drift/app_database.dart`, `tables/*.dart`, `recognized_schema_v8.dart`, `offer_pricing_schema.dart`, `development_database_reset.dart` | `src/entities/*.entity.ts`, `src/app.module.ts`, `src/migrations/*`; synchronize/migrationsRun false |
| Copia y reemplazo | `lib/data/local/backup/database_snapshot_service.dart`, `database_state_reader.dart`, `database_restore_service.dart`, `safe_database_replacement.dart` | No hay recuperación equivalente; no reutilizar restore local destructivo sobre A |
| Persistencia de eventos | `drift_local_event_store.dart`, `drift_synced_event_store.dart`, `drift_sync_persistence.dart`, `daos/event_dao.dart`, `event_ref_dao.dart`, `sync_checkpoint_dao.dart` | `src/sync/sync.service.ts`, `src/entities/event.entity.ts`, `event-ref.entity.ts`; índice emisor/contador y filtro synced |
| Sync/red | `lib/application/sync/sync_push_service.dart`, `sync_pull_service.dart`, `sync_preflight_service.dart`, `sync_availability_monitor.dart`, `sync_conflict_report_service.dart`, configuración y consumidor WS | `src/sync/sync.controller.ts`, `sync.service.ts`, `sync-conflict.service.ts`, `dto/*.ts`, `src/events/events.gateway.ts`; guard integral nuevo |
| Ventas y evidencia | `lib/application/commands/ventas/prepare_sale_adjustment.dart`, servicios de ajustes/conciliación, `lib/application/sync/payloads/*`, `drift_confirmed_sale_store.dart`, `drift_sale_adjustment_store.dart`, `drift_sale_reconciliation_store.dart`, `drift_customer_credit_store.dart` | `venta-event.handler.ts`, `sale-adjustment-event.handler.ts`, `sale-reconciliation-event.handler.ts`, `abono-cliente-event.handler.ts`, `customer-credit.projector.ts` |
| Composición/UI | `lib/main.dart`, `lib/core/di/application_dependencies.dart`, `lib/presentation/onboarding/first_run_setup_screen.dart`, `lib/presentation/pages/pantalla_principal/sync_settings_page.dart`, `sync_settings_screen.dart`, `menu_lateral.dart` y página de backup | `src/app.module.ts`; composición de nuevos guards/servicios sin habilitación automática |

## Nuevos archivos y migraciones previstos (no creados en S1)

Nombres propuestos; un archivo por responsabilidad/clase principal. No dejar
esqueletos sin uso al implementar. El contrato define responsabilidades, no obliga
a crear capas duplicadas de las existentes.

| Sesión | Cambio previsto | Condición de cierre |
| --- | --- | --- |
| S2 | Nest `src/recovery/recovery.controller.ts`, `recovery-session.service.ts`, `recovery-eligibility.service.ts`, `recovery-authorization.service.ts`, `server-state.guard.ts`, DTOs propios y entidades de control | Guard antes de toda escritura y negociación de bootstrap/generación, no motor |
| S2 | Migración explícita `CreateRecoveryProtocol` (timestamp real por asignar): `server_state`, `recovery_sessions`, `recovery_chunks`, registro de credenciales hasheadas/enrolamiento y bindings; constraints de único intento activo y estados/CAS | Up/down en PG aislado, seed de identidad una vez sin dataset; sin synchronize ni cambio destructivo |
| S2 | `sync.controller/service`, conflictos, informes, gateway y seed: guard compartido dentro de transacción; DTO health/protocolo/binding | Rechazo legado y carreras R05–R08/R33–R34. Quitar WS lateral sin autenticación |
| S3 | Flutter `lib/application/recovery/` con diagnóstico, manifest, modelos de paquete/sesión, servicio de captura y puertos; `lib/data/local/recovery/` adaptadores snapshot/lectura | Snapshot autocontenido, metadatos de copia, chunks acotados y origen preservado |
| S3 | Migración física Drift v9→siguiente reconocida: revisión durable de escrituras, sesión local de recuperación y metadatos de vínculo/dataset/generación; ampliar registro de huellas verificables y fixtures | Versionar según estado real al implementar; no asumir que basta incrementar schemaVersion. Build_runner después de tablas; conservación en ambos modos |
| S4 | Nest `recovery-validation.service.ts`, `recovery-publication.service.ts`, adaptadores tipados por familia y `baseline-bootstrap.service.ts`/controller | Importa evidencia/proyecciones sin replay; publica transacción y bootstrap durable |
| S4 | Migración `CreateRecoveryDataset`: staging tipado versionado o namespace restringido, `recovery_datasets`/evidencia-sidecar y recibo/descriptor, watermark y procedencia de filas/eventos, outbox si se usa | No alterar FK para admitir evidencia inventada; archivo bootstrap privado hasta commit |
| S4 | Flutter `baseline_bootstrap_service.dart`, puerto de descarga/instalación, adaptador de staging reconocido y binding; ampliar checkpoint y persistencia si no quedó en S3 | Cliente vacío materializa baseline, luego pull >H, comandos posteriores en PG reales |
| S5 | Pantalla compartida y accesos desde onboarding y ajustes, progreso/reanudación, endpoint dedicado, coordinador de vinculación | No reset setupCompleted; no monitor normal durante recuperación; detectar cambios desde corte |
| S5 | Guard Flutter de identidad/binding en todos los servicios de sync y socket, DI y configuración persistente | No red en standalone, no cursores cruzados ni pérdida de pendientes |
| S6 | Guía operativa, fixtures integración A/B/C, ensayos crash/volumen y copia real si disponible | Evidencia por caso, datos aislados, límites y procedimiento para otros dispositivos |

Las migraciones deben cubrir también staging, metadatos de bootstrap y autorización;
crear solo una tabla de sesión no resuelve compatibilidad de clientes. Registrar
nuevas migraciones explícitamente en `app.module.ts` y herramienta de aplicación
administrativa; el arranque no las ejecuta. `down` no puede borrar negocio activo:
rechazar downgrade con dataset/bindings activos o requerir procedimiento separado.
No ejecutar ninguna migración en esta sesión.

## Cambios al plan derivados de S1

- Bootstrap y binding son parte estructural del motor S4, no un ajuste cosmético
  de la UI S5. S2 debe reservar DTOs/capacidades/guard, S3 el esquema local durable.
- El origen puede tener historia parcial y aun así ser rescatable mediante base
  inicial, pero no si faltan las dependencias esenciales enumeradas.
- Las restricciones de corte limpio y exclusiones locales permanecen propuestas
  hasta respuesta de producto. El acceso desde dispositivo configurado ya fue
  solicitado explícitamente y deja de ser pregunta pendiente.
- Los ensayos S1 justifican diseño y uso de evidencia original; la aceptación de
  recuperación integral queda para S4/S6 y no se declara por los tests de contratos.

## Cobertura posterior S3

[[Contrato S3]] y [[Verificacion S3]] registran captura/WAL, diagnóstico, paquete,
revisión local v10 y conservación. No convierten en verdes los casos de publicación,
bootstrap ni vinculación de S4/S5. Se verifican partes S3 de R10–R16, R18–R20,
R32/R36; R37 y ensayo integral continúan pendientes. El transporte representa
checkpoint no conocido como null, con aviso, sin requerir al servidor perdido.
Los datos del inventario S1 siguen siendo la fotografía histórica v9; S3 añade
una tabla técnica y triggers, sin cambiar el inventario de negocio exportable.

## Cobertura posterior S5 parcial

[[Verificacion S5]] añade comprobaciones de acceso/diagnóstico y destino para
R09/R10/R13: dos accesos en ambos modos, preservación de configuración/origen,
red operativa pausada, health 0 sin decisión de vacío, credencial/compatibilidad
y cambio de generación entre consultas. SQLite y HTTP usan fixtures reales;
los accesos usan dobles de monitor/servicios. No cierra R20/R22–R35 ni la
transferencia/vinculación; S4 comercial sigue pendiente. La matriz histórica
conserva sus criterios y no se redefine por este subconjunto.

## Auditoría posterior S4–S5

[[Auditoria S4-S5]] añade pruebas de completitud inversa, inventario independiente,
hechos financieros sin caja y operaciones posteriores de entrada/abono sobre
bootstrap HTTP real. No cierra R26–R31 globalmente: faltan ventas, cargos/FIFO,
ajustes, conciliaciones, cajas y el catálogo completo. R32/R35 siguen sin cierre
de vinculación/reemplazo en S5. R37 permanece fuera de esta ejecución (S6).


## Cobertura de cierre S4–S5 (2026-11-10)

[[Cierre tecnico S4-S5]] contiene la correspondencia ejecutada R01–R35 y sus
archivos de prueba. R36 conserva la medición S3 con límites, sin acreditación de
capacidad máxima; R37 no ejecutado (S6). La matriz anterior es histórica y sus
marcas Diseño/Parcial no describen el cierre actual. Evidencia, comandos, fallos y
resultados: `Evidencia/Continuacion-S4-S5/README.md`.


## Ejecución S6 (2026-11-10)

Matriz vigente ejecutada caso por caso: [[Matriz de aceptacion S6]]. El ensayo
aisladamente aprobado no cierra R05/R35 completos ni R37. [[Informe S6]] precisa
las comparaciones y [[Guia operativa S6]] expone el acceso de C todavía ausente.
No atribuir cobertura total a las agrupaciones históricas de S4–S5.
