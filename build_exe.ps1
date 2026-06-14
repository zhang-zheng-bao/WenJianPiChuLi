$ErrorActionPreference = "Stop"

python -m PyInstaller `
  --name "BatchRenamer" `
  --onefile `
  --windowed `
  --clean `
  --icon ".\assets\app_icon.ico" `
  --add-data ".\assets;assets" `
  ".\batch_renamer.py"

Write-Host ""
Write-Host "Build complete: dist\BatchRenamer.exe"
