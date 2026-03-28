import httpx

from app.config import settings


async def classify_image(image_bytes: bytes, filename: str) -> dict:
    """Forward image to the AI service and return classification result."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            f"{settings.AI_SERVICE_URL}/predict",
            files={"file": (filename, image_bytes, "image/jpeg")},
        )
        response.raise_for_status()
        return response.json()
