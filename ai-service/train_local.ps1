# PowerShell helper to create venv, install deps and run training for Fruits-360
param(
    [string]$DatasetPath = "C:\data\fruits-360",
    [int]$Epochs = 20,
    [int]$BatchSize = 64
)

$ErrorActionPreference = 'Stop'

Write-Host "Dataset path: $DatasetPath"
Write-Host "Epochs: $Epochs, Batch size: $BatchSize"

if (-not (Test-Path -Path $DatasetPath)) {
    Write-Error "Dataset path not found: $DatasetPath"
    exit 1
}

# Create venv
if (-not (Test-Path -Path ".venv")) {
    python -m venv .venv
}

# Activate venv (PowerShell)
. .\.venv\Scripts\Activate.ps1

pip install --upgrade pip
pip install -r requirements.txt

# Run training
python -m app.model.train --dataset-path "$DatasetPath" --epochs $Epochs --batch-size $BatchSize

Write-Host "Training finished. Check app/model/weights and app/model/labels.json"
