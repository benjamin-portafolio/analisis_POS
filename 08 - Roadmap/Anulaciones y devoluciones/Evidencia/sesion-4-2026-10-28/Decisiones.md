# Decisiones de implementación — sesión 4

Fecha de trabajo 28–29 de octubre de 2026. Se preservaron los cambios sin commit de sesiones 1–3 y se reutilizó el contrato v1; no se cambió el fixture común ni dependencias.

## 4A

- Preparación de intención sin escrituras: snapshot histórico, cantidades restantes, costo, factor atómico y caja actual. Los formularios llaman al comando existente, no escriben Drift. Tras un error conservan payload e identidades; antes de confirmar muestran consecuencias. Cancelar no crea diario ni evento. Navegan al comprobante después del commit.
- Originales inmutables; lectura conjunta compartida para Hoy, historial, informes y beneficio. Los ajustes se cuentan por fecha de operación, incluso para ventas anteriores. Las incidencias quedan fuera del neto comercial oficial y visibles por separado.
- Cuenta y resumen usan la misma consulta de cargos netos. Las regularizaciones de crédito tienen identidad y etiqueta propias: no son abonos ficticios. Transferencias muestran compensaciones documentadas, sin integración bancaria.
- Comprobante vinculado reutiliza TicketDocument, TicketPrintAction y generación de imagen/SharePlus; consultar, compartir o imprimir no vuelve a ejecutar el comando.

## 4B y requisito completado

Faltaba el libro persistente de reconocimiento/consumo de evidencia y su receptor. Se completó antes de cerrar 4B: comando, payload, registro de handler, diario, persistencia, ACK/eco, migración PostgreSQL explícita, receptor y UI. No basta cambiar el estado del conflicto para resolverlo.

- `sale_reconciliation_effects` conserva identidad única, evento dueño, libro, destino, delta, payload, `is_recovery` y aplicación local. Es un libro inmutable de contenido con excepción documentada a CommonFields. Un intento terminal puede ceder propiedad únicamente del mismo contenido al nuevo intento, conservando si ya fue aplicado.
- Stock y cajón conservan IDs físicos originales. Efectos documentales tienen UUID determinista propio: primeros 16 bytes SHA-256 de `pos.sale-adjustment.effect.v1/{ledger}/{operationId}`, con bits UUID v4/RFC4122. Transferencia y efectivo sin cajón apuntan al documento de ajuste; crédito al cliente. El ID del efecto no reutiliza el ID de operación/evento.
- La evidencia se deriva de la rama local perdedora y se compara exactamente. Cantidades comerciales siguen las operaciones oficiales. Conciliar reconoce los deltas ya realizados, no los vuelve a ejecutar. Un cliente limpio aplica los deltas oficiales una vez. ACK y retirada de superposición son transaccionales.
- Recuperaciones posteriores son explícitas, con signo opuesto y acumulado limitado a lo preservado, fecha y caja actual abierta del dispositivo. El rechazo conserva evidencia, recuperaciones ya realizadas y la incidencia. Revisión obsoleta exige nueva intención. Se permite evidencia vacía solo si el ajuste histórico realmente no produjo stock ni dinero; no se fabrican movimientos cero.
- Los cortes cerrados conservan su snapshot. Un nuevo corte puede reconocer un origen conflictivo mediante la conciliación aceptada y listar varios efectos distintos de ella; no edita la fila física ni el corte anterior.
- Notas de crédito usan FIFO derivado independiente (`sale_reconciliation_credit_allocations` en servidor), sin crear ventas ni customer_payments. El bloqueo se ordena por caja, cuenta, venta y recursos compartidos.
- Capacidades separadas `sale_adjustments_v1` / `sale_reconciliations_v1`; capacidades ausentes bloquean envío. Referencias declaradas/validadas en ambos modos; solo server_sync persiste event_refs. Standalone sigue not_required y no invoca remotos ni convierte historia.
- La compuerta pública permanece cerrada en server_sync. Solo arneses aislados habilitan captura de integración; la UI pública puede consultar la incidencia. Habilitación integral reservada a sesión 5.
