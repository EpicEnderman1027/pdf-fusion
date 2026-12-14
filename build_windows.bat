@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Run setup_windows.bat first.
    pause
    exit /b 1
)

call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pyinstaller
if errorlevel 1 goto :error

if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

pyinstaller --noconfirm --clean --windowed --onedir ^
  --name PDF-Fusion ^
  --collect-all tkinterdnd2 ^
  --collect-all fitz ^
  pdf_fusion.py

if errorlevel 1 goto :error

echo.
echo Build complete: dist\PDF-Fusion\PDF-Fusion.exe
echo Keep the complete PDF-Fusion folder together.
pause
exit /b 0

:error
echo.
echo Build failed. Check the error above.
pause
exit /b 1
