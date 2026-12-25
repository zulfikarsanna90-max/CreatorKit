@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3 -m venv .venv || goto :fail
)
.venv\Scripts\python.exe -m pip install -r requirements-build.txt || goto :fail
.venv\Scripts\python.exe -m unittest discover -s tests -v || goto :fail
.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onefile --windowed --name CreatorKit app.py || goto :fail
echo Build complete: dist\CreatorKit.exe
pause
exit /b 0
:fail
echo Build failed. Check the error above.
pause
exit /b 1
