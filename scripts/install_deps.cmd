@echo off
cd /d "%~dp0.."
echo Instalando dependencias de Pricing War-Gamer...
python -m pip install -r requirements.txt
echo.
if %ERRORLEVEL% EQU 0 (
  echo Dependencias instaladas correctamente.
) else (
  echo Hubo un error en la instalacion. Revisa el mensaje anterior.
)
echo.
pause
