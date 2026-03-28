from fastapi import FastAPI

from app.routes.predict import router as predict_router

app = FastAPI(
    title="HortiVision AI Service",
    description="CNN-based fruit and vegetable classifier (Fruits-360 dataset).",
    version="0.1.0",
)

app.include_router(predict_router, tags=["prediction"])


@app.get("/health")
def health():
    return {"status": "ok"}
