# 🛡️ DEEPFAKE AI SHIELD

### AI-Powered Deepfake Detection and Digital Media Verification

Deepfake AI Shield is an AI-powered web application designed to help users identify potentially AI-generated or manipulated images and videos.

The project promotes digital safety, media awareness, and responsible use of artificial intelligence.

---

## 📌 Problem Statement

With the rapid growth of generative AI, creating realistic synthetic images and videos has become increasingly easy.

Such content can be misused for:

- Misinformation and fake news
- Digital identity impersonation
- Online fraud
- Social media manipulation
- Cyberbullying
- Reputational damage

Identifying manipulated media manually is becoming increasingly difficult.

## 💡 Proposed Solution

Deepfake AI Shield provides a simple web interface where users can upload images and videos for AI-powered analysis.

The application returns:

- REAL
- FAKE
- UNCERTAIN
- Model confidence score
- Media file type

The results help users make more informed decisions about digital content.

---

## 🚀 Key Features

- AI-powered image detection
- AI-powered video detection
- JPG, JPEG, PNG and MP4 support
- Image and video preview
- Real-time analysis requests
- Model confidence score display
- Maximum file size of 50 MiB
- File format and content validation
- Corrupted media detection
- Temporary file cleanup
- AI model error handling
- CPU and compatible CUDA GPU support
- Responsive web interface
- Automated backend testing

---

## 🛠️ Technology Stack

| Component | Technologies |
|---|---|
| Frontend | HTML5, CSS3, JavaScript |
| Backend | Python, FastAPI, Uvicorn |
| AI Model | OpenFake SwinV2 |
| Deep Learning | PyTorch, Torchvision |
| Model Integration | Hugging Face Transformers, Safetensors |
| Image Processing | Pillow |
| Video Processing | OpenCV |
| Numerical Processing | NumPy |
| Testing | Pytest, HTTPX |
| Version Control | Git, GitHub |
| Development Environment | Visual Studio Code |

---

## 🏗️ System Architecture

```text
User
  |
  v
Frontend Web Interface
  |
  | POST /predict
  v
FastAPI Backend
  |
  v
File Validation
  |
  v
Temporary File Storage
  |
  v
AI Detection Model
  |
  v
Prediction and Confidence Score
  |
  v
Temporary File Cleanup
  |
  v
Frontend Result Display
```

---

## 📂 Project Structure

```text
DEEPFAKE-AI-SHIELD/
|
|-- ai_model/
|   |-- __init__.py
|   |-- detector.py
|   |-- preprocessing.py
|   |-- universal_detector.py
|   |-- test_model.py
|   |-- requirements.txt
|
|-- backend/
|   |-- __init__.py
|   |-- main.py
|   |-- media_validator.py
|   |-- requirements.txt
|   |-- tests/
|       |-- test_api.py
|
|-- frontend/
|   |-- index.html
|   |-- style.css
|   |-- script.js
|
|-- API_CONTRACT.md
|-- requirements-dev.txt
|-- README.md
|-- .gitignore
```

---

## ⚙️ Installation Guide

### Prerequisites

- Python 3.11 (tested with Python 3.11.9)
- Git
- Internet connection for the initial model download
- Sufficient RAM and disk space
- Visual Studio Code (optional)

### 1. Clone the repository

Repository access is required while the repository is private.

```bash
git clone https://github.com/ak1934khan-lgtm/DEEPFAKE-AI-SHIELD.git
cd DEEPFAKE-AI-SHIELD
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
```

### 3. Activate the virtual environment (Windows)

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install development dependencies

```powershell
python -m pip install -r requirements-dev.txt
```

### 5. Verify dependencies

```powershell
python -m pip check
```

---

## ▶️ Running the Application

### Start the Backend

Open a terminal in the project root:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload
```

Backend URL:

http://127.0.0.1:8000

Interactive API Documentation:

http://127.0.0.1:8000/docs

### Start the Frontend

Open a separate terminal in the project root:

```powershell
.\.venv\Scripts\python.exe -m http.server 5500 --bind 127.0.0.1 --directory frontend
```

Open the application in your browser:

http://127.0.0.1:5500/

Keep both servers running.

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Welcome message |
| GET | /health | Backend health check |
| POST | /predict | Analyze uploaded media |
| GET | /docs | Interactive API documentation |

### Example Prediction Response

```json
{
  "status": "success",
  "prediction": "fake",
  "confidence": 0.9986,
  "file_type": "image",
  "simulated": false
}
```

### Error Handling

| Status Code | Description |
|---|---|
| 200 | Successful processing |
| 400 | Invalid, empty or unsupported media |
| 413 | File size exceeds the allowed limit |
| 422 | Invalid or missing request data |
| 500 | Media processing failure |
| 503 | AI inference failure |

For additional information, refer to API_CONTRACT.md.

---

## 🧠 AI Model

The current implementation uses a pretrained OpenFake SwinV2 image classification model.

Model repository:

https://huggingface.co/bendavidsteel/openfake-swinv2-base

### Image Detection

The uploaded image is preprocessed and analyzed using the AI classification model.

### Video Detection

- Extracts sampled frames using OpenCV.
- Analyzes frames using the image detection model.
- Aggregates frame-level predictions.
- Returns a video-level classification.

The application supports CPU inference and compatible CUDA-enabled GPU inference.

The model weights are downloaded during the initial model-loading operation and cached locally.

---

## 🧪 Automated Testing

Run backend tests using:

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests/test_api.py -v
```

### Verified Backend Test Results

| Metric | Result |
|---|---|
| Total tests | 18 |
| Passed | 18 |
| Failed | 0 |
| Post-merge execution time | 8.38 seconds |

### Testing Coverage

- Backend health check
- Image and video uploads
- Unsupported file rejection
- Empty file rejection
- File size validation
- Corrupted media rejection
- Image format validation
- CORS configuration
- AI model failure handling
- Invalid prediction and confidence handling
- Temporary file cleanup

Automated backend tests use a mocked detector and do not measure AI detection accuracy.

---

## 📊 Preliminary AI Testing Results

| Sample | Expected Type | Prediction | Confidence |
|---|---|---|---|
| AI-generated cat image | Fake | Fake | 99.86% |
| AI-generated video | Fake | Fake | 99.84% |
| AI-generated table image | Fake | Real | 96.72% |
| Genuine camera video | Real | Uncertain | 50.00% |

These are preliminary observations from individual test samples, not a statistically representative accuracy benchmark.

Model reliability improvements are in progress.

---

## 🔐 Privacy and Safety

- Uploaded media is processed using temporary files.
- Temporary files are cleaned up after processing.
- Uploaded media is validated before AI inference.
- The application does not intentionally maintain a permanent media archive.

Users should avoid uploading confidential or sensitive media to untrusted deployments.

---

## ⚠️ Known Limitations

- AI predictions are not proof of authenticity.
- Genuine content may be incorrectly classified.
- AI-generated content may evade detection.
- Video analysis uses sampled frames rather than every frame.
- Performance can vary across AI generators and media quality.
- CPU inference may be slower than GPU inference.
- Confidence scores do not represent overall model accuracy.
- Fresh environment and public deployment validation are pending.

---

## 🌍 Social Impact

Deepfake AI Shield aims to support:

- Digital literacy
- Misinformation awareness
- Responsible social media usage
- Cybersecurity awareness
- Media verification
- Protection against digital impersonation

The application is intended as an assistive screening tool rather than a definitive verification system.

---

## 👥 Team Contributions

| Team Member | Role |
|---|---|
| Abuzar | Backend development, API integration and automated testing |
| Rishabh | AI model development, inference and reliability improvement |
| Rehan | Frontend development, UI/UX and API integration |

---

## 🔮 Future Scope

- Improved AI detection reliability
- Multi-model detection
- Improved video frame aggregation
- Explainable AI results
- Audio deepfake detection
- Detection reports
- Browser extension
- Cloud deployment
- Expanded evaluation datasets

---

## 📍 Project Status

- [x] Frontend development
- [x] Backend development
- [x] AI model integration
- [x] Media validation
- [x] Actual image detection
- [x] Actual video detection
- [x] Automated backend testing
- [x] Frontend and backend integration
- [ ] AI reliability improvement
- [ ] Fresh environment validation
- [ ] Model licence review
- [ ] Cloud deployment
- [ ] Final public testing

---

## 📜 Disclaimer

Deepfake AI Shield is an educational and research prototype.

Its predictions should not be used as the sole basis for legal, financial, disciplinary or other high-stakes decisions.

Third-party models and libraries are subject to their respective licences.

---

### Built for a safer and more trustworthy digital future. 🛡️