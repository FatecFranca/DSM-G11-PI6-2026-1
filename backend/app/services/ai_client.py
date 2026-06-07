import httpx

from app.config import settings


class AIServiceError(Exception):
    pass


async def classify_image(image_bytes: bytes, filename: str) -> dict:
    """Forward image to the AI service and return classification result."""
    async with httpx.AsyncClient(timeout=120.0) as client:
        try:
            response = await client.post(
                f"{settings.AI_SERVICE_URL}/predict",
                files={"file": (filename, image_bytes, "image/jpeg")},
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as exc:
            try:
                detail = exc.response.json().get("detail")
            except ValueError:
                detail = None
            raise AIServiceError(detail or "O serviço de IA recusou a imagem.") from exc
        except httpx.TimeoutException as exc:
            raise AIServiceError("A identificação demorou mais de 120 segundos.") from exc
        except httpx.RequestError as exc:
            raise AIServiceError("Não foi possível conectar ao serviço de IA.") from exc


async def get_ai_status() -> dict:
    async with httpx.AsyncClient(timeout=5.0) as client:
        try:
            response = await client.get(f"{settings.AI_SERVICE_URL}/health")
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError:
            return {
                "status": "unreachable",
                "model_ready": False,
            }
