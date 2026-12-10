@echo off
cd /d "%~dp0"

if not exist "servidor.py" (
  echo [ERROR] No se encuentra el archivo "servidor.py" en esta carpeta:
  echo %~dp0
  echo Asegurate de haber copiado todos los archivos de "Carpeta PANTALLA Remota".
  pause
  exit /b 1
)

echo Evitando suspension y apagado de pantalla en Windows...
powercfg /change standby-timeout-ac 0 >nul 2>&1
powercfg /change monitor-timeout-ac 0 >nul 2>&1

set "PY_CMD="
py --version >nul 2>&1 && set "PY_CMD=py"
if not defined PY_CMD (
  python --version >nul 2>&1 && set "PY_CMD=python"
)
if not defined PY_CMD (
  for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do (
    if exist "%%D\python.exe" (
      "%%D\python.exe" --version >nul 2>&1 && set "PY_CMD=%%D\python.exe"
    )
  )
)
if not defined PY_CMD (
  for /d %%D in ("%ProgramFiles%\Python3*") do (
    if exist "%%D\python.exe" (
      "%%D\python.exe" --version >nul 2>&1 && set "PY_CMD=%%D\python.exe"
    )
  )
)

if not defined PY_CMD (
  echo [ERROR] No se encontro Python 3 funcional en este PC.
  echo Abre cmd y escribe "python --version" para comprobar la instalacion.
  pause
  exit /b 1
)

echo Usando Python: %PY_CMD%
start "Servidor Pantalla Remota" /min cmd /k ""%PY_CMD%" servidor.py"

echo Esperando a que el servidor responda en http://localhost:8080/ ...
powershell -NoProfile -Command "$ok=$false; for($i=0; $i -lt 20; $i++){ try { $r=Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8080/api/estado' -TimeoutSec 1; if($r.StatusCode -eq 200){ $ok=$true; break } } catch {}; Start-Sleep -Milliseconds 500 }; if(-not $ok){ exit 1 }"
if %errorlevel% neq 0 (
  echo [ERROR] El servidor no arranco a tiempo en el puerto 8080.
  echo Abre la ventana minimizada "Servidor Pantalla Remota" para ver el error.
  pause
  exit /b 1
)

set "URL=http://localhost:8080/"
if exist "%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe" (
  start "" "%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe" --kiosk "%URL%" --edge-kiosk-type=fullscreen --no-first-run
) else if exist "%ProgramFiles%\Microsoft\Edge\Application\msedge.exe" (
  start "" "%ProgramFiles%\Microsoft\Edge\Application\msedge.exe" --kiosk "%URL%" --edge-kiosk-type=fullscreen --no-first-run
) else if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" (
  start "" "%ProgramFiles%\Google\Chrome\Application\chrome.exe" --kiosk "%URL%" --no-first-run
) else (
  start "" "%URL%"
)
