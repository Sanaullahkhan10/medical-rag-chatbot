# Creates the virtual environment, installs packages and gets the offline model
Set-Location (Split-Path $PSScriptRoot -Parent)

if (-not (Test-Path .venv)) { python -m venv .venv }
$python = ".\.venv\Scripts\python.exe"
& $python -m pip install --upgrade pip
& $python -m pip install -r requirements.txt
& $python -m pip install -e .

# Folders that are not stored in git
New-Item -ItemType Directory -Force data\raw, data\processed, storage | Out-Null

if (Get-Command ollama -ErrorAction SilentlyContinue) {
    ollama pull qwen2.5:1.5b
} else {
    Write-Host "Install Ollama, then run: ollama pull qwen2.5:1.5b" -ForegroundColor Yellow
}
Write-Host "Setup finished." -ForegroundColor Green
