# Evidencia S5 — 20 de noviembre de 2026

Contrato: [[../../Contrato S5]]. Seguimiento: [[../../Estado y continuidad]].
Alcance: recorrido público de recepción, parciales/cierre, historial y tickets.
No acredita instalación operativa, entrega a proveedor ni hardware físico.

## Inspección y preservación

Se revisaron AGENTS de los tres proyectos, plan/continuidad/matriz, contratos y
evidencia S1–S4, flujo/checklist offline de Flutter y las implementaciones reales
de comandos, handler/proyección SQLite, inversas, servidor y pruebas S4. El núcleo
existía; se revalidó con comandos/SQLite reales, cierre abrupto, backups y HTTP/PG.

Flutter HEAD `4328a5fb19ff29590ed75f96bb1d2e09ed945ded`; NestJS
`a1e05f32fb0d73ab69c7abee387316a1d8b9a6d3`. El árbol S1–S4 ya estaba sin commit.
Se conservó junto a los cambios ajenos del vault. Sin commits, resets, despliegue
ni migraciones sobre archivos/servidores operativos.

Los manifiestos `*-hashes-iniciales.json` y `*-cambios-S5.json` identifican
**15 archivos Flutter modificados/nuevos, cero NestJS y cero archivos iniciales
ausentes**. `fuentes/flutter/` conserva las versiones finales e incluye los no
rastreados. Los patches son diffs acumulados contra HEAD; no son el delta S5 ni
incluyen por sí solos los archivos no rastreados. La documentación propia es
Contrato S5, Plan, Estado, Matriz y esta evidencia.

## Resultado implementado

- Listados existentes abren detalle observable para pedidos confirmados/terminales.
  El borrador conserva su editor; tras confirmar enlaza a detalle/recepciones/tickets.
- Captura desde remanente, Llegó conforme → revisión, excepciones por partida,
  cantidades cero, precios desconocidos/cero, unidades y referencia, exceso explícito.
  Sin agregar variantes ajenas ni crear movimientos desde UI.
- Revisión por partida, previsión de saldo vigente + entrada e importes reales.
  Volver conserva texto; cambiar base exige revisar sin sustituir intención.
- Prerrequisito añadido: base de catálogo/saldo revisada opcional en comando local,
  cotejada dentro de la transacción S4. La UI siempre la proporciona. El reintento
  aplicado se recupera antes de exigir esa base; no cambia evento/wire/DDL/remoto.
- Intento estable ante error/doble toque y respuesta perdida después de guardar;
  resultado consultable. Parcial y remanente, cierre explícito y cancelación sin
  recepciones. No edición/borrado de documentos recibidos.
- Guardado local, pendiente, aceptación remota y conflicto/rechazo diferenciados.
  Reconstrucción explícita de intención rechazada en otra captura sobre la base
  vigente, sin reenviar evento fallido ni aceptar automáticamente excesos.
- La captura sin confirmar vive solo en la ruta: salida con descarte explícito.
  No se promete recuperación de borrador de recepción tras cerrar la aplicación.
  Los recibos confirmados se recuperan al reabrir SQLite sin ejecutar otra vez.
- Tickets sobre snapshots: pedido estimado y recibo real, acumulado hasta ese
  recibo, unidad/referencia/precio/cantidad, proveedor, fecha, moneda y UUID.
  Un recibo posterior y renombrar catálogo no cambian el documento anterior.
- Vista previa/generación PNG, SharePlus y TicketPrintAction/perfiles/gateways
  existentes. Documento/bytes seleccionados fijos durante la acción. Cancelar,
  compartir, reintentar/reimprimir no emite negocio. Rechazo observable mientras
  se muestra el ticket bloquea nuevos envíos y conserva la imagen seleccionada.
- Standalone mantiene not_required/cero refs persistidas y gates de red intactos;
  server_sync mantiene transporte S4. No promoción de historia ni drivers nuevos.

## Verificación acreditada

No sumar suites superpuestas ni tratar guards/omisiones como aprobaciones.

| Ejecución | Resultado | Log |
|---|---|---|
| dart analyze final | Sin incidencias | logs/analyze-final.log |
| Widgets públicos S3/S5 + documentos | 16 aprobadas, sin omisiones | logs/flutter-ui-final.log |
| Comandos/proveedores, contratos, capacidades, restore, recuperación, impresión/tickets comunes | 204 aprobadas, sin omisiones | logs/flutter-focused.log |
| HTTP/PostgreSQL real: recepción + pedidos/rechazo | 3 aprobadas, sin omisiones | logs/flutter-http.log |
| Editor de proveedores aislado tras timeout global | 7 aprobadas | logs/flutter-supplier-isolated.log |
| Flutter global final, fuentes congeladas | 3488 aprobadas, 40 omitidas, 2 fallos ajenos al flujo S5 | logs/flutter-global-final.log |
| ER --check | Ambas capturas coinciden, sin cambios estructurales | logs/er-check.log |
| git diff --check Flutter | Aprobado | logs/flutter-diff-check.log |

La suite pública final conserva fuente y capturas posteriores a los últimos
ajustes de accesibilidad y al bloqueo de ticket rechazado. La suite enfocada de
204 incluye la prueba nueva de la carrera lectura/confirmación, las pruebas S4
atómicas/idempotentes/SIGKILL y pruebas compartidas de impresión. Fue anterior al
último aviso observable del ticket, verificado después por las 16 de interfaz.

El caso de respuesta interrumpida inyecta un error **después** del `receive` real:
reintentar presenta el mismo receipt_id y un solo movimiento. El conflicto visual
inyecta el estado de transporte, pero aplica la inversa transaccional real S4 y
conserva los eventos; **no sustituye** las tres integraciones HTTP/PG reales.
Estas últimas ejercitan dos terminales concurrentes, ventas, rechazo tardío,
reapertura y replay usando NestJS/PG. El gap entre lectura y escritura se provoca
determinísticamente en SQLite; el comando lo rechaza y el reintento aplicado
ignora una base ya consumida.

Cuatro recorridos usan SQLite **en archivo** privado: 320/1024 px × ambos modos,
con texto 1.5, Llegó conforme, revisión sin entrada previa, doble toque y reapertura.
Otros casos cubren inválidos, cero total y una partida cero entre positivas,
parciales/otra recepción, excesos aceptados, precio cero/modificado/desconocido,
cierre/cancelación, cambio de base, descarte y recuperación de intención fallida.
Se compara el pedido original, el conteo de documentos/eventos y saldos.

Los documentos se prueban con el generador real de imagen, snapshots renombrados,
acumulado que no cambia al recibir después, precio por kg/piezas, selector cancelado,
error/reintento y dos envíos por gateway/encoder falsos. La generación falla una
vez y reintenta el mismo documento; el selector falla una vez y luego se cancela.
Tras invalidación del recibo el botón compartir queda deshabilitado. No se atribuye
impresión ni entrega física a estas verificaciones.

## Regresión global y límite del cierre

Primera global: **3487 aprobadas, 40 omitidas y 2 fallos**, anterior al último
caso de precio desconocido/estado observable del ticket. Global final con código
y pruebas congelados: **3488 aprobadas, 40 omitidas y 2 fallos**. No se declara
regresión global verde. Los dos fallos son:

- `product_supplier_ui_flow_test.dart`, «seleccionar, guardar, reabrir, cambiar
  precio y retirar último desde UI»: timeout en pumpAndSettle, línea 272. El
  mismo archivo ejecutado aislado pasa sus siete casos. No se modificó su código
  ni su expectativa. La aprobación aislada no sustituye la global fallida.
- `physical_barcode_assignment_test.dart`, «segundo plano conserva asignación y
  exige reanudar antes de agregar», línea 756: fallo previamente registrado y
  reproducido en HEAD original durante S1. No se tocó Caja para ocultarlo.

P36 y la entrega integral permanecen abiertos para S6. La final no presenta los
40 casos omitidos por guards como aprobados. El alcance público S5 sí tiene sus
16 pruebas finales sin omisiones, además de la regresión enfocada/HTTP y revisión
visual acreditadas. No hay requisitos funcionales S5 dejados como botones futuros.

## Iteraciones y correcciones

Los primeros ensayos detectaron nulabilidad al pasar la base de pedido y un
`setState` del reintento de imagen cuyo callback devolvía Future; ambos se corrigieron
antes de las ejecuciones acreditadas. Los helpers de pruebas requirieron distinguir
scroll vertical del TextField horizontal, seleccionar cantidad en lugar de precio,
y drenar explícitamente futures de limpieza bajo el reloj simulado. No se corrigió
el núcleo para satisfacer esas expectativas ni se cambiaron reglas monetarias
(precio cero se presenta como 0.00). Se cargaron fuentes solo para PNG de evidencia.
Esos intentos fallidos/interrumpidos no se cuentan como aprobaciones. La primera
suite de prerrequisitos falló por compilación del código S5 en desarrollo; la suite
final de 204 revalidó los casos S4, incluido SIGKILL, con el error corregido.

## Revisión visual

Se abrieron y revisaron PNG reales de `visual/`: captura/revisión mixta a 320 y
1024 px, conformidad en ambos modos y tickets de pedido/recepción y medido con
nombre largo. El generador usa la fuente Arial del entorno cargada como Roboto
solo para evidencia; MaterialIcons se carga desde assets de pruebas. No se alteran
fuentes de la app. Los UUID/fechas son sintéticos; algunos fixtures S4 usan época
1970. No son documentos de una compra real.

La revisión corrigió título y helper truncados en teléfono/texto 1.5. Los nombres
largos y precios/unidades se ajustan sin sobreposición; la revisión y el botón de
confirmación son accesibles por scroll. El ticket completo conserva nombres largos,
columnas e importes. Las capturas de revisión pueden mostrar el scroll intermedio;
la automatización recorre hasta confirmar y volver. Foco/teclado se simulan con
Flutter; no se acredita teclado nativo ni interacción táctil de hardware real.

## Entorno aislado y reproducción

```sh
# Flutter
dart analyze
POS_S5_VISUAL_DIR=/tmp/pos-s5-visual flutter test test/presentation/pages/gestion_inventario/pedidos
flutter test test/application/commands/proveedores test/application/sync/supplier_order_contract_test.dart test/application/sync/supplier_replenishment_availability_test.dart test/data/local/drift/supplier_order_restore_test.dart test/data/local/drift/supplier_receipt_backup_test.dart test/data/local/recovery test/application/recovery test/presentation/tickets test/application/printing
POS_SUPPLIER_SYNC_URL=<URL-del-harness-privado> flutter test --concurrency=1 test/integration/supplier_receipts_server_test.dart test/integration/supplier_orders_server_test.dart test/integration/supplier_order_rejection_test.dart
flutter test
# Vault
python3 tools/er/generar.py --fecha 2026-11-19 --check
```

Se reanudó únicamente el clúster sintético S4 `/tmp/pos-s4/pg` (PG18), loopback,
puerto 55494, usuario supplier_s4/base pos_nest_test_supplier_s4. El harness
`test/support/supplier-orders-server.ts` creó su propio schema
`seg_phase3_http_51383_1795172746458`, aplicó allí el DDL S1 y escuchó en 52349.
No cargó .env ni tocó el esquema operativo. La primera orden de arranque sin
opciones intentó el puerto predeterminado ocupado y no arrancó; se corrigió a
loopback/55494 sin detener el otro servidor. Estado de limpieza en
`entorno-y-limpieza.json`.

No cambia estructura: SQLite v11 y migración/DDL S1 conservados. No se renuevan
capturas para simular instalación; ER --check conserva las capturas acreditadas.
PostgreSQL operativo conserva pendientes de instalación previamente documentados.
No hubo build nuevo ni validación con terminal, impresora, WhatsApp real o respaldo
operativo. Rendimiento máximo, validación integral y hardware pertenecen a S6;
no se marcan aprobados por los widgets o gateways falsos.
