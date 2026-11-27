---
tipo: informe_ensayo
sesion: 6
actualizado: 2026-11-10
estado: ensayo_aislado_verificado_cierre_operativo_incompleto
---

# Informe del ensayo A/B/C — S6

**El núcleo pasó el ensayo A/B/C aislado, incluida la pantalla real de recuperación de A, HTTP/PostgreSQL/SQLite y operaciones posteriores. La funcionalidad operativa completa no queda cerrada:** faltan el acceso de alta/instalación de C en la app y dos subcasos exactos de aceptación (R05/R35). Tampoco hay copia real autorizada para acreditar recuperación productiva. La [[Matriz de aceptacion S6]] separa esos pendientes de las verificaciones aprobadas; la [[Guia operativa S6]] contiene procedimiento reproducible y límites.

## Contraste real de S1–S5 antes del ensayo

Se leyeron AGENTS de las tres raíces y ancestros existentes, plan, guía/continuidad, contratos S1/S2/S3, inventario, matriz, verificaciones S1–S5, auditoría y cierre técnico/README de continuación. Los documentos anteriores que declaraban S4/S5 parciales son fotografías históricas; el último cierre es el del 10 de noviembre. Se contrastó con fuentes/tests locales, capacidades actuales, migraciones y composición DI/UI.

La preimagen S6 registra HEAD, estado y SHA-256 de 1.345 archivos Flutter y 281 NestJS, excluyendo artefactos Android de build. Ambos árboles ya contenían cambios ajenos y la recuperación sin commit. S6 no los limpió, reseteó ni atribuyó como propios.

El código implementa recepción durable, validación comercial, publicación atómica, bootstrap, vinculación de A y guards generacionales. Se ejecutaron nuevamente las suites determinantes: 43 destino/contratos, 64 importación comercial y 64 Flutter dirigidas. No se tomó el resumen histórico como prueba del árbol actual ni se repitió la suite global sin una duda que lo justificase.

Hallazgos previos o de revisión que limitan el cierre:

1. C tiene servicio/instalador/protocolo reales, pero no un recorrido de enrolamiento desde configuración inicial ni promoción de ese resultado privado a la instalación operativa por esa pantalla. Guardar la URL no hace bootstrap. Se registra como trabajo técnico pendiente O01, sin ocultarlo detrás del worker.
2. La prueba HTTP concurrente de S2 usa requests sin binding válido. Verifica rechazo/reserva, pero no un push válido previo ganando. Se añadió un writer SQL real admitido primero, con espera de lock observada; el subcaso HTTP exacto R05 sigue pendiente.
3. Las caídas SQLite A estaban cubiertas por SIGKILL antes/después de commit. Para C había ack perdido/reintento y validación atómica, pero no SIGKILL dentro de su transacción de instalación. R35 conserva ese pendiente.
4. El arranque no crea esquema de negocio; `recovery-admin migrate` solo aplica DDL de recuperación. El ensayo construye el esquema fixture de forma explícita, sin convertir synchronize en instrucción productiva.
5. No se identificó una copia real consistente y autorizada ni una versión instalada. Se solicitó su disponibilidad sin detener las verificaciones independientes. R37 queda pendiente; no se buscó ni abrió una base productiva por conjetura.

## Preparación y aislamiento

B utiliza PostgreSQL 18.4 real, cluster `/tmp/pos-recovery-s4-pg`, puerto 55484, base `pos_nest_test_recovery_s4`, rol fixture administrador y runtime separado no propietario `recovery_s4_runtime`. La suite comprueba `current_database` y `data_directory` antes de DROP SCHEMA del fixture. HTTP usa puerto efímero en 127.0.0.1 y AppModule real. S2 usa su cluster exclusivo `/tmp/pos-recovery-s2-pg`, puerto 55482/base dedicada. Se verificaron identidades y ambos se detuvieron al terminar.

No se cargó `.env` productivo, no hubo despliegue ni migración sobre instalaciones ajenas. Las credenciales del ensayo son sintéticas y los archivos privados no se copian a evidencia. El puente administrativo nuevo se crea solo en el test, en loopback, y no es una ruta de AppModule.

A es una **copia SQLite de fixture comercial admisible**, con historia original creada primero por servicios/handlers normales. El fixture incluye catálogo/precios/ofertas/receta, cliente/proveedor, ventas normales/medidas/crédito, pagos/abonos, inventario, ajustes, ramas físicas conciliadas, caja cerrada, banco negativo y movimientos a ambos lados de la frontera. El primer cliente de preparación hace operaciones y una conciliación auténtica, exporta S3 y preserva el corte; esa copia se usa como A del ensayo S6. No se repara historia productiva ni se cambian eventos del origen a pending.

En la corrida de volumen se agregan 2.000 proveedores **como historia nueva de fixture mediante SyncService**, antes de construir la base de A. No se inventan eventos para completar un rescate incompleto. B se restablece vacío exclusivamente dentro del fixture antes del recorrido A→B. C comienza con un directorio SQLite privado nuevo y recibe su propio enrolamiento/device_id.

Herramientas: Flutter 3.41.6, Dart 3.11.4, Node 26.0.0, npm 11.12.1, macOS 27.2 arm64. Versiones y huellas exactas en `Evidencia/S6/entorno.json`, `estado-inicial.json` y `conservacion.json`.

## Recorrido ejecutado y comparación

`test/support/recovery_s6_ui_worker.dart` ejecuta el widget de producción `RecoveryReadinessScreen`, sin sustituir su servicio, snapshot, inspector, transporte o binder. Pulsa diagnóstico, prepara paquete desde la copia, recibe grant del operador fixture, comprueba identidad/vacío de B, transfiere/valida, exige checkbox antes de publicar, consulta completed, usa un enrolamiento separado y vincula A. El callback global de reinicio se sustituye por cierre de la conexión y reapertura de la base fixture: no se afirma probar una app instalada ni la reconstrucción completa de su DI.

La copia original tiene SHA-256 idéntico al final. El nuevo A y C tienen device_id distintos entre sí y del emisor anterior; dataset/generación/H coinciden con B. Se instala needs_pull y se ejecuta el primer pull antes de habilitar operaciones de prueba. Se conserva el snapshot original.

C descarga descriptor/chunks inmutables reales. Se interrumpe de forma controlada después de obtener por HTTP la respuesta del lote 1: no se confirma instalación/binding. Al reintentar, lote 0 se descarga una sola vez, lote 1 dos veces y hay un solo ack de instalación. Se mantienen dataset/digest; no se mezclan páginas de negocio vivo.

Se comparan dos fronteras independientes:

- **Corte original de A → C:** cada fila y columna lógica de las entidades del contrato, excepto tres metadatos con transformación declarada: event_refs reconstruidas canónicamente, orden observado SQLite en event_provenance y projection_provenance de normalización física. Esas tres entidades son comprobadas por validadores/descriptor; no se anuncia igualdad de sus bytes con el origen.
- **A ya vinculada → C recién instalado:** todas las columnas/filas ordenadas de las 38 tablas de `recoveryRevisionTables`, salvo sync_checkpoints, comparadas exactamente. El checkpoint nuevo H e identidad se verifican por el instalador/primer pull. La tabla técnica recovery_local_state no es negocio ni pertenece a esa lista.

Fotografía de volumen al instalar: **2.047 eventos, 2.001 proveedores, 6 ventas/6 líneas, 4 pagos directos, 2 créditos, 2 abonos, 1 asignación FIFO, 4 recursos/saldos, 14 movimientos de inventario, 2 cajas, 4 movimientos de caja y 12 efectos de conciliación**. Hay 6 ajustes físicos en SQLite; lógicamente 5 oficiales y 1 documento perdedor en evidencia, con sus líneas/reducciones separadas. No se presenta esa diferencia de clasificación como una pérdida. Todas las cantidades por entidad e identidades están en `abc-metrics-delivered.json`.

La validación PostgreSQL contrasta materialización con filas lógicas y derivados bajo una transacción de ensayo que revierte; finalize publica una sola vez negocio/dataset/bootstrap/recibo sin replay histórico. Las pruebas negativas comerciales alteran importes/configuración/dependencias/FIFO/saldos/sidecars y exigen failed_validation con cero negocio operativo.

## Operaciones posteriores y convergencia

A y C completan primer pull y se desconectan mediante la compuerta de admisión. Cada uno crea por comando normal una entrada pendiente sobre **un recurso recuperado distinto** (+2 en A, +3 en C). Se comprueba que ambos tienen un pendiente y red bloqueada; se reconectan, hacen push/pull y repiten entrega/pull. Ambos convergen a los mismos libros/saldos, sin pendientes ni entradas duplicadas. Todas las filas de las tablas monetarias permanecen exactamente iguales durante esa fase de inventario.

Después C crea dos ventas nuevas con comandos reales: receta **300 centavos / consumo -2**, y tarifa oferta **450 centavos / consumo -1**. B acepta dos eventos, A/C convergen en ventas/pagos/libros/saldos y reintentos no añaden filas ni efectos. Las operaciones se realizan sobre configuración/evidencia recuperada, no un catálogo resembrado nuevo.

El worker comercial anterior ejecutado por la misma integración acredita además abono transfer 300, devolución medida posterior de 34 sobre ajuste previo 33, costos 17/16, apertura de caja propia y conciliación de una rama perdedora auténtica. Preserva original/confirmación/consumo, caja histórica expected 250, saldo cliente y banco negativo. Otro worker escribe un evento remoto durante sustitución de A; se recibe por primer pull >H y se comprueba WS real con una operación posterior.

El primer intento del nuevo escenario enviaba desde C un cambio sobre el mismo recurso usando una base anterior a la operación de A. El servidor no lo aceptó como synced; la expectativa de aceptación era errónea. El recorrido de convergencia usa recursos distintos para comprobar desconexión/reconexión sin presuponer mezcla automática de bases obsoletas. Los conflictos comerciales y su conciliación se ensayan de manera explícita en el worker comercial; no se borraron pendientes para hacer pasar el caso.

## Interrupciones, negativos y modos

Se ejecutaron staging/validación/publicación con SIGKILL y reinicios de Node/PostgreSQL; rollback después de reserva de secuencia; respuestas perdidas en start/chunk/validate/finalize; aborto antes y después de completed; token ausente/TTL/scope inválido; paquetes corruptos, duplicados, incompatibles y dependencias ausentes. La lista exacta por caso está en la matriz, sin atribuir SIGKILL de C por analogía con A.

Al vincular A se mutan todas las tablas pobladas y se restaura el contador con contenido distinto: se bloquea y conserva el origen. Un writer antiguo encolado queda rechazado después del reemplazo. Clientes legacy/generación anterior hacen push real con pendientes; el rechazo conserva sus sobres y proyecciones. Standalone conserva not_required/sin refs y no abre los canales de sincronización. Los tests de accesos usan dobles de monitor; los transportes/gates y datos locales tienen sus verificaciones propias.

Con volumen mayor el test de lector externo encontró SQLITE_BUSY durante el reemplazo en SQLite rollback-journal: la escritura puede volcar páginas y tomar EXCLUSIVE antes del commit. Se corrigió **la expectativa del test**, admitiendo solo código 5 como bloqueo seguro; no se acepta ningún otro error ni se elimina la comparación exacta posterior. No se cambió el producto para prometer lecturas concurrentes que SQLite no ofrece en ese modo. Los logs de fallo y posteriores permanecen.

## Medición y límites

Los valores definitivos de la corrida completa están en [abc-metrics-delivered.json](Evidencia/S6/abc-metrics-delivered.json); son observaciones únicas bajo las condiciones anteriores, no un benchmark general.

| Medida | Comercial con 2.000 proveedores adicionales |
| --- | ---: |
| NDJSON / manifest / chunks | 3.045.734 bytes / 8.532 bytes / 42 |
| Captura + diagnóstico local | 824 ms |
| Generación de paquete | 987 ms |
| HTTP de lotes acumulado | 145 ms |
| Validación HTTP | 2.382 ms |
| Transferencia + validación + controles UI | 2.970 ms |
| Publicación HTTP / con revisión UI | 1.997 / 2.152 ms |
| Vinculación origen | 850 ms |
| Instalación C, incluyendo interrupción y reintento | 697 ms |
| RSS Flutter muestreado entre pasos UI | 397.426.688 bytes |

Medición separada de exportación: **20.001 eventos + 20.001 proveedores**, snapshot 9.539.584 bytes, NDJSON 22.291.065 bytes,65 chunks; captura 137 ms, total 3.785 ms; RSS inicial 183.631.872, pico 215.744.512, aumento 32.112.640 bytes (muestreo 10ms). Ese fixture no pasó una transferencia/validación/publicación de 20.001 filas en S6; no se extiende a ello el resultado de exportación.

El RSS incluye VM/fixture/test, no es heap máximo ni memoria de tablet; no se midió pico por etapa de Node/PostgreSQL. La prueba grande concentra volumen en proveedores/eventos, no en miles de ventas/FIFO/cierres; no equivale a la distribución de una tienda real. No se ensayaron 100 GiB, llenado de disco real, TLS real, pérdida eléctrica, periféricos ni app instalada. Existen cancelación/errores de archivos inyectados y SIGKILL de procesos; no son equivalentes a esas condiciones físicas.

## Cambios y estado de cierre

S6 agrega arnés de pantalla A/B/C, puente administrativo exclusivo de test, volumen comercial parametrizado y el caso writer-first SQL. Corrige únicamente expectativas/temporización del arnés (runAsync de IO real, bases obsoletas, lectura SQLite ocupada). **No modifica código productivo, tablas Drift, migraciones o eventos del usuario.** No se requiere build_runner por estos cambios; las migraciones/conservación existentes sí se ejecutaron entre las dirigidas. Build macOS debug, build NestJS y analyze pasan. Evidencia de comandos y conservación: `Evidencia/S6/README.md`.

Cierre separado:

- Núcleo de implementación: verificado con fixtures admitidos.
- Ensayo aislado: acreditado por arnés A/B/C y pantalla A, con pendientes precisos R05/R35 para la matriz completa.
- Operación integral instalada: **incompleta**, O01 y aprovisionamiento O03 pendientes; no elevar el cierre S4–S5 anterior a esa capacidad.
- Copia real/recuperación productiva: **pendiente**, R37/O02. Conservar respaldo original hasta completar aceptación operativa y de datos reales.
