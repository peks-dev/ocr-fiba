from __future__ import annotations

from typing import Any

from fastapi import HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from ocr_engine_core.exceptions import OcrEngineError


def error_response(
    status_code: int,
    code: str,
    message: str,
    *,
    retryable: bool = False,
    details: dict[str, Any] | None = None,
) -> HTTPException:
    error: dict[str, Any] = {
        "code": code,
        "message": message,
        "retryable": retryable,
    }
    if details:
        error["details"] = details
    return HTTPException(
        status_code=status_code,
        detail={
            "success": False,
            "error": error,
        },
    )


def engine_error_response(exc: OcrEngineError) -> HTTPException:
    return HTTPException(
        status_code=422,
        detail={
            "success": False,
            "error": exc.to_dict(),
        },
    )


async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    """Serve every HTTP error with a top-level ``error``, keeping FastAPI's ``detail``."""
    detail = exc.detail
    if isinstance(detail, dict) and isinstance(detail.get("error"), dict):
        error = detail["error"]
    else:
        error = {"code": f"HTTP_{exc.status_code}", "message": str(detail), "retryable": False}
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "error": error, "detail": detail},
        headers=exc.headers,
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Give FastAPI request validation failures the standard envelope."""
    errors = jsonable_encoder(exc.errors())
    fields = [
        {"field": ".".join(str(part) for part in item.get("loc", ())), "message": item.get("msg", "")}
        for item in errors
    ]
    summary = "; ".join(f"{item['field']}: {item['message']}" for item in fields)
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "error": {
                "code": "INVALID_REQUEST",
                "message": f"Invalid request: {summary}",
                "retryable": False,
                "details": {"errors": fields},
            },
            "detail": errors,
        },
    )
