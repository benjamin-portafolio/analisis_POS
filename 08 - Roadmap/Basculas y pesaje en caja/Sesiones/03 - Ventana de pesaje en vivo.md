---
tipo: sesion_implementacion
estado: implementada_probada_sin_acceso_desde_lectores
sesion: 3
revision_plan: 1
actualizado: 2026-10-20
---

# Sesión 3: ventana de pesaje e importe en vivo

## Instrucción para retomar

Implementa la sesión 3 del [[08 - Roadmap/Basculas y pesaje en caja/Plan de implementacion|plan]]. Lee [[08 - Roadmap/Basculas y pesaje en caja/Estado y continuidad|continuidad]], [[08 - Roadmap/Basculas y pesaje en caja/Matriz de verificacion|matriz]], AGENTS y las condiciones reales fijadas en sesión 1. Proyecto: C:/Users/Benjamin/Documents/Proyects/POS/pos_flutter.

## Entrega

1. Crear ventana/controlador separados para pesaje de Caja, inyectando condiciones, borrador observable, perfil y servicio de sesión. Mantener SaleQuantityDialog manual y los demás accesos con su comportamiento actual.
2. Mostrar producto/variante, precio/referencia real, báscula, peso y cobro actual destacado; acumulación prevista si aplica. No añadir campo de importe objetivo ni aceptación automática al llegar a $20.
3. Comenzar esperando lectura de la sesión nueva. Convertir masa exactamente a gramos enteros y a la unidad del producto mediante el codec. Reutilizar MeasuredSaleCalculator y MeasuredSalePreview. No double ni ceil sobre el peso físico.
4. Invalidar positividad/importe al recibir cero, negativo, error, sobrecarga, unidad inválida o subgramo no representable. Aplicar frescura con reloj monotónico y temporizador, incluso sin nuevas lecturas. Resolver/documentar la política de estabilidad del plan conforme al protocolo observado.
5. Enter deliberado y Aceptar comparten aceptación única. Capturar la muestra efectivamente presentada y las condiciones revisadas; congelar esa intención para que otra trama no la cambie. Proteger actualización pendiente de render, doble clic, tecla repetida y aceptación al abrir el modal.
6. Devolver SaleQuantityFormResult: measuredQuantity con peso real en unidad de producto, targetAmountMinor = null, unidad/precio/referencia esperados y cantidad visible. La ventana no ejecuta un comando ni escribe eventos.
7. Cancelar devuelve null. Ante error ofrecer Reintentar, captura manual explícita o Cancelar. Antes del recorrido manual liberar báscula y descartar su cantidad. No seleccionar otro dispositivo automáticamente.
8. Cerrar/pausar y descartar muestra al perder foco de ventana, actividad o ruta. Al volver, pedir reanudación explícita y lectura nueva. Liberar conexión y suscripciones en todas las salidas, incluso mientras abre/lee.

## Verificación

Cubrir B16–B26 y B36 con gateway/clock falsos, además de cierre de B23. Ejemplos obligatorios: 400 g y 430 g a $50/kg; producto en g con referencia 100 g; precio que genera fracciones de centavo al acumular; peso subgramo y overflow.

Verificar que el importe visible coincide con el comando que se obtendría del resultado, que lecturas posteriores no alteran la aceptación y que el temporizador vuelve inválida una muestra sin esperar otra trama. Ejecutar dart analyze y flutter test.

## Criterio de salida

Ventana probada con simulación del flujo completo de lectura/aceptación/cancelación, cálculo exacto y ciclo de vida. Si esta sesión termina antes de integración, registrar expresamente que el componente está probado pero aún sin acceso desde los lectores; esa es una entrega intermedia del plan, no una funcionalidad publicada.

Actualizar continuidad, guía y matriz con política aplicada, resultados y siguiente paso: sesión 4. No habilitar el componente en buscador o edición para darle un uso fuera del alcance acordado.


## Resultado implementado — 2026-10-20

Ventana y controlador en `lib/presentation/pages/caja/weighing/`:
`sale_weighing_dialog.dart` y `sale_weighing_controller.dart`. Se reutilizan perfil,
servicio exclusivo, parser y protocolo de S1–S2 sin cambios. No se modifica
SaleQuantityDialog ni se conectan lectores, buscador o edición.

Política aplicada: estabilidad desconocida del protocolo observado, confirmación
manual de lectura válida/positiva/representable/reciente. Consultas objetivo 250 ms,
frescura 2 s con reloj monotónico del servicio y temporizador aun sin nuevas tramas.
No se infiere estabilidad ni se redondea subgramo. Cantidad/importe/acumulación usan
codec y calculadora/vista previa existentes.

El frame presentado acredita una revisión; una actualización pendiente de render
bloquea aceptar. Enter nuevo y botón congelan una sola intención antes del cierre,
con cantidad real y `targetAmountMinor = null`. Se conservan condiciones esperadas
para revalidación del comando. Cierre pendiente/fallido mantiene exclusión; manual
libera primero y relee condiciones sin trasladar el peso. Foco/actividad/ruta obligan
a reanudación explícita y lectura nueva.

B16–B26/B36 cubiertos en el alcance de componente: 34 pruebas nuevas en
`test/presentation/pages/caja/weighing/`, incluidas 5 con comando/SQLite reales.
`dart analyze` sin incidencias; regresión focalizada **156 aprobadas, 1 omisión
intencional de hardware**. Incluye las pruebas anteriores de básculas/DI/manual.
Logs, hashes, comando exacto y suite global en
[[08 - Roadmap/Basculas y pesaje en caja/Evidencia/2026-10-20-sesion-3/README|evidencia S3]].
No se abrió hardware, repitió build Windows ni modificó esquema/dependencias.

1. **La ventana está probada pero todavía sin acceso desde los lectores, pendiente
   de sesión 4.** La cola, el rechazo visible del comando y la escritura única se
   integrarán allí; esta ventana nunca escribe eventos.
2. Conservar B21/B24 físicos y los pendientes físicos S1–S2/B38. No se declara
   compatibilidad física completa ni cierre global por tener dobles aprobados.


### Resultado final de suite global S3

`flutter test --reporter expanded`: **2598 aprobadas, 74 fallos y 24 omisiones**
(23 HTTP condicionadas por entorno y 1 prueba física optativa). **Ningún fallo de
básculas/pesaje. La suite global no está verde.** Los 74 casos fallidos coinciden
con casos fallidos de S2; no hubo casos fallidos exclusivos de esta revisión final.
Contraste por nombre de caso: `session2_comparison.json`; detalle en
`failed_cases.txt` y `flutter_test.txt` de evidencia S3. No se corrigieron flujos ajenos.

La corrida previa a la corrección final de ciclo de vida tuvo 2594 aprobadas,
76 fallos y 24 omisiones. Incluyó restore de mínimos serverSync con `No element`
en `_edit:226`, que pasó en la corrida final; no se presenta ese caso como
reproducido en HEAD original. Hay variación entre corridas, como en S1–S2.
B37 sigue sin cierre global. No se atribuye el build de S1 a esta revisión.
