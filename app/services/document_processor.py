import asyncio
import io
import logging
from typing import Any

import pandas as pd
from pypdf import PdfReader

from app.core.config import get_settings
from app.core.exceptions import DocumentProcessingError, UnsupportedFileTypeError
from app.models.schemas import CSVMetadata, PDFMetadata

logger = logging.getLogger(__name__)


class DocumentProcessorService:
    def __init__(self) -> None:
        self.settings = get_settings()

    async def process(
        self, filename: str, content_type: str | None, file_bytes: bytes
    ) -> tuple[str, CSVMetadata | PDFMetadata, dict[str, Any] | str, str]:
        file_type = self._detect_file_type(filename=filename, content_type=content_type)

        if file_type == "csv":
            metadata, content, llm_input = await self._parse_csv(file_bytes)
            return file_type, metadata, content, llm_input

        if file_type == "pdf":
            metadata, content, llm_input = await self._parse_pdf(file_bytes)
            return file_type, metadata, content, llm_input

        raise UnsupportedFileTypeError("Only CSV and PDF files are supported.")

    def _detect_file_type(self, filename: str, content_type: str | None) -> str:
        normalized_filename = filename.lower()
        normalized_content_type = (content_type or "").lower()

        if normalized_filename.endswith(".csv") or "csv" in normalized_content_type:
            return "csv"

        if normalized_filename.endswith(".pdf") or "pdf" in normalized_content_type:
            return "pdf"

        raise UnsupportedFileTypeError("Only CSV and PDF files are supported.")

    async def _parse_csv(
        self, file_bytes: bytes
    ) -> tuple[CSVMetadata, dict[str, Any], str]:
        try:
            dataframe = await asyncio.to_thread(
                pd.read_csv, io.BytesIO(file_bytes), keep_default_na=False
            )
        except Exception as exc:
            logger.exception("CSV parsing failed.")
            raise DocumentProcessingError("Failed to parse CSV document.") from exc

        preview = dataframe.head(self.settings.max_csv_preview_rows)
        content = {
            "records": preview.to_dict(orient="records"),
            "dtypes": {column: str(dtype) for column, dtype in dataframe.dtypes.items()},
        }
        metadata = CSVMetadata(
            rows=int(dataframe.shape[0]),
            columns=int(dataframe.shape[1]),
            column_names=[str(column) for column in dataframe.columns.tolist()],
        )
        llm_input = preview.to_csv(index=False)[: self.settings.max_csv_characters_for_llm]
        return metadata, content, llm_input

    async def _parse_pdf(self, file_bytes: bytes) -> tuple[PDFMetadata, str, str]:
        try:
            extracted_text, page_count = await asyncio.to_thread(
                self._extract_pdf_text, file_bytes
            )
        except Exception as exc:
            logger.exception("PDF parsing failed.")
            raise DocumentProcessingError("Failed to parse PDF document.") from exc

        cleaned_text = self._clean_text(extracted_text)
        metadata = PDFMetadata(
            page_count=page_count,
            character_count=len(cleaned_text),
        )
        llm_input = cleaned_text[: self.settings.max_pdf_characters_for_llm]
        return metadata, cleaned_text, llm_input

    def _extract_pdf_text(self, file_bytes: bytes) -> tuple[str, int]:
        reader = PdfReader(io.BytesIO(file_bytes))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages), len(reader.pages)

    def _clean_text(self, text: str) -> str:
        return " ".join(text.split())
