
import cv2
import numpy as np
import tempfile

from pathlib import Path
from PIL import Image

from ai_model.universal_detector import (
    detect_deepfake as detect_image,
    load_model
)


def detect_video(file_path):

    cap = cv2.VideoCapture(str(file_path))

    if not cap.isOpened():
        raise ValueError("Unable to open video")

    results = []

    try:
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        if total <= 0:
            raise ValueError("Invalid video")

        indices = np.linspace(
            0, total - 1,
            min(12, total),
            dtype=int
        )

        with tempfile.TemporaryDirectory() as folder:

            frame_path = str(Path(folder) / "frame.png")

            for index in indices:

                cap.set(cv2.CAP_PROP_POS_FRAMES, int(index))

                success, frame = cap.read()

                if not success:
                    continue

                rgb = cv2.cvtColor(
                    frame, cv2.COLOR_BGR2RGB
                )

                Image.fromarray(rgb).save(frame_path)

                results.append(detect_image(frame_path))

    finally:
        cap.release()

    if not results:
        raise ValueError("No valid video frames")

    fake = sorted([
        r["confidence"] for r in results
        if r["prediction"] == "fake"
    ])

    real = [
        r["confidence"] for r in results
        if r["prediction"] == "real"
    ]

    if len(fake) >= 2:
        prediction = "fake"
        confidence = fake[-2]

    elif len(real) == len(indices):
        prediction = "real"
        confidence = min(real)

    else:
        prediction = "uncertain"
        confidence = 0.5

    return {
        "prediction": prediction,
        "confidence": round(confidence, 4)
    }


def detect_deepfake(file_path: str) -> dict:

    extension = Path(file_path).suffix.lower()

    if extension in [".jpg", ".jpeg", ".png"]:
        return detect_image(file_path)

    if extension == ".mp4":
        return detect_video(file_path)

    raise ValueError("Unsupported file format")
