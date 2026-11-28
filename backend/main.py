from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from backend.media_validator import validate_media
from tempfile import TemporaryDirectory
from pathlib import Path
from ai_model.detector import detect_deepfake
from fastapi.staticfiles import StaticFiles
app = FastAPI(
    title="Deepfake AI Shield",
    description="AI-powered deepfake detection API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

MAX_FILE_SIZE = 50 * 1024 * 1024

ALLOWED_TYPES = {
    "image/jpeg",
    "image/png",
    "video/mp4"
}

FILE_EXTENSIONS = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "video/mp4": ".mp4"
}


@app.get("/")
def home():
    return {
        "message": "Welcome to Deepfake AI Shield"
    }


@app.get("/health")
def health_check():
    return {
        "status": "success",
        "message": "Backend is running"
    }


@app.post("/predict")
def predict(file: UploadFile = File(...)):

    try:
        if file.content_type not in ALLOWED_TYPES:
            return JSONResponse(
                status_code=400,
                content={
                    "status": "error",
                    "message": "Unsupported file format"
                }
            )

        with TemporaryDirectory() as temp_dir:

            extension = FILE_EXTENSIONS[file.content_type]
            file_path = Path(temp_dir) / ("upload" + extension)

            size = 0

            with open(file_path, "wb") as temp_file:

                while chunk := file.file.read(1024 * 1024):

                    size += len(chunk)

                    if size > MAX_FILE_SIZE:
                        return JSONResponse(
                            status_code=413,
                            content={
                                "status": "error",
                                "message": "File exceeds 50 MB limit"
                            }
                        )

                    temp_file.write(chunk)

            if size == 0:
                return JSONResponse(
                    status_code=400,
                    content={
                        "status": "error",
                        "message": "Empty file"
                    }
                )

            if not validate_media(file_path, file.content_type):
                return JSONResponse(
                    status_code=400,
                    content={
                        "status": "error",
                        "message": "Invalid or corrupted media file"
                    }
                )

            file_type = (
                "image"
                if file.content_type.startswith("image/")
                else "video"
            )

            try:
                result = detect_deepfake(str(file_path))
                prediction = result["prediction"]
                confidence = float(result["confidence"])

                if prediction not in ("real", "fake", "uncertain"):
                    raise ValueError("Invalid prediction")

                if not 0 <= confidence <= 1:
                    raise ValueError("Invalid confidence")

            except Exception:
                return JSONResponse(
                    status_code=503,
                    content={
                        "status": "error",
                        "message": "AI model inference failed"
                    }
                )

            return {
                "status": "success",
                "prediction": prediction,
                "confidence": confidence,
                "file_type": file_type,
                "simulated": False
            }


    except Exception:
        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "message": "Media processing failed"
            }
        )

    finally:
        file.file.close()
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

app.mount(
    "/app",
    StaticFiles(directory=str(FRONTEND_DIR), html=True),
    name="frontend"
)