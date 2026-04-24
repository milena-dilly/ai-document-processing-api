from typing import Any, Literal

from pydantic import BaseModel, Field


class CSVMetadata(BaseModel):
    rows: int
    columns: int
    column_names: list[str]


class PDFMetadata(BaseModel):
    page_count: int
    character_count: int


class LLMResult(BaseModel):
    model: str
    task: Literal["summary", "insights"]
    output: str


class DocumentResponse(BaseModel):
    filename: str
    file_type: Literal["csv", "pdf"]
    metadata: CSVMetadata | PDFMetadata
    content: dict[str, Any] | str
    llm_result: LLMResult | None = None
    background_job_message: str = Field(
        default="Processing audit log scheduled successfully."
    )


class ErrorResponse(BaseModel):
    detail: str
