---
tipo: evidencia_verificacion
estado: s4_ampliada_parcial_s5_parcial
actualizado: 2026-11-09
---

> Registro histórico de la auditoría parcial anterior. El estado vigente es
> [[Cierre tecnico S4-S5]]: se completó el trabajo comercial y la vinculación
> mediante continuación con pruebas reales aisladas. S6 no iniciada.


# Auditoría y correcciones S4–S5

**El encargo hasta S5 no está completo. S4 y S5 siguen parciales.** Esta auditoría
no cambia el alcance aprobado ni convierte las dependencias comerciales en una
decisión pendiente de producto. No hay impedimento externo identificado para
implementar esas dependencias: lo pendiente sigue siendo trabajo técnico.
No se ejecutó S6 ni se acredita recuperación productiva.

## Contraste de partida

Se leyeron AGENTS de las tres raíces y los documentos del directorio: plan, guía,
continuidad, contratos S1/S2/S3, inventario, matriz, viabilidad/verificaciones y
README de evidencia. Se inspeccionaron árboles locales, migraciones, validación,
publicación, bootstrap, accesos S5 y arneses. S5 **no resolvió** las familias
comerciales de S4: seguían los rechazos y `commercial_recovery_complete=false`.
Había cambios ajenos y entregas S2–S5 sin commit. Se capturaron sus hashes antes
de editar (`Evidencia/Auditoria-S4-S5/estado-inicial.json`).

## Defectos corregidos y capacidades nuevas

1. **Completitud inversa ausente.** Un paquete canónico podía omitir entero el
   chunk de proveedores/clientes conservando su evento de alta. Ahora cada alta
   oficial de esas familias exige su proyección y creador exactos. Cada evento
   importado exige su fila de procedencia. Pruebas negativas quitan el chunk
   completo y recalculan manifest/digests: no dependen de corrupción de transporte.
2. **Inventario independiente.** Se amplía S4 a `inventory_items`,
   `inventory_movements` e `inventory_balances`: identidad/unidad/origen, altas,
   renombres/bajas, bases/versiones, entradas, ajustes manuales y reversiones.
   Cada movimiento debe corresponder exactamente al payload, evento, recurso,
   delta, costo nullable, fecha, secuencia y reversión. Se comprueban las dos
   direcciones de completitud, reversión única/opuesta del mismo recurso y
   versiones/procedencia de ambos saldos. Cantidades exactas mediante BigInt/PG.
   Se valida historia por páginas de 500, sin cargar todo el historial del recurso.
   No se inventa saldo inicial ni se ejecutan handlers para importar.
3. **Hechos financieros inmutables.** Se amplía a `financial_categories`,
   `financial_entries`, `customer_payments` y `account_balance_baselines` sin
   binding de caja. Se comparan todos los campos comerciales con parsers
   existentes; creador/último evento/versiones, identidad, categoría histórica,
   cliente y orden causal se contrastan en servidor. Saldo bancario negativo y
   frontera `as_of_ms` se conservan. No se reduce la deuda ni se inventa crédito.
4. **Referencias incompletas para las nuevas familias.** Registro puro común
   para validar/reconstruir el conjunto semántico y los UUIDv5. Incluye recurso,
   unidad, movimiento, cuenta/cliente, categoría financiera y slot bancario.
   Se rechazan referencias extra o alteradas. El conjunto se publica con negocio,
   artefacto y recibo dentro de la misma transacción existente.
5. **Bootstrap inverso ampliado.** Flutter instala las siete tablas adicionales
   en SQLite staging nuevo. PK/conteos/digests por tabla, tipos y mapeos explícitos,
   dependencias, procedencia, libro/saldos de inventario, FK diferidas dentro del
   commit y huella final. No se llama a handlers para cargar historia. Se
   conserva checkpoint H y el binding nuevo fuera de la base.
6. **Compatibilidad de evidencia legada.** La igualdad obligatoria con `toJson`
   descartaba representaciones admitidas por parsers: origen explícitamente null
   y defaults ausentes. Se conserva el payload original validado y se contrasta
   su forma cerrada, permitiendo únicamente los null opcionales documentados;
   no se aceptan campos desconocidos ni siquiera con null. El filtro S3 de
   Flutter recibe la misma corrección y comprueba longitudes de arrays.
7. **Carrera en operaciones financieras posteriores.** La regresión PG encontró
   que dos pushes del mismo registro podían entrar antes del commit y guardar
   un conflicto sobre el evento aceptado (`createdAtServer` indefinido). El
   registro financiero ahora usa el lock transaccional de event_id y relee el
   resultado antes del handler. La prueba existente se amplió a ocho requests:
   un accepted, siete duplicate, evento original synced/payload/fecha intactos.

La publicación sigue sin replay: las inserciones de negocio son desde staging,
seguidas de validación. Las operaciones nuevas de los arneses sí usan comandos,
handlers y push/pull normales. `setval`, bloqueo durable, aborto pospublicación,
generación y recibo mantienen el protocolo existente. Sin nuevas migraciones ni
cambios Drift; no correspondía build_runner. No se aplicaron migraciones fuera
de las bases fixture.

## Fixtures y recorridos ejecutados

Se construyen dos historias **sintéticas nuevas**, con cada hecho original
explícito. No se repararon los harness incompletos S1/S3 ni se añadieron antecedentes
a una captura existente. El test construye las filas wire y evidencia conocidas;
no equivale a exportar una copia comercial instalada con todos sus comandos.

- Inventario: alta con +10, entrada +5, renombre, reversión -5. Corte: saldo 10,
  versión recurso 4, versión saldo 3 y tres movimientos. PostgreSQL publica sin
  aplicar hechos; Flutter vacío descarga por HTTP e instala esos mismos valores.
  Comando real de entrada +7 sobre el recurso recuperado → push aceptado >99 →
  push repetido duplicate → pull/eco: saldo 17, cuatro movimientos, versión 5.
- Finanzas: cliente, categoría de gasto, saldo bancario -1000 a `as_of_ms=1000`,
  abono transfer 200 posterior a esa frontera y gasto transfer 300 anterior.
  Flutter vacío instala el conjunto, crea otro abono real de 300 sobre el cliente
  recuperado y sincroniza con envío repetido. Se conservan dos abonos por 500,
  saldo declarado -1000 y gasto original. **No acredita crédito/FIFO**: el fixture
  no contiene cargos. Tampoco acredita el reporte bancario integral.
- Se conserva el recorrido previo de proveedor recuperado y edición posterior.
- Negativos: omitir proyección/procedencia completas, movimiento/saldo/categoría/
  abono/gasto ausentes, cantidades, bases/versiones, identidad/origen, signo de
  baseline, clasificación y payload desconocido. No hay negocio ni dataset
  parcialmente publicados tras rechazo.
- Se repiten los ensayos anteriores S4 de corrupción, duplicados, concurrencia,
  SIGKILL, reinicios Node/PG, respuesta perdida, fallos de publicación/setval y
  aborto previo/posterior. Esas inyecciones usan el fixture de proveedor; no se
  presentan como caídas ejecutadas sobre todos los nuevos conjuntos comerciales.

## Frontera que continúa abierta

El código conserva `commercial_recovery_complete=false`. La lista anunciada
`validated_entities` se deriva de las tablas realmente validadas. Se rechazan
familias sin validador antes de activar; no se omiten sus filas.

Faltan catálogo completo (categorías/productos/variantes/recetas/relaciones,
memorias/descartes), ventas/líneas/pagos, cargos/reducciones/FIFO/asignaciones,
ajustes/remanentes, conciliaciones/sidecars, cajas/cierres y comparaciones
integrales de saldos. `cash` no null en las nuevas familias monetarias bloquea
con `unsupported_cash_validation`. Inventario ligado a ventas/conciliaciones
continúa bloqueado por esas dependencias. Las columnas wire existentes no son
prueba de implementación. No se acreditan venta ni ajuste nuevos sobre baseline.

S5 conserva únicamente accesos/diagnóstico/comprobación de destino de su entrega
anterior. Faltan transferencia, journal durable/reanudación/consulta de intento en
UI, confirmaciones funcionales de publicación/vínculo, instalación/reemplazo
recuperable del origen, exclusión de comandos/appliers entre comprobación final y
reemplazo, binding/configuración operativa coherentes, headers en transportes y
primera sincronización >H. No se habilitaron por haber ampliado un subconjunto S4.
Los clientes incompatibles siguen rechazados por backend; no se modificaron
pendientes ni entregas de ningún origen productivo.

## Verificación y conservación

Resultados, comandos, logs intermedios y huellas de esta auditoría:
`Evidencia/Auditoria-S4-S5/README.md`. No sumar corridas solapadas. La suite global
Flutter tuvo cuatro timeouts y errores secundarios tras sus teardowns; se conserva
como fallida. La repetición dirigida de esos archivos pasó sin cambiar sus
assertions ni límites de tiempo. No se atribuye causalidad a carga/suspensión sin
prueba. La primera regresión PG también falló, por la carrera financiera descrita,
y se repitió completa tras corregirla.

Se conservaron bytes de los archivos previos no editados; hashes inicial/final y
lista de cambios intencionales en evidencia. No se restauraron archivos ajenos,
no se creó commit, no se desplegó ni se abrió una base del usuario. Únicamente
PG fixture loopback:55484 y SQLite/directorios temporales nuevos. El clúster se
conserva y se detiene al finalizar los ensayos.

## Archivos de código de esta auditoría

Raíz `/Users/benjamin/Projects/POS/pos_flutter`:

- `lib/application/recovery/recovery_event_contract.dart`.
- `lib/data/local/recovery/sqlite_baseline_bootstrap_installer.dart`.
- `test/data/local/recovery/recovery_event_contract_test.dart`.
- `test/support/baseline_bootstrap_http_worker.dart`.

Raíz `/Users/benjamin/Library/CloudStorage/GoogleDrive-benjamin94833@gmail.com/My Drive/Projects/POS/pos-nest`:

- `src/recovery/recovery-event-references.ts`.
- `src/recovery/recovery-financial-validation.ts`.
- `src/recovery/recovery-import.postgres.spec.ts`.
- `src/recovery/recovery-inventory-validation.ts`.
- `src/recovery/recovery-logical-schema.ts`.
- `src/recovery/recovery-payload-shape.spec.ts`.
- `src/recovery/recovery-payload-shape.ts`.
- `src/recovery/recovery-publication.service.ts`.
- `src/recovery/recovery-session.service.ts`.
- `src/recovery/recovery-validation.service.ts`.
- `src/sync/financial-events.postgres.spec.ts`.
- `src/sync/sync.service.ts`.

