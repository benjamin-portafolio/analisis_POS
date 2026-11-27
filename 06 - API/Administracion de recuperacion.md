---
tipo: contrato_api
estado: implementado
actualizado: 2026-11-27
---

# Administración de recuperación desde escritorio

El menú lateral Flutter tiene **Administración del servidor** únicamente en Windows,
macOS y Linux con `server_sync`. Integra consulta del destino, habilitación y
revocación de recuperación y aprobación/rechazo de solicitudes del dispositivo origen.
El origen conserva diagnóstico, preparación, transferencia, validación, publicación
confirmada y vinculación. La computadora autoriza y consulta; no lee remotamente SQLite.

Esta herramienta es administrativa y requiere servidor: no reemplaza comandos de
negocio offline ni cambia la paridad de ventas, catálogo o inventario. No hace llamadas
en standalone ni importa silenciosamente su historial. Los command services siguen
validando LocalEventRef en ambos modos; event_refs solo se persiste en server_sync y
standalone conserva delivery_status = not_required.

## Contrato implementado

- GET `/recovery-admin/status`: identidad, generación, revisión, elegibilidad,
  recuperación habilitada, dataset/recuperación activos y últimas 100 solicitudes
  de esta generación con estado de sesión y lotes recibidos.
- POST `/recovery-admin/actions`: `action`, `expected_revision` y `request_id` para
  approve/reject. Acciones: enable, disable, approve, reject.
- Acceso independiente de usuarios restaurados: credencial operativa aleatoria de
  64 caracteres hexadecimales; SHA-256 configurado como
  `POS_RECOVERY_ADMIN_TOKEN_SHA256` en NestJS. No se persiste el secreto en Flutter.
- Ambos endpoints exigen bearer administrativo, protocolo recovery 1, identidad y
  generación. El cliente consulta health sin secreto y verifica la identidad del
  estado. No sigue redirecciones ni reintenta escrituras automáticamente.
- Mutaciones con lock del singleton, revisión esperada, reglas de estado y auditoría
  en la misma transacción. El log usa el emisor compartido desktop-recovery-admin;
  no representa autenticación nominativa. Estado fuera de fecha exige nueva consulta.

## Límites

Solo destino vacío y compatible. No borra ni sustituye un dataset publicado.
No deshabilita ni rechaza una sesión iniciada: finalizar/abortar desde el origen.
Deshabilitar antes del inicio revoca autorizaciones pendientes. No aprueba solicitudes
rechazadas ni habilita enrolamiento automático. Publicar cambia generación; las consultas
siguientes muestran el dataset publicado y solicitudes de la nueva generación.
No garantiza rescatar datos que solo estaban en dispositivos diferentes del origen.

No hay cambios de esquema, migraciones ni aplicación de migraciones: se reutilizan
server_state, recovery_connection_requests, recovery_sessions, recovery_authorizations,
recovery_bootstrap_grants y recovery_audit existentes. No se modifican las capturas ER.

## Referencias de implementación

- Flutter: `lib/presentation/pages/recovery/server_administration_screen.dart`,
  acceso desde `menu_lateral.dart` y cliente `http_recovery_admin_client.dart`.
- NestJS: controlador/servicio `recovery-administration`, guard `recovery-admin.guard`.
- Instrucciones para generar e instalar credencial y recorrido operativo:
  `pos-nest/docs/recovery-administration.md`.
- El procedimiento de preparación del servidor sigue requiriendo esquema y
  migraciones compatibles ya instalados; la pantalla no sustituye ese aprovisionamiento.
- [[08 - Roadmap/Recuperacion de servidor desde dispositivo/Guia operativa S6|Guía operativa de recuperación]]
