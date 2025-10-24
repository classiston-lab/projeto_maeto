
@echo off
REM Atalhos de execução (Windows)
echo [1] Criar/validar banco
python create_database.py
echo.

echo [2] Rodar scraper (termo passado como argumento)
REM Ex.: run_scraper.bat lampada
python -m src.app %*
echo.

echo [3] Exportar CSV (products.csv)
python tools\export_csv.py
echo.
