from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel

from app.model.classifier import model_status, predict

router = APIRouter()

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}


class TopPrediction(BaseModel):
    family: str
    confidence: float
    plu: str
    raw_class: str


class PredictionResponse(BaseModel):
    product_name: str
    product_code: str
    confidence: float
    model_version: str = "fruits360-cnn-v2"
    raw_class: str | None = None
    low_confidence: bool | None = None
    threshold: float | None = None
    top_predictions: list[TopPrediction] | None = None


@router.post("/predict", response_model=PredictionResponse)
async def predict_image(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file type: {file.content_type}.",
        )

    image_bytes = await file.read()

    try:
        result = predict(image_bytes)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {exc}") from exc

    return PredictionResponse(**result)


@router.get("/health/model")
def health_model():
    status = model_status()
    ready = status["model_exists"] and status["labels_exists"]
    return {"ready": ready, **status}
