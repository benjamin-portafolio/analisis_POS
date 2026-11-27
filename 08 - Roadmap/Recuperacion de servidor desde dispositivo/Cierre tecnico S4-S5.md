---
tipo: cierre_tecnico
sesiones: [4, 5]
actualizado: 2026-11-10
---

# Cierre técnico S4–S5

Este documento registra la continuación del alcance completo, posterior a
[[Auditoria S4-S5]]. La evidencia final y los resultados exactos están en
`Evidencia/Continuacion-S4-S5/README.md`. Las verificaciones anteriores parciales
se conservan como historia; no son el fundamento de este cierre.

## Auditoría y correcciones

Se contrastaron los contratos confirmados S1–S3, inventario, matriz, plan, guía,
verificaciones S1–S5 y cambios locales de ambos repositorios. S4 solo cubría parte
del negocio y S5 solo preparación; S5 no había resuelto la dependencia comercial.
No se tomó una regresión global verde como prueba de las familias ausentes.

El receptor ahora valida todas las entidades del esquema lógico acordado y los
sidecars de evidencia, con columnas cerradas, contratos tipados, conteos, hashes,
identidades, versiones, dependencias y comprobación inversa de completitud. Los
validadores de catálogo, ventas, inventario, finanzas, caja y conciliación comparan
las proyecciones recibidas con la evidencia original. No invocan handlers para
reconstruir proyecciones históricas. Se extrajeron parsers puros compartidos de
categoría/configuración histórica de venta para evitar reglas divergentes.

La publicación inserta directamente el conjunto validado en orden FK. Solo se
reconstruye lo derivable: referencias canónicas y FIFO/asignaciones, cuyo resultado
se compara exactamente con el paquete. Se conservan event_id, evidencia original,
versiones e identidades. Las secuencias nuevas quedan por encima de H; un fallo de
reserva puede dejar huecos, nunca reducir un generador. Negocio, dataset,
generación, artefacto bootstrap y recibo se publican en la misma transacción.

Comprobaciones comerciales incorporadas:

- Catálogo y bajas, orden/cambios colaterales de categorías, variantes históricas,
  recetas, ofertas, precios, configuración original, cotizaciones y memoria de
  proveedores; no se confunde catálogo actual con el usado en una venta pasada.
- Ventas/líneas/pagos, créditos, abonos, notas, FIFO/asignaciones y saldo a favor,
  con enteros exactos; nada de tolerancias por coma flotante.
- Ajustes encadenados y revisión/base original, acumulados, cantidades, importes,
  costos, redondeo repartido y reposición. El comando nuevo Flutter obtiene la
  base oficial efectiva antes de crear un ajuste sobre una venta recuperada.
- Inventario/libro/saldos/versiones, procedencia de último evento y efectos físicos
  de ramas perdedoras resueltas; dependencias sin origen acreditable bloquean.
- Conciliaciones: rama perdedora/ganadora, ancestros, identidad/revisión/base,
  decisión justificada y efecto canónico único. Documentos perdedores e incidentes
  originales permanecen en sidecars; no se promueven a documentos oficiales.
- Caja: aperturas y propiedad del dispositivo, sesiones no solapadas, movimientos,
  efectos conciliados, snapshot congelado del cierre y saldo exacto. Se conserva
  también una base bancaria negativa y la frontera temporal de sus movimientos.

Un recorrido físico real detectó que el diagnóstico S3 rechazaba un diario de
intención original cuyo evento perdedor ya tenía conciliación oficial. Se corrigió
para admitir únicamente la intención idéntica al evento original y una resolución
acreditada; sin evento conserva el diagnóstico missing_event. No se inventa una
intención ni se borra el diario. Las bajas standalone de inventario no admitidas por
V1 server_sync se rechazan explícitamente.

El primer ensayo de WebSocket después de vincular descubrió desbordamiento del
timer Node para bindings de treinta días: desconectaba inmediatamente. El timer
ahora se rearma en intervalos representables hasta la expiración real; se probó con
reloj simulado y conexión real desde Flutter.

## Bootstrap y operaciones posteriores

El instalador inverso Flutter crea una base privada v10 completa, con familias
comerciales, referencias y sidecars, sin replay. Verifica descriptor/chunks,
orden/conteos, huella, FK, integridad, dependencias, FIFO e inventario antes de
aceptarla. La caché privada se identifica por digest y comprueba cada chunk;
reintentar descarga o respuesta de instalación perdida reutiliza el mismo dataset
íntegro, sin mezclar páginas vivas.

El fixture comercial se creó **como historia nueva** mediante comandos/handlers
normales del servidor, antes del rescate. Luego se exportó y vació exclusivamente
el destino fixture. No se repararon los antecedentes incompletos de S1/S3 con
hechos inventados. La recuperación consume base inicial y evidencia.

El cliente vacío instala H, comprueba importes/identidades y realiza venta,
abono, ajuste medido, entrada de inventario y apertura propia de caja. Push,
pull y eco repetidos no duplican efectos. En particular el ajuste medido reparte
33 + 34 = 67 y costos 17 + 16, conserva el primer ajuste original y usa base oficial.
El saldo bancario negativo inicial y sus fronteras se verifican antes y después.

Dos clientes generan después una devolución ganadora y una intención física
perdedora auténtica. El perdedor recibe conflicto, crea incidente, concilia con
el comando real y sincroniza. Su SQLite vuelve a pasar S3, se exporta, se valida
y se publica en otro rescate aislado. También se corrompen deliberadamente cinco
sidecars de ese paquete y se exige failed_validation sin negocio publicado.

## S5: transferencia y vinculación

Ambos accesos llevan a la pantalla compartida sin resetear setupCompleted.
Standalone conserva diagnóstico local y la prohibición de red/paquete remoto.
La pantalla muestra corte/digest, alcance/exclusiones, destino comprobado,
confirmación explícita para publicar, progreso, error, recibo y vinculación separada.
El endpoint/credencial de recuperación no reemplaza los operativos.

El diario privado se escribe antes de iniciar remotamente. Cada reanudación consulta
el estado y páginas recibidas del mismo intento; no adivina si una respuesta perdida
confirmó. Reabre proceso/cliente tras perder respuesta de start, chunk, validate y
finalize. Conserva el corte preparado, permite renovar credencial y consultar el
recibo. Archivar exige estado terminal y conserva bytes, paquete y snapshot;
reabrir no crea identidad/paquete nuevos. Un diario histórico ilegible no bloquea
la consulta del intento actual. Abortar antes de publicación deja destino vacío;
solicitar aborto después de completed devuelve/consulta el recibo sin borrar datos.

Vincular exige recibo, paquete, digest y corte coincidentes, confirmación y token
separado de enrolamiento. Descarga una base nueva y obtiene binding antes de tocar
el origen. Verifica TODOS los datos persistidos: revisión, identidad, filas/valores
de cada tabla v10, diarios excluidos y sqlite_sequence. Compara contenido lógico
exacto, pues reabrir/VACUUM puede cambiar páginas SQLite sin cambiar sus datos.
También detecta contenido diferente con contador restaurado al mismo valor.

La comprobación final y copia se ejecutan bajo exclusión del executor y lock de
escritura SQLite, con segunda comprobación dentro de transacción. Un lector en otra
conexión solo ve el estado anterior confirmado o el nuevo; nunca la copia parcial.
Writers antiguos encolados fallan al salir, porque la conexión queda query_only
hasta reiniciar los servicios. Se conserva el snapshot original inmutable.

Un diario durable permite distinguir caída antes del commit (origen intacto) y
después del commit pero antes de publicar la configuración operativa (repara la
configuración a la nueva identidad). Repetir el mismo recibo no reemplaza una base
ya vinculada ni resetea sus nuevas operaciones. No se reutiliza el cursor de la
generación anterior: se instala H del nuevo dataset.

El binding operativo se guarda aparte del token recovery. Guards HTTP y socket
comprueban endpoint, protocolo, servidor, generación y dispositivo. En needs_pull
solo health/pull están habilitados y la pantalla de activación bloquea negocio.
Un primer pull completo >H activa el runtime; un fallo mantiene la compuerta.
Se prueba un evento creado DURANTE la sustitución después de descargar baseline,
su pull inicial, notificación WS posterior, otro pull y una nueva entrada de
inventario con push/pull idempotentes. Clientes legados o de generación antigua
son rechazados conservando exactamente sus pendientes.

## Matriz de aceptación hasta S5

La tabla original [[Aceptacion y mapa S1]] conserva el enunciado de R01–R37.
La cobertura ejecutada se distribuye así; las suites se solapan, no se suman.

| Casos | Evidencia ejecutable / condición verificada |
| --- | --- |
| R01–R08 | recovery.postgres.spec.ts y regresión S2: vacío real/semillas/catálogo, locks, propietarios, autorización y escritores laterales. |
| R09–R10 | recovery_destination_inspector_test, recovery_readiness_screen_test, contratos/compuerta y regresión de modos: sin fallback ni red standalone. |
| R11–R13 | recovery_capture/interruption/migration/readiness tests: WAL, copia, DDL, contratos, pendientes/diarios y conservación. |
| R14–R16 | commercial baseline + roundtrip físico y negativos: procedencia, configuración/dependencias, H/cobertura sin fabricar historia. |
| R17–R23 | recovery-import.postgres: duplicados/corrupción, SIGKILL y restart Node/PG, rollback, setval, finalize concurrente/idempotente, respuestas perdidas y ambos abortos. |
| R24–R25 | baseline_bootstrap_test, commercial/source_binding_http_worker: caché/reintento verificado, dataset inmutable y pull de evento posterior creado mientras se instala. |
| R26–R31 | commercial_http_worker: ajustes medidos, FIFO/abonos/notas/conciliación, venta/receta, caja propia/cierre histórico y banco negativo/frontera; publicación de su exportación real. |
| R32 | source_binding_http_worker: cambios en cada tabla poblada y contenido distinto con mismo contador bloquean, original conservado; exclusión final/copia y writer encolado. Comparador recorre todas las tablas, también vacías. |
| R33–R34 | rechazo real HTTP/WS y SyncPushService legacy/generación ajena con pendientes intactos; enrolamiento distinto del binding operativo. |
| R35 | source_binding_crash_worker: SIGKILL real antes/después de commit y proceso nuevo; diario/identidad/H coherentes. |
| R36 | Medición histórica S3 de 20001 eventos/proveedores y límites de fila/streaming; no ensayo de capacidad máxima/hardware (S6). |
| R37 | **No ejecutado: S6**, copia real instalada/operación productiva fuera del encargo. |

## Migraciones, conservación y límites

No se añade migración en esta continuación. Se usan las explícitas
1794096000000-CreateRecoveryProtocol y 1794182400000-CreateRecoveryDataset ya
existentes; synchronize/migrationsRun permanecen false. Flutter sigue v10, sin
cambio de tablas ni DDL; build_runner y migraciones/conservación se verifican.
El inventario SHA y los patches son del **delta contra la preimagen de esta
continuación**, separado del trabajo previo sin commit. No se borran archivos
iniciales, no hay commits ni despliegues.

Todo se ejecuta con fixtures/copias privadas y PostgreSQL loopback aislado. Los
logs de fallos intermedios y sus reparaciones se conservan. No se modificó el
origen productivo, no se promovieron eventos originales a pending y no se cambió
el contrato standalone/server_sync.

No se ejecutó S6. No se acredita rescate productivo, copia real instalada, TLS real,
corte eléctrico de hardware, rendimiento máximo/100 GiB ni guía operativa S6.
Las pruebas de SIGKILL y reinicio son de procesos y cluster fixture, no evidencia
de pérdida eléctrica física. Las omisiones de integración por falta de entornos
específicos se declaran; el arnés comercial dedicado usa HTTP/PG/SQLite reales.
