@echo off
cd /d "%~dp0"
echo ================================================================
echo   PREPARACION DEL PC PARA PANTALLA REMOTA (RED PRIVADA)
echo ================================================================
echo.

echo [1/3] Abriendo puerto 8080 en el Firewall de Windows...
netsh advfirewall firewall delete rule name="Pantalla Remota 8080" >nul 2>&1
netsh advfirewall firewall add rule name="Pantalla Remota 8080" dir=in action=allow protocol=TCP localport=8080 >nul 2>&1
if %errorlevel%==0 (
  echo   OK: Puerto 8080 abierto.
) else (
  echo   AVISO: Ejecuta este archivo como Administrador para abrir el Firewall.
)

echo [2/3] Configurando energia (nunca suspender ni apagar pantalla)...
powercfg /change standby-timeout-ac 0 >nul 2>&1
powercfg /change hibernate-timeout-ac 0 >nul 2>&1
powercfg /change monitor-timeout-ac 0 >nul 2>&1
echo   OK: Energia configurada.

echo [3/3] Creando inicio automatico con Windows...
powershell -NoProfile -Command "$ws = New-Object -ComObject WScript.Shell; $s = $ws.CreateShortcut([Environment]::GetFolderPath('Startup') + '\PantallaRemota.lnk'); $s.TargetPath = '%~dp0iniciar_kiosk.bat'; $s.WorkingDirectory = '%~dp0'; $s.Save()" >nul 2>&1
if %errorlevel%==0 (
  echo   OK: Acceso directo creado en Inicio de Windows.
) else (
  echo   AVISO: No se pudo crear el acceso directo automatico.
)

echo.
echo ================================================================
echo   Direcciones IP de este PC en la red privada:
powershell -NoProfile -Command "Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.254.*' } | ForEach-Object { Write-Host ('  -> http://' + $_.IPAddress + ':8080/controlador.html') }"
echo ================================================================
echo.
pause
