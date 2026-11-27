---
tipo: plan_implementacion
estado: implementacion_integrada_verificacion_parcial_sesion_5
revision: 1
actualizado: 2026-10-20
---

# Básculas y pesaje con importe en vivo en Caja

## Objetivo acordado

Registrar básculas en Configuración con una experiencia similar a Impresoras. Al escanear en Caja un producto vendido por peso en kg o g, mostrar el peso leído y su importe en vivo; agregar la cantidad a la venta únicamente al pulsar Enter o Aceptar.

Caso principal: el cliente pide $20 de croquetas. El vendedor escanea primero el producto y agrega o retira croquetas mientras observa el importe. Puede confirmar un importe mayor o menor si el cliente acepta esa cantidad. El peso confirmado determina cantidad, cobro y consumo posterior mediante el flujo existente.

Estado actualizado tras sesiones 1–5: contratos, configuración y pesaje integrado en HID Windows implementados. La sesión 5 acredita análisis, regresiones, build, configuración/reinicio y pesadas nativas por botón/Enter con acumulación y ticket de prueba de 700 g/$35.00. Foco, segundo plano, desconexión/silencio y recuperación explícita comprobados con datos aislados. HID físico sigue pendiente por lector sin entrada. **Verificación física parcial y suite global no verde; no hay cierre completo.** Resultados y límites vigentes en continuidad, matriz y evidencia S5. La base real descrita debajo es una fotografía histórica de planificación.

Documentos de trabajo:

- [[08 - Roadmap/Basculas y pesaje en caja/Estado y continuidad|Estado y continuidad]]. Leer al comenzar y actualizar al terminar cada sesión.
- [[08 - Roadmap/Basculas y pesaje en caja/Matriz de verificacion|Matriz de verificación B01–B38]].
- [[08 - Roadmap/Basculas y pesaje en caja/Sesiones/01 - Protocolo y conexion Windows|Sesión 1: protocolo y conexión Windows]].
- [[08 - Roadmap/Basculas y pesaje en caja/Sesiones/02 - Configuracion de basculas|Sesión 2: configuración de básculas]].
- [[08 - Roadmap/Basculas y pesaje en caja/Sesiones/03 - Ventana de pesaje en vivo|Sesión 3: ventana de pesaje en vivo]].
- [[08 - Roadmap/Basculas y pesaje en caja/Sesiones/04 - Integracion con escaneo en caja|Sesión 4: integración con escaneo en Caja]].
- [[08 - Roadmap/Basculas y pesaje en caja/Sesiones/05 - Verificacion y cierre|Sesión 5: verificación y cierre]].

## Alcance y supuestos de implementación

1. Primera plataforma propuesta: **Windows**, donde está conectada la báscula del usuario. Primer modelo: **Rhino BAR-8RS**. Esta elección de plataforma parte del entorno observado; registrar cualquier cambio de alcance antes de implementar otro transporte.
2. Varias básculas registradas por instalación, con una predeterminada opcional para Caja. Solo una sesión de lectura activa en la aplicación.
3. Alta, edición, eliminación, selección de predeterminada y prueba local de lectura. Un modelo se ofrece como compatible cuando su protocolo esté implementado y verificado; un nombre o puerto COM no basta para identificarlo.
4. Primera entrega física desde el lector HID de Caja en Windows. Compartir la decisión de captura entre los recorridos de lector físico y cámara, manteniendo captura manual donde no exista transporte compatible. mobile_scanner 7.4.2 no declara soporte Windows; no añadir cámara Windows ni báscula a Android/macOS/web para esta entrega. La cámara conserva su comportamiento y sus reglas de permisos y pausa en sus plataformas actuales.
5. Elegibilidad: venta medida y unidad activa de dimensión masa, específicamente kg o g en esta primera entrega. Piezas, L y ml conservan su comportamiento. No detectar elegibilidad por el nombre del producto.
6. El buscador textual y la edición posterior de líneas conservan la captura actual. Integrar pesaje también allí requeriría ampliar el alcance; una modificación compartida del diálogo no debe habilitarlo incidentalmente.
7. Con ninguna báscula predeterminada, conservar el diálogo manual actual. Si hay una predeterminada y falla la conexión, mostrar el problema y permitir Reintentar, captura manual explícita o Cancelar. No cambiar silenciosamente de dispositivo ni guardar un peso anterior.
8. Configuración local en ambos modos de app. Lecturas, conexiones y pruebas de báscula no producen eventos de negocio. La aceptación usa el comando y evento de borrador existentes.
9. Quedan fuera: nuevos modelos sin verificar, Android USB/Bluetooth, macOS/iOS/web como transportes de báscula, servidor, push/pull/WebSocket, tara o cero enviados desde la app, calibración, envío de precios a la báscula, impresión de etiquetas, códigos con peso embebido, compra por presupuesto máximo y otro flujo de inventario.

La arquitectura permite añadir adaptadores para nuevos modelos o transportes cuando se soliciten. Implementar ahora solamente lo que usa la Rhino en Windows; no crear clases vacías, campos de transportes futuros o drivers ficticios.

## Base real inspeccionada el 2026-10-20

Repositorio Flutter: C:/Users/Benjamin/Documents/Proyects/POS/pos_flutter. HEAD observado: **62204fb**, árbol de trabajo limpio al revisar. Volver a comprobarlo en cada sesión; no asumir que ese commit será el actual.

Rutas de la tabla relativas a ese repositorio:

| Componente | Comportamiento comprobado y uso previsto |
| --- | --- |
| lib/presentation/pages/pantalla_principal/sync_settings_screen.dart | Contiene el acceso a Impresoras fuera del bloque exclusivo de server_sync. Añadir Básculas en una posición equivalente. |
| lib/presentation/pages/impresoras/printer_settings_screen.dart | Patrón de lista, alta, edición, quitar, predeterminada y prueba. Reutilizar la experiencia, manteniendo modelos y comunicación de báscula independientes. |
| lib/application/printing/printer_profile.dart y printer_settings_controller.dart | Referencia de perfiles locales, invariantes y guardado serializado. No añadir campos de báscula a PrinterProfile. |
| lib/data/local/printing/printer_settings_file_store.dart | Archivo local versionado, escritura de reemplazo y recuperación. Seguir el patrón en un archivo propio de básculas. |
| lib/data/printing/windows_printer_gateway.dart y windows_printer_native.dart | Precedente de acceso Windows encapsulado y fuera del hilo de UI. La comunicación de una báscula requiere su propio transporte serial. |
| lib/presentation/pages/caja/barcode/physical_barcode_reader.dart | Abre SaleQuantityDialog desde requestQuantity. Coordina foco, diálogos, pausas y asignación de códigos desconocidos. |
| lib/presentation/pages/caja/sale_barcode_scanner_screen.dart | Abre el mismo diálogo; detiene la cámara durante los diálogos propios. |
| lib/presentation/pages/caja/barcode/sale_barcode_read_coordinator.dart | Resuelve producto, pide cantidad y llama VentaBorradorCommandService.agregar. Mantener esta única escritura. |
| lib/presentation/pages/articulos/sale_quantity_dialog.dart | Captura manual por importe o cantidad, vista previa, Enter y protección de doble envío. Conservar ese recorrido. |
| lib/presentation/pages/articulos/sale_quantity_form_result.dart | Resultado de presentación que ya transporta cantidad y unidad/precio/referencia esperados. Reutilizarlo en pesaje. |
| lib/presentation/pages/articulos/measured_sale_preview.dart | Vista previa y acumulación con las mismas condiciones de SaleItemSnapshot. |
| lib/domain/ventas/measured_sale_calculator.dart | Cálculo con BigInt y redondeo half-up del total; conversión por importe separada. |
| lib/domain/inventario/inventory_quantity_codec.dart | Conversión exacta entre texto de unidad y átomos. No admite fracciones de átomo. |
| lib/domain/inventario/unidad_inventario.dart y dimension_unidad.dart | Identifican dimensión, factor atómico, decimales y estado de la unidad. |
| lib/application/commands/ventas/venta_borrador_command_service.dart | Relee catálogo, valida condiciones esperadas, acumula y registra ProductoAgregadoBorradorPayload. El borrador usa delivery_status = not_required en ambos modos. |
| lib/core/di/data_dependencies.dart, application_dependencies.dart e injection.dart | Registrar carga de ajustes, servicio compartido y liberación del recurso en el ciclo de DI. |

El catálogo actual representa masa en gramos enteros: g tiene factor 1 y cero decimales; kg tiene factor 1000 y tres decimales. La aplicación ya tiene ffi; no hay una dependencia serial declarada ni una integración de báscula en lib, test o pubspec.yaml. El pubspec de mobile_scanner 7.4.2 instalado declara Android, iOS, macOS y web, sin Windows; no hay en esta primera fase una combinación de cámara real y transporte de báscula soportados en la misma plataforma.

Windows enumeró **USB-SERIAL CH340 (COM3)** mediante Get-PnpDevice. No se abrió el puerto ni se enviaron comandos. Esto identifica un adaptador presente; **no certifica que sea la Rhino, su protocolo, estabilidad ni lectura continua**. COM3 es evidencia del entorno, nunca una constante de producción.

Planes relacionados: [[08 - Roadmap/Impresion de tickets/Plan de implementacion|Impresión de tickets]], [[08 - Roadmap/Escaneo en caja/Plan de implementacion|Escaneo en Caja]] y [[08 - Roadmap/Venta a granel por importe/Plan de implementacion|Venta a granel por importe]]. Ante diferencias entre sus fotografías históricas y el código actual, verificar el código y registrar el cambio.

## Experiencia de uso

### Configuración → Básculas

1. Abrir una lista de perfiles guardados. Mostrar nombre, modelo, puerto y cuál es la predeterminada. Un perfil guardado no implica conexión activa.
2. Agregar: enumerar puertos disponibles por acción explícita, elegir puerto y modelo compatible, y asignar alias. Incluir Actualizar lista si se conecta o retira un dispositivo.
3. Precargar los parámetros comprobados del modelo. Mostrar detalles técnicos solo en la configuración cuando ayuden a resolver la conexión. No pedir al cajero parámetros seriales durante una venta.
4. Probar lectura: abrir una sesión temporal, mostrar peso y unidad sin crear ventas. Cerrar el puerto al salir. Informar puerto ocupado, ausente, sin respuesta, formato no compatible o error de conexión.
5. Guardar el perfil localmente. Permitir elegir o quitar la predeterminada explícitamente. Agregar la primera no elige una automáticamente; quitar la predeterminada deja la selección vacía.
6. Impedir dos perfiles para el mismo destino normalizado. Editar/eliminar un perfil en uso debe esperar su liberación o mostrar Ocupada; nunca retargetear una captura activa.

### Caja → escanear → pesar → aceptar

1. Resolver el código con el recorrido actual. Si tiene varias coincidencias, elegir primero la variante. Un código desconocido conserva sus recorridos actuales: asignación solo donde ya existe.
2. Para una variante elegible con predeterminada, abrir una ventana de pesaje con producto/variante, precio por su referencia real, nombre de báscula, peso actual e **importe de esta pesada destacado**. Mostrar también acumulación prevista cuando corresponda.
3. Iniciar una sesión nueva. Mostrar Esperando lectura hasta recibir una muestra completa y válida de esa sesión. No reutilizar la última lectura de Configuración, de otro producto o de otra pesada.
4. Actualizar peso e importe mientras se agrega o retira producto. Un pedido verbal de $20 es una referencia para el vendedor; no hace falta teclearlo. No agregar un campo de objetivo, alarma o aceptación automática en esta entrega.
5. Habilitar Aceptar con peso positivo, representable, reciente y con su importe visible. Enter y Aceptar ejecutan la misma acción. Cancelar devuelve null y no agrega producto.
6. Aceptar captura de manera inmutable la muestra **efectivamente mostrada**, la cantidad de esa pesada y las condiciones de precio revisadas. Una nueva trama o el retiro del producto no modifica esa intención aceptada. No guardar una muestra todavía no presentada.
7. Devolver SaleQuantityFormResult con measuredQuantity en la unidad del producto, targetAmountMinor = null y todas las condiciones esperadas. El coordinador continúa con el comando existente; la ventana no persiste por su cuenta.
8. Liberar la sesión antes de admitir otra pesada. Al volver a Caja se observa el mismo borrador persistido. Dos pesadas compatibles pueden acumularse en una línea conforme a las reglas existentes.

### Teclado, pausa y errores

- El Enter final del lector HID pertenece al código escaneado: no debe aceptar la ventana que acaba de abrir. El pesaje requiere una nueva pulsación deliberada; ignorar repeticiones de tecla y bloquear doble envío.
- Mientras se pesa, el lector físico conserva su cola y las pausas actuales, sin admitir códigos dentro del modal. La cámara mantiene sus barreras de retirada y relectura.
- Usar un reloj monotónico inyectable para frescura. Incluso sin nuevas tramas, un temporizador debe deshabilitar la aceptación al vencer el plazo. Una muestra positiva previa deja de ser utilizable tras cero, negativo, error, unidad desconocida, desconexión o dato vencido.
- Al perder foco de ventana, pasar a segundo plano, cambiar a una ruta ajena o cerrar: invalidar la muestra, detener lectura y liberar recursos. Al regresar, requerir reanudación explícita y una muestra nueva. No aceptar con el peso anterior al cambio de foco.
- Si cambia precio, referencia, modo o unidad mientras se pesa, conservar la validación transaccional del command service: rechazar la intención obsoleta y pedir revisar el producto. Nunca guardar silenciosamente con otro precio.
- Si falla el guardado después de aceptar, mostrar el resultado sin reintento automático. La cola y los mensajes actuales siguen decidiendo cómo continuar; el hardware no vuelve a agregar por su cuenta.
- Cambiar a captura manual es una acción explícita: cerrar la sesión e iniciar la captura manual sin conservar una cantidad de báscula implícita. Cancelar cualquiera de los recorridos no crea un agregado de venta.

## Contrato de cantidades e importes

Separar siempre el peso de la báscula, la cantidad expresada en la unidad del producto y la referencia a la que corresponde su precio.

    Q = peso convertido exactamente a gramos enteros
    P = precio de catálogo, en centavos
    R = referencia del precio, en átomos de masa
    C = halfUp(P * Q / R)

Usar MeasuredSaleCalculator y MeasuredSalePreview; no duplicar aritmética monetaria. P * Q y los intermedios se calculan con BigInt. Respetar el rango existente de enteros seguros. El factor 1000 convierte kg a g; no asumir que todo precio es por kilo.

| Configuración del producto | Lectura física | Cantidad enviada al comando | Importe de esa pesada |
| --- | --- | --- | --- |
| $50 por 1 kg, unidad kg | 0.400 kg | 0.4 kg | $20.00 |
| $50 por 1 kg, unidad kg | 0.430 kg | 0.43 kg | $21.50 |
| $0.05 por 1 g, unidad g | 0.400 kg | 400 g | $20.00 |
| $12 por 100 g, unidad g | 0.150 kg | 150 g | $18.00 |

Parsear tramas y decimales sin double. Admitir solo las unidades documentadas por el driver inicial; libras o valores sin unidad inequívoca no se interpretan como kg. Una lectura de 0.4 g no cabe en el átomo actual: rechazarla y explicarlo; no redondearla hacia arriba ni modificar el catálogo para acomodarla.

La conversión por importe objetivo que usa ceil pertenece al diálogo manual existente. **No usarla para reconstruir un peso real a partir del dinero mostrado.** En pesaje se cobra el peso confirmado, incluso si supera o queda debajo de $20.

Conservar el redondeo sobre la línea acumulada de SaleItemSnapshot.plus, la agrupación por sameConditions y la vista prevista de MeasuredSalePreview.accumulated. No sumar los importes individuales redondeados para reemplazar el total de una línea.

## Arquitectura propuesta

Los nombres son orientativos; respetar una clase principal por archivo y la organización real al implementar.

| Capa | Responsabilidad y piezas propuestas |
| --- | --- |
| application/weighing | ScaleDevice, ScaleProfile, ScaleReading, errores/resultados tipados, ScaleGateway, ScaleSettingsStore, ScaleSettingsController y ScaleSessionService. Dart puro, sin Flutter, Drift ni plugin. |
| data/weighing | Enumeración y transporte serial Windows; parser RhinoBar8RsProtocol; construcción por plataforma. El parser interpreta bytes, no reglas de cobro. |
| data/local/weighing | ScaleSettingsFileStore, archivo propio scale_settings.json versionado; guardado serializado y recuperación explícita del original dañado. |
| presentation/pages/basculas | Pantalla de perfiles, formulario y prueba de lectura, con responsabilidades separadas. |
| presentation/pages/caja/weighing | Ventana/controlador de pesaje y selección del recorrido de cantidad para los lectores de Caja. El resultado sigue en presentation. |
| domain/ventas e inventario | Reutilizar calculadora, dimensiones, unidades y codec. Agregar solo reglas puras necesarias, sin dependencias hacia data. |
| core/di | Registro único, carga de ajustes y cierre de sesiones al reiniciar/cerrar dependencias. Construir servicios no abre un COM. |

ScaleProfile guarda identidad propia del perfil, alias, modelo/protocolo soportado, destino serial y únicamente parámetros que realmente use el adaptador. La predeterminada referencia un perfil existente. Para reconocer el destino, conservar identificadores del sistema cuando estén disponibles; si cambia el puerto, requerir reselección en vez de elegir otro COM silenciosamente.

ScaleReading representa peso exacto, unidad, identificador de sesión/secuencia, instante monotónico de recepción y validez. El estado de estabilidad puede ser estable, inestable o desconocido **solo si se deriva de un protocolo comprobado**; no inventar una bandera a partir del texto ESTABLE de la pantalla física. Bytes crudos pueden guardarse como evidencia de diagnóstico, sin incorporarlos a eventos de venta.

ScaleSessionService coordina propiedad exclusiva entre prueba y venta. Secuencia mínima: inactiva → conectando → esperando lectura → leyendo; puede pasar a error o cierre. Un propietario obtiene una sesión identificable y la libera al terminar. Concurrencia devuelve Ocupada; no cambia destino ni entrega muestras al siguiente propietario. Descartar callbacks tardíos de sesiones cerradas.

Para equipos de consulta/respuesta: una sola solicitud pendiente, frecuencia acotada y tiempos límite; para emisión continua: consumir el flujo documentado. No asumir que BAR-8RS transmite continuamente. Bufferizar tramas fragmentadas, separar tramas concatenadas y acotar memoria ante ruido. No publicar fragmentos como pesos válidos.

La E/S nativa no debe bloquear el hilo de UI. Elegir **una** implementación tras revisar versión, licencia, compatibilidad, cancelación y distribución Windows: una biblioteca serial que cumpla, o acceso Win32 encapsulado usando el precedente FFI. No instalar candidatos descartados ni actualizar SDK/dependencias ajenas. Future.timeout por sí solo no cierra una lectura nativa; confirmar su terminación y cierre antes de reutilizar la conexión.

## Persistencia y flujo offline

    Configuración local → archivo de básculas
    Lecturas → estado temporal de sesión → vista previa
    Aceptar → SaleQuantityFormResult → AgregarProductoBorradorCommand
      → VentaBorradorCommandService.agregar
      → ProductoAgregadoBorradorPayload → evento existente
      → LocalEventStore.appendAndApply → handler idempotente → proyección
      → repository → Caja observa el borrador

No se necesitan nuevas tablas, event_types, campos de payload, schemaVersion ni migraciones. Identidad de báscula, tramas, estabilidad y reloj de lectura son datos de sesión/configuración; no se persisten como negocio en esta entrega.

Conservar LocalEventRef declaradas y validadas en ambos modos, event_refs persistidas únicamente en server_sync y delivery_status = not_required para el evento de borrador actual. Standalone no activa push, pull, preflight, health checks ni WebSocket. Confirmación, inventario y ticket consumen los mismos snapshots ya existentes.

Si un hallazgo exige cambiar un contrato persistido, registrar la necesidad y revisar el plan antes de ampliar el esquema. No aplicar automáticamente todos los pasos del checklist offline-first cuando ya se reutiliza el evento existente.

## Comprobaciones pendientes y criterios propuestos

1. **Identidad y protocolo reales de la Rhino.** Comprobar qué puerto corresponde, cable/controlador, parámetros, comando de lectura si lo requiere, terminadores, unidad, signo, representación de cero, error y sobrecarga. La guía del fabricante para USB menciona CH340 y 9600/8N1 sin control de flujo; usarlo como candidato, no como resultado físico. No explorar puertos enviando comandos de cero, tara o calibración.
2. **Frescura y frecuencia.** Medir la cadencia y respuesta en sesión 1; documentar antes de integrar la UI un intervalo de consulta y un plazo máximo de lectura. Como punto de partida de evaluación, 250 ms y 2 s respectivamente; no fijarlos como valores certificados sin medición. Reloj y límites deben ser inyectables en tests.
3. **Estabilidad.** El usuario solicitó confirmación manual. Criterio propuesto: permitir aceptar una lectura positiva, válida y reciente; si el protocolo informa explícitamente inestable, bloquear Aceptar hasta una lectura estable. Sin bandera comprobada, tratar estabilidad como desconocida y conservar aceptación manual de peso válido/reciente. Registrar el criterio aplicado antes de cerrar sesión 3. No introducir un algoritmo de estabilidad inferida sin analizarlo.
4. **Plataforma y superficies.** Plan base: Windows, registro local y lector físico; enrutamiento compartido con cámara para preservar la alternativa manual en sus plataformas actuales. No cambia búsqueda textual ni edición. Si se requiere Android/macOS, cámara Windows o pesaje desde otros accesos, documentar la ampliación y su transporte en otra revisión.

Los puntos 1–2 son comprobaciones técnicas necesarias para certificar la lectura; se puede avanzar con interfaces y dobles de prueba mientras no haya hardware, dejando el adaptador como no verificado. No declarar soporte físico completo hasta cerrarlos. Las propuestas 3–4 deben quedar registradas como criterio aplicado o como cambio antes de cerrar su implementación.

## Secuencia por sesiones

| Sesión | Dependencias | Entregable y cierre |
| --- | --- | --- |
| 1. Protocolo y conexión Windows | Código y equipo real disponibles para certificar | Contratos, parser, transporte, exclusión/cierre y evidencia del protocolo. Si falta equipo, separar automatizado de físico pendiente. |
| 2. Configuración de básculas | Contratos/servicio de 1 | Perfiles persistidos, predeterminada y prueba local desde Configuración en ambos modos. |
| 3. Ventana de pesaje en vivo | 1; perfil/servicio de 2 | Ventana con peso/importe, frescura, aceptación inmutable y alternativa manual; probada con dobles. |
| 4. Integración con escaneo en Caja | 1–3 | HID Windows usa pesaje; cámara y plataformas sin báscula conservan captura manual mediante el enrutamiento compartido. Preservar cola, foco y único comando. |
| 5. Verificación y cierre | 1–4 | Matriz, regresiones, compilación Windows y prueba real de punta a punta; cierre explícito de límites. |

Pueden ejecutarse consecutivamente en una sesión larga. También pueden agruparse 1–2 y 3–4. Mantener cada criterio de salida y actualizar continuidad en cada corte. Una sesión no debe repetir una fase cerrada salvo cambio de código, fallo nuevo o preocupación concreta.

## Verificación y evidencia

Después de cambios funcionales ejecutar dart analyze y flutter test, más pruebas focalizadas por fase. Por transporte nativo, compilar flutter build windows --debug en Windows y probar la distribución de las bibliotecas nativas si las hay. No agregar migraciones ni ejecutar build_runner salvo cambio real de tablas; este plan no lo requiere.

Registrar comando, resultado, commit/archivos probados y límites. Usar datos/base de prueba; no borrar datos del usuario para preparar verificaciones. Crear evidencia de cada sesión cuando exista, en Evidencia/AAAA-MM-DD-sesion-N dentro de esta carpeta, y enlazarla desde continuidad. No crear carpetas vacías como sustituto de evidencia.

La entrega funcional se cierra al completar los casos aplicables B01–B38. Las pruebas con dobles no certifican COM, cable, peso físico ni foco del lector real. Si queda un caso físico pendiente, decirlo y dejar un siguiente paso concreto.

## Fuentes técnicas y límites

Consultadas el 2026-10-20:

- [Guía de conexión del fabricante Rhino, copia publicada en Scribd](https://es.scribd.com/document/649776607/Rhino-I-QY-Conexion-USB-PC): incluye BAR-8RS, identificación CH340/COM y parámetros 9600, 8 bits, sin paridad, 1 stop, sin control de flujo. No describe suficientemente las tramas ni certifica la versión conectada.
- [Microsoft: COMMTIMEOUTS](https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-commtimeouts): límites nativos para lectura/escritura serial. Configurarlos forma parte del transporte.
- [Microsoft: cancelar E/S pendiente](https://learn.microsoft.com/en-us/windows/win32/fileio/canceling-pending-i-o-operations): solicitar cancelación no garantiza su finalización; comprobar el resultado antes de reutilizar recursos.

El manual BAR-8RS alojado por terceros no pudo abrirse de forma fiable en esta revisión. No se toma como validación de un comando concreto. No se eligió ni instaló una dependencia serial en la planificación.

