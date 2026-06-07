Training the Fruits-360 CNN (HortiVision)

This document explains how to run training locally and enable the trained model in the service.

Prerequisites
- Python 3.10+ (3.11 recommended)
- ~10-20 GB free disk space for dataset + models
- (Optional) GPU + CUDA for faster training

1) Download the Fruits-360 dataset
- Kaggle: https://www.kaggle.com/datasets/moltean/fruits
- Extract the archive into a folder, example Windows: `C:\data\fruits-360`
- The layout must contain either `Training` and `Test` subfolders, or a root with class subfolders.

2) Quick commands (Windows PowerShell)
```powershell
cd ai-service
# Edit DatasetPath if needed
.\train_local.ps1 -DatasetPath "C:\data\fruits-360" -Epochs 20 -BatchSize 64
```

Linux / macOS (bash)
```bash
cd ai-service
./train_local.sh ./data/fruits-360 20 64
```

3) What the scripts do
- Create a virtualenv `.venv`
- Install dependencies from `requirements.txt` (includes TensorFlow)
- Run `python -m app.model.train` using provided dataset path
- Save the model to `app/model/weights/fruits360_cnn.h5`
- Save labels to `app/model/labels.json`

4) After training: enable the model
- Edit `ai-service/.env` or create one with:
```
USE_MOCK=false
MODEL_PATH=app/model/weights/fruits360_cnn.h5
LABELS_PATH=app/model/labels.json
DATASET_PATH=C:\data\fruits-360
```
- Restart the AI service (uvicorn) or rebuild Docker image if running in container.

5) Quick inference test
```powershell
# From repository root
curl -F "file=@path/to/example.jpg" http://localhost:8001/predict
```
Expected JSON: `{ "product_name": "Apple", "product_code": "4129", "confidence": 0.98 }`

6) Troubleshooting & tips
- If GPU is available, install the matching `tensorflow` package for your CUDA version.
- If training consumes too much memory, reduce `--batch-size` to 32 or 16.
- Use `--epochs` to control training duration.
- For debug, run a single epoch and inspect logs:
  `python -m app.model.train --dataset-path "C:\data\fruits-360" --epochs 1`

7) Next steps / improvements
- Add data augmentation (flip, rotate, brightness)
- Use Transfer Learning (EfficientNet / MobileNet) for better accuracy
- Save training metrics (accuracy/loss) to CSV for plotting

If you want, I can:
- produce a PowerShell script to automatically create `.env` and start `uvicorn` after training
- add a small evaluation script to compute confusion matrix and save metrics

8) Evaluation (after training)

Run the evaluation script to compute accuracy, classification report and confusion matrix:

Windows PowerShell:
```powershell
cd ai-service
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m app.model.evaluate --dataset-path "C:\data\fruits-360" --model-path "app/model/weights/fruits360_cnn.h5" --labels-path "app/model/labels.json" --output-dir "./eval"
```

Linux / macOS:
```bash
cd ai-service
. .venv/bin/activate
pip install -r requirements.txt
python -m app.model.evaluate --dataset-path ./data/fruits-360 --model-path app/model/weights/fruits360_cnn.h5 --labels-path app/model/labels.json --output-dir ./eval
```

Artifacts saved in `./eval`: `metrics.json`, `classification_report.json`, `confusion_matrix.csv`, `confusion_matrix.png`.
