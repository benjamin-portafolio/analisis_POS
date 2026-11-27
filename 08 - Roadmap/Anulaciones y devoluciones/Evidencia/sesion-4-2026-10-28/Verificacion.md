# Verificación de sesión 4 — 4A y 4B

## Entorno y aislamiento

macOS 27.0.1 (26A434), host arm64; Flutter 3.41.6 (db50e20168), Dart 3.11.4; Node 26.0.0; PostgreSQL 18.4 de Postgres.app. Widget tests ejecutados por Flutter sobre macOS (motor darwin-x64), superficie lógica 1280×900, DPR 1. No tablet física.

SQLite: archivos temporales separados, cerrados y eliminados por los arneses. PostgreSQL: clúster exclusivo `/tmp/pos-session4/pg`, loopback puerto 55484, usuario de pruebas `pos_session4`; bases `pos_nest_test_session4` y `pos_cash_test_session4`, esquemas temporales por ejecución. Sin .env productivo, despliegue ni bases de uso. La extensión uuid-ossp se ubicó en public exclusivamente en la base temporal para reutilizarla tras eliminar esquemas de prueba. Esquema base creado por synchronize solo dentro del arnés; migraciones nuevas verificadas con down/up explícito. App productiva conserva synchronize=false y migrationsRun=false.

## Resultados reproducibles

| Comando/control | Resultado | Evidencia |
| --- | --- | --- |
| Punto inicial 4A focal | 111 aprobadas | [log](4A-punto-inicial.log) |
| `dart run build_runner build --delete-conflicting-outputs` | Generación correcta; schemaVersion sigue 8 | [log](drift-generation.log) |
| `flutter test --no-pub` (suite completa final) | 2976 aprobadas, 27 omitidas, 3 fallos previos | [log](flutter-completo.log) |
| `dart analyze` | Sin incidencias | [log](dart-analyze.log) |
| Focal final: conciliación, widgets ajustes, transferencias y resumen cliente | 31 aprobadas | [log](flutter-focal.log) |
| `npm run build` | Correcto | [log](backend-build.log) |
| Suite backend completa con DATABASE_* del clúster aislado | 52 suites, 748 aprobadas | [log](backend-tests.log) |
| HTTP real Flutter → Nest/PostgreSQL final | 1 escenario compuesto aprobado | [log](http-integracion.log) |
| Widgets con fuentes reales + capturas | 5 aprobadas | [log](visual-tests.log) |

Focal Flutter: `flutter test --no-pub test/application/commands/ventas/sale_reconciliation_test.dart test/presentation/pages/ajustes test/data/repositories/transfer_summary_repository_impl_test.dart test/data/repositories/cliente_resumen_repository_impl_test.dart`.

HTTP: arrancar `test/support/sale-adjustments-server.ts` con DATABASE_HOST=127.0.0.1, DATABASE_PORT=55484, DATABASE_USER=pos_session4, DATABASE_NAME=pos_nest_test_session4 y POS_ADJUSTMENTS_URL_FILE temporal; arnés legacy `variant-tracking-server.ts` independiente. Ejecutar `flutter test --no-pub test/integration/sale_adjustments_server_test.dart` con POS_ADJUSTMENTS_SYNC_URL y POS_ADJUSTMENTS_LEGACY_URL devueltas por los procesos. Cada arranque usa puerto/esquema nuevos. No usar estas credenciales o arneses contra una base de uso.

## 4A — casos y observaciones

| Casos | Evidencia ejecutada |
| --- | --- |
| A18 | Menú Hoy/ticket en ambos modos, compuerta pública, cancelar sin escrituras; commit fallido por trigger SQLite conserva captura/IDs; doble toque aplica una vez y navega después de commit. |
| A19 | Standalone confirma ajuste y abre comprobante vinculado; estado Anulada y total original intacto; lectura común conserva parcial/total e historial. |
| A20–A22 | 17 intenciones válidas de fixtures en preparación/informes; bruto/neto, beneficio histórico y costo desconocido; ajuste de venta anterior por fecha de operación, método y acumulados sin doble descuento. Regresiones de fecha/historia en suite completa. |
| A23–A24 | Reglas/commands y regresiones de caja: sin apertura bloquea, deshabilitada no crea cajón; recuperación en caja actual y snapshot cerrado inmutable. Caso HTTP confirma nuevo corte tras conciliación. |

## 4B — casos y observaciones

| Casos | Evidencia ejecutada |
| --- | --- |
| S16 | Perdedor conserva documento, stock/dinero e incidencia; detalle presenta causa, ganador/base disponible y separación registrado/oficial/diferencia. Nuevas acciones bloqueadas mientras la incidencia esté abierta. |
| S17 | Reconocimiento, recuperación explícita, reintento/eco, rollback SQLite y PG, crédito FIFO separado y transferencia sin duplicación; revisión obsoleta, evidencia manipulada y colisión conservan incidencia. Rechazo no borra recuperación ya realizada. |
| S08/S10/S11/S15/S18/S19 y transversales | Regresiones de causalidad/dependencias, ACK/eco, corte y restore/replay. HTTP usa cuatro clientes SQLite independientes (A/B/C/D), reapertura del archivo B y replay desde vacío de D. Se pierde la respuesta **después** del commit HTTP real; retry devuelve duplicado y la superposición se retira una vez. El corte anterior y la fila física perdedora permanecen iguales; las cantidades comerciales oficiales no aumentan por conciliar. |

En el receptor PostgreSQL se verificaron migración up/down y protección de evidencia, carreras/locks, fallo transaccional en efectos/saldos/refs, nota de crédito independiente, reconocimiento y recuperaciones múltiples por conciliación. En cliente se verificó que una conciliación no invalida por sí sola la revisión comercial de una devolución posterior.

## Inspección visual y límites

Se inspeccionaron las cuatro imágenes finales, con Arial y MaterialIcons reales: texto legible, consecuencias/checkbox/botones completos, formulario desplazable de incidencia sin desbordamiento. El segundo recorte acredita acceso al pie de la incidencia. [Anulación](visual/void-1280x900.png), [devolución](visual/return-1280x900.png), [incidencia](visual/incident-1280x900.png), [pie incidencia](visual/incident-bottom-1280x900.png).

Estas pruebas acreditan render/widget y generación/consulta de documentos; no acreditan impresión física, destinatario real de SharePlus, devolución bancaria ni hardware móvil. S20, regresión integral final y habilitación pública pertenecen a sesión 5. Las omisiones de suite no se consideran aceptación. No se alteraron fixtures ni dependencias para forzar resultados.


Los tres fallos finales son los mismos acreditados en la evidencia de sesión 3:
`caja_screen_test.dart` (dos textos $109.00 esperados, uno encontrado), y
`sale_barcode_weighing_test.dart` (finder Card ambiguo con grams=false y true).
La suite global final no está verde. Las pruebas nuevas no añaden fallos.
Los procesos HTTP y el clúster PostgreSQL temporal se detuvieron al finalizar.
