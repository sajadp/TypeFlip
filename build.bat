@echo off
cd /d "%~dp0"
python -m unittest discover -s tests || exit /b 1
python -m PyInstaller --noconfirm --workpath build/v130 TypeFlip.spec || exit /b 1
start "" /wait "dist\TypeFlip-1.3.0.exe" --smoke
if errorlevel 1 exit /b 1
echo Smoke test passed
