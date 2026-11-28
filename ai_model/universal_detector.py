import torch
from functools import lru_cache
from PIL import Image, ImageOps
from transformers import (
    AutoImageProcessor,
    AutoModelForImageClassification
)

MODEL_NAME = "bendavidsteel/openfake-swinv2-base"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


@lru_cache(maxsize=1)
def load_model():
    processor = AutoImageProcessor.from_pretrained(
        MODEL_NAME
    )

    model = AutoModelForImageClassification.from_pretrained(
        MODEL_NAME,
        use_safetensors=True
    )

    model.to(DEVICE)
    model.eval()

    return processor, model


def detect_deepfake(file_path: str) -> dict:

    with Image.open(file_path) as img:
        image = ImageOps.exif_transpose(img).convert("RGB")

    processor, model = load_model()

    inputs = processor(
        images=image,
        return_tensors="pt"
    )

    inputs = {
        k: v.to(DEVICE)
        for k, v in inputs.items()
    }

    with torch.inference_mode():
        outputs = model(**inputs)

    probabilities = torch.softmax(
        outputs.logits / 2.0, dim=-1
    )[0]

    ai_score = probabilities[1].item()

    if ai_score >= 0.70:
        prediction = "fake"

    elif ai_score <= 0.30:
        prediction = "real"

    else:
        prediction = "uncertain"

    return {
        "prediction": prediction,
        "confidence": round(
            max(ai_score, 1 - ai_score), 4
        )
    }