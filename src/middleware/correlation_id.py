import uuid

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from src.core.context import correlation_id as _correlation_id_ctx

CORRELATION_ID_HEADER = "X-Request-ID"


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        request_id = request.headers.get(CORRELATION_ID_HEADER) or str(uuid.uuid4())
        token = _correlation_id_ctx.set(request_id)
        request.state.correlation_id = request_id

        try:
            response = await call_next(request)
        finally:
            _correlation_id_ctx.reset(token)

        response.headers[CORRELATION_ID_HEADER] = request_id
        return response
