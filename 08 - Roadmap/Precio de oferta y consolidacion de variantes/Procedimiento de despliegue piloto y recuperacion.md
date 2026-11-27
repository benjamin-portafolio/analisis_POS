---
tipo: procedimiento
estado: preparado_no_autorizado_para_ejecucion_produccion
actualizado: 2026-10-31
---

# Despliegue, piloto y recuperación de precio de oferta

**No ejecutar aún en producción. Dictamen S6: pendiente.** Faltan respaldo real,
versiones instaladas, hardware, release inmutable y aceptación del ensayo real.
Este procedimiento prepara la ejecución futura; S6 no despliega ni consolida.

## Identificación de la entrega y compatibilidad

Fuentes verificadas: Flutter HEAD `084b10cd5a7d31a068ae0215472d12ef4114478c`
+ delta sin commit y NestJS HEAD `b99481021535e39707db7d086c54716950ea324f`
+ delta sin commit. Inventario exacto/hashes/patches en
`Evidencia/sesion-6-2026-10-31/release-sources.json` y paquetes de fuentes.
No distribuir solo esos HEAD: omiten oferta. Antes del corte, revisar el delta,
crear commits de entrega por proyecto y build firmado por plataforma; registrar
SHA de ambos commits y binarios y versión de instalación. Volver a ejecutar
verificación sobre esos commits. Los números actuales 0.1.0+1 / 0.0.1 no bastan
para distinguir clientes antiguos. No hay versión mínima comercial acreditada.

La terminal mínima del piloto debe contener **todo el candidato S6** (contrato v2,
presencia/undo/CSV, motor/UI, schema 9, arranque/restore seguro y gating por endpoint).
Se identificarán sus binarios por hash/build en el inventario. Todas las escritoras
y lectoras deben actualizarse antes de habilitar oferta; terminal ausente o sin
versión acreditada se mantiene fuera de operación hasta reconciliar y actualizar.

Servidor: receptor con capacidad `offer_pricing_v2` y migración
`AddOfferPricing1793404800000`. Requiere esquema previo con product_variants,
sales y proyecciones relacionadas del backend acreditado. SQLite soportado:
huella completa v8 capturada de HEAD Flutter 084b10c→9, y v9 fresca/migrada
reconocidas. Versiones 4–7, otras v8, extensiones manuales o v9 desconocidas se
rechazan conservando archivo; requieren otra ruta acreditada antes de abrir.
No confundir schemaVersion con versión mínima de app.

## Puertas previas al corte

1. Inventariar terminales, UUID dispositivo, modo server_sync, plataforma/build,
   endpoint, pendientes/conflictos/checkpoints, borradores, cajas y ventas offline.
   Registrar versión backend/PG, ledger de migraciones, esquema físico y volumen.
2. Drenar ventas legadas cobradas y eventos pendientes de todas las terminales;
   resolver conflictos. No convertir standalone a pendientes. Una terminal offline
   no cuenta como drenada. Pausar escrituras durante la captura del corte.
3. Exportar snapshot consistente SQLite con el flujo de backup de app (VACUUM INTO)
   y manifiesto; conservar config/identidad por separado. Si se copia archivo,
   cerrar conexiones y tratar WAL correctamente; no copiar solo principal activo.
   Conservar original inmutable y SHA-256 (`shasum -a 256 archivo`). No ejecutar
   checkpoints ni abrir el original con la app. Registrar fecha/build/esquema.
4. Respaldar PostgreSQL consistentemente (`pg_dump --format=custom --file=...`
   con destino/credenciales verificados del operador), roles/configuración y
   datos necesarios. SHA-256 y restauración de prueba con pg_restore en cluster
   aislado. No colocar secretos ni datos personales en evidencia compartida.
5. Copiar SQLite a entorno sin endpoint/credenciales de producción. Aislar red y
   asignar identidades de ensayo si se prueba sync; nunca conectar una copia con
   device_id duplicado al servidor real. No editar eventos históricos para hacerlo.
6. Antes de abrir copia con app, inspeccionar user_version y DDL físico completo;
   cotejar con registro reconocido, integrity_check y foreign_key_check. Ensayar
   arranque real, cierre/segunda apertura y restore al destino aislado; comparar
   todas las filas/columnas previas normalizadas (UUID, ventas/líneas, pagos,
   créditos/abonos/asignaciones, costos, caja, stock/movimientos, eventos/refs,
   undo y checkpoints). Registrar conteos/SHA por tabla y tiempos/espacio máximos.
7. Restaurar dump PG aislado y ensayar migraciones reales/ledger, segunda ejecución,
   integridad y comparación de historia/saldos/secuencias. Diferencias autorizadas:
   DDL nuevo, columnas null/legado y ledger; cero cambios de negocio previos.
8. Validar en dispositivos de ensayo HID/cámara/báscula/impresora, foco y ticket,
   y el recorrido de abajo. Adjuntar modelo/SO/build y evidencia física.

Si falla una puerta, detener el corte sin habilitar oferta y conservar bases/logs.
Se mide la ventana con respaldo real; los tiempos pequeños de fixtures S6 no son
estimación válida del tiempo de producción. Reservar espacio para original, probe,
staging, WAL y copia anterior; no purgar pos-before-restore-* hasta aceptar restore.

## Orden de actualización

1. Cerrar ventana de escrituras y conservar respaldos conciliados. Publicar primero
   esquema PostgreSQL y receptor compatible; mantener todas las terminales detenidas
   durante el cambio. `synchronize=false`, `migrationsRun=false`: arrancar AppModule
   **no aplica** la migración. No usar synchronize ni SQL para recalcular historia.
2. Desde el paquete backend aprobado, usar el script adjunto
   `Evidencia/sesion-6-2026-10-31/aplicar-oferta.cjs`. No carga .env ni AppModule;
   requiere DATABASE_HOST/PORT/USER/PASSWORD/NAME/SCHEMA y POS_OFFER_BUILD_DIR
   (directorio absoluto del build aprobado que contiene migrations/). Cargar las
   credenciales mediante el gestor del despliegue sin imprimirlas. Primero ejecutar
   `node /ruta/absoluta/aplicar-oferta.cjs` (consulta columnas y ledger), comparar
   con el ensayo acreditado. Después ejecutar el mismo comando con `--apply`:
   solo AddOfferPricing1793404800000, `runMigrations({transaction:'all'})` y ledger
   TypeORM. Una segunda ejecución debe devolver `applied: []`. El script se probó
   dos veces sobre el esquema HTTP descartable S6; no reemplaza el precheck físico
   ni aplica automáticamente prerrequisitos desconocidos. Registrar salida, DDL,
   restricciones y comparaciones de datos. No usar synchronize ni inventar un
   archivo DataSource CLI inexistente.
3. Migraciones registradas previas: AddVariantMinimumStock1792368000000,
   CreateSaleAdjustments1793145600000, CreateSaleReconciliationEffects1793232000000,
   AlignSaleAdjustmentProjectionComments1793318400000. Cotejar ledger y huella con
   el dump real; si falta una prerrequisito, ensayar su ruta completa y revisar
   efectos antes de continuar. La migración nueva es AddOfferPricing1793404800000.
   La presencia de scripts más antiguos en src/migrations no autoriza ejecutarlos
   todos a ciegas sobre un esquema desconocido.
4. Iniciar receptor y comprobar `GET /sync/health` con offer_pricing_v2, esquema y
   una terminal nueva de ensayo. La capacidad anuncia recepción; por sí sola no
   certifica DDL instalado ni todas las apps. Guardar respuesta/build sin secretos.
5. Instalar clientes aprobados uno por uno, sin habilitar oferta comercial; abrir
   sobre esquema acreditado, verificar migración a 9 sin reset, historial/saldos,
   segunda apertura, UUID/config y sync. Esperar convergencia y revisar conflictos.
6. Con todas las terminales acreditadas y pruebas físicas aprobadas, permitir
   configurar oferta en un producto piloto mediante el comando normal de catálogo;
   verificar aceptación y pull en otra terminal. No consolidar ni retirar variantes
   como parte de este despliegue. No existe interruptor central de piloto: el control
   operativo consiste en ventana, acceso y configuración de ofertas. El botón solo
   cambia tarifa de la venta; la capacidad cacheada no es un kill switch remoto.

En cada paso, responsable y hora quedan en el acta. Firmar lista de terminales
admitidas y hashes de release; sin esa lista no se habilita el piloto.

## Recorrido mínimo del piloto

En terminales acreditadas A/B y una nueva C, catálogo pequeño con una variante con
oferta, otra sin oferta, piezas y medida. Registrar IDs de eventos/ventas/recursos,
precios/costo iniciales, saldos y total esperado antes de operar:

1. A establece/cambia/retira y vuelve a establecer oferta; B confirma pull. Editar
   barcode/proveedor/costo/receta únicamente en fixtures de ensayo y comprobar
   conservación; validar CSV viejo/nuevo y conflicto/restauración perdedora.
2. Venta normal; otra con oferta vacía y producto posterior; mezcla sin oferta.
   Alternar con preview/cancelación, desactivar con normal capturado, cambiar pestaña,
   reiniciar y comprobar nueva venta normal. Catálogo cambiado no reescribe capturas.
3. Manual/búsqueda/HID/cámara y báscula reales: 700g a 50/kg→35 y oferta 40/kg→28;
   importe 10 a oferta→250g y desactivar→12.50, con 250g constantes. Probar cantidad,
   redondeo/límites y legados de ensayo. Rechazar condiciones de diálogo obsoletas.
4. Cobrar efectivo, transferencia y crédito; comparar pago/cambio/deuda, costo,
   consumo y saldo. Comprobar doble pulsación, reintento e intento de cobro obsoleto
   sin cobro doble. Imprimir y reimprimir ticket físico; reporte/margen usa cobro.
5. Devolver parcialmente y cancelar ventas de ensayo antiguas/con oferta después
   de cambiar catálogo: sumar original y usar recurso/costo originales. No realizar
   devoluciones artificiales sobre operaciones comerciales reales.
6. Confirmar offline con fixture; cambiar/retirar variante desde otra terminal,
   luego enviar: misma venta/total/UUID, una salida de stock. Reintentar duplicado.
   Pull/replay en C reconstruye catálogo, ventas y saldos; borradores siguen locales.
7. Revisar cero eventos de negocio por migración/toggle de inventario, mismos
   movimientos salvo ventas/ajustes previstos, pendientes drenados y conflictos
   explicados. Mantener observación en el primer turno completo y conciliar su caja.

El hardware ausente S6 mantiene estos puntos pendientes aunque su simulación pase.
No ejecutar casos destructivos, inyecciones SQL o carreras en datos reales.

## Criterios de detener el piloto

Detener escrituras afectadas ante pérdida/reset, rechazo de esquema, diferencia
inexplicada en historia/saldo/costo, total/pago/ticket divergentes, doble cobro,
movimiento extra, legado clasificado falsamente, antigua terminal activa, oferta
borrada por omisión, conflicto sin recuperación, replay distinto o fallo de
hardware que comprometa la captura. Guardar logs/IDs, estado local/servidor y
respaldo del estado fallido; no reintentar generando nuevas identidades.
Si el error es sistémico, pausar todas las terminales y receptor de escrituras.
No resolverlo borrando pendientes, checkpoints o editando proyecciones por SQL.

## Recuperación técnica y compensación comercial

**Antes de aceptar eventos nuevos en servidor:** si no hubo actividad posterior,
parar app/servidor según alcance, verificar hash/integridad y restaurar respaldo
consistente por el flujo ensayado; conservar fallido y diario/copia anterior.
No retroceder binario a uno que borre o descarte el nuevo esquema. Incluso si
no hay escrituras locales, confirmar que ningún otro dispositivo haya recibido
aceptación; si la hubo, aplicar el apartado siguiente. Un fallo de DDL PG dentro
de transacción revierte; down de oferta está protegido, no forzarlo.

**Después de aceptación remota:** restaurar una terminal aislada NO deshace los
eventos aceptados; pull los reproduce y checkpoints/pendientes pueden divergir.
Si solo falla la terminal, recuperar técnicamente desde respaldo/replay con la
versión compatible, conservando historial local no enviado para conciliación;
no duplicar identidad activa ni reenviar con UUID nuevos. Comparar checkpoint y
aceptación de cada operación antes de reabrir.

Para corregir catálogo, emitir cambios compensatorios con base vigente y UUID
nuevo de evento: retirar/restablecer oferta según valor acreditado anterior,
esperar aceptación/pull y documentar evento original→compensatorio. Mantener
conocimiento explícito null; no volver a payload antiguo sin campo. Eso modifica
capturas futuras; borradores y ventas ya cobradas conservan snapshots. Revisar o
recapturar borradores deliberadamente. Corregir cobros solo con ajustes de negocio
auditables; nunca recalcular/borrar ventas históricas al revertir oferta.

Una recuperación total de servidor y todas las terminales requiere parada
coordinada, respaldo consistente, inventario de toda actividad posterior y
conciliación de cada venta/pago/evento antes de reabrir. Es una recuperación de
incidente propia; no promete pérdida cero ni equivale a downgrade. La estrategia
de consolidación/rehabilitación de variantes mantiene su manifiesto posterior.

## Pendientes que requieren información futura

1. Respaldo, huella física y build instalado por terminal; dump/ledger PG y endpoint.
2. Modelos/SO de dispositivos y hardware, y evidencia física del recorrido.
3. Commits/binarios finales, credenciales gestionadas y comando de migración del
   entorno, responsables/ventana y aceptación del ensayo real.

Ninguna de esas puertas se sustituyó por fixtures ni por documentación en S6.
