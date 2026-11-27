# Ejecutar el generador en otro equipo

Copia la carpeta `generador_codigos_barras` completa. Requiere Python 3.9 o posterior. El CSV se selecciona desde la página y puede estar en cualquier carpeta. No depende del proyecto POS ni necesita sus bases de datos.

La instalación inicial de ReportLab necesita internet. Después, el generador funciona sin internet. No copies entornos virtuales entre equipos: créalos en el equipo de destino.

## macOS y Linux

Abre una terminal dentro de esta carpeta y ejecuta, una sola vez:

```sh
python3 -m venv .venv-catalogo
./.venv-catalogo/bin/python -m pip install -r requirements-catalogo-barras.txt
```

Para iniciar cada vez:

```sh
./.venv-catalogo/bin/python generar_catalogo_barras.py
```

## Windows: abrir con doble clic

1. Instala Python 3.9 o posterior. Si usas el instalador `.exe`, marca **Add python.exe to PATH**.
2. Copia o extrae la carpeta completa en una ubicación donde puedas guardar archivos, por ejemplo Documentos. No ejecutes el programa desde dentro del ZIP.
3. Haz doble clic en **Abrir catalogo.bat**.

La primera vez crea su entorno de Python e instala ReportLab automáticamente; necesita internet durante ese paso. Después abre la interfaz en el navegador predeterminado. Los siguientes arranques funcionan sin internet.

Selecciona el CSV desde la interfaz y descarga el PDF. Conserva abierta la ventana del programa mientras lo uses. Para detenerlo, cierra esa ventana o presiona Ctrl+C; cerrar solo la pestaña del navegador no lo detiene.

Cada arranque elige un puerto libre, así que no necesitas configurar una dirección ni resolver puertos ocupados. Si el navegador no se abre, copia la dirección que aparece en la ventana. Si falla la preparación, el mensaje queda visible; corrige la causa y vuelve a abrir el `.bat`.

Esta forma de apertura requiere Python instalado. No es un ejecutable `.exe` independiente. No copies la carpeta `.venv-catalogo` de otro equipo; se prepara automáticamente en Windows.

También puedes iniciar manualmente desde PowerShell o CMD:

```powershell
py -3 -m venv .venv-catalogo
.\.venv-catalogo\Scripts\python.exe -m pip install -r requirements-catalogo-barras.txt
.\.venv-catalogo\Scripts\python.exe generar_catalogo_barras.py --puerto 0 --abrir
```

## Usar el generador

Abre http://127.0.0.1:8001 en el navegador del mismo equipo, selecciona tu CSV y descarga el PDF. Para detenerlo, presiona Ctrl+C en la terminal. Si el puerto está ocupado, agrega `--puerto 8002` al comando y abre http://127.0.0.1:8002.

En este Mac, Python ya tiene ReportLab instalado. Se puede iniciar desde cualquier carpeta con:

```sh
python3 "/Users/benjamin/Library/CloudStorage/GoogleDrive-benjamin94833@gmail.com/My Drive/Projects/POS/analisis /generador_codigos_barras/generar_catalogo_barras.py"
```

Consulta `LEEME-CATALOGO-BARRAS.md` para los formatos CSV, opciones de impresión y pruebas. Las fuentes utilizadas vienen incluidas en ReportLab y la interfaz no usa recursos externos.
