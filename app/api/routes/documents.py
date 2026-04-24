import logging
from typing import Literal

from fastapi import APIRouter, BackgroundTasks, File, Form, HTTPException, UploadFile, status

from app.core.exceptions import (
    DocumentProcessingError,
    LLMServiceError,
    UnsupportedFileTypeError,
)
from app.models.schemas import DocumentResponse, ErrorResponse
from app.services.background_tasks import log_processing_event
from app.services.document_processor import DocumentProcessorService
from app.services.llm_service import LLMService

router = APIRouter(tags=["documents"])
logger = logging.getLogger(__name__)

document_processor = DocumentProcessorService()
llm_service = LLMService()


@router.post(
    "/process-document",
    response_model=DocumentResponse,
    responses={
        400: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
        502: {"model": ErrorResponse},
    },
)
async def process_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    use_llm: bool = Form(default=False),
    llm_task: Literal["summary", "insights"] = Form(default="summary"),
) -> DocumentResponse:
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file must include a filename.",
        )

    try:
        file_bytes = await file.read()
        file_type, metadata, content, llm_input = await document_processor.process(
            filename=file.filename,
            content_type=file.content_type,
            file_bytes=file_bytes,
        )

        llm_result = None
        if use_llm:
            llm_result = await llm_service.analyze_document(
                document_text=llm_input,
                task=llm_task,
            )

        background_tasks.add_task(
            log_processing_event,
            filename=file.filename,
            file_type=file_type,
            use_llm=use_llm,
        )

        return DocumentResponse(
            filename=file.filename,
            file_type=file_type,
            metadata=metadata,
            content=content,
            llm_result=llm_result,
        )
    except UnsupportedFileTypeError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except DocumentProcessingError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except LLMServiceError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Unhandled error while processing document.")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unexpected server error while processing document.",
        ) from exc
