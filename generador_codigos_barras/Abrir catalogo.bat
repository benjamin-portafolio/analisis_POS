@echo off
setlocal
title Catalogo de caja
pushd "%~dp0"
if errorlevel 1 goto carpeta_error

echo Preparando el catalogo de caja...
if exist ".venv-catalogo\Scripts\python.exe" goto dependencias

py -3 -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>&1
if not errorlevel 1 goto crear_con_py
python -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>&1
if errorlevel 1 goto python_error
python -m venv ".venv-catalogo"
if errorlevel 1 goto entorno_error
goto dependencias

:crear_con_py
py -3 -m venv ".venv-catalogo"
if errorlevel 1 goto entorno_error

:dependencias
".venv-catalogo\Scripts\python.exe" -c "import reportlab; from importlib.metadata import version; assert version('reportlab').split('.')[0] == '4'" >nul 2>&1
if not errorlevel 1 goto iniciar
echo Instalando dependencias. Esta primera preparacion necesita internet...
".venv-catalogo\Scripts\python.exe" -m pip install -r "requirements-catalogo-barras.txt"
if errorlevel 1 goto dependencia_error

:iniciar
echo Se abrira el navegador. Conserva esta ventana abierta mientras lo uses.
echo Para terminar, cierra esta ventana o presiona Ctrl+C.
".venv-catalogo\Scripts\python.exe" -u "generar_catalogo_barras.py" --puerto 0 --abrir %*
if errorlevel 1 goto inicio_error
popd
exit /b 0

:python_error
echo.
echo No se encontro Python 3.9 o posterior.
echo Instala Python desde https://www.python.org/downloads/windows/
echo Marca "Add python.exe to PATH" y vuelve a abrir este archivo.
goto error

:entorno_error
echo No se pudo preparar Python. Comprueba que puedas escribir en esta carpeta.
goto error

:dependencia_error
echo No se pudieron instalar las dependencias. Revisa tu conexion a internet.
echo Puedes volver a abrir este archivo para reintentar.
goto error

:inicio_error
echo No se pudo ejecutar el catalogo. Revisa el mensaje anterior.
goto error

:carpeta_error
echo No se pudo abrir la carpeta del programa.
pause
exit /b 1

:error
echo.
pause
popd
exit /b 1
