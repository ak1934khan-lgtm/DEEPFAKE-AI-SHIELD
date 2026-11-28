from fastapi.testclient import TestClient
from backend.main import app
from PIL import Image
from io import BytesIO
import cv2
import numpy as np

client = TestClient(app)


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


def test_jpg_upload():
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
    assert response.json()["simulated"] is True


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


def test_fake_jpg():
    response = client.post(
        "/predict",
        files={"file": ("fake.jpg", b"not an image", "image/jpeg")}
    )
    assert response.status_code == 400
    assert response.json()["message"] == "Invalid or corrupted media file"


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
