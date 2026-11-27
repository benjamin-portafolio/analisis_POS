# Actualizar el diagrama ER

Archivo de consulta: [Diagrama ER actual](../../05%20-%20Datos/Diagrama%20ER%20actual.md).
Se renderiza como diagramas en Obsidian y otros lectores Markdown con Mermaid.

Este procedimiento actualiza documentacion; no aplica migraciones ni modifica
bases persistentes. Se requiere Python 3, Flutter y acceso de lectura al catalogo
PostgreSQL para renovar la captura central.

## 1. Renovar SQLite cuando cambie su estructura

Desde `/Users/benjamin/Projects/POS/pos_flutter`, regenerar Drift si cambiaron
tablas (`dart run build_runner build`) y ejecutar:

```sh
flutter test test/tools/export_er_schema_test.dart --dart-define='ER_SCHEMA_OUTPUT=/Users/benjamin/Library/CloudStorage/GoogleDrive-benjamin94833@gmail.com/My Drive/Projects/POS/analisis /tools/er/sqlite.json'
```

El exportador usa `NativeDatabase.memory()` y ejecuta la creacion real de
`AppDatabase`: captura columnas, DDL, FK, indices y triggers. No abre archivos SQLite
persistentes. Sin `ER_SCHEMA_OUTPUT`, escribe en el directorio temporal del
sistema (`pos_sqlite_er.json`). La captura representa una base nueva con el codigo
actual; no demuestra que una instalacion antigua ya haya migrado.

## 2. Renovar PostgreSQL cuando cambie su estructura

Ejecutar [postgresql.sql](postgresql.sql) mediante la conexion POS de solo lectura
de metadatos o con `psql`. Guardar el **valor JSON de la columna `schema`** en
`postgresql.json`, sin el envoltorio de respuesta del conector.

Ejemplo desde esta carpeta, usando una conexion `psql` ya configurada:

```sh
psql -X -A -t -v ON_ERROR_STOP=1 -f postgresql.sql > postgresql.nuevo.json
python3 -m json.tool postgresql.nuevo.json > /dev/null
mv postgresql.nuevo.json postgresql.json
```

La consulta incluye también los triggers no internos y sus funciones.

Revisar las entidades y migraciones de `pos-nest` junto al catalogo. Si una
migracion todavia no esta instalada o no hay conexion al servidor, conservar la
ultima captura acreditada y documentar fecha, cambio previsto y estado pendiente
en `notas.md`, con su ER de codigo si corresponde. No aplicar migraciones para
actualizar este documento ni presentar una captura anterior como recien verificada.

## 3. Actualizar notas y regenerar

Editar [notas.md](notas.md) para explicar diferencias, restricciones relevantes y
cambios que Mermaid no expresa. Si hay una tabla nueva, asignarla a un modulo en
`GROUPS` de [generar.py](generar.py); el generador rechaza tablas sin clasificar.

Desde la raiz del vault, usando la fecha real de verificacion:

```sh
python3 tools/er/generar.py --fecha 2026-11-19
python3 tools/er/generar.py --fecha 2026-11-19 --check
```

`--check` compara el documento con las capturas; no consulta servidores ni detecta
por si solo cambios del codigo. Las capturas tambien deben renovarse. Revisar el
diff y abrir el Markdown en Obsidian para comprobar los diagramas antes de cerrar
la tarea. Registrar junto con el cambio de esquema el documento, notas y capturas
afectadas. Una modificacion de datos sin cambio estructural no requiere este flujo.
