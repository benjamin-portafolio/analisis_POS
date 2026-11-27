# Analisis POS offline-first

Vault de Obsidian para documentar el analisis incremental de un sistema de punto de venta y comandas con dispositivos moviles offline-first.

Entrada recomendada: [[00 - Inicio/Mapa del vault|Mapa del vault]]

Consulta del esquema fisico: [[05 - Datos/Diagrama ER actual|Diagrama ER actual]]
(SQLite y PostgreSQL). Se actualiza junto con cada cambio de estructura;
procedimiento: [tools/er/README.md](tools/er/README.md).

Objetivo del vault:

- Mantener decisiones tomadas y pendientes.
- Documentar los modos de operacion `standalone` y `server_sync`.
- Documentar el modelo de sincronizacion offline-first.
- Documentar la paridad operativa offline: toda operacion online debe poder registrarse offline salvo imposibilidad externa.
- Servir como fuente de verdad para desarrollo.
- Registrar cambios de criterio conforme avance el proyecto.

Estado inicial del analisis: en construccion.
