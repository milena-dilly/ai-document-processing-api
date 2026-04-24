class DocumentProcessingError(Exception):
    """Raised when a document cannot be processed."""


class UnsupportedFileTypeError(DocumentProcessingError):
    """Raised when the uploaded file type is not supported."""


class LLMServiceError(Exception):
    """Raised when the LLM service fails."""
