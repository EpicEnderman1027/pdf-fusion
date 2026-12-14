@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" pdf_fusion.py
) else (
    py -3 pdf_fusion.py
)
if errorlevel 1 (
    echo.
    echo PDF Fusion exited with an error.
    pause
)
