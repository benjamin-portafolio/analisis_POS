# Contexto del proyecto

Cuando se hable de dispositivos moviles, app movil, Flutter, SQLite local o POS en tablet, usar como referencia:

```text
/Users/benjamin/Projects/POS/pos_flutter
```

Cuando se hable del servidor, API, sync server, NestJS, PostgreSQL o backend, usar como referencia:

```text
/Users/benjamin/Library/CloudStorage/GoogleDrive-benjamin94833@gmail.com/My Drive/Projects/POS/pos-nest
```

La carpeta actual contiene el analisis y documentacion de sincronizacion offline first. Usar esos proyectos externos como codigo fuente de referencia para validar implementacion, esquemas y comportamiento real.

## Regla de referencias por modo

- Los command services declaran y validan `LocalEventRef` en `standalone` y
  `server_sync`.
- La app Flutter solo persiste `event_refs` en `server_sync`, donde sirven para
  preflight y conflictos.
- En `standalone`, el evento usa `delivery_status = not_required`, se aplica a
  la proyeccion local y no genera filas en `event_refs`.
- Push, pull, preflight, health checks y WebSocket no deben ejecutarse en
  standalone.
- Una futura importacion de historial standalone debe reconstruir referencias
  explicitamente; no debe convertir silenciosamente eventos locales en
  pendientes de sincronizacion.

## Diagrama ER obligatorio con cambios de base de datos

- El archivo de consulta del esquema fisico es `05 - Datos/Diagrama ER actual.md`.
- En cada tarea que cambie tablas, columnas, tipos, nulabilidad, PK/FK, relaciones,
  restricciones, indices, triggers relevantes o migraciones de SQLite o PostgreSQL,
  actualizar ese archivo como parte de la misma tarea; no dejarlo para despues.
- Seguir `tools/er/README.md`: renovar las capturas de estructura del motor
  afectado, actualizar `tools/er/notas.md`, regenerar el ER y ejecutar `--check`.
- Validar contra Flutter y NestJS reales. Distinguir esquema definido en codigo,
  esquema instalado y cambios pendientes; no ejecutar migraciones solo para
  documentarlas. Conservar la ultima captura acreditada si no hay conexion.
- Documentar diferencias entre motores y respetar las reglas por modo anteriores.
- Los cambios de filas de negocio sin cambios de estructura no requieren ER nuevo.
