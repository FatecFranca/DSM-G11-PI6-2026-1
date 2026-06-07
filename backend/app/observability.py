import json
import logging
import socket
import time
import uuid

from fastapi import Request

logger = logging.getLogger("hortivision.api")
INSTANCE_ID = socket.gethostname()


async def request_logging_middleware(request: Request, call_next):
    request_id = request.headers.get("x-request-id", uuid.uuid4().hex)
    started = time.perf_counter()
    response = await call_next(request)
    duration_ms = round((time.perf_counter() - started) * 1000, 2)
    response.headers["x-request-id"] = request_id
    response.headers["x-instance-id"] = INSTANCE_ID
    logger.info(
        json.dumps(
            {
                "event": "http_request",
                "request_id": request_id,
                "instance": INSTANCE_ID,
                "method": request.method,
                "path": request.url.path,
                "status": response.status_code,
                "duration_ms": duration_ms,
            }
        )
    )
    return response
