@echo off
setlocal
set "TF_EXE=%~dp0TypeFlip-1.2.1.exe"
if not exist "%TF_EXE%" exit /b 1
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; $dir=Join-Path $env:LOCALAPPDATA 'Programs\TypeFlip'; $exe=Join-Path $dir 'TypeFlip-1.2.1.exe'; $link=Join-Path ([Environment]::GetFolderPath('Programs')) 'TypeFlip.lnk'; if((Test-Path -LiteralPath $exe) -or (Test-Path -LiteralPath $link)){throw 'Existing installation found. No files replaced.'}; New-Item -Type Directory -Force -Path $dir | Out-Null; Copy-Item -LiteralPath $env:TF_EXE -Destination $exe; $shell=New-Object -ComObject WScript.Shell; $s=$shell.CreateShortcut($link); $s.TargetPath=$exe; $s.WorkingDirectory=$dir; $s.Save(); Write-Host 'Installed. Open TypeFlip in the Start menu.'"
if errorlevel 1 exit /b 1
pause
