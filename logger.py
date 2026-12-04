
import logging
import json
import time

from datetime import datetime, timezone


logger = logging.getLogger("shelfspace")

logger.setLevel(logging.INFO)

if not logger.handlers:

    handler = logging.StreamHandler()

    handler.setFormatter(
        logging.Formatter("%(message)s")
    )

    logger.addHandler(handler)

logger.propagate = False


async def request_logging_middleware(
    request,
    call_next
):

    start_time = time.perf_counter()

    status_code = 500

    try:

        response = await call_next(request)

        status_code = response.status_code

        return response

    finally:

        duration = (
            time.perf_counter() - start_time
        ) * 1000

        log_data = {
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
            "method": request.method,
            "path": request.url.path,
            "status_code": status_code,
            "duration_ms": round(duration, 2)
        }

        logger.info(json.dumps(log_data))
