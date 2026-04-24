import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


def log_processing_event(filename: str, file_type: str, use_llm: bool) -> None:
    logger.info(
        "Background processing event | filename=%s | file_type=%s | use_llm=%s | processed_at=%s",
        filename,
        file_type,
        use_llm,
        datetime.now(timezone.utc).isoformat(),
    )
