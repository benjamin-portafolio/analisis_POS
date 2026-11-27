---
tipo: guia_operativa
actualizado: 2026-11-20
estado: entrega_preparada_con_limites
---

# Pedidos a proveedores: uso y preparación de entrega

Resultados y restricciones: [[Evidencia/sesion-6-2026-11-20/README]],
[[Matriz de aceptacion]] y [[Estado y continuidad]]. Esta guía no autoriza ni
acredita despliegue. La aceptación integral permanece incompleta por los límites
P33/P34/P35/P36; conservarlos dentro de la sesión 6.

## Recorrido de uso

1. En el editor de la variante, asociar primero un proveedor con cotización y
   fecha válidas. Seleccionar explícitamente **proveedor actual** y capturar la
   **existencia objetivo** en la unidad mostrada. El mínimo sigue independiente.
   Vacío retira objetivo; cero lo configura en cero. Cambiar estos campos no
   modifica existencias ni precios. También están disponibles en edición masiva,
   tarea Reposición. La plantilla CSV pública ahora es simplificada: proveedor
   por nombre y `existencias_objetivo` en la unidad de inventario (por ejemplo,
   1.5 para 1.5 kg). En estas dos columnas del CSV, vacío conserva y `RETIRAR`
   quita la configuración; cero es un objetivo válido. El mismo nombre del
   proveedor actual conserva su identidad; otros nombres ambiguos se rechazan.
   La relación con proveedor/cotización debe existir antes de asignarlo.
   CSV v2 con UUID y átomos sigue admitido como formato histórico:
   [[Contrato S2]] y [[Ejemplo CSV v2.csv]]. La especificación del formato público
   está en `pos_flutter/docs/testing/csv_simplificado_verificacion.md`.
2. Abrir Gestión del inventario → Pedidos a proveedores. Proveedor e informe
   de existencias restantes llegan al mismo módulo. Revisar sugerencias por
   proveedor: objetivo menos saldo vigente menos pendientes de **todos** los
   proveedores. Los borradores no reservan. Corregir configuraciones incompletas.
3. Preparar pedido, editar cantidades/precios/notas, guardar y reabrir. Revisar
   la base vigente y confirmar. Se congela el documento estimado; **no entra
   inventario**. Un precio desconocido sigue desconocido; cero es un precio real.
   Máximo 50 partidas y 80 KiB de payload; si hay más, filtrar y preparar pedidos
   separados. La base puede cambiar mientras se trabaja: volver a revisarla.
4. En detalle, abrir Ticket del pedido y compartir la imagen o imprimir con el
   perfil existente. Cancelar selector, fallar y reintentar o reimprimir conserva
   el pedido y el stock. Compartir no acredita entrega al proveedor.
5. Desde Pendientes de recibir → detalle, usar Llegó conforme para revisar todo
   el remanente, o Recibir mercancía para editar excepciones. Verificar cantidad,
   precio real, unidad/referencia, saldo vigente y saldo previsto. Cero omite
   partida; todo cero no confirma. Cada exceso exige aceptación explícita.
6. Confirmar entrada de inventario. Solo aquí se suman las cantidades realmente
   recibidas al saldo vigente. El precio real queda documental: no cambia venta,
   costo estándar ni cotización. Un parcial conserva remanente; recibir otra vez
   o cerrar faltantes explícitamente. Cerrar faltantes no modifica stock. Cancelar
   un pedido solo está disponible sin recepciones.
7. Consultar historial/detalle y los tickets propios de pedido y de cada recepción.
   Una recepción posterior no reescribe los documentos anteriores. En server_sync,
   distinguir aplicación local pendiente de aceptación remota. Un conflicto retira
   la recepción perdedora completa y conserva el motivo; Revisar intención
   rechazada abre una captura nueva que requiere otra revisión/confirmación.

En la pestaña **Borradores**, el botón de papelera permite **Eliminar borrador**.
El editor ofrece la misma acción. El diálogo pide confirmación: **Volver**
conserva el pedido y la captura; confirmar lo retira de Borradores y lo conserva
como cancelado en **Historial**. No modifica existencias ni otros pedidos.
Si el pedido cambia mientras está abierto el diálogo, se rechaza la eliminación
y se muestra el error para revisar la versión vigente.

La captura de recepción sin confirmar no es un borrador durable. La salida pide
descarte; cerrar la app pierde ese formulario. El documento confirmado sí persiste
y se recupera por historial. Ante respuesta interrumpida, reintentar el mismo
intento; no crear manualmente otra recepción para sustituirlo.

Dos pedidos distintos preparados offline pueden solaparse. Al conocerlos por
sincronización se advierte; no hay exclusividad global ni cancelación automática.

## Respaldo y orden de despliegue

1. Registrar SHA **y hashes del árbol** de los tres proyectos: la entrega ensayada
   contiene cambios sin commit. Preservar respaldo consistente de PostgreSQL y
   SQLite, manifiestos/hash y preferencias externas de cada terminal. Preferir
   exportación de la app/VACUUM INTO; no copiar un SQLite activo ignorando WAL.
   Ensayar una copia del respaldo real antes de habilitar escritores. S6 no recibió
   un respaldo operativo; los fixtures no sustituyen ese ensayo.
2. Coordinar una ventana sin clientes antiguos escribiendo o consumiendo eventos
   nuevos. El anuncio de capacidades comprueba al receptor, no la versión de las
   otras terminales. Conservar bases y pendientes; no reiniciar para actualizarlas.
3. Instalar primero esquema y receptor compatibles. NestJS mantiene
   synchronize=false y migrationsRun=false. Inspeccionar historial instalado y
   prerrequisitos; aplicar explícitamente las migraciones pendientes mediante el
   procedimiento de instalación del entorno, en transacción. La migración
   CreateSupplierOrders1795046400000 exige transacción y rechaza recuperación
   activa. No usar TypeORM synchronize sobre bases operativas.
4. **Límite de herramientas:** recovery-admin migrate solo registra las
   migraciones de recuperación/conexión; no instala CreateSupplierOrders ni
   aprovisiona todo el esquema de negocio. No usarlo como instalador de pedidos.
   Este proyecto no acredita un instalador completo desde PostgreSQL vacío.
   Comprobar previamente el plan exacto de migraciones sobre una copia aislada.
5. Verificar columnas actuales/objetivo, cuatro tablas supplier_*, FK, constraints,
   índices, triggers y huella de recuperación. El receptor debe admitir y anunciar
   supplier_replenishment_v1, supplier_orders_v1 y supplier_receipts_v1, con sus
   validadores de recuperación y bootstrap. La captura PostgreSQL del ER sigue
   siendo la última acreditada S1; S6 no inspeccionó ni migró producción.
6. Actualizar todas las apps compatibles antes de habilitar configuración,
   pedidos y recepciones. Flutter reconoce DDL completo v8/v9/v10 acreditado y
   migra a v11 antes de Drift; las desconocidas se rechazan conservando archivos
   y sidecars. Un user_version coincidente no acredita compatibilidad. No usar reset.
7. Habilitar operación tras revisar los límites pendientes de aceptación. En
   standalone: not_required, cero event_refs y cero actividad de push/pull,
   preflight, health o WebSocket. En server_sync: refs y dependencias, aceptación
   por evento y convergencia. No promover historia standalone a pending.

## Comprobaciones posteriores

Sobre datos de ensayo separados, repetir configuración → pedido 4 sobre saldo 3
→ venta real 2 → recepción 4: saldo 5, un recibo, sus partidas y movimientos únicos.
Comprobar que confirmar/cancelar/compartir/reimprimir pedido no suma inventario;
probar parcial, cierre, precios reales, historial y reapertura. Comparar IDs y
filas de documentos/hijos/movimientos/balances y pendientes entre dos clientes
tras preflight/push/pull; conservar eventos conflict/rejected y sus motivos.

Revisar integridad/FK, versiones, cursores, capacidades e identidad/generación.
No usar solo health o conteos como aceptación. Probar ticket largo en cada equipo
y perfil físico antes de asumir que el PNG generado cabe en su memoria/transporte.
S6 midió un PNG de unos 5,4 MB y 116 MB de RGBA; no es un presupuesto aprobado
ni una acreditación de teléfono/tablet/impresora.

## Recuperación compatible con los documentos nuevos

Para restaurar SQLite, conservar original/hash y validar compatibilidad; el
servicio restaura por staging, migra allí, valida integridad/FK/huella y sustituye
mediante diario recuperable. Reabrir y comparar catálogo/configuración, ventas,
eventos/refs, pedidos/partidas, recepciones/partidas, movimientos y saldos. S6
comprueba además que repetir la identidad de recepción restaurada no duplica.
Un respaldo desconocido o con WAL pendiente se rechaza; no borrar para continuar.
Las preferencias externas y archivos requieren su conservación separada.

En server_sync, restaurar una terminal aislada no deshace hechos aceptados por
el servidor. Conservar toda actividad posterior y coordinar reconciliación antes
de volver a operar. Si se pierde el servidor, usar únicamente el protocolo de
recuperación compatible con supplier_* y la guía
[[../Recuperacion de servidor desde dispositivo/Guia operativa S6]]. El rescate
parte del corte acreditado de un dispositivo server_sync; no demuestra cobertura
global y conserva los límites operativos de enrolamiento/aprovisionamiento allí
descritos. S6 ensayó publicación/bootstrap/reexportación/revinculación con parcial
y cierre, ventas y caja reales en fixtures; no ensayó una pérdida de producción.

No se promete downgrade seguro con datos/eventos nuevos. La inversa de esquema
está protegida frente a datos no representables. Ante un fallo, detener nuevos
escritores, conservar base/eventos y respaldos, diagnosticar y avanzar con receptor
compatible o recuperación coordinada ensayada. No eliminar documentos, truncar
tablas o restaurar balances absolutos para ocultar un conflicto.
