#!/usr/bin/env bash
set -euo pipefail

DATASET_PATH=${1:-"./data/fruits-360"}
EPOCHS=${2:-20}
BATCH_SIZE=${3:-64}

echo "Dataset path: $DATASET_PATH"
echo "Epochs: $EPOCHS, Batch size: $BATCH_SIZE"

if [ ! -d "$DATASET_PATH" ]; then
  echo "Dataset path not found: $DATASET_PATH"
  exit 1
fi

python -m venv .venv
. .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

python -m app.model.train --dataset-path "$DATASET_PATH" --epochs $EPOCHS --batch-size $BATCH_SIZE

echo "Training finished. Check app/model/weights and app/model/labels.json"
