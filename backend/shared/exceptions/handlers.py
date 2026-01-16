"""
Global exception handlers to prevent information leakage
"""

from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import logging
from typing import Union

logger = logging.getLogger(__name__)


async def http_exception_handler(request: Request, exc: Union[HTTPException, StarletteHTTPException]) -> JSONResponse:
    """
    Handle HTTP exceptions without exposing internal details
    """
    # Log the full error internally
    logger.warning(
        f"HTTP Exception: {exc.status_code} - {exc.detail}",
        extra={
            "path": str(request.url.path),
            "method": request.method,
            "client_ip": request.client.host if request.client else "unknown",
            "status_code": exc.status_code
        }
    )

    # Return clean error to user
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": str(exc.detail)}
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """
    Handle validation errors without exposing internal details
    """
    # Log validation errors
    logger.warning(
        "Validation Error",
        extra={
            "path": str(request.url.path),
            "method": request.method,
            "errors": exc.errors(),
            "client_ip": request.client.host if request.client else "unknown"
        }
    )

    # Return sanitized validation errors
    return JSONResponse(
        status_code=422,
        content={
            "detail": "Invalid input data",
            "errors": [
                {
                    "field": ".".join(str(loc) for loc in error["loc"][1:]),  # Skip 'body'
                    "message": error["msg"]
                }
                for error in exc.errors()
            ]
        }
    )


async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Handle all unhandled exceptions - NEVER expose internal details!
    """
    # Log full error with stack trace internally
    logger.error(
        f"Unhandled exception: {type(exc).__name__}",
        exc_info=True,
        extra={
            "path": str(request.url.path),
            "method": request.method,
            "client_ip": request.client.host if request.client else "unknown"
        }
    )

    # Return generic error to user (NO details!)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error. Please try again later."
        }
    )


def configure_exception_handlers(app):
    """
    Configure all exception handlers for the FastAPI app
    """
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, general_exception_handler)
