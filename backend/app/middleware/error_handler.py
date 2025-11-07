from fastapi import Request
from fastapi.responses import JSONResponse
import logging
import traceback
import uuid


logger = logging.getLogger(__name__)


async def global_exception_handler(request: Request, exc: Exception):
    """
    Handle all unhandled exceptions with structured logging and user-friendly messages.

    Args:
        request: The FastAPI request object
        exc: The exception that was raised

    Returns:
        JSONResponse with error details (error_id for debugging, generic message for user)
    """
    error_id = str(uuid.uuid4())

    # Log the full error with context for debugging
    logger.error(
        f"Unhandled exception [{error_id}]: {str(exc)}",
        extra={
            "error_id": error_id,
            "method": request.method,
            "path": str(request.url.path),
            "client_host": request.client.host if request.client else "unknown",
            "traceback": traceback.format_exc()
        }
    )

    # Return user-friendly error message (don't expose internal details)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error. Please try again later.",
            "error_id": error_id  # User can report this for debugging
        }
    )
