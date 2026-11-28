from fastapi.testclient import TestClient
from backend.main import app
from PIL import Image
from io import BytesIO
from unittest.mock import Mock
from pathlib import Path
import pytest
import cv2
import numpy as np

client = TestClient(app)


@pytest.fixture(autouse=True)
def mock_detector(monkeypatch):
    detector = Mock(return_value={
        "prediction": "fake",
        "confidence": 0.95
    })

    monkeypatch.setattr(
        "backend.main.detect_deepfake",
        detector
    )

    return detector


def create_image(image_format):
    buffer = BytesIO()
    Image.new("RGB", (100, 100), "red").save(
        buffer, format=image_format
    )
    return buffer.getvalue()


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_jpg_upload(mock_detector):
    response = client.post(
        "/predict",
        files={
            "file": (
                "test.jpg",
                create_image("JPEG"),
                "image/jpeg"
            )
        }
    )

    assert response.status_code == 200
    assert response.json()["file_type"] == "image"
    assert response.json()["simulated"] is False
    assert response.json()["prediction"] == "fake"
    assert response.json()["confidence"] == 0.95

    mock_detector.assert_called_once()

    file_path = mock_detector.call_args.args[0]
    assert not Path(file_path).exists()


def test_png_upload():
    response = client.post(
        "/predict",
        files={
            "file": (
                "test.png",
                create_image("PNG"),
                "image/png"
            )
        }
    )

    assert response.status_code == 200
    assert response.json()["file_type"] == "image"
    assert response.json()["simulated"] is False


def test_video_upload(tmp_path):
    video_path = tmp_path / "test.mp4"

    writer = cv2.VideoWriter(
        str(video_path),
        cv2.VideoWriter_fourcc(*"mp4v"),
        10,
        (64, 64)
    )

    try:
        assert writer.isOpened(), "Video codec unavailable"

        for _ in range(10):
            frame = np.zeros((64, 64, 3), dtype=np.uint8)
            writer.write(frame)
    finally:
        writer.release()

    response = client.post(
        "/predict",
        files={
            "file": (
                "test.mp4",
                video_path.read_bytes(),
                "video/mp4"
            )
        }
    )

    assert response.status_code == 200
    assert response.json()["file_type"] == "video"
    assert response.json()["simulated"] is False


def test_unsupported_file():
    response = client.post(
        "/predict",
        files={"file": ("test.pdf", b"test", "application/pdf")}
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


def test_fake_jpg(mock_detector):
    response = client.post(
        "/predict",
        files={"file": ("fake.jpg", b"not an image", "image/jpeg")}
    )

    assert response.status_code == 400
    assert response.json()["message"] == "Invalid or corrupted media file"

    mock_detector.assert_not_called()


def test_fake_video():
    response = client.post(
        "/predict",
        files={"file": ("fake.mp4", b"not a video", "video/mp4")}
    )

    assert response.status_code == 400
    assert response.json()["message"] == "Invalid or corrupted media file"


def test_corrupted_image():
    corrupted = create_image("JPEG")[:100]

    response = client.post(
        "/predict",
        files={"file": ("corrupted.jpg", corrupted, "image/jpeg")}
    )

    assert response.status_code == 400
    assert response.json()["message"] == "Invalid or corrupted media file"


def test_mismatched_image_format():
    response = client.post(
        "/predict",
        files={
            "file": (
                "fake.jpg",
                create_image("PNG"),
                "image/jpeg"
            )
        }
    )

    assert response.status_code == 400


def test_cors():
    response = client.get(
        "/health",
        headers={"Origin": "http://127.0.0.1:5500"}
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:5500"


def test_model_failure(mock_detector):
    mock_detector.side_effect = RuntimeError("Model unavailable")

    response = client.post(
        "/predict",
        files={
            "file": (
                "test.jpg",
                create_image("JPEG"),
                "image/jpeg"
            )
        }
    )

    assert response.status_code == 503
    assert response.json()["status"] == "error"
    assert response.json()["message"] == "AI model inference failed"

    file_path = mock_detector.call_args.args[0]
    assert not Path(file_path).exists()


@pytest.mark.parametrize("result", [
    {"prediction": "unknown", "confidence": 0.95},
    {"prediction": "fake", "confidence": 1.5},
    {"prediction": "real", "confidence": -0.5},
    {"prediction": "fake", "confidence": float("nan")},
    {"prediction": "fake"}
])
def test_invalid_model_output(mock_detector, result):
    mock_detector.return_value = result

    response = client.post(
        "/predict",
        files={
            "file": (
                "test.jpg",
                create_image("JPEG"),
                "image/jpeg"
            )
        }
    )

    assert response.status_code == 503
    assert response.json()["status"] == "error"