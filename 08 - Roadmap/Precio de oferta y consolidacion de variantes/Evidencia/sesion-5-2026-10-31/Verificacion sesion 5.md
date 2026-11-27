---
tipo: evidencia
sesion: 5
actualizado: 2026-10-31
estado: implementada_verificada_automatizada_validacion_fisica_pendiente
---

# Sesión 5 — botón de Caja e integración visual

Botón «Precio de oferta» conectado al motor persistido de S4. Captura, revisión,
cobro y ticket verificados con SQLite aislada y widgets reales. **Implementación
terminada y verificada automáticamente; validación física pendiente.** No se declara
cierre integral en dispositivos ni preparación de producción. No hubo despliegue,
consolidación, migraciones de negocio ni acceso a bases o servidor reales.

## Base y dependencias comprobadas

Se leyeron AGENTS de análisis/Flutter/NestJS, plan, guía, continuidad, contrato
cerrado, mapa, matriz y evidencias S2–S4. N1–N4 se conservaron. Flutter HEAD
`084b10cd5a7d31a068ae0215472d12ef4114478c` con S2–S4 sin commit; inventario inicial
`flutter-before-status.txt`. El análisis y NestJS también tenían cambios ajenos,
conservados. No se hicieron commits. El patch adjunto es incremental contra los
archivos al inicio de S5, incluyendo archivos nuevos anteriores; no contra HEAD.

Se cotejaron comando/preview/handler de tarifa, resolución efectiva, guardas de
captura, DAO transaccional, lectura coherente de cabecera/líneas y confirmación.
La focalizada inicial del motor S4 más Caja/pestañas pasó **71 pruebas**. La suite
completa posterior vuelve a ejercitar motor, migraciones, catálogo y regresiones.
No se encontró una ruta de captura que omitiera el resolver S4. Las dependencias
faltantes eran de presentación y transporte de revisión completa hacia pago.
No se modificaron NestJS, esquemas, generated Drift, reset/restore o sincronización.
La evidencia PostgreSQL/HTTP de S2–S4 es histórica, no una nueva ejecución S5.

## Cambios y comportamiento

- Caja observa `pricingMode` persistido de la venta. El botón muestra Normal/Activo,
  icono y estado semántico toggled. No hay booleano optimista de tarifa ni ajuste
  global que afecte otras ventas/terminales.
- Vacía cambia inmediatamente; con líneas, `SalePricingReviewDialog` presenta
  tarifa anterior/nueva, totales, líneas que cambian de importe, solo de origen
  y sin oferta. Confirmar envía exactamente el comando/base del preview; cancelar
  no llama a cambiar tarifa ni escribe evento. No se agregan confirmaciones extra.
- Reutiliza `_runAction`: bloquea doble pulsación, cobro, edición, pestañas y
  navegación durante la acción; drena/pausa HID y restaura su modo/foco. Las reglas
  de precio permanecen en aplicación/dominio.
- Conserva el UUID al reintentar la misma intención sobre la misma base. Relee
  mediante suscripción al repositorio al terminar, también después de error o
  respuesta interrumpida. Botón, líneas y total siempre provienen de una lectura
  persistida conjunta. No anuncia éxito antes del commit.
- Las etiquetas usan `effectivePriceOrigin`: «Oferta aplicada», normal sin oferta
  capturada o tarifa sin acreditar para legado. Oferta global no etiqueta falsamente
  el fallback normal; igualdad de importes tampoco deduce origen.
- Legado conserva importes; preview bloqueado explica terminar con los originales
  o recapturar. Incompatibilidad de receptor explica conexión/actualización sin
  mostrar el identificador técnico de capacidad al cajero. No realiza nueva red.
- Pago recibe `expectedVersion`, evento y total para efectivo/transferencia/crédito.
  `SaleDraftChangedException` identifica el rechazo ya existente en el motor y
  devuelve a Caja, mostrando la venta actual y mensaje para revisarla antes de cobrar.
  Otros errores conservan el formulario. No cambia la lógica financiera.
- Desactivar usa normal capturado. Cambiar catálogo conserva la captura y nuevas
  condiciones se resuelven al agregar. Edición de cantidades conserva snapshots;
  peso/importe conserva cantidad física al alternar.
- El cobro y ticket continúan leyendo snapshots efectivos. En el recorrido visual:
  normal $59.00 → oferta $44.00; agregado repetido a $20.00 produce total $64.00;
  transferencia y ticket guardan $64.00, con líneas $40.00 y $24.00.

## Verificación ejecutada

| Ejecución | Resultado |
|---|---|
| `dart analyze` | Sin incidencias (`analyze-final.log`) |
| Motor S4 + Caja + pestañas inicial | 71 aprobadas (`baseline-motor-ui.log`) |
| Nueva UI integrada y capturas visuales | 20 aprobadas (`ui-final.log`) |
| Asignación/alta/báscula, ambos modos y plataformas simuladas | 35 aprobadas (`capture-extra.log`) |
| `flutter test --no-pub --reporter expanded`, sin variables HTTP | 3238 aprobadas / 35 omitidas, sin fallos |
| `git diff --check` | Sin incidencias |
| Generación Drift | No corresponde: ninguna tabla ni esquema cambió; generado idéntico al inicial |
| Servidor | No modificado; no se ejecutaron nuevas pruebas NestJS/PostgreSQL/HTTP |

Los conjuntos focalizados se solapan con la suite completa; no sumar sus conteos.
Las 35 integraciones optativas sin entorno se omiten de forma explícita, incluidas
las 8 HTTP de oferta. Su evidencia anterior no se presenta como ejecutada de nuevo.
El conjunto de S5 añade 20 casos de UI y 8 casos a asignación/alta/pesaje.

## Rutas realmente ejercitadas

| Ruta o condición | Evidencia automatizada S5 |
|---|---|
| Vacía, productos posteriores, pestañas y nueva normal | Botón real con repositorio/comandos SQLite y selección por UUID |
| Mezcla, sin oferta, oferta igual a normal | Preview/origen explícitos; misma suma no implica misma tarifa |
| Cancelar y desactivar tras cambiar catálogo | Comparación de todas las tablas al cancelar; normal original al desactivar |
| Reinicio | Cerrar/reabrir SQLite temporal en disco y reconstruir Caja con nuevo repositorio |
| Doble acción, fallo antes de aplicar, respuesta perdida | Espera controlada, mismo UUID de retry y recuperación del estado guardado |
| Línea añadida durante revisión | Comando obsoleto rechaza completo y se muestra total actual, luego nueva revisión |
| Cobro abierto y tarifa cambia externamente | Cobro viejo rechazado; retorna a Caja con oferta/total actuales sin cobrar |
| Búsqueda manual y agregado repetido por piezas | Caja → búsqueda real → comando guardado → total → cobro/ticket |
| Lector HID | Teclado/Enter/TextInputAction simulados sobre lector real; oferta y foco restaurado |
| Cámara | Plugin nativo fake, widget/controller/coordinador reales; oferta activa y regreso a Caja |
| Peso/cantidad e importe | Diálogo real a $40/kg: 700g/$28 y 250g/$10; desactivar conserva 700g/$35 y 250g/$12.50 |
| Edición de cantidades | Editor real por piezas y medida; precio efectivo/capturado conservado |
| Barcode desconocido, asignación | HID en ambos modos y cámara; oferta $4.00 conservada y agregada a la venta original |
| Alta desde Caja | HID, búsqueda y cámara; oferta de $9.00 capturada al alta dentro de venta con oferta activa |
| Báscula | Asignación + pesaje fake Windows: 750g a oferta $16/kg produce $12.00, total mixto $22.00; sin hardware |
| Receptor incompatible / legado | Mensajes accionables; no cambia venta ni inventa alternativas |

Las rutas de entrada reutilizan `prepararCaptura`/`capture.bind` de búsqueda o del
coordinador HID/cámara; asignación y alta vuelven a ese coordinador. Se revisó
código y se ejecutaron sus pruebas. No se cambió esa lógica, ni se duplicó el
resolver en widgets. Los tests del motor/regresión cubren rollback real SQL,
refs por modo, redondeos, stock/costo y guardas de catálogo/tarifa/revisión.

## Evidencia visual y accesibilidad

`visual/` contiene 23 PNG generados por widgets y renderer de ticket reales sobre
fixtures. No son capturas de una tablet física. Tamaños lógicos: **360×740**,
**800×1280**, **1280×800**; errores a **420×950** y texto **160 %** a 360×740.
Se cargaron Roboto y MaterialIcons del SDK Flutter para lectura visual; no se
modificaron assets ni fuentes de producción. Tests sin variables usan fuentes
habituales de prueba. Estado semántico del botón se verifica automáticamente.

Se inspeccionaron Caja normal/oferta, revisión, errores de revisión/legado/cobro,
pago y ticket. Importes y etiquetas son legibles, no hay RenderFlex overflow ni
excepciones de layout. El diálogo se desplaza al ampliar texto, mantiene acciones
accesibles y confirma solo el preview. El ticket se desplaza hasta total/pago;
las capturas `ticket-total-*` lo muestran. Conserva el wrap habitual de columnas.
La revisión usa etiquetas separadas de tarifa anterior/nueva para evitar depender
de un glifo de flecha que no estaba en la fuente de captura.

Ejemplos:

![Caja con venta mixta](visual/caja-oferta-360x740.png)
![Revisión](visual/revision-360x740.png)
![Ticket con total cobrado](visual/ticket-total-360x740.png)

## Incidencias durante la ejecución

Los primeros tests nuevos tuvieron errores de compilación (Finder, parámetro de
helper), espera de SQLite en reloj simulado y liberación tardía de SemanticsHandle.
Se corrigieron en el harness. HID simulado necesitaba también TextInputAction.done
para Android. Los primeros PNG con Ahem eran ilegibles y se regeneraron con fuentes.
La flecha de la tarifa carecía de glifo en la captura y se sustituyó por texto claro.

Una suite amplia se interrumpió para fijar textos. Otra coincidió con la edición
de textos/asserts y compiló versiones diferentes del diálogo/test, fallando la
expectativa «Tarifa actual: Normal». Se conservó como `flutter-full-during-text-change`
y se repitió la suite completa con fuentes de código fijas. No se atribuyen estos
fallos a defectos preexistentes ni se usa una pasada parcial como evidencia final.
Logs de iteraciones se conservan comprimidos en `desarrollo/`.

## Límites y continuidad

No se ejecutó app instalada, cámara/lector HID/báscula/impresora físicos, corte de
energía, actualización con respaldo real ni piloto. No se probó físicamente
Windows/Android/iOS/tablet: cambiar TargetPlatform en tests no equivale a dispositivo.
No se envió ticket, compartió con terceros ni realizó transacción comercial.
Standalone conserva `not_required`, refs solo en server_sync y sin red standalone.
Los tests usan identidades ficticias y SQLite en memoria/disco temporal; capacidades
simuladas locales, cámara y báscula fake. Ningún ensayo apunta al servidor real.

**No declarar cierre integral S5 ni habilitar producción por estas pruebas.**
Pendiente: repetir en los dispositivos usados el cambio/revisión/cancelación,
lector/cámara/báscula, foco, navegación y ticket físico. No se detectan pendientes
funcionales de software del alcance S5 en el ensayo automatizado. S6 puede iniciar
su regresión con esta evidencia y debe resolver esos pendientes junto al respaldo,
versiones instaladas, receptor/terminales y procedimiento de piloto. Conservar
límites financieros anteriores de S2 hasta reevaluación controlada propia.

Reproducción desde Flutter:

```sh
dart analyze
flutter test --no-pub --reporter expanded
flutter test --no-pub test/presentation/pages/caja/physical_barcode_assignment_test.dart --reporter expanded
POS_OFFER_VISUAL_DIR=/tmp/pos-offer-s5-visual POS_OFFER_VISUAL_FONTS=/opt/homebrew/share/flutter/bin/cache/artifacts/material_fonts flutter test --no-pub test/presentation/pages/caja/offer_pricing_ui_test.dart --reporter expanded
```

Adaptar el directorio del SDK de fuentes al host. No conectar una copia con
identidad de producción a ningún servidor real. Archivos/hashes y patch incremental:
`archivos-sesion5.json`, `flutter-archivos.txt`, `flutter-sesion5.patch`.
