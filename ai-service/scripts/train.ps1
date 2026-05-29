# Treina a CNN HortiVision (execute na pasta ai-service)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot\..

if (-not (Test-Path .\.venv)) {
    python -m venv .venv
}
& .\.venv\Scripts\Activate.ps1
pip install -r requirements-train.txt
python -m app.model.train @args
