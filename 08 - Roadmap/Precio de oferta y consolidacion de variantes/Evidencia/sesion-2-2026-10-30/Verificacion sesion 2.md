---
tipo: evidencia
sesion: 2
actualizado: 2026-10-30
estado: alcance_implementado_validado_en_fixtures_sin_certificacion_produccion
---

# Sesión 2 — persistencia y recepción verificadas

Implementación sobre Flutter `084b10cd5a7d31a068ae0215472d12ef4114478c`
y NestJS `b99481021535e39707db7d086c54716950ea324f`. Ambos árboles estaban
limpios al inicio. No se crearon commits, no se desplegó ni se conectó ningún
ensayo a producción. El análisis tenía cambios ajenos conservados.

## Resultado y alcance

La sesión 1 sí estaba cerrada documentalmente: contrato, ejemplos, matriz A01–A54
y N1–N4 aceptadas. No había implementación de oferta. El commit nuevo de Flutter
solo cambiaba la edición de cantidades; se contrastaron nuevamente los contratos,
proyecciones, arranque, restore y migraciones existentes. No quedó una decisión
de negocio esencial pendiente ni se volvió a consultar N1–N4.

SQLite tiene esquema destino **9**. Se reconoce la huella completa de tablas,
constraints e índices del esquema **8 de HEAD 084b10c**, no cualquier archivo con
`user_version=8`. DDL y hashes verificables están en `recognized_schema_v8.dart`.
Se agregan oferta, cabecera de tarifa y snapshots v2 mediante `ALTER ADD COLUMN`,
con controles de rango/N1 y triggers de coherencia; todos los valores anteriores
permanecen, sin backfill comercial ni reescritura de eventos.

La comprobación inicial trabaja sobre copia de archivo/WAL/SHM para evitar que
SQLite modifique marcas SHM de un desconocido incluso en modo readOnly. La
migración real usa `BEGIN IMMEDIATE`, vuelve a comprobar versión y huella,
verifica integridad/FKs y cambia versión solo dentro de la misma transacción.
Se eliminó el camino destructivo de arranque. Las rutas antiguas de `onUpgrade`
que reconstruían tablas desde versiones 4–7 no se ejecutan a ciegas: archivos
sin huella acreditada fallan conservados. Una conexión Drift directa a una versión
anterior debe prepararse físicamente primero; no basta cambiar `schemaVersion`.

Restore comprueba hash, copia a staging en el filesystem del destino, comprueba
otra vez el hash copiado, migra y valida allí. Después cierra conexiones y usa un
diario recuperable y renombrados; la base anterior queda en `pos-before-restore-*`.
El arranque recupera una sustitución interrumpida antes de abrir SQLite. El archivo
fuente permanece intacto; un snapshot con WAL pendiente se rechaza y requiere una
captura consistente. No se elimina la única base válida para empezar una copia.

PostgreSQL agrega `offer_price_minor` y modo/versión de venta mediante
`1793404800000-AddOfferPricing`, registrada en AppModule. Comprueba tipos físicos
previos, incluye N1 y coherencia de cabecera, tolera segunda ejecución y protege
el downgrade. `synchronize=false` y `migrationsRun=false` permanecen: registrar
no equivale a aplicar o desplegar. Los snapshots de líneas siguen en JSONB;
los eventos y JSONB históricos no se transforman.

NestJS conserva presencia de oferta en contratos completos, creación, actualización,
base y retiros. Ausente legado no significa retirar; null explícito acredita sin
oferta. La promoción a conocimiento es monotónica incluso con null y se rechaza
el escritor que lo omite sobre base conocida, también al borrar el producto.
No se hace un merge que cambie la intención del evento aceptado.

Ventas v2 conservan contrato, modo y todos los campos de snapshot. Validan
normal/oferta/costo/unidad/referencia contra el **evento histórico de precio**;
consumo conserva su validación contra su propio evento histórico independiente.
No se compara contra precio o estado activo vigente del catálogo. Se aceptan
ventas legadas y mixtas sin inventar origen ni alternativas. Se anuncia la
capacidad del receptor `offer_pricing_v2`.

Flutter regenera Drift y adapta lectura tipada, comparaciones, proyecciones y
undo para conservar oferta y snapshots nuevos. La edición de catálogo, CSV y
masiva siguen pendientes de sesión 3; el motor de cambio y nuevas capturas
comerciales son sesión 4; el botón es sesión 5. El cliente actual puede bloquear
una escritura que pierda presencia en lugar de borrar oferta. No debe presentarse
como cliente comercial completo de oferta ni desplegarse así. No se modificaron
LocalEventRef, la persistencia por modo ni las compuertas de red de standalone.

## Pruebas y conservación

| Comprobación | Resultado real |
|---|---|
| Flutter antes de cambios | 3083 correctas, 27 omitidas |
| Generación Drift final | Correcta; `.g.dart` generado por build_runner |
| `dart analyze` final | Sin incidencias |
| Suite Flutter completa | 3125 correctas, 27 omitidas; sin fallos |
| Casos específicos S2 finales | 41 correctos: 32 de contrato/proyección/undo y 9 de migración/restore/WAL |
| NestJS unitarias finales | 527 correctas; 280 casos PostgreSQL omitidos en esta ejecución sin flag |
| PostgreSQL/NestJS específicos de oferta | 93 correctos, 4 suites, sin omisiones |
| NestJS/PostgreSQL suite completa final | 806 correctas, 1 fallo intermitente previo de registros financieros, 807 totales |
| Compilación productiva TypeScript | Correcta con `tsc -p tsconfig.build.json --outDir /tmp/.../nest-build` |
| `tsc --noEmit` incluyendo specs | 49 diagnósticos previos, mismos mensajes que HEAD inicial ignorando línea/columna |
| `git diff --check` | Sin errores |

El último caso WAL reconocido se añadió después de la suite global y se ejecutó
en el conjunto específico final de 41 casos; no se afirma una segunda suite global
con ese caso añadido. También se ejecutó el conjunto específico después del último
ajuste de arranque. Los 27 omitidos Flutter son casos de integración optativos del
proyecto; no se certifica con ellos sincronización integral entre dos terminales.

La fixture SQLite v8 contiene producto/variante, venta confirmada, borrador,
pago/cambio, costos históricos distintos del catálogo y costo cero conocido,
evento/refs/secuencia 42, inventario/saldo/movimiento, diario de operación/undo,
memoria de inventario y checkpoint 42/55. La comparación recorre **todas las tablas y
todos los campos anteriores**, excluyendo solo las columnas nuevas esperadas;
verifica integridad/FKs, segunda apertura y ausencia de eventos de negocio nuevos.
Un caso adicional conserva cambios confirmados que todavía estaban solo en WAL.
No se trata de una copia de una terminal real.

Pruebas de fallo: excepción tras ALTER con rollback; terminación real de proceso
hijo después de ALTER y antes de COMMIT (salida 73), reapertura en v8 y reintento;
archivo desconocido con SHA de principal/WAL/SHM inalterados; restore v8 con origen
inalterado y dos aperturas; hash/esquema inválidos sin sustituir destino; fallo tras
respaldar destino y recuperación por diario de una sustitución interrumpida.

PostgreSQL comprueba datos previos de productos, variantes, ventas, pagos, JSONB de
línea/costo, eventos, refs, recursos, saldos y movimientos. Ejecuta rollback de DDL,
`runMigrations`, segunda ejecución y `up` repetido, SQL inválido/N1 y downgrade
protegido. Los ensayos del receptor incluyen null conocido sin cambio comercial,
escritor antiguo y borrado, replay desde cero de producto retirado, duplicados,
venta tardía con catálogo cambiado/inactivo, precio y consumo desde eventos
separados, manipulación, oferta medida por receta y venta mixta legado/v2.
Flutter verifica round-trip compartido y undo en cadena con restauración exacta.

## Fallos previos y límites de los checks

La comparación inicial PostgreSQL descubrió cuatro suites con listas de entidades
incompletas para relaciones de ajustes. Se reprodujeron en una copia de HEAD y se
corrigieron **solo los registros de fixtures** de inventario, proveedores, producto
y venta para que las pruebas reales pertinentes pudieran ejecutarse.

El test `financial-events.postgres.spec.ts` «push concurrente del mismo event_id
produce accepted + duplicate» falla de forma intermitente en
`FinancialEntryEventHandler.result`: `createdAtServer` no está presente al guardar
un conflicto concurrente y se invoca `toISOString`. Código productivo financiero
intacto. Ocho ejecuciones ordinarias aisladas de HEAD pasaron; el mismo fallo se
reprodujo de forma determinista en **HEAD inicial**, controlando solo el orden de
las lecturas del test en una copia temporal. Véanse `baseline-financial-scheduling.patch`
y `nest-financial-baseline-controlled.log`. No se ocultó ni se arregló dentro de
oferta. La suite amplia no se declara totalmente verde por este defecto previo.

Los 49 diagnósticos de `tsc` que incluye todos los specs se verificaron iguales
al HEAD inicial; el proyecto productivo sí compila. El primer `npm run build`
falló al limpiar `dist` con ENOTEMPTY antes de compilar; se validó la compilación
en un directorio de salida temporal sin borrar el dist ajeno.

No hay respaldo real ni esquema instalado inventariado. **Producción no está
certificada.** Versiones 4–7, otros estados de desarrollo que también se llamaron
8, extensiones de esquema y huellas diferentes no tienen ruta soportada por
inferencia; se conservan y requieren incorporar una migración acreditada.
La validación sintética no sustituye conteos/hashes, WAL, tiempos ni restauración
del respaldo real ni una prueba de corte eléctrico. El sondeo conserva seguridad
mediante copia y su costo de disco/tiempo debe medirse con el tamaño real. Las
copias `pos-before-restore-*` se conservan: no hay purga automática de respaldos.

## Reproducción aislada y archivos

PostgreSQL de ensayo fue un cluster nuevo en `/tmp/pos-offer-session2/pgdata`,
usuario ficticio `offer_test`, solo loopback `127.0.0.1:55439`, bases
`pos_nest_test_offer_s2` y `pos_cash_test_offer_s2`; sin usar `.env` ni herramientas
conectadas al servidor real. Cada suite usa esquema propio y cleanup. El cluster temporal quedó detenido al terminar. Los ejemplos
UUID y fixtures no pertenecen a una terminal real. No se inició app con DI/red.

Comandos principales, desde su proyecto:

```sh
# Flutter
 dart run build_runner build
 dart analyze
 flutter test --no-pub --reporter expanded
 flutter test --no-pub test/data/local/drift/offer_pricing_migration_test.dart test/application/sync/offer_pricing_contract_test.dart
# NestJS: DATABASE_* apunta exclusivamente al cluster de ensayo indicado arriba.
 npm test -- --runInBand
 RUN_POSTGRES_INTEGRATION=1 DATABASE_HOST=127.0.0.1 DATABASE_PORT=55439 DATABASE_USER=offer_test DATABASE_PASSWORD=isolated DATABASE_NAME=pos_cash_test_offer_s2 npm test -- --runInBand
 npx tsc -p tsconfig.build.json --outDir /tmp/pos-offer-session2/nest-build
```

`contracts/offer_pricing/v2.json` es idéntico en ambos proyectos; hash en
`fixtures.sha256`. Los inventarios completos de archivos están en
`flutter-archivos.txt` y `nestjs-archivos.txt`; los diffs rastreados se guardaron
como patch para revisión. Los archivos nuevos se conservan en sus proyectos.
Los logs extensos se guardan comprimidos `.log.gz`; no son resúmenes inventados.
No se crearon commits ni se cambió ninguna base de producción.

Para sesión 3: usar el esquema y receptor actuales, completar dominio/comandos y
UI de catálogo con conservar/establecer/retirar, auditar barcode/proveedores,
CSV/masiva y sus copias de snapshots, y exigir `offer_pricing_v2` antes de nuevas
escrituras en server_sync. Reutilizar los fixtures; verificar dos terminales de
ensayo. Caja y el comando de tarifa siguen fuera de sesión 3. Si llega un respaldo
con otra huella, ampliar la ruta segura con pruebas antes de abrirlo en la app.
