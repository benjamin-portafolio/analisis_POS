---
tipo: seguimiento_implementacion
estado: sesion_1_completada_con_fallos_previos_documentados
revision_plan: 2
actualizado: 2026-10-28
---

# Estado y continuidad

Sesión 1 completada: contratos Dart/TypeScript, comandos preparados, modelos de
lectura/resultado, validadores puros, conciliación y fixtures compartidos.
Reglas técnicas adoptadas tras contrastar las propuestas con el código vigente:
[[08 - Roadmap/Anulaciones y devoluciones/Contrato tecnico|Contrato técnico v1]].
No se habilitaron acciones de usuario ni se implementaron tablas, proyecciones,
handlers de aplicación, persistencia de ajustes o transporte remoto.

| Sesión | Estado | Próximo resultado |
| --- | --- | --- |
| 1. Contratos y fixtures | Completada (contratos, no aceptación integral) | Contrato técnico v1 y 127 pruebas por lenguaje |
| 2. Persistencia y lectura | Pendiente; siguiente sesión | Esquema, puertos/proyecciones y consulta conjunta |
| 3. Anulación | Pendiente | Compensación total atómica |
| 4. Devoluciones | Pendiente | Parciales sucesivas y liquidación |
| 5. UI e informes | Pendiente | Recorrido completo desde Hoy |
| 6. Verificación local | Pendiente | Evidencia A01–A30; hito local |
| 7. PostgreSQL y NestJS | Pendiente | Migraciones, receptor atómico, locks y carreras |
| 8. Sincronización Flutter | Pendiente | Entrega causal, refs, ACK/eco y replay |
| 9. Incidencias | Pendiente | Conservación de evidencia y conciliación explícita |
| 10. Verificación distribuida | Pendiente | A/S completas y habilitación en ambos modos |

## Archivos y conservación de cambios

Manifiesto completo de rutas de ambos proyectos y documentación:
[[08 - Roadmap/Anulaciones y devoluciones/Evidencia/sesion-1-2026-10-28/Archivos|Archivos de sesión 1]].

Flutter: `contracts/sale_adjustments/`, cuatro contratos de comandos en
`lib/application/commands/ventas/`, tipos/validadores en
`lib/application/sync/payloads/`, resultado en `application/sync/models/`, modelos
comerciales/oráculo FIFO en `domain/ventas/` y
`test/application/sync/payloads/sale_adjustment_contract_test.dart`.
NestJS: `contracts/sale_adjustments/` y contratos/pruebas correspondientes en
`src/sync/payloads/` (lista exacta en manifiesto). Ningún archivo tracked anterior
de esos proyectos cambió; los dos working trees estaban limpios al inicio.
Análisis: se agrega contrato técnico, fixtures y evidencia, y se actualiza este
estado. Se conservan todos los cambios ajenos previos, incluidos los archivos de
Obsidian/Mapa y otras carpetas sin rastrear.

## Decisiones técnicas fijadas

- `operation_id` = ID de documento/intención, event_id y movimientos UUID v4
  distintos y estables. Comparar intención antes de revisar base en reintentos;
  una colisión de eventId u operationId no permite sobrescritura.
- Agregado sale; revisión comercial de ajustes inicial 0;
  base_version = expected_revision + 1. Base efectiva = secuencia aceptada de
  confirmación o último ajuste, nunca cursor/contador/secuencia local.
- Dependencias de confirmación → ajustes → corte, más apertura actual; espera
  transitoria y terminal/incidencia diferenciadas. No fusionar bases obsoletas.
- LocalEventRef declaradas/validadas en ambos modos; affects sale común,
  documento/líneas/libros y uses de eventos/históricos. Standalone not_required,
  sin persistir refs ni red. Server_sync pending/refs solo al integrar;
  `integrationVerified=false` mantiene compuerta temporal por defecto.
- Half-up acumulado BigInt; cantidad devuelta q y reintegrable r separadas;
  residuo monetario cero válido sin pagos/caja cero. Cantidades/factores,
  consumos y costo exclusivamente históricos. Anulación revierte recetas;
  devolución de receta no reintegra componentes. Costo desconocido sigue null.
- Mismo método original; efectivo por neto; corrección de no recibido distinta
  de devolución física. Transferencia declarada con referencia, sin banco.
  Caja actual abierta si aplica; corte anterior intacto. Cargos netos y FIFO
  preservan deuda original/abonos y saldo a favor sin reembolso automático.
- `operacion_venta_conciliada`: evidencia preservada exacta + recuperación
  posterior explícita. Consume efecto una vez sin repetir dinero/stock ni
  aumentar cantidades comerciales. Revisión/base comercial actual, vínculo al
  ganador/perdedor y estado de incidencia independiente. Perdedor terminal es
  vínculo auditable, no dependencia que deba terminar accepted.

La preparación es pura y no está registrada en servicios/DI; los contratos de
comandos, lectura y resultados se conservan deliberadamente por alcance de esta
sesión. Los futuros command services deben usar validación autoritativa y
compuerta antes de append, bajo transacción, sin exponer el flag de prueba a UI.

## Fixtures y casos cubiertos

Tres copias idénticas de `v1.json` (Flutter, NestJS y `Fixtures/` del plan),
con SHA-256 `494a26a085fa980dfeeb4e6279c4cb9b1a5007f99f65a0c4170f164ec77252e2` fijado por ambas suites.
54 ajustes: 17 válidos y 37 inválidos, ejecutados en ambos modos. Incluyen
anulación de efectivo neto/transferencia/crédito, no recibido, efectivo tras
corte (reembolso y corrección diferenciados), caja deshabilitada/cerrada,
parciales medidas 33/34/33, incremento monetario cero, destinos mixtos, recetas
(incluido consumo histórico redondeado cero), sin seguimiento/costo desconocido,
y rechazos por sobredevolución, línea ajena, historia incompatible, revisión o
dependencia incorrecta, importe/costo/stock/identidad manipulados, UUID, campos,
rangos, fecha y tipo inválidos. Se comparan refs completas contra golden común.

Seis vectores aritméticos (incluye half-up y producto mayor al entero seguro),
tres FIFO (relocalización de abonos, saldo a favor y reducción excesiva), cinco
conciliaciones (reconocimiento, recuperación explícita, revisión obsoleta,
efecto duplicado y evidencia alterada), más identidad/normalización/compuerta y
base efectiva. **127 pruebas por lenguaje**.

S01 está cubierto a nivel de contrato común. A01–A17/A21–A27/A29 y S04–S08/
S12–S17 tienen vectores o reglas parciales; **no se declaran aceptados como
flujos reales**. La matriz A01–A30/S02–S20 permanece pendiente de sus sesiones
con SQLite/PostgreSQL/HTTP/UI/hardware cuando correspondan.

## Verificación real

Detalle, comandos, plataforma y logs:
[[08 - Roadmap/Anulaciones y devoluciones/Evidencia/sesion-1-2026-10-28/Verificacion|Evidencia de sesión 1]].

| Verificación | Resultado |
| --- | --- |
| Dart analyze final | Limpio, exit 0 |
| Flutter focal final | 127 pasadas, exit 0 |
| Flutter suite global ejecutada | 2865 pasadas, 26 omitidas, 3 fallos previos reproducidos; exit 1 |
| NestJS build final | Correcto, exit 0 |
| TypeScript focal final | 127 pasadas, exit 0 |
| NestJS suite final | 490 pasadas, 224 omitidas (PostgreSQL opt-in), exit 0 |
| Copia limpia Flutter HEAD, dos archivos afectados | 31 pasadas y los mismos 3 fallos; exit 1 |

Los tres fallos previos son el conteo de textos `$109.00` en caja_screen_test
y finder Card ambiguo en las dos variantes de search weighs and accumulates
(grams=false/true). Se reprodujeron exportando HEAD limpio fuera del workspace
con la misma resolución de paquetes y --no-pub. No se tocaron esos flujos/tests.
La suite global Flutter precede a las últimas ampliaciones focalizadas; estas
últimas sí pasan en los dos lenguajes. No hay cambios Drift: no corresponde
build_runner. No se levantó arnés PostgreSQL/HTTP nuevo en sesión 1 ni se probó
hardware. No presentar omisiones como pruebas aprobadas.

## Pendientes y decisiones por concretar

1. Sin contradicción de negocio bloqueante detectada. Las propuestas de recetas,
   liquidación, caja y fechas quedan adoptadas técnicamente según contrato v1;
   cualquier cambio de negocio posterior necesita nueva revisión de contrato y
   fixtures, no atribuirlo a un acuerdo previo del usuario.
2. Sesión 2 debe fijar persistencia de intención estable para recuperación,
   cabecera/líneas, revisión/base comercial, movimientos/orígenes y reducción
   neta sin alterar documentos originales. La atomicidad real está pendiente.
3. Sesiones 7–9 concretarán consumo único de evidencia, overlay oficial/local,
   locks, bases de conciliación, efectos de recuperación y propagación al corte.
   Los validadores puros no reemplazan esas transacciones ni el receptor.
4. Sesión 10 resolverá negociación/capacidad y retiro de compuerta temporal.
   Server_sync debe quedar utilizable offline al cerrar, sin bloqueo permanente
   por modo o conectividad. Nunca promover historial standalone silenciosamente.
5. Los tres fallos previos de caja/pesaje quedan fuera del alcance de sesión 1;
   conservar su evidencia al evaluar regresiones posteriores.

## Siguiente paso exacto: sesión 2

Releer AGENTS, plan revisión 2, este estado y contrato técnico; revisar git status
de ambos proyectos y preservar estos archivos aún sin commit y cambios ajenos.
Implementar **solo esquema/persistencia y lectura conjunta local** de sesión 2:

- Crear cabecera/líneas de ajustes, identidades/unicidad, origen de venta/evento,
  instante/día/offset, motivo/autor/dispositivo, revisión/base comercial,
  cantidades/importes/destinos/liquidación y vínculos a consumos/pago/crédito.
  Usar CommonFields donde corresponda y justificar libros inmutables que no lo
  usen; preparar separación de estado comercial y entrega/incidencia.
- Extender relaciones de inventario/caja y cargo neto/FIFO sin emitir nuevos
  pagos ni alterar originales. Preparar puertos, DAOs, adaptadores y repositorio
  reactivo que combine confirmación y ajustes; registro/DI de lectura/persistencia.
  No implementar todavía handlers de anulación/devolución ni comandos ejecutores.
- Mantener schemaVersion **8**, adaptar detección y _resetDatabaseOnStartup según
  AGENTS. Nunca resetear una base de uso para verificar. Regenerar Drift con
  `dart run build_runner build`; pruebas SQLite **temporal** de constraints,
  unicidad, lectura reactiva, rollback e idempotencia de persistencia. Ejecutar
  `dart analyze` y `flutter test`, separando los fallos previos documentados.
- Mantener UI sin acciones nuevas y compuerta temporal server_sync. No iniciar
  sesiones 3–10, handlers/trasporte NestJS, migraciones PostgreSQL ni UI de ajustes.

Actualizar este estado y evidencia al terminar sesión 2. El plan completo sigue
pendiente hasta sesión 10, incluso si el hito standalone de sesión 6 pasa.
