---
tipo: guia_operativa
sesion: 6
actualizado: 2026-11-10
estado: procedimiento_aislado_verificado_limites_operativos_abiertos
---

# Guía operativa de recuperación desde dispositivo

La recuperación rescata el corte acreditado de **un dispositivo server_sync** en un servidor vacío. No demuestra que ese corte contenga todo lo que existía en el servidor perdido. El ensayo reproducible con fixtures y sus límites están en [[Informe S6]] y [[Matriz de aceptacion S6]].

**Límite operativo vigente:** la pantalla permite recuperar y vincular el origen A. El alta de una instalación C vacía dispone de protocolo, servicio e instalador verificados, pero no tiene acceso de enrolamiento en la configuración inicial. El procedimiento C de esta guía es técnico y se ejecuta en el arnés aislado; no se presenta como una secuencia disponible para un cajero en una app instalada. El aprovisionamiento del esquema de negocio inicial de PostgreSQL también es un requisito previo: `recovery-admin migrate` no lo crea. Estos límites impiden declarar cerrado un procedimiento productivo autónomo.

## Administración desde escritorio incorporada el 2026-11-27

La app `server_sync` de Windows/macOS/Linux ahora ofrece **Administración del servidor**
en el menú lateral: consulta del destino, enable/disable y aprobación/rechazo de
solicitudes. Ver [[06 - API/Administracion de recuperacion|Administración de recuperación]]
y `pos-nest/docs/recovery-administration.md` para configurar la credencial independiente.
El origen conserva la transferencia y confirmación de publicación. Esta alternativa
no aprovisiona el esquema inicial, no sustituye un dataset existente ni cierra los
límites productivos o de enrolamiento identificados por el ensayo S6. El procedimiento
por consola documentado a continuación sigue disponible.

## 1. Requisitos y compatibilidad

- Registrar revisiones **y hashes del árbol**, no solo HEAD: la implementación ensayada tiene cambios locales. Inventarios: `Evidencia/S6/estado-inicial.json` y `conservacion.json`; herramientas: `entorno.json`.
- Ensayado: Flutter 3.41.6 / Dart 3.11.4; Node 26.0.0, PostgreSQL 18.4, macOS arm64. Build macOS debug aprobado. No acredita Android/iOS/Windows instalados ni otras versiones de PostgreSQL.
- SQLite: huella física reconocida v10. v8/v9 reconocidas migran de forma conservadora; un número de versión igual sin DDL reconocido no basta. Conservar archivo y WAL/SHM al rechazarlo.
- Wire `pos-server-recovery/1` según manifest/contratos actuales, protocolo recovery 1; sync 2; bootstrap `pos-baseline-bootstrap/1`. Usar el receptor con validación/publicación y capacidad comercial completa. Verificar el literal `format` del manifest real; no editarlo manualmente.
- Paquete sin compresión: manifest ≤16 MiB; lote ≤4 MiB y 1.000 filas; ≤100.000 lotes y 100 GiB declarados. Son límites de admisión, no capacidad operativa acreditada.
- Reservar espacio para origen conservado, snapshot, paquete, staging PostgreSQL/bootstrap y nuevas bases SQLite. No hay factor de espacio máximo acreditado.
- Operador administrativo SQL distinto del runtime. Runtime sin propiedad/DDL, superusuario, creación de roles/bases, replicación o bypass. El arranque verifica esos privilegios.
- Fuera de loopback, HTTPS y control de acceso de infraestructura aprobados por operación. El ensayo no acredita TLS real ni exposición pública.

## 2. Preparar B y habilitar administrativamente

1. Crear una instalación **aislada**, con host/puerto/base/rol explícitos. Comprobar `current_database()` y `SHOW data_directory`. No apuntar herramientas de ensayo a producción.
2. Aprovisionar el esquema de negocio compatible y su historial por el procedimiento de instalación aprobado. **Dependencia abierta:** no se ensayó aquí un instalador de negocio desde PostgreSQL sin tablas. El arnés usa TypeORM `synchronize` únicamente dentro de sus bases fixture; no es una instrucción para un servidor real.
3. En la raíz NestJS, configurar `DATABASE_HOST`, `DATABASE_PORT`, `DATABASE_NAME`, `DATABASE_USER`, `DATABASE_PASSWORD` para el operador. Mantener `POS_IGNORE_ENV_FILE=1`. No incluir secretos en logs o capturas compartidas.
4. Ejecutar la herramienta local, que aplica las dos migraciones explícitas de recuperación y no carga `.env`:

   ```sh
   node -r ts-node/register src/recovery/recovery-admin.ts migrate
   node -r ts-node/register src/recovery/recovery-admin.ts status
   node -r ts-node/register src/recovery/recovery-admin.ts enable
   ```

5. Registrar `server_instance_id`, `generation_id`, modo, revisión y habilitación. Arrancar el servidor con el rol runtime separado. `synchronize=false` y `migrationsRun=false` en la app.
6. Health informa capacidades e identidad. **Health 0 no acredita vacío.** La consulta de elegibilidad revisa tablas/semillas/huella; el inicio vuelve a comprobar bajo exclusión con escritores. Filas inactivas, saldos cero, rejected/conflict, referencias o participantes también bloquean. Solo las cinco unidades exactas y control técnico admitido son compatibles con vacío.

No desactivar triggers, no truncar negocio para “hacer vacío” y no conceder DDL al runtime. Si el destino contiene datos, conservarlos y preparar otro destino.

## 3. Elegir A y acreditar el corte

1. Elegir el dispositivo con mayor cobertura conocida, sin mezclar otros dispositivos. Registrar modo, build, identidad/generación conocida o `legacy_unknown`, último pull completo y sus incertidumbres.
2. Conservar un respaldo consistente del origen y de sus preferencias externas por el procedimiento local existente. No copiar un SQLite abierto ignorando WAL. No cambiar eventos a pending.
3. Abrir «Recuperar servidor desde este dispositivo» desde Configuración o configuración inicial. No resetear `setupCompleted`. El acceso pausa red operativa y espera las respuestas anteriores.
4. Pulsar «Diagnosticar origen». La captura usa VACUUM INTO y conserva `source.sqlite`, `cut.json`, diagnóstico y revisión. Revisar fecha, conteos, estados, dependencias y advertencias.
5. Pending, failed, intención sin evento o conflicto físico sin resolución bloquean. Falta de confirmación/configuración/consumo/alta original también bloquea. Conservar el corte y el diagnóstico; no inventar antecedentes ni borrar pendientes. Un rechazo histórico cerrado solo se admite con evidencia suficiente.
6. Revisar exclusiones: borradores, cotizaciones, preferencias y diarios locales no se distribuyen como negocio. El snapshot conserva datos SQLite originales; las preferencias externas requieren conservación separada. No se acreditan archivos/fotos ni auditoría remota ausente.
7. «Preparar paquete del corte». Registrar ID, SHA-256 del manifest, ruta del paquete y origen del manifest. No editar chunks, hashes, secuencias o contenido para eludir validación.

En standalone solo hay diagnóstico local: sin health, push, pull, preflight, informe remoto ni WS. No convertir el modo del origen como vía de importación. Los comandos conservan validación LocalEventRef en ambos modos; event_refs solo se persiste en server_sync y standalone usa not_required.

## 4. Emitir la credencial y recuperar

El operador prepara un JSON privado para `grant` con los valores exactos de ese manifest:

```json
{
  "recovery_id": "UUID-v4-nuevo-o-del-intento-a-renovar",
  "package_id": "UUID-del-manifest",
  "manifest_digest": "SHA 256-del-manifest-canonico",
  "source_device_id": "source.device_id-del-manifest",
  "issuer": "operador-identificado",
  "recipient": "responsable-de-A"
}
```

Desde NestJS:

```sh
node -r ts-node/register src/recovery/recovery-admin.ts grant /ruta/privada/grant.json /ruta/privada/token-nuevo.json
```

El archivo de salida es nuevo, 0600. TTL recovery: 30 minutos. No confundirlo con enrolamiento ni binding de sync.

1. En A introducir URL y credencial temporal; «Comprobar destino». Revisar URL, identidad, generación y capacidad comercial. Editar URL/token invalida la consulta anterior.
2. «Transferir y validar paquete». El diario privado se guarda antes del primer inicio remoto. La elegibilidad previa era informativa; solo el inicio reserva B.
3. Revisar lotes confirmados y diagnóstico. En `ready_to_commit`, B aún no tiene negocio operativo publicado. Resolver una dependencia ausente requiere otro corte acreditado, no parchear staging.
4. Confirmar explícitamente corte, exclusiones y destino; «Publicar recuperación». Guardar recibo con recovery/package/digest, dataset, generación, H y bootstrap_digest.
5. Si la respuesta se pierde, consultar/reanudar el **mismo intento**. `completed` consultable es autoridad; no crear otro paquete ni repetir por push. Finalize repetido devuelve el mismo recibo sin sumar dinero o stock.

## 5. Consultar, reanudar y tratar fallos

| Estado/situación | Actuación |
| --- | --- |
| Sin respuesta a start/chunk | Reabrir la pantalla/intento y consultar estado. Solo lotes confirmados durablemente cuentan. |
| receiving | Enviar faltantes del mismo manifest. Bytes idénticos se reconocen; sustituir índice/contenido se rechaza. |
| validating tras caída | Consultar y reanudar validación; no liberar B ni habilitar sync por tiempo transcurrido. |
| failed_validation | Conservar diagnóstico y snapshot. No publicar ni reparar evidencias históricas a mano. Abortar antes de otro intento admisible. |
| ready_to_commit | Revisar informe y confirmar publicación o abortar. |
| completed | Consultar recibo y pasar a vinculación; no volver a importar ni abortar negocio. |
| 401/403 o TTL vencido | Operador renueva grant con el mismo recovery_id/package/digest/origen; «Actualizar credencial temporal de este intento». No libera reserva. |
| 409 identidad/generación | Detenerse y comprobar IDs/recibo/endpoint; no reutilizar cursores. |
| 426 | Cliente incompatible: actualizar por un procedimiento compatible, preservando datos. |
| 423 | Destino recovering: usar el intento propietario; no iniciar sync normal. |
| Reinicio local tras binding | El diario distingue antes/después del commit y repara la identidad al arrancar. Mantener respaldo/journal. Si falla reparación, conservar todo y revisar; no borrar archivos. |
| SQLite BUSY durante sustitución | Puede bloquear lectores externos en rollback-journal. No implica negocio parcial; esperar/reabrir tras concluir. No forzar desbloqueo borrando sidecars. |

Consulta técnica: `GET /recovery/sessions/{recovery_id}?offset=0`, con Bearer recovery y headers `X-POS-Protocol: 1`, `X-POS-Server`, `X-POS-Generation`. Seguir `next_offset` hasta null (ventanas ≤500). No exponer credenciales en historial de shell; usar una configuración privada del cliente HTTP. Los DTO y rutas exactos están en `recovery.controller.ts` y el contrato S2 actualizado por S4.

«Archivar intento conservando evidencia» solo después de terminal; conserva paquetes/snapshot y permite reabrir el historial. No borrar staging huérfano de otra ejecución. Identificar proceso propietario y completitud antes de retirar únicamente su temporal.

## 6. Abortar

Antes de publicar: «Abortar antes de publicar»; comprobar `aborted`, B sin negocio y control vacío. API: `POST .../{id}/abort` con `protocol_version=1`, `expected_revision` consultada y `reason`. Repetir tras respuesta perdida es idempotente. Si aparecen datos inesperados o deriva de esquema, conservar el bloqueo y diagnosticar.

Después de completed no existe aborto que deshaga el rescate: backend rechaza borrar el dataset y operaciones posteriores. El cliente consulta el recibo. Otra restauración exige un destino/procedimiento separado; no hacer rollback mediante DELETE/TRUNCATE.

## 7. Vincular A

1. El operador emite un enrolamiento independiente con JSON `{"issuer":"operador","recipient":"A"}`:

   ```sh
   node -r ts-node/register src/recovery/recovery-admin.ts bootstrap-grant /ruta/privada/enroll.json /ruta/privada/alta-A-nueva.json
   ```

2. En el resultado completed, ingresar esa credencial de alta, confirmar sustitución conservando respaldo y pulsar «Vincular este origen y reabrir».
3. Se descarga/verifica una nueva base privada, obtiene nueva identidad de dispositivo y contrasta todas las filas/revisión/identidad del origen bajo exclusión. Cualquier cambio posterior al corte bloquea y conserva origen completo, aunque se haya restaurado el contador.
4. Tras commit, diario e instalación coherentes permiten reiniciar servicios con la nueva identidad. No copiar el binding de otro dispositivo. El origen anterior queda en snapshot conservado.
5. La fase needs_pull permite health/pull y bloquea negocio. Completar primer pull **>H** antes de activar monitor/ventas. Ante fallo, conservar fase y reintentar. No resetear checkpoints a cero.

## 8. Alta de C vacío — protocolo disponible y límite de interfaz

Emitir un bootstrap-grant **distinto para cada dispositivo** como arriba. Registrar server/generation/dataset y bootstrap_digest del recibo. El protocolo es descriptor inmutable `GET /sync/bootstrap`, lotes `GET /sync/bootstrap/chunks/{index}` y ack `POST /sync/bindings`, con protocolo 2 e identidad del servidor. El ack tras commit local produce un device_id/binding propio; repetir el mismo ack recupera el mismo resultado.

En el código, `BaselineBootstrapService.installEmpty` con `HttpBaselineBootstrapTransport` y `SqliteBaselineBootstrapInstaller` instala un SQLite nuevo y privado, sin handlers históricos; valida digest, columnas/filas, dependencias, FK y H. La caché se identifica por dataset/digest y reanuda lotes. Después se requiere persistir instalación/endpoint y activar primer pull antes de operar en el runtime elegido.

**No hay botón de alta de C ni instalación de ese resultado en el archivo operativo desde FirstRunSetupScreen.** Guardar una URL de servidor o hacer pull desde cero no sustituye bootstrap. No copiar la base de A y su binding para simular un alta. Para reproducir C hoy, usar el arnés S6 siguiente; para una instalación real, queda pendiente completar ese acceso e instalación durable y su prueba. Este es trabajo técnico pendiente, no falta de autorización del usuario.

## 9. Dispositivos antiguos y pendientes

Conservar bases, preferencias y respaldos antes de actualizar. Una URL idéntica no implica la misma generación. Generación anterior, cliente legado y falta de binding se rechazan antes de mutar negocio. No borrar pendientes, no marcarlos delivered ni convertir historial standalone a pending. El dispositivo con pendientes no se trata como instalación vacía. La mezcla automática y conciliación entre varios dispositivos quedan fuera de V 1; mantenerlos aislados para tratamiento explícito.

## 10. Verificaciones posteriores y respaldo

Comparar IDs y relaciones, ventas/líneas/pagos (recibido/cambio), deuda original, abonos/FIFO/notas, saldos a favor, catálogo/receta/precios históricos, stock/libros, ajustes/conciliaciones, cierres y saldo bancario negativo/frontera. No usar solo conteos o health. Abrir caja propia; no heredar una sesión abierta de otro dispositivo. Ensayar operaciones nuevas sobre recuperados y repetir entrega/pull para comprobar idempotencia. Guardar reporte, hashes, recibo, diagnósticos y el respaldo original fuera de la copia operativa; limitar acceso a los secretos por separado.

Este rescate no equivale a un respaldo completo PostgreSQL: faltan hechos nunca recibidos por A, administración global de conflictos, roles/credenciales, configuración/jobs/extensiones/archivos y otros datos del servidor. No acredita existencia física real ni saldo bancario real. No se incluye un sistema de respaldos periódicos.

## 11. Reproducir el ensayo aislado

Con los repositorios y dependencias de `entorno.json` disponibles, desde este directorio de análisis:

```sh
python 3 '08 - Roadmap/Recuperacion de servidor desde dispositivo/Evidencia/S6/reproducir.py' --check
python 3 '08 - Roadmap/Recuperacion de servidor desde dispositivo/Evidencia/S6/reproducir.py'
```

El script comprueba rutas fijas, rechaza clústeres fixture ya ejecutándose y solo inicia/detiene los que le pertenecen. Las suites reinician/restablecen exclusivamente `/tmp/pos-recovery-s2-pg` puerto 55482 y `/tmp/pos-recovery-s4-pg` puerto 55484, bases dedicadas. Ejecuta matriz de destino/motor, pantalla comercial con 2.000 proveedores adicionales, pruebas Flutter, analyze y builds. Genera logs `repro-*` separados de los originales. Se comprobó su sintaxis y `--check`; los comandos de ensayo se ejecutaron individualmente en S6. No se afirma una segunda ejecución completa del script envoltorio.

El puente administrativo `test/support/recovery-s6-rehearsal.ts` solo existe en el arnés, escucha loopback efímero y nunca se registra en AppModule. No convertirlo en endpoint de producción. La prueba sustituye la reconstrucción global de dependencias por un callback que cierra/reabre la base de prueba; la recuperación/binding reales y primer pull se ejecutan, pero no equivale a manipular una app instalada.
