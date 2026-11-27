---
tipo: evidencia_verificacion
sesion: 5
estado: completa_con_vinculacion
actualizado: 2026-11-10
---

# Verificación vigente S5 — cierre de continuación

**S5 completa** según [[Cierre tecnico S4-S5]] y [[Estado y continuidad]].
La evidencia final está en `Evidencia/Continuacion-S4-S5/README.md`: integración
comercial real aislada, pruebas negativas/crashes y regresiones con alcance temporal
explícito. S6 no iniciada; no se acredita recuperación productiva.

## Fotografía histórica anterior — parcial en su fecha

Lo que sigue conserva la entrega original. Sus pendientes y afirmaciones de
capacidad describen ese momento, anterior al cierre enlazado arriba.


# Verificación S5 — preparación parcial

**S5 no está completa.** Se ejecutó primero el contraste de S1–S4 y se documentó
la dependencia técnica antes de implementar las partes independientes. Se añaden
accesos, diagnóstico local y comprobación de destino, sin habilitar transferencia,
publicación o vinculación. No se avanzó a S6. Esta entrega no reemplaza los criterios
de cierre de S4/S5 por una recuperación de catálogo.

## Auditoría posterior

Estado vigente: [[Auditoria S4-S5]] y [[Estado y continuidad]]. S4 se amplió sin
cerrarse; S5 sigue parcial. Este documento conserva la evidencia de su entrega
original, anterior a esa auditoría. No se inició S6.

## Dependencia comprobada e impacto

Se leyeron AGENTS de los tres proyectos, plan, guía, continuidad, contratos S1/S2/S3,
inventario, matriz y verificaciones previas. Se contrastaron árboles sin commit con
los servicios presentes. `Evidencia/S5/estado-inicial.json` registra HEAD y hashes de
56 archivos Flutter y 37 NestJS que ya estaban modificados/no versionados.

La frontera de S4 continúa en el código:

- `server-state.service.ts` y `recovery-session.service.ts` anuncian
  `commercial_recovery_complete=false`; eligibility enumera solo unidades,
  proveedores, clientes y su evidencia.
- `recovery-validation.service.ts` rechaza familias fuera de ese subconjunto,
  aunque sus columnas estén declaradas en el esquema lógico. No hay materializador
  comercial completo ni comparaciones requeridas por R26–R31.
- `BaselineBootstrapService.installEmpty` y
  `SqliteBaselineBootstrapInstaller.install` producen una base privada nueva;
  no coordinan sustitución del origen, configuración operativa o activación del
  runtime. No constituyen ya una vinculación segura del dispositivo A.
- Los transportes operativos Flutter aún carecen del binding/generación persistido
  y de headers v2. Los guards backend rechazan esos clientes; añadir una pantalla
  no los vuelve compatibles.

Esto impide acreditar transferencia/publicación comercial, rebootstrap del origen,
primera sincronización y operación posterior. Se mantiene el bloqueo; no se usan
handlers históricos, no se inventa procedencia y no se afloja el receptor para
admitir paquetes incompletos. La dependencia **no quedó resuelta**. Es trabajo
técnico pendiente de S4 y de la coordinación S5, no una decisión de producto ni
falta de permiso del usuario.

## Recorrido realmente implementado

1. «Recuperar servidor desde este dispositivo» aparece en configuración inicial y
   en Configuración del dispositivo configurado. Ambos usan `RecoveryAccessTile`.
   No se cambia `setupCompleted`, modo, identidad ni endpoint. El acceso se
   deshabilita durante guardado/configuración/sync en la pantalla anterior. El modo usado es el
   instalado; seleccionar otro valor en el formulario inicial no convierte datos
   standalone ni concede acceso remoto.
2. Antes de abrir se cierra admisión HTTP operativa, se detiene WS/monitor y se
   espera consumo de respuestas iniciadas. Si esa espera excede 20 s no se abre
   la revisión. La pausa no cancela ni revierte escrituras previas. El snapshot S3
   conserva su propia exclusión/transacción consistente.
3. «Diagnosticar origen» captura mediante el servicio S3 y muestra fecha, bloqueos,
   avisos, conteos y exclusiones. `source.sqlite`, `cut.json` y `diagnostic.json`
   permanecen en almacenamiento privado. Cierra la conexión readOnly al terminar.
   Se informa explícitamente incertidumbre sobre la totalidad del servidor perdido.
4. En server_sync se ingresa una URL de destino y una credencial temporal. Cliente
   dedicado de solo lectura: `GET /sync/health` negocia identidad/protocolo y luego
   `GET /recovery/eligibility` lleva token y headers de identidad. El informe debe
   corresponder a la misma generación. TLS salvo loopback, sin userinfo/ruta/query,
   sin redirects, respuesta de hasta 1 MiB y timeout de conexión/lectura.
5. Muestra URL comprobada, IDs/generación, elegibilidad informativa, bloqueos y
   falta de cobertura comercial. Editar destino o credencial invalida el informe.
   Health 0 nunca decide vacío. La consulta no reserva el servidor.
6. La pantalla advierte que transferencia y vinculación todavía no están
   disponibles; no ofrece controles ficticios para ejecutarlas. Salir cancela
   diagnóstico pendiente y cierra el cliente dedicado. Se limpia el campo de token;
   no se escribe token en archivos. Se libera la pausa y solo se reinicia un monitor
   que ya estaba iniciado antes de entrar.

En standalone solo existe diagnóstico local; no se construye el cliente dedicado.
La nueva compuerta también rechaza los cinco transportes HTTP operativos y el
arranque de WS registrados por DI en ese modo. No se crean `event_refs` ni se
transforma `not_required`. La pausa actual es de pantalla y memoria: al no existir
sesión remota ni modificación del endpoint, **no sustituye** el diario durable que
requerirá la recuperación real tras reinicio.

La revisión conserva la captura en disco pero aún no ofrece historial/reapertura
de informes en UI. No se genera paquete desde este acceso. No hay IDs de sesión
remota que reanudar porque no se invoca start/chunks/validate/finalize/abort.
No se anuncia como implementada la reanudación de la recuperación pedida para S5.

## Archivos de esta entrega

Flutter, cambios sobre los bytes presentes al iniciar:

- `lib/application/recovery/recovery_readiness_service.dart` y
  `recovery_destination_inspector.dart`.
- `lib/data/local/recovery/http_recovery_destination_inspector.dart`.
- `lib/application/sync/sync_network_gate.dart` y
  `lib/data/local/sync/guarded_sync_client.dart`.
- `lib/application/sync/sync_socket_listener.dart` admite compuerta antes de abrir
  y de emitir join; `sync_availability_monitor.dart` expone estado de inicio.
- `lib/presentation/pages/recovery/recovery_access_tile.dart` y
  `recovery_readiness_screen.dart`.
- Accesos en `presentation/onboarding/first_run_setup_screen.dart` y
  `presentation/pages/pantalla_principal/sync_settings_screen.dart`.
- Registro en las dos composiciones `lib/core/di/*_dependencies.dart`.
- Pruebas nuevas: `test/application/sync/sync_network_gate_test.dart`,
  `test/data/local/recovery/recovery_destination_inspector_test.dart`,
  `recovery_readiness_test.dart` y
  `test/presentation/pages/recovery/recovery_readiness_screen_test.dart`.

Son 17 archivos Flutter de esta sesión: 11 creados y 6 editados. No se cambiaron
NestJS, tablas Drift, versión v10 ni migraciones; no correspondía build_runner.
54 archivos Flutter que ya tenían cambios conservan sus bytes; los dos DI reciben
adiciones sobre su preimagen S4. Los 37 archivos NestJS previos conservan sus bytes.
Inventario/hashes, conservación y patch **solo delta S5**, no acumulado S2–S4, en
`Evidencia/S5/archivos.json`, `conservacion.json` y `flutter-s5.patch`.

## Verificación automatizada

Comandos desde Flutter:

```sh
dart analyze
flutter test --no-pub --concurrency 2 test/presentation/pages/recovery test/data/local/recovery test/application/sync/sync_network_gate_test.dart --reporter expanded
flutter test --no-pub --concurrency 2 --reporter expanded
git diff --check
```

NestJS, sin cambiar su código ni cargar `.env` productivo:

```sh
POS_IGNORE_ENV_FILE=1 npm run build
POS_IGNORE_ENV_FILE=1 npm test -- --runInBand src/recovery/recovery-contract.spec.ts
```

Resultados: analyze sin incidencias; **55 dirigidas** pasaron; suite global
**3318 pasaron / 36 omitidas**; build NestJS y **19 contratos** pasaron. Las cifras
se solapan. La global es anterior a dos últimos ajustes: precisión textual de
preferencias externas y protección de acceso durante guardado/sync en la pantalla
anterior. Se añadió un widget test de guardado en curso; tras esos ajustes se
repitieron analyze y las 55 dirigidas sobre la entrega. La global no se repitió.
Logs definitivos: `Evidencia/S5/README.md`.

Las nuevas pruebas verifican las dos entradas reales en ambos modos con dobles de
monitor/servicios, preservación de config/endpoint y liberación de pausa al volver;
revisión visible, invalidación de destino anterior, acceso deshabilitado durante
guardado de configuración, doble pulsación y navegación
atrás con diagnóstico aún pendiente. No son pruebas manuales de una app instalada.

Integración de componentes con fixtures: SQLite/Drift y comandos reales producen
orígenes standalone y server_sync pendiente; diagnóstico conserva **todas** las
filas/tablas, incluida revisión técnica, y deja captura/cut/informe releíbles.
Inspector usa además HTTP loopback real con dos lecturas repetidas, sin crear
sesión. MockClient comprueba headers, health 0, legacy, autorización, cambio de
identidad, URLs/redirects y separación de secreto. Compuerta comprueba rechazo de
health/push/pull/preflight/conflict-report, WS, espera de respuesta previa, pausas
anidadas y error de transporte. La regresión S3/S4 local conserva sus ensayos WAL,
SIGKILL, migración y cambios posteriores al corte, sin acreditar vinculación nueva.

Fallos intermedios conservados: analyze detectó dos lints de llaves, corregidos.
Una edición de ese bloque se completó antes de ejecutar pruebas. Dos corridas de
widgets fallaron por campo fuera del viewport y selector ambiguo de Scrollable;
se corrigió el desplazamiento del ensayo. Al ampliar ambos modos hubo dos fallos
porque el fixture aún fijaba server_sync; se corrigió a la variable del caso.
La primera suite global se interrumpió expresamente al detectar que esos tests
necesitaban corrección; no se usa como evidencia aprobada. La corrida amplia de
recuperación previa a esa corrección tampoco se declara verde. Se conservan logs
fallidos/interrumpidos y posteriores por separado.

No se ejecutó nuevo PostgreSQL, servidor Nest HTTP, TLS real, app instalada,
suspensión/reinicio del proceso en esta pantalla ni hardware. El HTTP nuevo usa
un servidor fixture Dart. Los ensayos PG/Node de S4 son evidencia histórica;
no se atribuyen a S5. Sin despliegue, commits, datos productivos ni cambios a pending.

## Frontera y siguiente paso

Pendientes para cumplir el pedido completo: cerrar S4 comercial; después integrar
paquete S3 y protocolo S2/S4 con journal durable anterior al primer start, consulta y
reanudación del mismo intento, CAS/validación/finalización y respuesta perdida;
confirmación de destino/corte antes de publicar; aborto previo y consulta posterior.

También faltan congelar comandos/appliers durante verificación/sustitución, detectar
cambios posteriores al corte y preservar A, descargar/reanudar staging validado,
publicar con diario recuperable conservando respaldo, persistir binding/device nuevo
fuera del paquete, actualizar endpoint/identidad/generación/checkpoints/refs de manera
recuperable, pull >H antes de habilitar operación, headers de identidad en todos los
transportes/WS y ensayo con otros dispositivos que conservan pendientes.

Por eso R20/R22–R35 no quedan cerrados por estas comprobaciones. R09/R10/R13 tienen
cobertura de preparación adicional, según lo descrito arriba. No confundir captura
preservada con sustitución recuperable, ni las dos lecturas repetidas con reanudación
de una recuperación publicada. **Retomar S4 y después completar S5; no iniciar S6.**
