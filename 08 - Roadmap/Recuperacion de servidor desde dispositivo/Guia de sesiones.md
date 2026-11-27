---
tipo: guia_ejecucion
estado: propuesta
actualizado: 2026-11-08
---

# Guía de sesiones

Leer [[Plan de implementacion]] y [[Estado y continuidad]]. Las seis sesiones
son consecutivas. Se recomienda una conversación por sesión, con la posibilidad
de agruparlas en una misma conversación conservando verificaciones y continuidad.
No son seis sesiones de duración garantizada: S4 o S6 pueden necesitar continuación.

## Instrucción común para retomar

```text
Trabaja en «Recuperacion de servidor desde dispositivo» desde el proyecto de análisis.
Lee los AGENTS.md aplicables y:
- 08 - Roadmap/Recuperacion de servidor desde dispositivo/Plan de implementacion.md
- 08 - Roadmap/Recuperacion de servidor desde dispositivo/Estado y continuidad.md

Flutter: /Users/benjamin/Projects/POS/pos_flutter
NestJS: /Users/benjamin/Library/CloudStorage/GoogleDrive-benjamin94833@gmail.com/My Drive/Projects/POS/pos-nest

Inspecciona el estado de los repositorios y conserva cambios ajenos. Usa fixtures
y copias aisladas; no modifiques datos productivos ni despliegues. No cambies
eventos del origen a pending. Conserva las reglas standalone/server_sync.
El diseño propuesto debe validarse en S1, especialmente recuperación por base
inicial o por historia y distribución posterior a un cliente vacío.

Ejecuta la sesión indicada y sus verificaciones. Resuelve decisiones técnicas
con el código y consulta solo decisiones de producto indispensables, en lista
numerada. Actualiza Estado y continuidad con cambios, pruebas reales, evidencia,
límites y siguiente paso. No marques cerradas tareas sin verificar.
```

## Prompts de sesión

1. **S1 — Contrato:** «Ejecuta S1 del plan. Produce el contrato funcional y de
   recuperación, inventario por entidad, matriz de aceptación y mapa de archivos.
   Acredita con fixtures cómo el estado recuperado llega a una app vacía y admite
   nuevas operaciones. Cierra las decisiones estructurales antes de implementar
   el motor; registra decisiones de producto todavía pendientes».
2. **S2 — Destino:** «Ejecuta S2 según el contrato S1. Implementa elegibilidad,
   autorización de recuperación, identidad/generación, exclusión de escritores,
   staging y protocolo durable. Verifica carreras y reintentos en PostgreSQL
   aislado. No habilites importaciones por health 0 solamente».
3. **S3 — Origen:** «Ejecuta S3. Implementa snapshot consistente, diagnóstico,
   manifest y paquete por lotes en Flutter. Verifica integridad y conservación
   del origen, política de pendientes y ausencia de red de sync en standalone».
4. **S4 — Importación:** «Ejecuta S4. Implementa transformación, validación y
   publicación atómica. Prueba reanudación, finalización idempotente, fallos,
   bootstrap desde app vacía y nuevas operaciones sobre registros recuperados».
5. **S5 — Interfaz:** «Ejecuta S5. Integra configuración inicial y acceso para
   dispositivo ya configurado; progreso, revisión y reanudación. Vincula sin
   perder cambios posteriores al corte ni usar cursores de otra generación.
   Verifica rechazo de clientes incompatibles y conservación de pendientes».
6. **S6 — Ensayo:** «Ejecuta S6. Completa matriz y ensayo A/B/C aislado; redacta
   guía operativa e informe. Si falta una copia real, registra esa verificación
   pendiente sin declarar recuperación productiva acreditada».

## Una conversación o varias

Para una sola conversación: «Ejecuta las sesiones consecutivamente siguiendo el
plan; actualiza continuidad al cerrar cada una. Si aparece una decisión esencial
de producto sin resolver, consulta esa decisión y avanza solo en trabajo independiente».

Para varias: pegar la instrucción común y el prompt de la sesión pendiente.
El archivo de continuidad manda sobre la numeración: retomar trabajo incompleto
antes de empezar una sesión dependiente. Esta guía no solicita agentes paralelos.
