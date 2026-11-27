---
tipo: plan_implementacion_servidor
estado: sesion_5_verificada_habilitada_con_compatibilidad
revision: 3
actualizado: 2026-10-29
---

# Modo servidor: bloques de las sesiones 3–5

Actualización de ejecución 2026-10-29: **3A/3B, 4A/4B y 5A/5B verificados**.
Captura pública server_sync habilitada con negociación persistida por endpoint,
conservando operación offline compatible y bloqueo real de incompatibilidad.
S01–S20 y A29/S20 finales acreditados con HTTP real, PostgreSQL aislado y seis
clientes SQLite; UI incluye revisión obsoleta, rechazo y nueva conciliación.
[Evidencia final y límites](Evidencia/sesion-5-2026-10-29/Verificacion.md).
La suite global Flutter conserva tres fallos previos ajenos; no está verde.
El contenido de diseño siguiente conserva el plan y sus criterios históricos.

Parte obligatoria del [[08 - Roadmap/Anulaciones y devoluciones/Plan de implementacion|plan revisión 3]].
El resultado final funciona offline en ambos modos. La sesión 2 completa el
núcleo local; la sesión 3 integra servidor y sincronización, la sesión 4 completa
interfaz/incidencias y la sesión 5 verifica y habilita el alcance completo. Estos son diseños propuestos, no código
implementado ni garantías acreditadas por pruebas.

## Referencias verificadas

Servidor:
`/Users/benjamin/Library/CloudStorage/GoogleDrive-benjamin94833@gmail.com/My Drive/Projects/POS/pos-nest`.
Flutter: `/Users/benjamin/Projects/POS/pos_flutter`.

| Código actual | Cambio previsto |
| --- | --- |
| NestJS `src/sync/venta-event.handler.ts` admite solo venta_confirmada y bloquea por sale_id | Handler específico de ajustes, serialización y validación contra confirmación histórica |
| `src/sync/sync.service.ts` selecciona handlers dentro de transacciones y devuelve estado original en duplicate | Registrar familias nuevas y validar identidad/contenido tanto en duplicate rápido como tras carrera |
| Preflight cruza eventos aceptados con EventRefEntity | Generar refs completas de venta/ajuste/recursos/cuenta/caja desde payload tipado |
| `CustomerCreditProjector` bloquea cuenta antes de venta y reconstruye FIFO | Usar cargos netos sin editar cargo original; preservar orden de locks |
| `CashOperationPayload` reconoce venta, abono y movimiento financiero | Añadir nuevo origen compensatorio con dirección/importe derivados del documento |
| `CashMovementEntity` exige un origen exclusivo de tres clases | Migrar FK, índice y constraint para ajuste; adaptar evidencia de corte |
| Flutter `SalePendingEventValidator.restore` no deshace cobros | Crear tratamiento específico de ajuste e incidencias; no usar limpieza destructiva genérica |

La búsqueda en `src` mostró pull por eventos, sin demostrar un endpoint de
bootstrap por snapshot. Usar replay desde origen para aceptación con cliente
limpio; si se encuentra una ruta real de snapshot al implementar, extenderla y
probarla. No declarar bootstrap soportado por añadir solo entidades.

## Contrato distribuido que se fija en sesión 1

1. Los mismos payloads tipados Dart/TypeScript y fixtures compartidos para
   venta_anulada y devolucion_venta_registrada. Identidades estables de evento,
   operación, documento y movimientos; nunca regenerarlas por timeout.
2. Venta origen, evento de confirmación, revisión de ajustes conocida y evento
   anterior de ajuste. Una venta sin ajustes usa la confirmación como base. La
   versión exacta y base oficial efectiva se verifican en servidor; la cola
   espera dependencias locales antes de enviar el siguiente ajuste.
3. Toda operación afecta una referencia común de venta, además de líneas,
   recursos, cuenta y caja pertinentes. El preflight debe descubrir operaciones
   de otra tablet sobre esa venta antes de push cuando estén disponibles.
4. Cantidades, importes y consumos se validan contra el snapshot original y
   acumulados aceptados. Servidor recalcula con enteros seguros/BigInt, no confía
   en deltas enviados ni usa configuración comercial actual.
5. Base obsoleta genera conflicto incluso si dos parciales caben juntas. No
   fusionar silenciosamente: el operador debe revisar una nueva intención. Este
   criterio evita reinterpretar dinero ya entregado bajo otro acumulado/redondeo.
6. Distinguir pending transitorio de conflict/rejected terminal. Una dependencia
   aún no entregada bloquea/reintenta causalmente; una dependencia definitivamente
   rechazada exige incidencia. Respuesta duplicate incluye estado original y
   compara contenido de negocio, excluyendo únicamente metadatos de transporte.
7. Standalone conserva not_required y cero event_refs persistidas. Server_sync
   guarda pending y refs. Los dos modos declaran/validan LocalEventRef. No subir
   historial standalone ni habilitar procesos remotos en ese modo.

## Sesión 3, bloque A. Migraciones PostgreSQL y receptor NestJS

Releer AGENTS, contratos y estado del repositorio. Crear entidades de documentos,
líneas y regularizaciones necesarias, con identidades/FK/unicidad equivalentes
a SQLite. Ajustar inventario, caja y crédito; índices por venta, evento y fecha.
Usar migración explícita up/down, sin depender de synchronize ni ejecutar contra
base de uso. Probar con datos históricos sin ajustes y datos nuevos aislados.

Registrar handler de ajustes y contratos en AppModule/SyncService. Un solo
EntityManager transaccional debe guardar evento aceptado, refs, proyección de
ajuste, estado derivado, movimientos, cargo neto y asignaciones. La participación
de CashEventHandler debe permanecer dentro de esa transacción.

Respetar orden compartido de bloqueo: cuenta de cliente antes de venta cuando
corresponda, y recursos/saldos por IDs ordenados; integrar el lock de caja según
el envoltorio existente. Auditar también abono, venta, inventario y corte para
evitar orden inverso. Bloquear por venta incluso antes de existir su ajuste.
Releer base y acumulados tras adquirir locks. Constraints son defensa adicional.

Validar pertenencia de documentos/líneas/pagos, identidad de cliente, moneda,
sesión/dispositivo y trazabilidad histórica; usar controles existentes de acceso
sin introducir roles nuevos. Un ACK de ajuste no prueba ejecución bancaria.
Resolver duplicates antes de revalidar una base ya superada, comparando payload.

Verificar S01–S06, S12–S15 con PostgreSQL real y carreras reproducibles. Inyectar
fallos después de escribir cada familia de efectos para acreditar rollback.
Ejecutar `npm run build`, tests focalizados y suite relevante; evitar lint con
--fix sobre cambios ajenos. Punto de verificación 3A: receptor probado sin habilitación pública Flutter;
continuar con 3B dentro de la misma sesión.

## Sesión 3, bloque B. Entrega causal, preflight, pull y ecos en Flutter

Integrar payloads, handler, referencias y revalidador en los registros reales de
la aplicación. Extendidos los contratos de sesión 1, usar resolución efectiva
de secuencia de base aceptada para no enviar la revisión local como oficial.

La cola ordena confirmación → ajuste(s) → cierre de caja que los contiene; exige
apertura de caja y dependencias históricas pertinentes. Un corte creado offline
después del ajuste no puede enviarse antes de resolver ese ajuste. Mantener
pending cuando procede, con backoff existente, sin bucles de reenvío terminal.

Preflight debe incluir impactos sobre venta, recursos, cuenta y caja, respetar
paginación y no confundir su cursor con el de pull completo. ACK/eco actualiza
secuencia y metadatos sin volver a ejecutar efectos. Una tablet receptora aplica
el movimiento en su sesión de origen, no en la caja abierta del receptor.

Al recibir una operación oficial diferente sobre una venta con ajuste local,
mantener ambas identidades y pasar por la política de incidencia de sesión 4.
No aplicar el ganador sobre un saldo ya optimista y después volver a sumar el
perdedor. Separar estado oficial y efectos locales pendientes en la lectura y
reconstruir consistentemente; preservar el libro de evidencia física.

Soportar reinicio, respaldo/restauración y replay en cliente limpio desde pull.
No avanzar cursor ante un tipo desconocido que impediría reconstruir saldos;
detener con incompatibilidad visible. Hasta cerrar sesión 5, habilitar solamente
en arneses aislados. Punto de verificación 3B: S07–S11 y S18–S19 reproducibles; registrar incidencias
y contratos que debe completar la sesión 4.

## Sesión 4, bloque B. Conflictos e incidencias de operaciones ya realizadas

Offline no permite reservar globalmente cantidades: dos tablets pueden devolver
la misma mercancía antes de conocerse. El servidor limita cantidades aceptadas,
pero un rechazo no recupera dinero ni borra mercancía recibida en otra terminal.
El sistema debe mostrar esa diferencia y ofrecer resolución explícita.

Política propuesta para implementar y verificar:

1. Documento local conserva motivo, cantidades, dinero, autor, fecha y evidencia
   de caja; deliveryStatus pasa a conflicto/rechazado con causa y vínculo al
   ganador. Nunca borrar el documento ni emitir otro reembolso automáticamente.
2. Mostrar por separado proyección oficial aceptada y efectos locales pendientes
   o en incidencia. La existencia física y el cajón local no se sobrescriben
   fingiendo que la operación no ocurrió; su diferencia queda identificada. Un
   cliente distinto no incorpora al oficial el evento rechazado como devolución.
3. Suspender nuevas acciones sobre la venta en esa terminal mientras haya una
   incidencia sin resolver. Un corte conserva evidencia de todos los efectos
   realmente registrados. Si su dependencia falla, queda también con atención
   pendiente; no descartar ni publicar un corte incompleto como conciliado.
4. Añadir detalle de incidencia desde ticket/estado de sincronización: venta,
   ganador oficial, operación local, dinero/stock implicados y causa. La resolución
   requiere declaración del operador; refrescar o reintentar no equivale a resolver.
5. Registrar un evento tipado de conciliación vinculado al incidente y revisión
   oficial, con identidad estable, motivo y desglose de diferencias de dinero,
   inventario y crédito. Puede reconocer el exceso como ajuste independiente
   justificado, sin aumentar cantidades devueltas aceptadas más allá de la venta.
   Si hubo recuperación física posterior, documentarla explícitamente, con su
   fecha y caja actual; nunca suponerla ni modificar un corte ya cerrado.
6. La conciliación consume el efecto local conservado una sola vez: al aceptarse
   lo representa oficialmente y retira su superposición pendiente sin mover
   otra vez dinero/mercancía. Las otras tablets aplican el ajuste oficial una vez.
   Repeticiones y ecos no duplican. Un rechazo de conciliación conserva la
   incidencia abierta, con evidencia anterior intacta.

El contrato técnico de conciliación se diseña en sesión 1 y se concreta en las sesiones 3–4:
no cerrar el plan dejando un botón «resolver» sin efecto. Reutilizar los ajustes
existentes solo si admiten origen, atomicidad y trazabilidad suficientes; si no,
crear el contrato específico necesario. No fabricar una venta o abono para
forzar convergencia. Probar además la revisión obsoleta de una conciliación.
Punto de verificación 4B: S16–S17 y propagación de incidencias a dependientes,
con UI funcional, junto al bloque 4A del plan principal.

## Sesión 5, bloque B. Prueba distribuida, compatibilidad y habilitación

Usar NestJS HTTP real, PostgreSQL temporal y dos SQLite independientes A/B.
Registrar versiones, bases aisladas, fixtures y resultados. Cubrir aceptación,
desconexión, reconexión, duplicados tras perder respuesta, carreras entre
devoluciones/anulación, abonos concurrentes, cortes, rechazo y conciliación.
Comparar documentos y proyecciones oficiales, existencias, caja por sesión,
cuentas FIFO, informes, secuencias y pendientes. Con incidencia abierta comparar
también diferencia local explícita, sin exigir igualdad falsa de saldo físico.

Restaurar con operaciones pendientes, abrir cliente vacío y reconstruir desde
pull paginado. Verificar versión antigua de servidor/cliente: estrategia de
compatibilidad/capacidad antes de habilitar, sin enviar tipos no soportados ni
perderlos por cursor. Reutilizar mecanismo existente si lo hay; no inventar que
health ya anuncia capacidades. Si no existe, implementar negociación mínima
versionada. Con servidor incompatible, bloquear la función con causa clara;
con servidor compatible y sin red, conservar la operación offline según la
capacidad compatible previamente conocida por la instalación.

Al completar A01–A30/S01–S20, habilitar las acciones en server_sync y verificar
de nuevo desde UI que guardan pending/refs, luego aceptadas. Confirmar standalone
not_required sin refs ni red, sin transformar historial al cambiar de modo.
Ejecutar `dart analyze`, `flutter test`, `npm run build` y suites backend con
integración PostgreSQL según configuración real. Registrar resultados completos,
fallos previos y límites físicos. No desplegar ni tocar base de uso como parte
de esta planificación. La revisión 3 cierra solo con ambos modos verificados.
