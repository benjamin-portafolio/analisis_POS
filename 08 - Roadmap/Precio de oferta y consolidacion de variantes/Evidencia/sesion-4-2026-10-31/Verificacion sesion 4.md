---
tipo: evidencia
sesion: 4
actualizado: 2026-10-31
estado: motor_y_cobro_verificados_en_ensayo_aislado
---

# Sesión 4 — motor del borrador, cobro e historial

**Sesión 4 cerrada en entorno de ensayo.** El comando funciona sin botón nuevo;
la integración visual del botón/preview pertenece a S5. No hay despliegue,
consolidación, migración comercial de variantes ni certificación de producción.

## Base contrastada antes de implementar

Se leyeron AGENTS de análisis, Flutter y NestJS, se buscaron instrucciones en
ancestros y descendientes, y se contrastaron plan, guía, continuidad, contrato,
matriz, mapa, decisiones N1–N4 y evidencia S2/S3 con código real. Flutter HEAD
`084b10cd5a7d31a068ae0215472d12ef4114478c`; NestJS HEAD
`b99481021535e39707db7d086c54716950ea324f`. Ambos árboles tenían S2/S3 sin commit;
se conservaron sus cambios y los ajenos del análisis. No se creó commit.

Existían SQLite v9, columnas/metadatos v2, receptor histórico separado de consumo,
capacidad, catálogo y escritores completos de oferta. La captura de venta seguía
normal, no había comando de tarifa y las copias de cabecera perdían modo. Por eso
S2/S3 no se asumieron como motor terminado. Fixture v2 idéntico en ambos repositorios,
SHA `f5857a8f97dcc35d22028a0aa2611edada00b3149d074fa02428b9dc675fa8db`.
Las migraciones y el receptor previos se reejecutaron en las suites pertinentes.
No hubo dependencia impeditiva restante para S4. El respaldo/versiones instaladas
y hardware reales mantienen su alcance posterior.

## Implementación y decisiones

- `EffectiveSalePrice.resolve` resuelve importe/origen desde modo y alternativas;
  snapshot nuevo v2 acredita normal/oferta/costo mediante evento de producto.
  Sin oferta usa normal; importes iguales conservan origen explícito. Sin evento
  de catálogo se rechaza nueva captura: no se fabrica historia.
- `CambiarTarifaVentaBorradorCommand`, payload tipado y handler local. Base exacta
  de venta/propietario/dispositivo/estado, versión, último evento y total. Primera
  cabecera vacía durable, misma venta al agregar. Before/after incluye todas las
  líneas en orden. Preview sin escritura y conteos de importe/origen/sin oferta.
- Evento ID = operationId. Consulta del resultado aplicado antes de validar base;
  reintento devuelve el resultado original incluso tras edición/cobro/limpieza.
  Misma identidad con otra intención falla. Un UUID desconocido con versión vieja
  no pasa por ser la proyección más reciente. No-op valida condiciones y total.
- Reutiliza el estado existente de events como marcador interno transaccional:
  **solo** el evento nuevo se inserta temporalmente como failed, se aplica y se
  marca applied antes del commit. La consulta durable no confunde inserción en
  curso con aplicación terminada. Rollback elimina evento/refs y revierte todas
  las líneas/cabecera. No se agrega tabla ni cambia versión física de esquema.
- Registro en familia local y DI. Refs sale/sale_item declaradas/validadas en ambos
  modos; solo server_sync persiste filas. not_required en ambos, sin push de
  borradores ni endpoint NestJS. Standalone conserva ausencia de red.
- Ediciones/agregados conservan modo; cantidades conservan snapshots. Al alternar
  no fusiona, divide, refresca catálogo ni cambia costo/consumo físico. Normal
  capturado al desactivar; legado bloquea todo toggle y puede cobrarse mixto.
- `prepararCaptura`/`SaleCaptureConditions.bind` vinculan diálogo a venta, revisión,
  modo y evento de precio; guardas parciales/obsoletas fallan. Búsqueda manual y
  coordinador HID/cámara utilizan el flujo, incluidas condiciones para báscula e
  importe. Las vistas previas comparan todos los metadatos de agrupación. No se
  añadió botón, selector individual ni flujo visual de confirmación de tarifa.
- Cobro serializa en el mismo DAO, comprueba último evento/total y permite además
  expectedVersion explícita sin romper consumidores previos. Todo cambio de modo
  avanza revisión y último evento aunque conserve total. Precio y consumo llevan
  dependencias distintas. Cotización recuperada recaptura v2 normal con catálogo
  actual y exige compatibilidad del receptor en DI; documento previo intacto.
- Lectores de borrador, historial y withAdjustments conservan metadatos; legado
  se expone unknown. Ticket, reportes, crédito/pagos y ajustes usan cobro/costo
  originales. No se cambió aritmética de devolución acumulada ni de consumo.
- El receptor S2 resultó suficiente: NestJS solo añade pruebas de venta v2 por los
  tres métodos y devolución/anulación histórica HTTP con catálogo distinto. No
  fue necesario modificar producción del servidor, contrato remoto o esquema.

Guía operativa: Flutter `docs/offer_pricing_drafts.md`. Inventarios exactos y diffs
**incrementales respecto al inicio de S4**, no respecto a HEAD, en
`archivos-sesion4.json`, `flutter-archivos.txt`, `nest-archivos.txt` y patches.
Los archivos nuevos de S2/S3 no se atribuyen como implementación de S4.

## Verificación ejecutada

| Ejecución | Resultado real |
|---|---|
| `dart run build_runner build` | Correcta; generado app_database.g.dart idéntico al inicio S4, sin cambio de esquema |
| `dart analyze` final | No issues found |
| Suite completa Flutter final, con entorno HTTP de oferta habilitado | **3218 aprobadas, 27 omitidas**, ninguna falla; 2m52s |
| Motor focalizado previo a dos casos finales de identidad antigua | 57 aprobadas en pricing4; esos dos casos adicionales también pasan en suite completa final |
| Regresión búsqueda medida/cámara/HID/ticket de báscula | 182 aprobadas en capture-regression; regresión completa final posterior incluida |
| Coordinador compartido con oferta por piezas/importe y cambio durante diálogo | 22 aprobadas; incluidas en suite final |
| HTTP real Flutter/catálogo/cobro/replay | 8 aprobadas (2 nuevas S4 y 6 S3); ejecutadas separadamente y dentro de suite final |
| NestJS unitarias (`npm test -- --runInBand`, integración opcional deshabilitada) | 527 aprobadas; 280 de integración omitidas |
| NestJS/PostgreSQL pertinente final | **132 aprobadas**, 5 suites; contratos/migración/receptor/ajustes |
| TypeScript productivo `tsc -p tsconfig.build.json --outDir /tmp/pos-offer-session4/nest-build-final` | Código de salida 0 |
| `git diff --check` ambos repositorios | Correcto |

Los logs finales son `flutter-final.log.gz`, `analyze-final2.log`,
`drift-generation.log`, `nest-targeted-final2.log`, `nest-unit.log` y
`nest-build-final.log`; este último vacío corresponde a compilación sin errores,
con código de salida comprobado. Se conserva salida extensa comprimida sin resumir
los fallos. No se afirma haber ejecutado las 27 integraciones omitidas ni una
suite PostgreSQL global nueva.

Casos ejercitados: vacío/múltiples líneas/mezcla sin oferta, precio igual con origen
distinto, normales/ofertas capturadas tras edición/retiro, cantidad y agrupación,
700g/3500→2800, 250g por importe1000→1250, ceil/half-up y overflow, costo/stock
intactos, legado mixto, reinicio SQLite real y aislamiento, guardas de catálogo/
pestaña/tarifa/revisión, SQL abortando segunda línea/cabecera/marcador/refs con
rollback y reintento, retry/replay tras cobro/limpieza y carrera en ambos órdenes.
La suite anterior conserva también límites de suma, precisión, consumo incompatible,
redondeo de devoluciones y regresiones de modos.

Ticket/margen/pagos cash/transfer/credit se comprueban desde la confirmación v2
real local; NestJS comprueba importe efectivo de los tres métodos y crédito/pago.
Devolución sucesiva y anulación local conservan original pese a cambiar precio,
costo y estado del catálogo; PostgreSQL/HTTP comprueba devolución/anulación v2,
duplicado y lectura del original. No se imprimió ticket físico.

En HTTP, Flutter crea catálogo por comandos y sincroniza; agrega línea, activa
oferta, cambia catálogo, agrega otra línea sin fusionarla y cobra. Precios 500 y
700, total 1200, y eventos de precio/consumo distintos. Push real acepta efectivo
y transferencia; duplicado conserva identidad y dos bases SQLite independientes
reconstruyen historial mediante pull/replay. Los borradores no aparecen remotamente.

## Fallos encontrados y límites

Las ejecuciones iniciales fallaron por fixtures de catálogo insertados directo sin
evento de origen, prueba de DI sin capacidad acreditada, expectativa de snapshots
legados al recapturar cotización y previsualización medida que no transportaba v2.
Se corrigieron las fixtures/expectativas de captura nueva y la propagación de
metadatos; no se fabricaron precios históricos ni se ocultaron fallos. Hubo además
errores durante creación de los tests (getter/acción de ajuste/formato de ticket/
clave de entidad), corregidos. Son incidencias del desarrollo S4, **no** fallos
preexistentes atribuidos a otra sesión. Suite final completa verde sobre fuentes
finales. Se conservan logs iniciales como evidencia del proceso.

El fallo financiero intermitente y los diagnósticos TypeScript de specs documentados
en S2 no se reevaluaron aquí en suite amplia/controlada: no se declara que estén
resueltos ni se amplía su alcance por inferencia. El build productivo sí pasó.

No se ensayó respaldo ni esquema instalado real, corte de energía, dispositivos
físicos, terminales de producción o piloto. Los ensayos de fallo S4 son abortos SQL
reales transaccionales, no prueba de corte eléctrico. Hardware de cámara/HID/báscula
usa fakes de entrada en tests; la cadena de persistencia/comandos es real.

## Aislamiento y reproducción

Cluster nuevo `/tmp/pos-offer-session4/pgdata`, usuario ficticio offer_test,
loopback `127.0.0.1:55447`, base `pos_nest_test_offer_s4`. Se usó el harness existente
`test/support/variant-tracking-server.ts`, sin AppModule/.env ni identidad real.
URL/schema en `http.json`. Los tests PostgreSQL usan esquemas descartables propios;
el harness se cerró con SIGTERM y el cluster quedó detenido (`isolation-stop.log`).

Desde NestJS con DATABASE_* explícitos a ese cluster de ensayo:

```sh
npm test -- --runInBand
RUN_POSTGRES_INTEGRATION=1 npm test -- --runInBand src/sync/venta-event.handler.postgres.spec.ts src/sync/producto-event.handler.postgres.spec.ts src/sync/sale-adjustments.postgres.spec.ts src/sync/payloads/offer-pricing-contract.spec.ts src/migrations/1793404800000-AddOfferPricing.postgres.spec.ts
npx tsc -p tsconfig.build.json --outDir /tmp/pos-offer-session4/nest-build-final
```

Desde Flutter:

```sh
dart run build_runner build
dart analyze
flutter test --no-pub test/application/commands/ventas/offer_draft_pricing_test.dart --reporter expanded
flutter test --no-pub --reporter expanded
```

Para incluir los 8 HTTP en la suite, iniciar el harness con DATABASE_* aislados y
POS_PHASE3_URL_FILE; usar su URL/schema nuevos en POS_OFFER_SYNC_URL y
POS_OFFER_PG_SCHEMA, además de DATABASE_* explícitos. No reutilizar el puerto/schema
antiguo como si el servidor siguiera activo. Sin esas variables se omiten los HTTP.

## Inicio concreto de S5

Leer esta evidencia y guía operativa, inspeccionar árboles sin descartar S2–S4.
Añadir botón global y estado de tarifa por venta/pestaña, preview/confirmación N2 y
cancelación sin comando, avisos de legado y receptor incompatible, y presentación
del rechazo por guarda obsoleta. Reutilizar command/preview/operationId estable y
prepararCaptura; transportar revisión completa a pago donde corresponda. Verificar
etiquetas/accesibilidad y todos los canales sobre esa UI, más hardware cuando esté
disponible. No implementar selector individual, refresco implícito, sincronización
de borradores, consolidación o despliegue. Producción conserva sus puertas de S6.
