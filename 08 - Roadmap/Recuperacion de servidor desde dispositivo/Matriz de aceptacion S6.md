---
tipo: matriz_ejecutada
sesion: 6
actualizado: 2026-11-10
estado: fixtures_verificados_con_pendientes_explicitos
---

# Matriz de aceptación S6

Conserva los criterios de [[Aceptacion y mapa S1]], sin redefinirlos por las pruebas existentes. **Aprobado** significa resultado ejecutado con fixtures en el alcance indicado; **fallido** significa ejecución con resultado contrario; **omitido** significa que no se ejecutó ese subcaso; **pendiente** significa que falta evidencia o implementación para cerrar el criterio. Un test parametrizado solo cubre sus parámetros enumerados. Los logs completos contienen nombres, resultados y duración. No sumar cifras de suites que se solapan.

Fuentes ejecutables: [D: destino](../../../pos-nest/src/recovery/recovery.postgres.spec.ts), [I: importación](../../../pos-nest/src/recovery/recovery-import.postgres.spec.ts), [F: fixture comercial](../../../pos-nest/test/support/recovery-commercial-fixture.ts). Las rutas Flutter parten de `/Users/benjamin/Projects/POS/pos_flutter/`; se indican en cada caso. Evidencia D: [43 originales](Evidencia/S6/nest-destino.log), [writer-first nuevo](Evidencia/S6/writer-first.log). I: [64 casos](Evidencia/S6/nest-abc.log). U: [pantalla/volumen final](Evidencia/S6/ui-abc-delivered.log), [métricas y comparaciones](Evidencia/S6/abc-metrics-delivered.json), [worker final](Evidencia/S6/delivered-s6-ui.log). L: [64 Flutter dirigidas](Evidencia/S6/flutter-dirigidas.log).

| ID | Resultado S6 | Prueba concreta / preparación | Evidencia y frontera |
| --- | --- | --- | --- |
| R01 | Aprobado | D `R01/R02: health sequence zero is not empty…` con proyecciones inactivas, eventos rejected y conflictos | D. No usa health como decisión de vacío. |
| R02 | Aprobado | D `R02: standalone references and resolved conflict participants…` y conteos de todas las tablas | D. Refs/participantes bastan aunque health sea cero. |
| R03 | Aprobado | D `R03: exact seed allowed…` unidades exactas, faltantes, alteradas, extra/inactivas | D. No reparación silenciosa. |
| R04 | Aprobado | D `R04: unknown table or physical schema change fails closed` | D. Huella/catálogo desconocido bloquea. |
| R05 | Pendiente parcial | D reserva gana; D nuevo `S6 R05: a previously admitted writer commits first…` mantiene transacción INSERT abierta, observa espera Lock, confirma y exige 409/sin sesión | D + writer-first. Acredita ambos órdenes del gate SQL. **Omitido:** push HTTP válido ya en vuelo ganando a reserva. El HTTP concurrente existente carece de binding válido y no acredita ese subcaso; no se le atribuye por similitud. |
| R06 | Aprobado | D dos Node/procesos y dos inicios simultáneos, mismo y distinto paquete | D. Mismo intento idempotente; propietario único. |
| R07 | Aprobado | D `R05/R07: reservation wins…` DELETE/TRUNCATE en cada tabla, seed, rol runtime y reporte HTTP concurrente | D. Cubre writers SQL ordinarios bajo ese rol; no se ensayó un job productivo externo ni privilegios de operador. |
| R08 | Aprobado | D `R08: disabled, absent, expired, wrong operation and wrong scope…`; renovación en prueba crash | D. Sin secreto almacenado en claro ni liberación de reserva. |
| R09 | Aprobado | `test/data/local/recovery/recovery_destination_inspector_test.dart`, health legacy/capacidad/identidad cambiada; D protocolo incompatible | L + D. Sin fallback a push ni cambio de endpoint. |
| R10 | Aprobado | `recovery_readiness_screen_test.dart`: 2 accesos × 2 modos; `recovery_readiness_test.dart`; `sync_network_gate_test.dart`; bootstrap standalone | L. Red bloqueada antes de construir canal operativo; estado/refs conservados. Los monitores de los accesos usan dobles, no hardware. |
| R11 | Aprobado | `recovery_capture_test.dart`: writer WAL en otro isolate, proyección/checkpoint en un commit, VACUUM y corte inmutable | L. Concurrencia real SQLite; no copia de archivo abierto. |
| R12 | Aprobado | `recovery_migration_test.dart`, `recovery_schema_test.dart`, captura con fechas/contratos incompatibles | L. v8/v9→v10 y rechazo de huella desconocida con conservación. No se cambió Drift en S6. |
| R13 | Aprobado | readiness/capture: pending, failed, intención sin evento, reserva masiva y shared not_required | L. Diagnóstico y respaldo disponibles; publicación bloqueada. |
| R14 | Aprobado | I comercial: rama física perdedora auténtica, conflicto y conciliación; S3 exporta SQLite, cinco corrupciones de sidecars fallan | I + U. Perdedor conservado como evidencia, sin segunda devolución oficial. |
| R15 | Aprobado | I parámetros `events.missing_configuration`, `inventory_movements.missing_movement`, `customer_payments.missing_payment`, `missing-creator` | I. failed_validation y cero negocio operativo; no se acepta clausura por checksum. |
| R16 | Aprobado | capture: full pull 12/preflight 99, checkpoint desconocido null; I procedencia null explícita | L + I. H no implica historia global completa; salto no se diagnostica como pérdida. |
| R17 | Aprobado | D `R17/R18: durable idempotent chunks…`; I validate/finalize repetidos | D + I. Mismos bytes, ack sin duplicar. |
| R18 | Aprobado | D hash/índice/chunk extra; I duplicate identity entre chunks, corrupt-storage y PK repetida | D + I. Rechazo durable sin negocio parcial. |
| R19 | Aprobado | D protocolo/formato/no canónico/límites y oversized body; capture fila >4 MiB y ruta alterada | D + L. Sin truncado ni path libre. |
| R20 | Aprobado | D rollback chunk, SIGKILL/reinicio Node y PostgreSQL; I SIGKILL `recovery_rows` y `validation_trial`; transfer worker start/chunk/validate | D + I y logs hijos. Estado consultable, ack durable y recovering preservado. |
| R21 | Aprobado | I fallo publicación, fallo después de reserva de secuencia y SIGKILL `recovery_dataset_chunks` | I. Rollback negocio/artefacto/recibo, generador no se reduce. |
| R22 | Aprobado | I finalize/respuesta perdida/reinicio/concurrencia; `recovery_transfer_http_worker.dart` fase finalize | I. Mismo recibo; push/pull repetidos en workers sin doble dinero/stock. |
| R23 | Aprobado | D aborto durable; I transfer abort antes de publicar y aborto posterior a completed con nuevas operaciones | D + I. Antes deja vacío; después no borra dataset. |
| R24 | Aprobado | U `_InterruptedBootstrap`: HTTP real recibe lotes 0/1, pierde respuesta del 1, sin ack; reintenta mismo digest, 0 una vez/1 dos veces/ack una vez | U + métricas `C_lost_page_resumed_same_dataset`; además L binding response perdida y caché corrupta. **No acredita acceso instalado de C**, ver O01. |
| R25 | Aprobado | `recovery_source_binding_http_worker.dart`: escribe proveedor DESPUÉS de bajar baseline/durante sustitución y primer pull >H; evento WS posterior | I y [binding final](Evidencia/S6/delivered-source-binding.log). Sin replay ≤H. |
| R26 | Aprobado | commercial worker: venta medida con ajuste 33/costo 17, devolución nueva 34/costo 16, acumulado 67; bases oficiales, consumo original intacto | I. Nuevas entregas/eco repetidos no duplican efectos. |
| R27 | Aprobado | commercial worker: abono transfer 300 sobre cliente/créditos recuperados; saldo inicial 300/final 1100 según historia y conciliación | I + comparación lógica U. Cargos originales y asignación canónica verificados. |
| R28 | Aprobado | F crédito devuelto/conciliado, evidencia preservada y recuperación credit delta -200; I reconstrucción/asignaciones exactas y corrupciones credit_allocations/reducciones | I + U: comparación de cada fila/columna de credit_sales, pagos, allocations, reductions y efectos. No se prueba una importación de cualquier historia no incluida en F. |
| R29 | Aprobado | U ventas nuevas C: receta total 300/consumo-2 y tarifa offer total 450/consumo-1, comandos reales, push 2, pull A/C y reintentos sin efecto adicional | U y métricas; comercial anterior prueba venta normal. No se confunde receta histórica con una nueva venta por receta. |
| R30 | Aprobado | commercial worker: sesión histórica closed conserva expected 250; C abre sesión propia opening 100 y devuelve en ella | I; U compara cajas/movimientos exactamente. No se transfieren permisos por user_id histórico. |
| R31 | Aprobado | I `immutable financial facts preserve negative bank baseline, its frontier…`; commercial worker saldo estimado -1200 y posterior -400 | I + U. Se preserva signo y filtro temporal; no se suman de nuevo ingresos previos a base. |
| R32 | Aprobado | source_binding worker: mutación por tabla poblada, mismo contador/contenido diferente, writer encolado y rollback; source original SHA intacto | I y binding final. Tablas vacías también las recorre el comparador; no se afirma mutación de filas inexistentes. |
| R33 | Aprobado | D HTTP/WS legacy/generación equivocada; commercial worker SyncPushService real con 5 pendientes, compara sobres antes/después | D + I. Pendientes y proyección conservados. |
| R34 | Aprobado | D scope dataset/device/expiry/cursores; I descriptor/binding separados; U device IDs origen/A/C distintos | D + I + U. Token recovery/enrolamiento no concede push operativo. |
| R35 | Pendiente parcial | source_binding_crash_worker SIGKILL antes/después de commit A y proceso nuevo; L ack perdido después de instalar C | I y logs killed/restarted. **Omitido:** SIGKILL durante transacción SQLite de instalación C y reinicio de ese proceso en ese punto; ack perdido no lo sustituye. |
| R36 | Aprobado acotado | U comercial 2.047 eventos/2.001 proveedores y todas sus etapas; captura separada 20.001 eventos/proveedores y fila enorme | [Volumen completo](Evidencia/S6/abc-metrics-delivered.json), [exportación](Evidencia/S6/volume-metrics.json). No máximo de memoria, capacidad/100 GiB ni escala de ventas/FIFO de una tienda real. |
| R37 | Pendiente | No se identificó copia real consistente autorizada ni versión instalada | No ejecutado. Datos reales/productivo no acreditados. |

Recuento R01–R37: **34 aprobados acotados a fixtures, 3 pendientes parciales/no ejecutados (R05, R35, R37), 0 fallidos finales**. Los subcasos omitidos permanecen explícitos dentro de R05/R35. Hay fallos intermedios del arnés conservados y corregidos; no se borran ni se cuentan como aprobados.

## Requisitos operativos adicionales del pedido

| ID | Resultado | Evidencia / pendiente |
| --- | --- | --- |
| O01 | Pendiente técnico esencial | FirstRunSetupScreen solo configura URL/modo; no expone enrolamiento/bootstrap e instalación durable del cliente C. El instalador privado y protocolo sí pasan. No se declara procedimiento completo de instalación real. |
| O02 | Pendiente de entorno/datos | Copia real y versiones instaladas, hardware/energía, TLS real y revisión física/comercial; no hay evidencia para completarlos con fixtures. |
| O03 | Pendiente de aprovisionamiento | `recovery-admin migrate` requiere esquema de negocio previo; los fixtures lo construyen con synchronize dentro del aislamiento. No se verificó provisión desde PostgreSQL sin tablas mediante un instalador operativo. |
| O04 | Aprobado en alcance | [[Guia operativa S6]], script de reproducción con `--check`, informe, matriz, conservación y comandos comprobados individualmente. El envoltorio completo no se ejecutó otra vez. |

Los pendientes O01/R05/R35 impiden declarar cerrada toda la funcionalidad. El núcleo de recuperación y el ensayo A/B/C por arnés se verificaron; la validación de datos reales es otra puerta de cierre. Ver [[Estado y continuidad]].
