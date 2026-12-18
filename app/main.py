from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.core.rate_limiter import limiter
from app.agents.research_agent import create_research_agent
from app.api.routes.research import router as research_router

from app.core.exceptions import (
    ResearchDatabaseError,
    AIProviderError,
    EmptyResearchAnswerError
)

from app.core.exception_handlers import (
    database_exception_handler,
    ai_provider_exception_handler,
    empty_answer_exception_handler
)






@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.research_agent = create_research_agent()
    yield


app = FastAPI(
    title="AI Research Assistant",
    version="1.0.0",
    lifespan=lifespan
)

app.add_exception_handler(
    ResearchDatabaseError,
    database_exception_handler
)

app.add_exception_handler(
    AIProviderError,
    ai_provider_exception_handler
)

app.add_exception_handler(
    EmptyResearchAnswerError,
    empty_answer_exception_handler
)

app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)

app.include_router(research_router)


@app.get("/health")
def health_check():
    return {"status": "healthy"}