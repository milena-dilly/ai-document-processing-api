from fastapi import FastAPI

from app.api.routes.documents import router as documents_router
from app.core.config import get_settings
from app.core.logging import configure_logging

configure_logging()
settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
    description="Upload CSV or PDF documents, parse them into structured output, and optionally enrich them with OpenAI-powered analysis.",
)

app.include_router(documents_router)


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}
