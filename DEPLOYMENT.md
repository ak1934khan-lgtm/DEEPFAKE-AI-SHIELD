# DEEPFAKE AI SHIELD - Docker Deployment

## Requirements
- Docker Desktop
- Internet connection for initial AI model download

## Build
docker build -t deepfake-ai-shield:v2 .

## Run
docker run -d --name deepfake-shield -p 127.0.0.1:8000:8000 -v deepfake-model-cache:/home/appuser/.cache/huggingface deepfake-ai-shield:v2

## Application URLs
- Website: http://127.0.0.1:8000/app/
- Health API: http://127.0.0.1:8000/health
- API Docs: http://127.0.0.1:8000/docs

## Stop
docker stop deepfake-shield

## Restart
docker start deepfake-shield

## Features
- CPU-based AI inference
- Persistent AI model cache
- Non-root container execution
- Integrated frontend and backend

## Limitations
AI predictions are estimates, not proof of authenticity.
Model accuracy varies across different media types.
