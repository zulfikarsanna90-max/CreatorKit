@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3 -m venv .venv || goto :fail
)
.venv\Scripts\python.exe -c "import PIL" >nul 2>&1
if errorlevel 1 (
    .venv\Scripts\python.exe -m pip install -r requirements.txt || goto :fail
)
.venv\Scripts\python.exe app.py || goto :fail
exit /b 0
:fail
echo CreatorKit could not start. Check the error above.
pause
exit /b 1
