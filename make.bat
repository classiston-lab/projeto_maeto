@echo off
setlocal
title Maeto Scraper Automation
chcp 65001 >NUL

set PY=python
set VENV=.venv\Scripts\activate
set DB=maeto.db

:MENU
echo.
echo ============================================
echo   Loja Maeto Scraper - Automacao de Tarefas
echo ============================================
echo.
echo   1 - Setup do ambiente (instalar deps)
echo   2 - Criar/validar banco SQLite
echo   3 - Rodar app (busca -> salva)
echo   4 - Exportar produtos para CSV
echo   5 - Ver ultimas linhas do banco (peek)
echo   0 - Sair
echo.

set /p CH="Escolha uma opcao: "
echo.

if "%CH%"=="1" (
    call %VENV%
    %PY% -m pip install -r requirements.txt
    echo.
    echo [OK] Dependencias instaladas.
    pause
    goto MENU
)

if "%CH%"=="2" (
    call %VENV%
    %PY% create_database.py
    echo.
    pause
    goto MENU
)

if "%CH%"=="3" (
    call %VENV%
    %PY% app.py
    goto MENU
)

if "%CH%"=="4" (
    call %VENV%
    %PY% tools\export_csv.py
    echo.
    pause
    goto MENU
)

if "%CH%"=="5" (
    call %VENV%
    %PY% tools\peek.py
    goto MENU
)

if "%CH%"=="0" (
    echo Saindo...
    exit /b
)

echo Opcao invalida.
pause
goto MENU
