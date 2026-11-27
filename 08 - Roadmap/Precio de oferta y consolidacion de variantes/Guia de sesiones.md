---
tipo: guia_ejecucion
estado: sesion_6_verificada_en_ensayo_piloto_pendiente
actualizado: 2026-10-31
---

# Guía de sesiones para precio de oferta

## Estado al 2026-10-31

S1–S4 cerradas en ensayo; S5/S6 verificadas automáticamente, con hardware y
respaldo real pendientes. S6 terminó regresión, matriz por caso y procedimiento:
3249 Flutter aprobadas/27 omitidas, 812 NestJS/PostgreSQL aprobadas; no equivale a
piloto aceptado. Usuario confirma que no dispone de datos ni dispositivos de
producción. Leer [[Estado y continuidad]],
[[Evidencia/sesion-6-2026-10-31/Verificacion sesion 6]] y
[[Procedimiento de despliegue piloto y recuperacion]]. Retomar las puertas reales
cuando estén disponibles; no rehacer motor ni consolidar/desplegar por este estado.

## Forma de trabajo

Ejecutar seis sesiones consecutivas, cada una en una conversación nueva o como
continuación de la anterior. Iniciar desde este proyecto de análisis para tener
a mano el plan y las referencias a Flutter y NestJS. Cada sesión puede modificar
ambos proyectos cuando lo necesite; documentar sus cambios por repositorio.

No ejecutarlas en paralelo: comparten contratos, esquema y código. Si una sesión
queda incompleta, retomarla antes de avanzar. Las verificaciones locales pueden
hacerse con fixtures; la validación de actualización sobre producción requiere
una copia consistente del respaldo real y conocer la versión instalada.

La carpeta de análisis tiene un espacio final en su nombre:

```text
/Users/benjamin/Library/CloudStorage/GoogleDrive-benjamin94833@gmail.com/My Drive/Projects/POS/analisis 
```

En cada conversación, pegar el bloque común y después el prompt de su sesión.
Los enlaces de este documento son notas del mismo directorio.

## Bloque común para todas las sesiones

```text
Trabaja en la funcionalidad «Precio de oferta y consolidacion de variantes».
Lee AGENTS.md aplicables y estos archivos del proyecto de análisis:
- 08 - Roadmap/Precio de oferta y consolidacion de variantes/Plan de precio de oferta.md
- 08 - Roadmap/Precio de oferta y consolidacion de variantes/Guia de sesiones.md
- 08 - Roadmap/Precio de oferta y consolidacion de variantes/Estado y continuidad.md

Flutter: /Users/benjamin/Projects/POS/pos_flutter
NestJS: /Users/benjamin/Library/CloudStorage/GoogleDrive-benjamin94833@gmail.com/My Drive/Projects/POS/pos-nest

Inspecciona el estado actual y conserva cambios ajenos. Producción usa
server_sync. El botón aplica oferta a toda la venta abierta y a productos
agregados después; sin oferta se conserva normal. Costo estándar no cambia.

Esta funcionalidad requiere preservar datos: la política de reset de desarrollo
no debe borrar bases de producción. No abras la base real con una app que pueda
reiniciarla. Trabaja con fixtures y copias aisladas; no despliegues ni cambies
registros de producción en estas sesiones.

Conserva la política de eventos y referencias de cada modo. No conviertas
eventos standalone en pendientes de sincronización.

Al terminar, actualiza Estado y continuidad con decisiones, archivos y commits
si los hay, pruebas realmente ejecutadas, evidencia, límites y siguiente paso.
No marques una sesión completa si quedan requisitos o pruebas necesarias.
Plantea dudas de negocio como lista numerada; resuelve decisiones técnicas
rutinarias con el contexto existente.
```

## Sesión 1 — Contrato y decisiones

Objetivo: convertir las propuestas en un contrato implementable antes de tocar
persistencia. No requiere la base real para avanzar con el diseño.

```text
Ejecuta la sesión 1: contrato de precio de oferta.
Contrasta el plan con el código actual y documenta el contrato funcional y de
eventos, la matriz de aceptación y el mapa de archivos a modificar.

Identifica lo confirmado y consulta solo reglas de negocio pendientes que
afecten el resultado: si oferta debe ser menor o igual a normal; confirmación
del recálculo de una venta abierta; comportamiento al desactivar; cantidad
física conservada en venta medida. No atribuyas al usuario propuestas sin aceptar.

Define snapshots de precio, origen efectivo, modo por venta, legado unknown,
agrupación de líneas, condiciones esperadas y cambio global atómico e idempotente.
Resuelve la relación entre versión de precios capturados y versión histórica
de consumo. Define ausente/conservar frente a null/retirar y cómo impedir que
clientes antiguos borren oferta. Contempla CSV y edición masiva.

Define el tratamiento de borradores previos que carecen de alternativas de
precio: conservar lo cobrado/capturado y pedir revisión explícita cuando no
pueda reconstruirse la alternativa, sin inventar un precio histórico.

Define la actualización no destructiva y orden de despliegue. Usa el respaldo
real si está disponible; si falta, registra qué queda sin validar. No cambies
datos ni implementes todavía el botón. Termina con contratos, ejemplos de
payload y casos verificables suficientes para las sesiones siguientes.
```

Salida: contrato documentado y decisiones necesarias cerradas. Si queda una
decisión esencial pendiente, registrar el bloqueo de esa parte antes de avanzar.

## Sesión 2 — Esquemas seguros y recepción del servidor

Objetivo: dejar preparada persistencia y recepción compatibles antes de habilitar
escrituras desde la app. Autoriza cambios de código, no despliegue.

```text
Ejecuta la sesión 2 usando el contrato cerrado de la sesión 1.
Implementa migraciones no destructivas SQLite/PostgreSQL para el alcance
completo del contrato. Coordina arranque, detección de esquema y restore para
que migren bases reconocidas y conserven intactas las desconocidas al rechazarlas.

Implementa en NestJS entidades, contratos, validadores, handlers de producto y
venta, proyecciones y conflictos necesarios para aceptar y conservar oferta y
snapshots nuevos. Conserva la lectura de eventos históricos y aplica la política
acordada para clientes antiguos, campo ausente y null explícito.

Prueba migración, segunda apertura, restore, replay, idempotencia y protección
ante escrituras antiguas. Comprueba que ventas, eventos y saldos anteriores
permanezcan. Usa PostgreSQL y SQLite de ensayo, nunca producción. Regenera
Drift y ejecuta los checks pertinentes; documenta cualquier límite real.
No declares compatible la base de producción sin ensayar su esquema real.
No habilites todavía el uso comercial de oferta.
```

Salida: persistencia y receptor compatibles, con evidencia de actualización
segura sobre los esquemas ensayados. Si faltó base real, esa validación queda
expresamente pendiente para la salida a producción.

## Sesión 3 — Catálogo Flutter y edición de oferta

Objetivo: configurar oferta sin perderla en otras ediciones del catálogo.

```text
Ejecuta la sesión 3: catálogo Flutter con precio de oferta.
Implementa dominio, comandos, payloads tipados, handlers, proyecciones,
repositorios y comparación/restauración de bases conforme al contrato.
Agrega oferta al editor de variantes y a edición masiva con conservar,
establecer y retirar explícitamente. Actualiza CSV según el contrato acordado.

Audita todas las escrituras de producto completo, incluyendo barcode,
proveedores, recetas y seguimiento: ninguna omisión debe borrar oferta.
Prueba alta, cambio, retiro, importación antigua/nueva, conflicto y propagación
entre dos terminales de ensayo. Verifica reglas server_sync y standalone.
Ejecuta generación Drift si corresponde, dart analyze y flutter test; registra
resultados y problemas preexistentes. Caja seguirá usando su flujo vigente
hasta la sesión siguiente. No consolides variantes ni cambies stock.
```

Salida: oferta editable y conservada en todos los recorridos de catálogo, con
sincronización y conflictos probados.

## Sesión 4 — Motor de precios del borrador y cobro

Objetivo: resolver la venta y su persistencia antes de conectar el botón.

```text
Ejecuta la sesión 4: lógica de precio efectivo por venta y línea.
Implementa el comando/evento de cambio global atómico, revisión esperada,
idempotencia, persistencia de modo por venta y snapshots acordados.
Resuelve activar/desactivar, líneas sin oferta, agrupación, nuevas líneas,
cambios posteriores de catálogo y borradores legados según contrato.

Integra captura por piezas, peso e importe y todos los puntos de entrada para
que resuelvan el mismo precio efectivo. Conserva cantidad física cuando cambie
tarifa sobre líneas medidas existentes. Verifica redondeo y límites de totales.

Integra confirmación y recepción de ventas, ticket, reportes y ajustes para
preservar precio/costo históricos y devolver el importe realmente cobrado.
Completa cualquier adaptación contractual de NestJS detectada y sus pruebas.
Prueba carrera cobro/cambio de tarifa, rollback ante fallo y reintento.
Ejecuta checks requeridos. No incorpores aún selector por producto ni migres datos.
```

Salida: casos de venta verificables mediante comandos, con atomicidad y
compatibilidad histórica; el botón todavía puede estar desconectado.

## Sesión 5 — Botón de Caja e integración visual

Objetivo: completar el recorrido del cajero sobre lógica ya verificada.

```text
Ejecuta la sesión 5: interfaz de precio de oferta en Caja.
Conecta el botón global al comando implementado, muestra estado por venta,
precio efectivo y la revisión de total acordada. Cubre venta vacía y mixta,
activación/desactivación, falta de oferta, errores y protección contra doble acción.

Verifica productos existentes y agregados después mediante búsqueda, HID,
cámara, captura manual y venta medida; las rutas usarán el mismo criterio de
precio. Comprueba pestañas, reinicio, nueva venta normal, cambios de catálogo
y borradores antiguos. No introduzcas selección individual por producto aún.

Revisa visualmente pantallas relevantes y prueba el recorrido hasta cobro y
ticket. Ejecuta dart analyze y flutter test, más pruebas de integración útiles.
Registra qué se verificó en dispositivo real y qué solo con pruebas automatizadas.
```

Salida: flujo completo de Caja utilizable en entorno de ensayo y evidencia
visual/funcional, con límites de hardware indicados.

## Sesión 6 — Regresión, ensayo real y preparación de despliegue

Objetivo: decidir con evidencia si la función está lista para un piloto.

```text
Ejecuta la sesión 6: verificación integral y preparación de producción.
Revisa lo implementado contra el contrato y la matriz de aceptación. Corrige
fallos del alcance y ejecuta checks finales de Flutter y NestJS/PostgreSQL.

Ensaya actualización y restore con una copia consistente del respaldo real
si está disponible. Nunca conectes la copia con identidad duplicada a producción.
Comprueba integridad, historial, pagos, saldos, eventos y checkpoints, arranque
sin reset, ida/vuelta entre terminales, conflictos, cliente antiguo y dispositivo
nuevo reconstruido desde eventos. Prueba ventas normales y con oferta,
devoluciones históricas y ventas offline tardías.

Entrega evidencia, versiones/migraciones exactas, orden de despliegue,
procedimiento de recuperación y checklist concreto para un piloto supervisado.
Si falta el respaldo, entorno o prueba física necesaria, indica exactamente qué
puede declararse verificado y qué impide declarar preparación de producción.
No despliegues ni ejecutes la consolidación masiva en esta sesión.
```

Salida: informe de preparación para piloto o lista explícita de pendientes.
La migración masiva de variantes se aborda después mediante
[[Estrategia de migracion de datos]], con su manifiesto y ensayo propios.

## Cómo retomar una sesión incompleta

Pegar bloque común y este texto, cambiando N por su número:

```text
Retoma la sesión N desde Estado y continuidad. Verifica primero código y
evidencia existentes. Completa pendientes de esa sesión sin rehacer lo que ya
está terminado. Actualiza continuidad y deja un cierre verificable.
```


## Evidencia de ejecución S4 — 2026-10-31

Motor/cobro cerrados en ensayo; S5 lista para empezar. Véase
[[Evidencia/sesion-4-2026-10-31/Verificacion sesion 4]] y [[Estado y continuidad]].
3218 Flutter aprobadas/27 omitidas, 8 HTTP de oferta ejecutadas, analyze/Drift
correctos y 132 PostgreSQL/NestJS pertinentes aprobadas. Sin despliegue ni
certificación de producción. La UI del botón y confirmación de preview sigue en S5.


## Evidencia de ejecución S5 — 2026-10-31

Interfaz conectada y verificada automáticamente. **3238 aprobadas / 35 omitidas, sin fallos**, analyze limpio,
20 casos UI y 35 asignación/alta/pesaje focalizados, 23 PNG legibles. Sin cambios
Drift/NestJS ni nuevo ensayo HTTP. Hardware real pendiente: no declarar cierre
integral S5 o preparación de producción. Inicio de S6 en continuidad y evidencia.
