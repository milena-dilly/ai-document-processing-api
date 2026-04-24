from io import BytesIO

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_process_csv_without_llm() -> None:
    csv_content = "name,age\nAlice,30\nBob,25\n"

    response = client.post(
        "/process-document",
        files={"file": ("people.csv", BytesIO(csv_content.encode("utf-8")), "text/csv")},
        data={"use_llm": "false"},
    )

    assert response.status_code == 200
    body = response.json()

    assert body["filename"] == "people.csv"
    assert body["file_type"] == "csv"
    assert body["metadata"]["rows"] == 2
    assert body["metadata"]["columns"] == 2
    assert len(body["content"]["records"]) == 2
    assert body["llm_result"] is None


def test_rejects_invalid_file_type() -> None:
    response = client.post(
        "/process-document",
        files={"file": ("notes.txt", BytesIO(b"hello"), "text/plain")},
        data={"use_llm": "false"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Only CSV and PDF files are supported."
