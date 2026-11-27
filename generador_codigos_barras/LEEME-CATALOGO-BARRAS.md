# Catálogo de caja con códigos de barras

Genera un PDF a partir del CSV del POS. Agrupa por categoría, ordena los nombres alfabéticamente y combina `nombre_articulo` con `nombre_variante`. Cada tarjeta contiene el nombre completo, las barras Code 128 y el código escrito debajo. Los precios quedan fuera del PDF.

## Abrir en Windows con doble clic

Con Python 3.9 o posterior instalado, haz doble clic en **Abrir catalogo.bat**. La primera vez instala ReportLab con internet y después abre el navegador automáticamente. Conserva la ventana del programa abierta mientras lo usas; ciérrala para detenerlo. Cada inicio selecciona un puerto libre.

Copia la carpeta completa al otro equipo, sin copiar `.venv-catalogo`. Si recibiste un ZIP, extráelo primero. Consulta `LEEME-TRASLADO.md` para más detalles.

## Iniciar el servidor

Desde Terminal:

```sh
cd '/Users/benjamin/Library/CloudStorage/GoogleDrive-benjamin94833@gmail.com/My Drive/Projects/POS/analisis /generador_codigos_barras'
python3 generar_catalogo_barras.py
```

Abre **http://127.0.0.1:8001**. Pulsa **Seleccionar CSV**, elige tu catálogo y después **Descargar PDF**. El servidor permanece funcionando mientras esa Terminal esté abierta. Detén el servidor con **Ctrl+C**.

Para cargar siempre un archivo al abrir la página:

```sh
python3 generar_catalogo_barras.py --csv '/ruta/actual/de/tu/catalogo.csv'
```

Después de guardar cambios desde WPS o Excel, pulsa **Recargar archivo**. Se vuelve a leer ese CSV del disco. Si usaste **Seleccionar CSV**, vuelve a seleccionarlo después de editarlo.

Si el puerto está ocupado:

```sh
python3 generar_catalogo_barras.py --puerto 8002
```

En ese caso abre http://127.0.0.1:8002. Funciona sin internet una vez instalada su dependencia.

## Dependencia

Necesita Python 3.9 o posterior y ReportLab. Si aparece el mensaje de dependencia faltante:

```sh
python3 -m pip install -r requirements-catalogo-barras.txt
```

Si Python pide un entorno virtual, créalo una sola vez:

```sh
python3 -m venv .venv-catalogo
./.venv-catalogo/bin/python -m pip install -r requirements-catalogo-barras.txt
./.venv-catalogo/bin/python generar_catalogo_barras.py
```

Los siguientes arranques pueden usar directamente `./.venv-catalogo/bin/python generar_catalogo_barras.py`.

## Preparar e imprimir

1. Asigna los códigos en WPS o Excel y conserva la columna `codigo_barras` como texto. Mantén los mismos códigos al cambiar nombres o precios. No uses el número de fila para recalcular códigos existentes.
2. Guarda el archivo como CSV. Se admiten comas, punto y coma y tabuladores, con codificación UTF-8, UTF-16 con BOM o Windows-1252.
3. Carga el archivo en el generador. Elige **Todos los tipos de venta**, **Por peso / fracción** (`tipo_venta=fraccion`) o **Por unidad**.
4. Selecciona las categorías y el formato: Carta o A4, con 2, 3 o 4 productos por fila. Tres columnas es el valor inicial.
5. Descarga el PDF e imprime con **tamaño real / 100%**, usando el mismo tamaño de papel elegido en el generador.
6. Importa ese mismo CSV en el POS. El código impreso identifica la variante; el peso se captura en el flujo del POS.

La vista previa de la página muestra el orden y contenido. El PDF realiza la paginación final: conserva cada tarjeta completa y repite el encabezado de categoría en las páginas de continuación.

## Filas pendientes

El programa muestra las filas que requieren corrección y las excluye del PDF:

- Productos sin código o sin nombre.
- Códigos con caracteres diferentes de dígitos, decimales o notación científica, o de más de 32 dígitos.
- Todas las filas que comparten un mismo código, incluso cuando pertenecen a categorías diferentes. Esto evita imprimir un código que podría seleccionar varias variantes.

La sección **Revisar filas pendientes** permite consultar número de fila, producto, código y motivo. Una categoría vacía se imprime como **Sin categoría**. No se asignan códigos automáticamente ni se modifica el CSV.

Las barras tienen márgenes blancos y un ancho mínimo de módulo de 0.254 mm. Si un código largo no cabe con suficiente anchura, se pide reducir la cantidad de columnas. Antes de imprimir todas las hojas, haz una prueba con tu impresora y lector.

## Archivos y pruebas

- `Abrir catalogo.bat`: inicio con doble clic en Windows y preparación automática.
- `generar_catalogo_barras.py`: servidor y generación del PDF.
- `catalogo_barras.html`: interfaz local, sin recursos externos.
- `requirements-catalogo-barras.txt`: dependencia de Python.
- `test_catalogo_barras.py`: pruebas de importación, duplicados, códigos, paginación y HTTP.

```sh
python3 -m unittest -v test_catalogo_barras.py
```

El servidor escucha en `127.0.0.1` por defecto y procesa los CSV en memoria. Solo sirve la interfaz, las imágenes de los códigos y los PDF generados; no ofrece una carpeta compartida ni escribe los archivos recibidos en el disco.
