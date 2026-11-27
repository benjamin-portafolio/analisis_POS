---
tipo: evidencia
sesion: 3
actualizado: 2026-10-30
estado: catalogo_implementado_y_verificado_en_ensayo_aislado
---

# Sesión 3 — catálogo Flutter y edición de oferta

Oferta configurable individualmente, en edición masiva y por CSV, con
conservar/establecer/retirar y conservación de snapshots completos. **Sesión 3
cerrada en fixtures y entorno HTTP aislado.** Producción no certificada ni
desplegada. Caja conserva su comportamiento y no tiene nuevo botón.

## Punto de partida y dependencias verificadas

Flutter HEAD `084b10cd5a7d31a068ae0215472d12ef4114478c`; NestJS HEAD
`b99481021535e39707db7d086c54716950ea324f`. Ambos tenían los cambios sin commit de
S2. Se conservaron, junto con cambios ajenos del análisis. No hubo commits.
Se leyeron AGENTS aplicables, plan, guía, continuidad, contrato cerrado, mapa,
matriz y evidencia S2. N1–N4 ya estaban confirmadas; no se volvieron a consultar.

S1 estaba cerrada documentalmente. S2 sí aportaba esquema SQLite 9, actualización
segura v8 acreditada, contratos/proyección/undo, recepción y capacidad del servidor;
no aportaba aún los escritores completos del catálogo. El hash del fixture v2
sigue idéntico a S2 en ambos repositorios:
`f5857a8f97dcc35d22028a0aa2611edada00b3149d074fa02428b9dc675fa8db`.
Se reejecutaron los 93 casos pertinentes Nest/PostgreSQL y la suite Flutter con
los tests S2. No se cambió el esquema ni la actualización segura. No se requirió
corregir NestJS: su diff final es byte por byte el mismo que al comenzar S3.

No quedaron dependencias impeditivas para S3. El respaldo/versiones instaladas,
ensayo con datos reales y hardware permanecen pendientes para producción y
etapas siguientes; no se sustituyen por pruebas sintéticas.

## Implementación y decisiones de aplicación

- Dominio de detalle/listado y repositorio leen oferta. Comandos/formularios
  separan valor leído e intención; copias, edición simple y avanzada conservan.
- `ProductoCommandService` superpone intención sobre la variante releída por ID;
  conserva oferta/presencia en barcode, proveedores, receta, mínimo, CSV y masiva.
  Primera edición explícita promueve uniformemente before/after, también null.
  N1 se valida al editar normal; no se recorta oferta automáticamente.
- Editor de variantes muestra «Sin oferta» y distingue no tocar de vaciar. La
  tarea masiva «Precio de oferta» usa captura modal y revisión antes/después.
  El modal posee su controller hasta terminar la animación de cierre.
- Diario mantiene ausencia/conservar frente a `offer_minor: null`/retirar. No
  cambia su identidad v1 ni reinterpreta operaciones anteriores. Reabre intención
  y resultado en SQLite real; reintento aplicado devuelve el resultado original.
- CSV actual: 14 columnas; anteriores de 10 y 12 admitidas. Acción/celda vacías
  conservan; importe sin acción establece; retirar exige vacío; contradicciones,
  cero, texto null y exceso de decimales se rechazan. Exportación de null conocido
  retira; null desconocido conserva. Revisión y UI muestran diferencias de oferta.
- Se aplica el contrato cerrado de importes **sin redondeo silencioso**, también
  al normal/costo del CSV. Los fixtures antiguos que usaban 18.005 para otra
  finalidad ahora usan 18.01; hay pruebas específicas que rechazan el exceso.
- La preparación CSV añade una lectura por conjunto de los eventos base para
  acreditar presencia; no consulta todo el historial ni hace N+1. Las aserciones
  de rendimiento pasan de seis a siete lecturas, incluso con 500 existentes en
  catálogo de 10000. No-op sigue sin escrituras.
- Capacidad por endpoint, persistida para trabajo offline, inyectada en las dos
  composiciones productivas de comandos (DI y diario). Standalone no la lee ni
  usa red. Push comprueba `offer_pricing_v2` antes de producto v2. Recursos
  independientes conservan el orden causal habitual; no se envía el producto a
  un receptor incompatible.

Auditoría detallada y evidencia por ruta: [[Auditoria de escrituras]]. Inventario
de los 55 archivos Flutter de S3 en `flutter-archivos.txt` y hashes en
`archivos-sesion3.json`. `flutter-session3.patch` es el delta contra el árbol
inicial de esta sesión, **no** un diff que atribuya a S3 los cambios previos S2.
La nota Flutter `docs/offer_pricing_catalog.md` describe los contratos operativos.

## Pruebas realmente ejecutadas

| Verificación | Resultado |
|---|---|
| `dart analyze` final | Sin incidencias |
| `flutter test --no-pub --reporter expanded` | 3147 correctas, 33 omitidas, sin fallos |
| Núcleo específico de catálogo/UI/capacidad | 24 correctas; incluido en suite global |
| Fallo SQL masivo y reintento, ambos modos | 2 correctas adicionales, ejecutadas tras iniciar la suite global |
| CSV y conservación/reintento en disco | 44 correctas en ejecución focalizada; incluidas después en suite global |
| Regresión masiva, importador y exportador | 130 correctas en última focalizada de esas áreas; suite global vuelve a cubrirlas |
| HTTP NestJS/PostgreSQL | 6 correctas, ninguna omitida en ejecución con endpoint |
| Contrato/receptor/migración NestJS/PostgreSQL S2 | 93 correctas en 4 suites |
| Generación Drift en S3 | No requerida: no cambian tablas, esquema 9 ni generado |
| `git diff --check` F/N | Correcto |

Los dos casos de fallo SQL se añadieron después de iniciar la última suite
global; se ejecutaron por separado, no se atribuyen a su conteo. Los 6 HTTP se
omiten dentro de la suite sin variables y se ejecutaron aparte contra servidor
real aislado. Las otras 27 integraciones optativas anteriores no se presentan
como ejecutadas en S3. No se repitió la suite global PostgreSQL: el fallo
financiero intermitente y diagnósticos de specs previamente documentados en S2
siguen fuera del alcance; los 93 casos pertinentes sí pasan. No se modificó ese
código ni se afirmó resolverlo.

Las primeras pasadas detectaron regresiones introducidas y expectativas de
contrato anteriores: encabezados de 12 columnas, redondeo, presencia en fixtures,
capacidad en DI, espacio/foco/accesibilidad en masiva y ciclo de vida del modal.
Se corrigieron y se conservaron logs de las pasadas amplias iniciales. La
penúltima suite tuvo solo dos expectativas de cero lecturas de historial;
la lectura acotada necesaria de bases se hizo explícita, pasó la focalizada de
44 y la última suite global quedó verde. Esos fallos **no** se atribuyen a defectos
preexistentes. Los cambios de formato ajenos al alcance se retiraron, restaurando
el contenido inicial incluyendo el patch S2.

## HTTP y aislamiento

Cada terminal utiliza su propio SQLite en disco y device_id ficticio; una tercera
reconstruye desde eventos. No se copió una identidad de producción. Servidor de
ensayo: `test/support/variant-tracking-server.ts`, sin AppModule/.env, endpoint
loopback registrado en `http.json`, schema `seg_phase3_http_47844_1793406850970`.
PostgreSQL nuevo en `/tmp/pos-offer-session3/pgdata`, usuario `offer_test`,
`127.0.0.1:55443`, base `pos_nest_test_offer_s3`. Harness y cluster detenidos al
terminar; `isolation-stop.log` acredita que PostgreSQL no sigue ejecutándose.

Los seis recorridos HTTP acreditan:

1. Alta/cambio/retirada, copia en otra terminal, duplicado, reinicio y replay de
   catálogo desde cero con null conocido, inventario intacto.
2. Concurrencia entre oferta y barcode de otra variante, preflight, conflicto
   de cadena, reporte, resolución desde base oficial y undo tardío seguro.
3. Rechazo real de before manipulado, restauración de oferta/cadena tras
   reapertura y conservación de un sucesor oficial posterior.
4. Borrado optimista de escritor antiguo rechazado, restaurando valores/presencia.
5. Health sin capacidad (proxy filtra solo ese campo de la respuesta del servidor
   real): ningún producto enviado y pendientes intactos; después sincroniza.
6. Respuesta perdida después de commit real: SQLite reabre pending, push recibe
   duplicate y conserva el mismo evento/precio sin duplicar efectos.

Los proxies no simulan aceptación, conflicto ni almacenamiento. No son pruebas
con tablets, lectores físicos o servidor de producción. No hubo despliegue,
consolidación, traslado de stock ni cambios de datos reales.

## Reproducción

En Flutter:

```sh
dart analyze
flutter test --no-pub --reporter expanded
flutter test --no-pub test/application/commands/articulos/offer_catalog_test.dart test/application/commands/articulos/offer_bulk_rollback_test.dart test/application/sync/offer_pricing_availability_test.dart test/presentation/pages/gestion_inventario/articulos/offer_editor_test.dart
```

Para HTTP, iniciar PostgreSQL **nuevo** con initdb y puerto libre de loopback;
crear una base `pos_nest_test_*`. Desde NestJS, con DATABASE_HOST/PORT/USER/
PASSWORD/NAME explícitos y POS_PHASE3_URL_FILE en directorio temporal, ejecutar
`npx ts-node test/support/variant-tracking-server.ts`. Leer su URL/schema y usar
POS_OFFER_SYNC_URL/POS_OFFER_PG_SCHEMA en la prueba
`flutter test --no-pub test/integration/offer_catalog_server_test.dart --reporter expanded`.
No reutilizar endpoints o bases reales. Los 93 casos se ejecutan con esas variables,
RUN_POSTGRES_INTEGRATION=1 y los cuatro specs de oferta/receptor/venta/migración
indicados en `nest-targeted.log.gz`. Logs extensos comprimidos junto a esta nota.

## Continuidad

S4 puede iniciar usando estos escritores y las bases seguras de S2. Implementar
captura comercial v2 y motor/snapshots del borrador, tarifa global atómica,
revisión/idempotencia/carrera de cobro y legado según contrato, todavía sin botón.
No inferir que las ventas actuales ya capturan oferta: Caja sigue en su flujo
vigente. El respaldo real, inventario de versiones/terminales y preparación de
piloto permanecen para S6; no avanzar a producción ni consolidación por este cierre.
