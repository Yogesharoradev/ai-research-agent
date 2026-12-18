
import logging
from fastapi import Request
from fastapi.responses import JSONResponse

from app.core.exceptions import (
    ResearchDatabaseError,
    AIProviderError,
    EmptyResearchAnswerError
)

logger = logging.getLogger(__name__)


async def ai_provider_exception_handler(
    request: Request,
    exc: AIProviderError
):
    logger.error("AI provider failed", exc_info=exc)

    return JSONResponse(
        status_code=502,
        content={
            "detail": "AI provider is temporarily unavailable."
        }
    )


async def database_exception_handler(
    request: Request,
    exc: ResearchDatabaseError
):
    logger.error("Database operation failed", exc_info=exc)

    return JSONResponse(
        status_code=503,
        content={
            "detail": "Database is temporarily unavailable."
        }
    )


async def empty_answer_exception_handler(
    request: Request,
    exc: EmptyResearchAnswerError
):
    logger.error("AI provider returned an empty answer")

    return JSONResponse(
        status_code=502,
        content={
            "detail": "Unable to generate a valid research answer."
        }
    )
