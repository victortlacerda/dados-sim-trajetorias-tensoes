@echo off
chcp 65001 >nul
title PLAXIS SoilTest - lote CU (para parar: crie PARAR.txt nesta pasta)
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8

set "PY=C:\ProgramData\Seequent\PLAXIS Python Distribution V3\python\python.exe"
set "PY312=C:\Users\User\AppData\Local\Programs\Python\Python312\python.exe"
set "PLAXIS=C:\Program Files\Bentley\Plaxis2D\Plaxis2DXInput.exe"
set "SENHAARQ=..\geo-dados-sim\senha_plaxis.txt"

if not exist "%PY%" (
  echo Nao achei o Python do PLAXIS: %PY%
  pause & exit /b 1
)
if not exist "%SENHAARQ%" (
  echo Nao achei o arquivo de senha: %SENHAARQ%
  pause & exit /b 1
)
set /p PLAXIS_PASSWORD=<"%SENHAARQ%"

echo ================================================================
echo  Ensaios CU no PLAXIS SoilTest - 32 casos (blocos A, B e C)
echo  Usa o plaxis_soiltest_auto.py validado (plaxis3d-automacao)
echo ================================================================
tasklist /fi "imagename eq Plaxis2DXInput.exe" | find /i "Plaxis2DXInput.exe" >nul
if errorlevel 1 (
  echo Abrindo o PLAXIS 2D Input com o servidor de scripts na porta 10000...
  call start "" "%PLAXIS%" --AppServerPort=10000 --AppServerPassword=%%PLAXIS_PASSWORD%%
  echo.
  echo Clique em Continue no aviso de licenca do PLAXIS.
  echo Quando o PLAXIS estiver aberto, volte aqui e aperte uma tecla.
  pause >nul
) else (
  echo O PLAXIS Input ja esta aberto. Ele precisa estar com o servidor de scripts
  echo ativo na porta 10000. Feche as janelas do SoilTest que estiverem abertas.
  pause
)

echo.
echo [1/2] Ensaios no SoilTest (casos ja concluidos sao pulados)...
"%PY%" plaxis\soiltest_cu.py lote
set RC=%ERRORLEVEL%

echo.
echo [2/2] Comparacao Python x PLAXIS e figuras...
"%PY%" -c "import numpy, matplotlib" 2>nul
if errorlevel 1 (
  if exist "%PY312%" (
    "%PY312%" -c "import numpy, matplotlib" 2>nul || "%PY312%" -m pip install --user numpy matplotlib
    "%PY312%" scripts\comparar_plaxis.py
  ) else (
    echo Sem matplotlib. Instale e rode: python scripts\comparar_plaxis.py
  )
) else (
  "%PY%" scripts\comparar_plaxis.py
)
set PLAXIS_PASSWORD=

echo.
if not "%RC%"=="0" echo ATENCAO: houve casos com falha. Veja plaxis_soiltest\log_soiltest.txt
echo Resultados em plaxis_soiltest\ e figuras\plaxis_*.png
if exist "plaxis_soiltest\relatorio_plaxis.md" start "" notepad "plaxis_soiltest\relatorio_plaxis.md"
pause
