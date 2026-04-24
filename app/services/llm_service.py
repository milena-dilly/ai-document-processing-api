import logging

from openai import APIError, AsyncOpenAI

from app.core.config import get_settings
from app.core.exceptions import LLMServiceError
from app.models.schemas import LLMResult

logger = logging.getLogger(__name__)


class LLMService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.client = (
            AsyncOpenAI(api_key=self.settings.openai_api_key)
            if self.settings.openai_api_key
            else None
        )

    async def analyze_document(self, document_text: str, task: str = "summary") -> LLMResult:
        if not self.client:
            raise LLMServiceError(
                "OpenAI API key is not configured. Set OPENAI_API_KEY to enable LLM processing."
            )

        prompt = self._build_prompt(document_text=document_text, task=task)

        try:
            response = await self.client.responses.create(
                model=self.settings.openai_model,
                input=prompt,
            )
        except APIError as exc:
            logger.exception("OpenAI API request failed.")
            raise LLMServiceError("OpenAI request failed during document analysis.") from exc
        except Exception as exc:
            logger.exception("Unexpected LLM processing failure.")
            raise LLMServiceError("Unexpected error during LLM processing.") from exc

        output = (response.output_text or "").strip()
        if not output:
            raise LLMServiceError("The LLM returned an empty response.")

        normalized_task = "insights" if task == "insights" else "summary"
        return LLMResult(
            model=self.settings.openai_model,
            task=normalized_task,
            output=output,
        )

    def _build_prompt(self, document_text: str, task: str) -> str:
        if task == "insights":
            instruction = (
                "Extract the most important structured insights from this document. "
                "Return concise bullet-style prose covering key entities, values, risks, and next actions."
            )
        else:
            instruction = (
                "Summarize this document for an API consumer. "
                "Keep it concise, factual, and useful for downstream processing."
            )

        return f"{instruction}\n\nDocument content:\n{document_text}"
