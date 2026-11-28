from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_jpg_upload():
    response = client.post(
        "/predict",
        files={"file": ("test.jpg", b"test-data", "image/jpeg")}
    )
    assert response.status_code == 200
    assert response.json()["file_type"] == "image"
    assert response.json()["simulated"] is True


def test_png_upload():
    response = client.post(
        "/predict",
        files={"file": ("test.png", b"test-data", "image/png")}
    )
    assert response.status_code == 200
    assert response.json()["file_type"] == "image"


def test_video_upload():
    response = client.post(
        "/predict",
        files={"file": ("test.mp4", b"test-data", "video/mp4")}
    )
    assert response.status_code == 200
    assert response.json()["file_type"] == "video"


def test_unsupported_file():
    response = client.post(
        "/predict",
        files={"file": ("test.pdf", b"test-data", "application/pdf")}
    )
    assert response.status_code == 400
    assert response.json()["message"] == "Unsupported file format"


def test_empty_file():
    response = client.post(
        "/predict",
        files={"file": ("empty.jpg", b"", "image/jpeg")}
    )
    assert response.status_code == 400
    assert response.json()["message"] == "Empty file"


def test_large_file():
    large_file = b"x" * (50 * 1024 * 1024 + 1)

    response = client.post(
        "/predict",
        files={"file": ("large.mp4", large_file, "video/mp4")}
    )
    assert response.status_code == 413
    assert response.json()["message"] == "File exceeds 50 MB limit"


def test_cors():
    response = client.get(
        "/health",
        headers={"Origin": "http://127.0.0.1:5500"}
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:5500"
