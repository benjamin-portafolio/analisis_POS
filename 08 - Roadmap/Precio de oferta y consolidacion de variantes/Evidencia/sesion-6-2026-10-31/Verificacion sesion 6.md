---
tipo: evidencia
sesion: 6
actualizado: 2026-10-31
estado: verificacion_automatizada_piloto_pendiente
---

# Sesión 6 — verificación integral

**Dictamen: pendiente para piloto de producción.** El usuario confirmó en esta
sesión: «por ahora no cuento ni con datos ni con dispositivos de produccion».
Los ensayos automatizados son satisfactorios; falta acreditar versión/esquema
instalado, restauración de respaldo real, hardware y paquete inmutable de entrega.
No se desplegó, habilitó oferta en producción ni consolidaron variantes.

## Base real y revisión de sesiones anteriores

Se leyeron AGENTS de análisis, Flutter y NestJS, contrato cerrado N1–N4, plan,
guía, continuidad, estrategia, mapa, matriz y evidencias S2–S5, incluida auditoría
de escritores S3. No se encontraron AGENTS descendientes en lib/test/src/roadmap.
Los cambios sin commit S2–S5 y los archivos ajenos se conservaron.
`baseline-files.json`, estados y patches `*-before` registran la base nueva.

| Sesión | Resultado contrastado con código y ensayos S6 |
|---|---|
| S1 | Cerrada documentalmente; N1–N4 vigentes y fixtures F/N idénticos |
| S2 | Migración física 8 acreditada→9, restore con staging/diario y receptor existen; ensayo real de producción pendiente |
| S3 | Catálogo, formularios, CSV 10/12/14 columnas, masiva, preservación y conflictos implementados; nueve HTTP S6 incluyen sus seis recorridos |
| S4 | Resolver/snapshots v2, tarifa local atómica, retry, carrera y cobro existen; HTTP conserva eventos separados de precio y consumo |
| S5 | Botón, preview, captura y pago conectados; 20 widgets reales y 23 PNG regenerados; cierre físico sigue pendiente |

HEAD Flutter: `084b10cd5a7d31a068ae0215472d12ef4114478c`.
HEAD NestJS: `b99481021535e39707db7d086c54716950ea324f`.
Estos HEAD por sí solos **no contienen la funcionalidad sin commit**. Véanse
`release-sources.json`, patches finales y paquetes de fuentes modificadas.
Flutter declara `0.1.0+1` y NestJS `0.0.1`; esos números no identifican una versión
comercial mínima certificada. Se requiere generar versiones/commits y binarios
identificables antes del piloto. No se hicieron commits de cambios ajenos.

## Cambios de esta sesión

No se identificó un defecto funcional nuevo de oferta que requiriera cambiar
código de producción. Se corrigieron brechas de verificación:

- Flutter `test/data/local/drift/offer_pricing_migration_test.dart`: fixture con
  cliente, crédito 7000, abono 2000 y asignación 2000; prueba directa de
  `AppDatabase()` sin preparar manualmente, dos aperturas y comparación de todas
  las columnas anteriores; rechazo desconocido por el arranque real. Restore
  ahora compara todas las tablas/columnas anteriores en dos aperturas, además
  del hash intacto del origen y las comprobaciones previas de pagos/eventos.
- Flutter `test/integration/offer_catalog_server_test.dart`: nueva venta offline
  en B a oferta 500; A retira la variante mediante comando y evento; B entrega
  después, servidor acepta, duplicado no descuenta de nuevo y C reconstruye desde
  cero venta 500/origen offer/UUID retirado y saldo 5 (inicial 6, consumo 1).
- NestJS `src/migrations/1793404800000-AddOfferPricing.postgres.spec.ts`: amplía
  fixture y comparación exacta a clientes, créditos, abonos y asignaciones,
  preservando deuda original 7000, abono/asignación 2000 y saldo derivado 5000.

También se entrega `aplicar-oferta.cjs`, comando operativo explícito del
procedimiento: consulta sin argumentos, aplica solo la migración nueva con
`--apply` y registra ledger transaccional. Se ensayó sobre el schema HTTP
sintético: consulta, aplicación de una migración y segunda aplicación vacía,
todas salida 0 (`migration-command-*.log`). No se ejecutó sobre respaldo real.

No se cambió esquema ni contrato. Drift se regeneró como comprobación; su archivo
generado conserva el hash inicial. No se añadieron selector por producto,
sincronización de borradores ni herramientas de consolidación.

## Verificación y línea base

Cada ejecución tiene `.json` con comando, cwd, salida y duración y `.log` completo.
Los conjuntos focalizados se solapan; no sumar sus aprobaciones a las globales.
La tabla final de resultados está en `resultados.md`.

La línea base Flutter sin HTTP pasó 3238/35 omitidas; analyze sin incidencias;
Nest unitarias 527/285 omitidas. El baseline global Flutter ya había cargado las
pruebas de migración antes de ampliarlas; la suite final se ejecutó con fuentes
fijas y el nuevo HTTP habilitado. Las 27 restantes son integraciones optativas
ajenas al endpoint de oferta; no se presentan como aprobadas.

El primer intento amplio PG produjo 795 aprobadas/17 fallos de configuración:
caja y saldo bancario exigen `DATABASE_NAME=pos_cash_test_*`. Se repitió la suite
completa en una base nueva con ese prefijo y pasó 812/812. También se repitió
tras ampliar la fixture de créditos. Los errores inyectados de reconciliación
que aparecen en stdout son casos de rollback esperados, no fallos de Jest.
El harness HTTP inicial coincidió con instalación de uuid-ossp de la suite;
falló por función no visible, se comprobó extensión y se reinició correctamente.
No se modificó producción para corregir estos errores del entorno de ensayo.

La prueba nueva de rechazo SQLite inicialmente falló durante cleanup:
`LazyDatabase.close()` propaga el mismo error del opener rechazado. Se corrigió
la expectativa del test (throwsStateError al cerrar), sin ignorar errores de
migración. El archivo permanece con SHA idéntico. Log inicial conservado.
No se atribuyen esas incidencias a regresiones preexistentes.

El defecto financiero concurrente intermitente documentado en S2 no apareció en
la suite amplia S6. No se modificó el handler financiero ni se declara resuelto
por una pasada verde. Tampoco se declara corregido `tsc --noEmit` de todos los
specs: S2 documentó 49 diagnósticos anteriores; S6 valida build productivo y Jest.

## Conservación y recuperación ensayadas

**Solo fixtures; no se recibió un respaldo real.** SQLite parte del DDL físico
v8 acreditado de `recognized_schema_v8.dart`, no de cualquier `user_version=8`.
El arranque real ejecuta recovery del diario→prepareAppDatabase→NativeDatabase.
Comparación exacta de filas/columnas anteriores: identidades, venta confirmada,
borrador, líneas/costos históricos, pagos/cambio, crédito/abono/asignación,
inventario/saldos/movimientos, evento previo, event_refs, undo/diario y checkpoints
42/55. Los IDs sintéticos no son UUID de producción; se comparan sin alterarlos.
Las pruebas HTTP emplean UUID válidos aleatorios y prueban su conservación.

Cambios esperados: user_version 9, columnas nuevas nullable y triggers; ninguna
reescritura de payload previo, importes, costo, saldo o evento de negocio nuevo.
Se comprueban integrity_check/FKs, segunda apertura, WAL reconocido, rollback
tras ALTER, muerte real del proceso hijo antes de COMMIT y reintento, rechazo de
huella desconocida con principal/WAL/SHM intactos, restore válido en staging,
rechazo de hash/esquema inválido y recuperación por diario de interrupción.
No se ensayó corte eléctrico físico ni durabilidad del almacenamiento real.

PG se ensaya solo en cluster nuevo loopback, con esquemas descartables;
runMigrations, segunda llamada vacía, up repetido, rollback DDL y downgrade
protegido; valores y JSONB previos conservados. La nueva fixture incluye créditos.
Los checkpoints son locales de SQLite; PostgreSQL conserva eventos/secuencias/refs,
no se inventa una tabla de checkpoints del servidor.

## Alcance funcional comprobado

La [[../../Matriz de aceptacion|matriz]] contiene correspondencia A01–A54 de S6.
Catálogo conserva oferta y conocimiento al cambiar barcode/proveedor/costo/receta;
CSV viejo conserva, nuevo retira solo explícitamente; masiva conserva diario,
rollback y retry. Dos SQLite y una nueva convergen por push/preflight/pull reales;
escritor antiguo no borra oferta conocida, null y ausente siguen distintos;
conflicto restaura perdedor/undo, eco y replay conservan sucesor.

Motor/UI cubren normal/oferta/mezcla, vacío, pestañas/reinicio/nueva normal,
producto posterior, piezas/peso/importe, redondeo/rango, agrupación/edición,
catálogo cambiado, legado unknown/mixto, preview/doble acción, error/rollback/retry
y carrera en ambos órdenes. Efectivo/transferencia/crédito, ticket, margen y
ajustes usan importe/costo realmente capturados; devoluciones antiguas y nuevas
mantienen originales. La venta offline retirada añade evidencia HTTP integral.

LocalEventRef se declara/valida en ambos modos. Store guarda filas solo en
server_sync; tarifa de borrador siempre not_required y no se envía. Standalone
no arranca push/pull/preflight/health/WS ni promueve eventos locales; lo comprueban
regresiones de DI/transporte/catálogo y motor por modo. No hubo app conectada con
identidad de terminal real.

## Revisión visual y hardware

Se regeneraron 23 PNG con fuentes del SDK local y widgets/renderer reales en
360×740, 800×1280 y 1280×800, errores 420×950 y texto 160 %. Se inspeccionaron
Caja normal/oferta, revisión, pago, errores y ticket; $59→$44, posterior $64,
etiquetas y acciones legibles, sin overflow/excepciones. Se conserva el wrap de
columnas del recibo (p. ej. Transferencia en móvil). No se infiere impresión física
ni compatibilidad Android/Windows/iOS a partir de widgets o TargetPlatform fake.

HID/Enter, cámara y báscula se ejercitan con entradas/plugins/gateways simulados;
SQLite, comandos y snapshots son reales de ensayo. Falta HID/cámara/báscula/
impresora usados en el negocio, foco/segundo plano y arranque instalado. No se
compartió ticket ni realizó una transacción comercial.

## Entorno y siguientes pasos

Se encontró `/tmp/pos-offer-session6/pgdata` ya activo antes de esta ejecución;
initdb se negó a sobrescribirlo. No se reutilizó ni se detuvo. Se creó otro
cluster (`isolation.json`), puerto 55459, usuario ficticio offer_test, bases
pos_nest_test_offer_s6_review / pos_cash_test_offer_s6_review y HTTP con puerto
aleatorio, sin cargar .env/AppModule. `isolation-stop.log` registra limpieza del
harness propio y parada exclusiva del cluster nuevo.

Versiones en `versions.json`. Contrato compartido SHA-256:
`f5857a8f97dcc35d22028a0aa2611edada00b3149d074fa02428b9dc675fa8db`.
No se usaron conectores de bases reales. Procedimiento siguiente:
[[../../Procedimiento de despliegue piloto y recuperacion]]. Falta recibir datos y
dispositivos, acreditar rutas y versiones, fijar release/binarios y ejecutar las
puertas allí descritas. A54 sigue separado y posterior al piloto aceptado.
