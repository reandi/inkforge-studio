@echo off
setlocal enabledelayedexpansion
echo ====================================================================
echo   InkForge Studio - Installer 1-Klik untuk Inkscape (Windows)
echo ====================================================================
echo.

set "PROJECT_DIR=%~dp0"
if "%PROJECT_DIR:~-1%"=="\" set "PROJECT_DIR=%PROJECT_DIR:~0,-1%"

REM 1. Cek Python 3
where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python tidak ditemukan di PATH!
    echo Silakan instal Python 3.10+ dari https://www.python.org/downloads/
    echo dan pastikan mencentang "Add Python to PATH".
    pause
    exit /b 1
)

echo [1/4] Membuat isolated virtual environment (venv)...
if not exist "%PROJECT_DIR%\venv\Scripts\python.exe" (
    python -m venv "%PROJECT_DIR%\venv"
    if errorlevel 1 (
        echo [ERROR] Gagal membuat venv!
        pause
        exit /b 1
    )
)

echo [2/4] Menginstal library dependency ke dalam venv terisolasi...
"%PROJECT_DIR%\venv\Scripts\python.exe" -m pip install --upgrade pip
"%PROJECT_DIR%\venv\Scripts\pip.exe" install -r "%PROJECT_DIR%\requirements.txt"
if errorlevel 1 (
    echo [ERROR] Gagal menginstal dependency dari requirements.txt!
    pause
    exit /b 1
)

echo [3/4] Menulis konfigurasi path otomatis (inkforge_config.json)...
set "VENV_PY=%PROJECT_DIR%\venv\Scripts\python.exe"
"%VENV_PY%" -c "import json, pathlib; p = pathlib.Path(r'%PROJECT_DIR%'); cfg = {'project_dir': str(p), 'venv_python': str(p / 'venv' / 'Scripts' / 'python.exe')}; (p / 'inkscape_extensions' / 'inkforge_config.json').write_text(json.dumps(cfg, indent=2), encoding='utf-8')"

echo [4/4] Memasang wrapper tipis ke folder User Extensions Inkscape...
set "INK_EXT=%APPDATA%\inkscape\extensions"
if not exist "%INK_EXT%" (
    mkdir "%INK_EXT%"
)

copy /Y "%PROJECT_DIR%\inkscape_extensions\inkforge_studio.inx" "%INK_EXT%\" >nul
copy /Y "%PROJECT_DIR%\inkscape_extensions\inkforge_studio.py" "%INK_EXT%\" >nul
copy /Y "%PROJECT_DIR%\inkscape_extensions\inkforge_quick_canvas.inx" "%INK_EXT%\" >nul
copy /Y "%PROJECT_DIR%\inkscape_extensions\inkforge_quick_canvas.py" "%INK_EXT%\" >nul
copy /Y "%PROJECT_DIR%\inkscape_extensions\inkforge_batch_zip.inx" "%INK_EXT%\" >nul
copy /Y "%PROJECT_DIR%\inkscape_extensions\inkforge_batch_zip.py" "%INK_EXT%\" >nul
copy /Y "%PROJECT_DIR%\inkscape_extensions\inkforge_config.json" "%INK_EXT%\" >nul

echo.
echo ====================================================================
echo   INSTALASI BERHASIL 100%!
echo ====================================================================
echo Folder proyek   : %PROJECT_DIR%
echo Folder Inkscape : %INK_EXT%
echo.
echo Tutup dan buka kembali Inkscape, lalu klik:
echo   Extensions ^> InkForge Studio ^> Buka InkForge Studio
echo   Extensions ^> InkForge Studio ^> Generate Cepat ke Kanvas
echo   Extensions ^> InkForge Studio ^> Ekspor Batch Massal (EPS, JPG, SVG + ZIP)
echo.
pause
