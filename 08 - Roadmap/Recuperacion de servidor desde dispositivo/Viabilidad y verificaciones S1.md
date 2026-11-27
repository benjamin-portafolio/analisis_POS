---
tipo: evidencia_viabilidad
sesion: 1
actualizado: 2026-11-08
---

# Viabilidad y verificaciones — S1

## Conclusión y alcance de la acreditación

Es viable diseñar una recuperación por base inicial que preserve los registros y
permita operar sobre ellos, **si incluye evidencia histórica y valida su clausura**.
Se acreditó con SQLite real y comandos existentes que cargar proyecciones/libros
junto con sus eventos en una base vacía permite continuar devoluciones y crédito.
Los contratos tipados Flutter/NestJS correspondientes pasan sus pruebas dirigidas.
No se ejecutó A→PostgreSQL B→HTTP→Flutter C: no hay todavía motor ni bootstrap.
La viabilidad integral del protocolo, autorización, locks y crash recovery sigue
pendiente de S2/S4/S6. Ningún resultado de este documento declara recuperable una
base productiva ni completa la matriz de aceptación.

## Evidencia fuente que determina la estrategia

Referencias relativas a raíces del inventario:

| Archivo y símbolo | Hecho comprobado por lectura | Decisión |
| --- | --- | --- |
| Flutter `drift_synced_event_store.dart`, `_upsertSyncedEvent` | Inserta recibidos sin su localSequence original | No exportar contador receptor como secuencia original de emisor |
| Flutter `sync_push_service.dart`; Nest `sync.service.ts`, `validateBaseEvent` | Emisor del request debe coincidir con eventos | Recuperación fuera de push habitual |
| Nest `sync.service.ts`, `pullEvents/getLatestServerSequence` | Pull y health filtran synced | Secuencia 0 no acredita vacío ni historial completo |
| Nest `event.entity.ts` | Índice único device/local_sequence, secuencia oficial bigint única, local_sequence nullable | Historia como evidencia con contador local null; H y generación explícitos |
| Nest `sale-adjustment-event.handler.ts`, `handle` | Lee confirmación en events, history payload, base oficial y movimiento original | Base sin eventos/consumos no permite devolución nueva |
| Flutter `prepare_sale_adjustment.dart`, `call` | Calcula ajuste con confirmación, historial y consumos, no catálogo actual | Bootstrap incluye mismos documentos/evidencia |
| Nest `abono-cliente-event.handler.ts`, `handle` | Exige evento de alta de cliente synced y createdEventId coincidente | Conservar alta cliente consultable, no solo su nombre/saldo |
| Nest `venta-event.handler.ts`, `validateHistory/validatePriceHistory` | Venta nueva verifica eventos históricos de configuración/precio | Incluir clausura del catálogo para operar sobre registros recuperados |
| Nest `customer-credit.projector.ts`, `rebuild` | FIFO por fecha/id con deuda neta, reducciones y notas; allocations derivadas | Reconstruir, no sumar asignaciones como cobros |
| Flutter `sale_adjustments.dart`; Nest `sale-adjustment.entity.ts` | Local admite rama physical commercial_active=false; PG no tiene ese discriminante | No copiar perdedores resueltos como ajustes oficiales |
| Flutter `database_snapshot_service.dart`, `createSnapshot` | VACUUM INTO y lectura posterior de estado en base viva | Reusar captura SQLite, mover metadata de recuperación a lectura de copia |
| Flutter `main.dart`, onboarding y checkpoints | SetupCompleted gobierna primer acceso; checkpoint carece de generación | Reentrada explícita y binding/bootstrap generacional |
| Nest `sync.controller.ts`, gateway y app.module | Sin guard de recuperación/generación; WS abierto; migraciones no automáticas | Nuevos guards/credenciales/migraciones antes de exponer recuperación |

## Fixtures de referencia conservados

`Evidencia/S1/fixtures-referencia.json` contiene cinco casos copiados del contrato
Flutter `contracts/sale_adjustments/v1.json`, con SHA-256 del archivo fuente:

- `cash_disabled_no_drawer`: venta efectivo de 1000, recibido 2000, cambio 1000,
  dos piezas consumidas y anulación que reintegra 2 y compensa 1000.
- `credit_return_reduce_charge_no_refund`: venta crédito 1000 por 2 piezas,
  devolución de 1 por 500, recuperación de costo 300 y reintegro 1; no reembolso.
- `measured_first_33`, `measured_second_34_not_33`, `measured_final_exact_100`:
  venta medida de 3 átomos por 100; devoluciones sucesivas de 1 con 33/34/33,
  recuperación de costo 17/16/17 y una unidad atómica de stock cada vez.

Conservar esas cantidades minúsculas detecta redondeo acumulado y doble efecto.
No corregir los fixtures con precios actuales: el catálogo del harness cambia e
inactiva productos/recursos deliberadamente para probar el uso de historia.
Los payloads históricos mantienen sus fechas de octubre; no son operaciones reales
realizadas el día de la sesión.

## Ensayo ejecutado: base inicial en cliente vacío y operación posterior

Archivo: `Evidencia/S1/base_inicial_viabilidad_test.dart`. Usa el esquema y DAOs
reales de Flutter, `NativeDatabase` en directorios temporales distintos por harness,
y comandos/handlers/repositorios actuales. Solo el helper de prueba
`injectFixtureRows` materializa filas desde A a C: C empieza vacío salvo seed,
recibe proyecciones y eventos directamente en una transacción y verifica FK y
snapshot. No reproduce eventos para reconstruir las proyecciones.

Este helper **no es** exportador/importador productivo: no tiene selección de datos,
paquete, validación de procedencia, HTTP, PG ni autorización, y no se agregó a la app.
Se conserva en análisis como experimento reproducible de S1, no motor adelantado.

| Fixture / corte | Estado en A e instalado en C | Operación nueva en C y aserciones ejecutadas |
| --- | --- | --- |
| Medido después del primer ajuste | Venta original 100; pago recibido 1100/cambio 1000; ajuste 33; consumo original -3, reintegro +1; stock sintético 99998 | Ajustes siguientes 34 y 33; suma 100; stock sube 2 a 100000; un solo sale_consumption; original y pago intactos; snapshot de A sin cambios |
| Crédito después de abono y devolución parcial | Dos cargos originales de 1000 del mismo cliente; abono transfer de 1500; reducción 500 del primer cargo y reintegro 1. Neto total 1500 y saldo 0; asignaciones FIFO 500/1000 | PrepareSaleAdjustment crea devolución nueva del remanente por 500; primer cargo neto 0, segundo 1000; saldo +500 a favor. Nuevo abono transfer 200: saldo +700. Ventas/cargos originales y primer abono intactos; FK válidas; snapshot A sin cambios |

En ambos casos los comandos se ejecutan en modo **standalone del harness aislado**,
por lo que refs persistidas vacías son correctas. No se afirma que esos fixtures
pasen elegibilidad `server_sync`: el harness siembra catálogo, clientes y saldos
sin todos sus eventos creadores, y no incluye un initial_balance que explique su
saldo sintético 100000. Tampoco genera tokens de servidor ni cambia eventos reales
del usuario. El ensayo prueba dependencia funcional local del baseline, no su
admisibilidad como paquete completo. El validador diseñado debe rechazar un paquete
que tuviera esas mismas omisiones de procedencia.

La advertencia Drift sobre múltiples AppDatabase se registró: las instancias de
este experimento usan **archivos y directorios temporales distintos**, sin compartir
QueryExecutor. No se silenció la advertencia ni se usó la base del usuario.

### Ejemplo adicional de diseño, no ejecutado: paquete admisible A→B→C

Este ejemplo ilustra cómo completar la evidencia faltante del harness; son datos
sintéticos de diseño, no eventos que deban inventarse al rescatar un origen real.
Los IDs abreviados son alias; el paquete real usa UUID como el fixture JSON.

| Secuencia oficial del ejemplo | Evidencia/estado real que debería existir en A |
| --- | --- |
| 1 | `EC`: cliente C creado, payload tipado y cliente.created_event_id=EC |
| 2 | `EP`: producto/variante/recurso R y configuración acreditada (unidad pieza) |
| 3 | `EI`: movimiento initial_balance +10 de R con UUID MI; saldo 10 |
| 4 | `EV1`: venta crédito S1 por 2 piezas/1000, consume M1=-2 sobre R |
| 5 | `EV2`: venta crédito S2 por 2 piezas/1000, consume M2=-2 sobre R |
| 6 | `EA`: abono transferencia 1500, depende EC; FIFO inicial 1000/500 |
| 7 | `ER1`: devolución S1 revisión 1 por 500, MR1=+1 revierte parte M1; reducción crédito 500; saldo físico R=7; FIFO 500/1000; saldo cliente 0 |

Captura con checkpoint 7 → paquete con esos eventos y libros/proyecciones → B
publica base/H=7 sin ejecutar handlers → C obtiene descriptor y chunks de bootstrap,
instala estado R=7, crédito neto=1500, abono=1500, revisión S1=1 y evidencia
EC/EP/EI/EV1/EV2/EA/ER1. C vincula device_id nuevo y hace pull >7.

Después C puede crear ER2 para devolver la pieza restante de S1 por 500:
base_server_sequence=7, base_version=expected_revision+1=2, previous_adjustment=ER1,
dependencias EV1/ER1 y original_movement_id=M1. B asigna secuencia >7, reduce
neto de S1 a 0, reintegra 1 (R=8), conserva cargos originales y deja +500 a favor.
Otro abono transfer 200 que referencia EC deja +700. Una venta **nueva** de 1 pieza
por 500 usa EP como configuración/precio, consume 1 (R=7) y su crédito puede usar
el anticipo. Esa última operación y sus nuevas secuencias son expectativa de diseño,
no prueba ejecutada en S1.

Para pago directo, el caso efectivo del fixture conserva payment_id,
received/change y confirmación: una devolución debe referenciar el pago original y
crear solo su compensación. Para caja habilitada C necesita una apertura propia y
su evento; el ejemplo cash_disabled_no_drawer no acredita ese recorrido. Para una
receta, conservar componentes/configuración histórica y movimientos de cada recurso;
no recalcular con receta actual. Los casos de conciliación y caja/banco se exigen
explícitamente en matriz R28/R30/R31, todavía pendientes de integración.

## Pruebas realmente ejecutadas

Comandos desde `/Users/benjamin/Projects/POS/pos_flutter`:

```sh
flutter test --no-pub test/application/commands/ventas/sale_adjustment_return_test.dart test/application/commands/ventas/sale_adjustment_void_test.dart test/data/local/drift/sale_adjustment_backup_test.dart test/data/local/drift/drift_synced_event_store_test.dart --reporter expanded
flutter test --no-pub '/Users/benjamin/Library/CloudStorage/GoogleDrive-benjamin94833@gmail.com/My Drive/Projects/POS/analisis /08 - Roadmap/Recuperacion de servidor desde dispositivo/Evidencia/S1/base_inicial_viabilidad_test.dart' --reporter expanded
```

Resultados: **85 pruebas existentes pasaron**, y **2 pruebas nuevas de experimento
S1 pasaron**. Los tests existentes cubren fixtures de pago/devolución/anulación,
crédito/abonos/FIFO, idempotencia, rollback de efectos, snapshot/restore local,
cursores y conservación de refs. Su cobertura exacta está en los nombres de tests
del log, no significa que todos los casos de recuperación de la matriz estén verdes.

Primer intento del experimento: 1 pasó y 1 falló por expectativa de signo equivocada
(+500 real frente a -500 esperado). Se contrastó `CustomerAccount.balanceMinor`:
pagos menos cargos; positivo es a favor. Se corrigió solo la expectativa del
experimento a +500/+700; sin cambios a código de negocio. Resultado final 2/2.
Se conserva log inicial y final; no ocultar esta corrección como fallo del producto.
Antes hubo un error de ruta al intentar crear el experimento con cwd Flutter; no
se creó ningún archivo allí, y se corrigió guardándolo en análisis.

Comando desde raíz NestJS:

```sh
npm test -- --runInBand src/sync/payloads/sale-adjustment-contract.spec.ts src/sync/payloads/venta-confirmada.payload.spec.ts src/sync/payloads/inventory-movement.payload.spec.ts
```

Resultado: **3 suites, 155 pruebas pasaron**, incluyendo parsers compartidos de
ventas, ajustes e inventario. No se ejecutaron specs PostgreSQL: varios usan
`synchronize:true` y variables del entorno; no se usaron credenciales ni base de
datos existente. No se ejecutó build/analyze/suite global porque no hubo cambio
funcional en los proyectos; esto no declara su estado global verde.

Logs conservados:

- `Evidencia/S1/flutter-regresion.log`
- `Evidencia/S1/nest-contratos.log`
- `Evidencia/S1/baseline-primer-intento.log`
- `Evidencia/S1/baseline-final.log`

El experimento se formateó con `dart format`. No se instaló dependencia alguna.
No se consultaron servicios externos ni datos productivos; no se desplegó ni se
cambió a pending ningún evento de origen productivo.

## Conservación de cambios ajenos y trazabilidad

Al iniciar había cambios ajenos en análisis, Flutter y NestJS. El anexo JSON
registra los de las raíces de código al capturar evidencia. Durante la sesión
ambas raíces recibieron commits externos y quedaron limpias: Flutter pasó de
`7065ec89dd7d2851db18ea4a3db3647f95ad44f7` a
`d95f0c29119d0f754bc8c0795b70324dc292d42f`; NestJS de
`b63f8087c749beed9fcbf71498335aba0e02a12b` a
`cd94513a144ed8acbbf15196b502bfe097f977f6`. Ningún archivo de tablas/entidades
inventariado cambió de hash entre captura y revisión final. Esta sesión no creó
commits ni editó esos repositorios. No se restauró ni limpió trabajo ajeno.

Los resultados pertenecen al árbol presente durante su ejecución, no solo al HEAD
inicial, que tenía cambios sin commit. Antes de S2 revalidar árbol y contratos.
Los documentos de S1 y evidencia son los únicos artefactos creados por este trabajo,
además de actualizar continuidad y referencias del plan.
