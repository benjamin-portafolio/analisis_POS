---
tipo: evidencia_verificacion
sesion: 2
estado: criterios_s2_verificados
actualizado: 2026-11-08
---

# Verificación S2

S2 implementa únicamente transporte, staging durable y protección del destino según
[[Contrato S1]] y [[Contrato S2]]. No implementa exportador Flutter, motor,
bootstrap ni pantalla, ni acredita recuperación productiva A→B→C.

## Bases y código usados

NestJS HEAD inicial `cd94513a144ed8acbbf15196b502bfe097f977f6`, limpio al iniciar.
Flutter `d95f0c29119d0f754bc8c0795b70324dc292d42f`, limpio al iniciar y terminar;
no se editó. AGENTS aplicables leídos; documentos S1 y evidencia contrastados.
Se preservaron los cambios preexistentes de análisis y no se crearon commits.

PostgreSQL real local en **cluster nuevo de esta sesión**:
`/tmp/pos-recovery-s2-pg`, host 127.0.0.1, puerto 55482, dueño `recovery_test`.
Bases UTF8 nuevas: `pos_nest_test_recovery_s2`, `pos_nest_test_recovery_admin`,
`pos_nest_test_recovery_regressions` y `pos_cash_test_recovery_regressions`.
El initdb tomó SQL_ASCII para las plantillas; las cuatro bases de ensayo se crearon
con template0 y `-E UTF8` expresamente. Identidad/versión real en
`Evidencia/S2/cluster-identity.log`. No se leyeron `.env` productivos ni se usaron
sus credenciales: los procesos Nest usan `POS_IGNORE_ENV_FILE=1` y DATABASE_*
explícitas. Los dos servidores HTTP usan el módulo de producción y rol runtime
separado no propietario `recovery_s2_runtime`. Los datos son sintéticos.

El esquema previo de negocio se construyó con TypeORM **solo en fixtures aislados**;
la extensión uuid-ossp se instaló explícitamente allí. DDL de recuperación se aplica
por la migración real dentro de una transacción, nunca synchronize. Además se
ensayó `runMigrations` mediante la herramienta administrativa contra otra base nueva,
con registro TypeORM real. Aplicación conserva synchronize=false/migrationsRun=false.
No se hizo migración ni despliegue sobre una instalación real.

## Comandos y resultados reales

Desde NestJS, salida completa y fallos intermedios preservados en `Evidencia/S2/`.
Los nombres de usuario/contraseña siguientes son **exclusivos del cluster sintético**.

```sh
/Applications/Postgres.app/Contents/Versions/latest/bin/initdb -D /tmp/pos-recovery-s2-pg -U recovery_test --auth=trust --no-locale
/Applications/Postgres.app/Contents/Versions/latest/bin/pg_ctl -D /tmp/pos-recovery-s2-pg -l /tmp/pos-recovery-s2-pg/server.log -o '-h 127.0.0.1 -p 55482 -k /tmp' start
/Applications/Postgres.app/Contents/Versions/latest/bin/createdb -h 127.0.0.1 -p 55482 -U recovery_test -T template0 -E UTF8 pos_nest_test_recovery_s2
npm run build
RUN_RECOVERY_POSTGRES=1 DATABASE_HOST=127.0.0.1 DATABASE_PORT=55482 DATABASE_USER=recovery_test DATABASE_PASSWORD=recovery_fixture_only DATABASE_NAME=pos_nest_test_recovery_s2 POS_IGNORE_ENV_FILE=1 npm test -- --runInBand src/recovery/recovery.postgres.spec.ts src/recovery/recovery-contract.spec.ts
npm test -- --runInBand
RUN_POSTGRES_INTEGRATION=1 DATABASE_HOST=127.0.0.1 DATABASE_PORT=55482 DATABASE_USER=recovery_test DATABASE_PASSWORD=recovery_fixture_only DATABASE_NAME=pos_cash_test_recovery_regressions POS_IGNORE_ENV_FILE=1 npm test -- --runInBand
git diff --check
```

- **Build final pasó** (`build-final.log`).
- **Dirigidas finales: 2 suites / 39 pruebas pasaron**: 24 casos PostgreSQL/HTTP/WS
  y 15 de serialización/integridad (`directed-final.log`). Incluye dos procesos
  Node independientes, SIGKILL/reinicio de uno y reinicio real del cluster PG.
- Regresión sin PG: **26 suites / 547 pruebas pasaron**, 31 suites/314 pruebas
  omitidas por flags en ese momento (`regressions.log`).
- Regresión amplia con PG: **56 suites / 840 pruebas pasaron**, 1 suite/24 pruebas
  S2 omitidas por su flag exclusivo, ejecutadas separadamente en la dirigida
  (`full-pg-regressions-final.log`). El log contiene errores de fallo inyectado
  esperado por pruebas de conciliación, no suites fallidas. No sumar esas cifras
  como pruebas únicas: comparten pruebas unitarias.
- `git diff --check` pasó. Prettier aplicado solo a archivos S2/modificados;
  no se ejecutó `npm run lint` porque aplica --fix global sobre archivos ajenos.
- CLI real contra `pos_nest_test_recovery_admin`: `migrate`, `enable`, `grant`
  y `disable` pasaron. Archivo secreto 0600, token 32 bytes, hash almacenado
  verificado sin imprimir secreto; registro `CreateRecoveryProtocol1794096000000`
  en migrations. Logs administrativos y resumen sin secretos preservados.
  El grant fixture usa manifest digest sintético; no acredita un paquete importable.

En el ensayo de reinicio, el test verifica `SHOW data_directory` exactamente antes
de ejecutar pg_ctl y detiene los dos procesos HTTP; crea nuevas conexiones y
procesos después. No reinicia un servicio ajeno. Las regresiones usan otra base;
no se ejecutan durante el reinicio del cluster dirigido.

## Fallos y correcciones, sin omitir intentos

1. `first-test.log`: 18 fallos de preparación, no existía uuid_generate_v4 tras
   reconstruir el schema fixture. Se añadió extensión uuid-ossp al fixture aislado.
2. `second-test.log`: 18 fallos de arranque por DATABASE_PASSWORD ausente en el
   harness con `.env` deshabilitado. Se pasó contraseña de ensayo explícita.
3. `third-test.log`: 16/18 pasaron; revisión/estado de respuestas incorrectos por
   forma de UPDATE RETURNING de TypeORM. Se corrigió el servicio: UPDATE y lectura
   de sesión bloqueada dentro de la misma transacción. `fourth-test.log`: 18/18.
4. `fifth-test.log`: 21/21 al ampliar concurrencia/roles/conflictos. Al añadir
   contraste físico, `sixth-test.log` falló compilación por usar ColumnMetadata
   como TableColumn; corregido con TableColumn explícito. `seventh-test.log`:
   falsos incompatibles por timestamps en mayúsculas y pg_enum name[]; corregidos
   normalización de tipo/cast text[]. `eighth-test.log`: 21/21.
5. `final-directed.log` quedó interrumpido: pg_ctl restart heredaba una tubería de
   stdout y el harness síncrono no terminaba aunque PG reiniciara. Se terminó
   **solo** ese proceso Jest y se corrigió pg_ctl para usar `-l server.log`.
   `directed-v2.log` detectó otro fallo real de SQL en huella (`text || char`);
   corregido cast explícito tgenabled::text. `directed-v3.log`: 39/39.
6. La primera regresión amplia con PG usó `pos_nest_test_recovery_regressions`:
   54 suites/823 pruebas pasaron y 2 suites/17 pruebas de caja/banco fallaron por
   su guard de nombre obligatorio `pos_cash_test_*`, sin ejecutar sus fixtures.
   Se creó otra base aislada con ese prefijo y la ejecución final pasó 840/840.
7. Revisión detectó bypass potencial por mayúsculas de URL si el interceptor
   decidía por req.path; se cambió a metadata de controlador/handler y se añadieron
   variantes `/SYNC/PUSH` y `/Reports/Financial` a la prueba. Dirigida final: 39/39.

Una actualización documental final se intentó desde cwd NestJS y dio
FileNotFoundError de ruta relativa; se repitió desde análisis sin alterar código.
No hubo que alterar contratos de negocio/eventos para resolver estos fallos.
No se ocultan fallos intermedios como un primer intento verde.

## Cobertura de matriz S1

| Caso | Evidencia S2 / límite |
| --- | --- |
| R01–R02 | Health 0 con producto inactivo/evento rejected, y refs/conflicto/participante sin synced; no elegible, sin reserva. Counts de las 33 tablas. |
| R03 | Seed exacto, ausente, alterado e inactivo. Seed no repara alteración. Comparación de cada campo y exclusión por UUID. |
| R04 | Tabla desconocida y columna inesperada bloquean; rol runtime no puede crear tabla ni desactivar trigger. Huella/tipos contra contratos. |
| R05–R07 | Dos Node, mismo y distinto paquete. Writers PG de producto y conflicto en curso hacen esperar a la reserva y causan no vacío. Reserva primero bloquea DELETE/TRUNCATE sobre las 33 tablas incluso sin filas; HTTP push/report concurrentes son 409/423 sin eventos. Seed en recovering no escribe. |
| R08 | Deshabilitado, token ausente/desconocido/vencido, otra operación/digest/identidad; sin mutación. Renovación preserva reserva, secretos hasheados/0600, rol runtime restringido. No hay credenciales productivas retiradas: solo operación aislada. |
| R09 | Rechazo de protocolo recovery/format incompatible y capacidades health explícitas. Cliente Flutter que detecta un servidor antiguo queda para S3/S5, no implementado aquí. |
| R17 | Repetición idéntica 200, mismo índice/revisión, una fila bytea. |
| R18 | Alteración tras ack 409, hash/contenido primero corrupto 422, índice extra 400, JSON no canónico/UTF8/filas repetidas rechazadas. **PK tipada/duplicados entre chunks y validación de negocio pendientes S4**. |
| R19 | Límites de manifest/chunk y nombres/índices/versión; cuerpo >4 MiB rechazado antes de persistir. Sin ensayo 100 GiB o memoria/concurrencia máxima. |
| R20 | SIGKILL/reinicio Node, reinicio PG, progreso/ack durable y reenvío idempotente; expirar/renovar no libera maintenance. Rollback explícito de chunk sin commit deja missing. No se simuló matar worker a mitad de publicación S4. |
| R23 | Aborto CAS, limpieza y reintento idempotente; revocación de transferencia, empty durable. Completed y down rechazados usando estado **fixture**, sin fingir publicación real. |
| R33–R34 | Todas las rutas sync/informes (también variantes de mayúsculas), IDs incorrectos, legado 426 y recovering 423; binding falso/sin bootstrap/device ajeno/revocado y cursores fuera [H,watermark]. Fixture de binding aprobado solo para probar guard; no existe emisor bootstrap S2. WS rechazado y sin broadcasts/datos de staging. |

No se marcan completas globalmente R09/R18/R20/R23/R33/R34: tienen partes
Flutter/motor/publicación futuras. Las partes de S2 requeridas sí se verificaron.
Pruebas de handlers de regresión se ejecutan con sus módulos/fixtures específicos;
la integración S2 usa el módulo real con interceptor y rol runtime, sin sustituirlo.

## Límites y siguiente paso

- Seis tablas de control/staging y funciones/triggers, registradas en migración
  explícita y CLI; ningún dato importado a tablas de negocio.
- Contratos/interfaces de validate/finalize intencionales, 501 hasta S4. Sus estados
  futuros son esquema requerido por esta sesión, sin motor placeholder de éxito.
- Publicación, recibo, watermark importado/generador, validación tipada, artefacto
  bootstrap, binding emitido y notificación final quedan para S4. La prueba de
  binding usa SQL fixture y no acredita instalación real de baseline.
- S4 debe extender inventario técnico/huella y el gate con permiso controlado de
  publicación atómica; no desactivar el trigger ni aceptar GUC libre como permiso.
- No se ejecutaron Flutter analyze/test, exportación ni UI por no modificarlos;
  no se ejecutó el e2e antiguo que arranca AppModule con entorno no aislado.
- Sin TLS real, copia productiva, volumen máximo, interrupción durante publicación
  o ensayo A→B→C. Esos límites no son criterios de cierre de transporte S2.
- Registros, inventario SHA-256 y patch en `Evidencia/S2`. Secretos temporales no se
  copiaron al vault. Bases/cluster son temporales y se detienen al terminar.

**S2 completa para su alcance**. El siguiente paso futuro autorizado sería S3,
releyendo el contrato actualizado; **no se inició S3 en esta sesión**.
