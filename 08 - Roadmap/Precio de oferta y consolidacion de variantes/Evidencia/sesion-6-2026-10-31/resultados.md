# Resultados S6 — 2026-10-31

| Comando / conjunto | Resultado | Log |
|---|---|---|
| flutter test baseline sin HTTP | 3238 aprobadas / 35 omitidas, salida 0 | flutter-baseline.log |
| dart analyze baseline y final | Sin incidencias | analyze-baseline.log, analyze-final.log |
| npm test -- --runInBand (unitarias baseline) | 527 aprobadas / 285 omitidas | nest-unit-baseline.log |
| dart run build_runner build | Correcto; generado con hash inicial | drift-generation.log |
| flutter test final con HTTP de oferta | **3249 aprobadas / 27 omitidas**, salida 0, 208.59 s | flutter-final.log |
| Migración/arranque/restore focalizada final | 11 aprobadas | migration-final2.log |
| HTTP oferta final focalizado | 9 aprobadas | offer-http-s6.log |
| UI/visual | 20 aprobadas, 23 PNG | ui-visual-final.log, visual/ |
| PostgreSQL/NestJS global final con créditos poblados | **812 aprobadas, cero omitidas**, 54 suites, salida 0 | nest-postgres-final2.log |
| npx tsc -p tsconfig.build.json --outDir /tmp/pos-offer-session6/build-review | Salida 0 | nest-build.log |
| Comando de migración consulta/aplicación/repetición | Tres salidas 0; una aplicada y luego [] | migration-command-*.log |
| git diff --check F/N | Salida 0 ambos | diff-check.json |

No sumar conjuntos focalizados solapados con suites completas. Los 27 omitidos
Flutter requieren otros entornos de integración; no se cuentan como verificados.
Los logs JSON hermanos registran comando exacto, raíz, exit_code y duración.
El build productivo y los 812 Jest incluyen el servidor; no se ejecutó build
firmado de app ni hardware físico. Los cambios S6 solo son pruebas y documentación.

Incidencias de desarrollo/configuración conservadas: migration-final.log (cleanup
Drift tras rechazo), nest-postgres-baseline.log (17 fallos por prefijo de base).
No se presentan como regresiones previas ni como estado final. Los errores SQL
inyectados para rollback aparecen en logs PG exitosos por diseño.

Fixture de respaldo real: **no disponible**, confirmado por usuario. Dictamen:
**pendiente para piloto de producción**; ver procedimiento y continuidad.
