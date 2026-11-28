from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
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
async def predict(file: UploadFile = File(...)):

    try:
        if file.content_type not in ALLOWED_TYPES:
            return JSONResponse(
                status_code=400,
                content={
                    "status": "error",
                    "message": "Unsupported file format"
                }
            )

        size = 0

        while chunk := await file.read(1024 * 1024):
            size += len(chunk)

            if size > MAX_FILE_SIZE:
                return JSONResponse(
                    status_code=413,
                    content={
                        "status": "error",
                        "message": "File exceeds 50 MB limit"
                    }
                )

        if size == 0:
            return JSONResponse(
                status_code=400,
                content={
                    "status": "error",
                    "message": "Empty file"
                }
            )

        file_type = (
            "image" if file.content_type.startswith("image/")
            else "video"
        )

        return {
            "status": "success",
            "prediction": "uncertain",
            "confidence": 0.50,
            "file_type": file_type,
            "simulated": True
        }

    finally:
        await file.close()
