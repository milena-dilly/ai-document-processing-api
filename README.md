# AI-Powered Document Processing API

A production-ready FastAPI backend for uploading CSV or PDF documents, parsing them into structured output, and optionally enriching the result with OpenAI-powered summarization or insight extraction.

## Features

- Upload CSV and PDF files through a single `POST /process-document` endpoint
- Parse CSV files with Pandas and return structured records plus schema metadata
- Extract and clean text from PDF files
- Optionally call the OpenAI API for summaries or document insights
- Async FastAPI endpoints with `BackgroundTasks` for post-response logging
- Typed Pydantic models, modular services, and focused error handling
- Docker support, environment-based configuration, and a basic endpoint test

## Architecture

The project follows a lightweight clean architecture:

```text
app/
  api/
    routes/
      documents.py      # HTTP layer and request orchestration
  core/
    config.py           # Environment-driven settings
    exceptions.py       # Domain-specific exceptions
    logging.py          # Basic logging configuration
  models/
    schemas.py          # Response and metadata models
  services/
    background_tasks.py # Post-response processing hooks
    document_processor.py # CSV/PDF parsing logic
    llm_service.py      # OpenAI integration
  main.py               # FastAPI application bootstrap
tests/
  test_process_document.py
```

### Request flow

1. The API receives a multipart upload.
2. The document processor validates the file type and parses CSV or PDF content.
3. If `use_llm=true`, the LLM service sends a trimmed version of the parsed content to OpenAI.
4. A background task logs a processing audit event after the response is returned.
5. The API responds with structured JSON, metadata, and optional LLM output.

## Tech Decisions

- **FastAPI** for async request handling, schema generation, and simple dependency management
- **Pandas** for pragmatic CSV parsing and lightweight tabular transformations
- **PyPDF** for straightforward PDF text extraction without overcomplicating OCR concerns
- **OpenAI Responses API** via the official Python SDK for modern LLM integration
- **Pydantic Settings** for clean configuration from environment variables
- **BackgroundTasks** to simulate asynchronous post-processing without introducing a queue

## How to Run Locally

### 1. Create and activate a virtual environment

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

```bash
cp .env.example .env
```

Set `OPENAI_API_KEY` if you want LLM-powered analysis.

### 4. Start the API

```bash
uvicorn app.main:app --reload
```

The service will be available at:

- API: `http://127.0.0.1:8000`
- Docs: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

## Example Request

### CSV without LLM

```bash
curl -X POST "http://127.0.0.1:8000/process-document" \
  -F "file=@sample.csv" \
  -F "use_llm=false"
```

### PDF with OpenAI summary

```bash
curl -X POST "http://127.0.0.1:8000/process-document" \
  -F "file=@report.pdf" \
  -F "use_llm=true" \
  -F "llm_task=summary"
```

## Example Response

```json
{
  "filename": "people.csv",
  "file_type": "csv",
  "metadata": {
    "rows": 2,
    "columns": 2,
    "column_names": ["name", "age"]
  },
  "content": {
    "records": [
      {
        "name": "Alice",
        "age": 30
      },
      {
        "name": "Bob",
        "age": 25
      }
    ],
    "dtypes": {
      "name": "object",
      "age": "int64"
    }
  },
  "llm_result": null,
  "background_job_message": "Processing audit log scheduled successfully."
}
```

## Error Handling

The API explicitly handles:

- Unsupported file uploads such as `.txt`
- CSV/PDF parsing failures
- Missing OpenAI configuration when `use_llm=true`
- OpenAI upstream failures
- Unexpected server-side errors

Representative status codes:

- `200 OK` for successful processing
- `400 Bad Request` for invalid file types or malformed uploads
- `422 Unprocessable Entity` for parsing failures
- `502 Bad Gateway` for OpenAI integration failures
- `500 Internal Server Error` for unexpected issues

## Running Tests

```bash
pytest
```

## Running with Docker

```bash
docker build -t document-processing-api .
docker run --env-file .env -p 8000:8000 document-processing-api
```

## Notes and Limitations

- PDF support is text-extraction focused and does not include OCR for scanned documents
- LLM requests are intentionally trimmed to keep payload size predictable
- Background processing is simulated with FastAPI native tooling rather than a full task queue

## Future Improvements

- Add OCR support for image-based PDFs
- Persist processing history in a database
- Add authentication and request rate limiting
- Move background work to Celery or a message queue when throughput grows
