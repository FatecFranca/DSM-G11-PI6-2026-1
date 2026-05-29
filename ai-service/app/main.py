from fastapi import FastAPI

from app.model.classifier import model_status
from app.routes.predict import router as predict_router

app = FastAPI(
    title="HortiVision AI Service",
    description="CNN-based fruit and vegetable classifier (Fruits-360 dataset).",
    version="0.2.0",
)

app.include_router(predict_router, tags=["prediction"])


@app.get("/health")
def health():
    status = model_status()
    ready = status["model_exists"] and status["labels_exists"]
    return {
        "status": "ok" if ready else "waiting_for_model",
        "model_ready": ready,
        **status,
    }
