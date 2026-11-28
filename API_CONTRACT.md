
# DEEPFAKE AI SHIELD - API CONTRACT

## Version
1.0

## Backend Base URL
http://localhost:8000

The frontend must use a configurable API base URL
for testing across different laptops.

## Endpoint 1: Health Check

Method: GET
Path: /health

Success Response (200):
{
  "status": "ok"
}

## Endpoint 2: Deepfake Detection

Method: POST
Path: /predict
Content-Type: multipart/form-data

## Request Format
- Field name: file
- Field type: File
- Supported images: JPG, JPEG, PNG
- Supported videos: MP4
- Maximum file size: 50 MB

## Success Response (200)
{
  "status": "success",
  "prediction": "fake",
  "confidence": 0.94,
  "file_type": "image",
  "simulated": false
}

## Response Rules
- prediction: real, fake or uncertain
- confidence: Number between 0 and 1
- file_type: image or video
- simulated: Boolean
- confidence represents a model score,
  not guaranteed accuracy.

## Error Response
{
  "status": "error",
  "message": "Unsupported file format"
}

## HTTP Status Codes
- 200: Success
- 400: Invalid or missing file
- 413: File too large
- 415: Unsupported file format
- 500: Internal server error
- 503: Model unavailable

## AI Model Integration

Module: ai_model/detector.py

Function:
detect_deepfake(file_path: str) -> dict

Expected Return:
{
  "prediction": "fake",
  "confidence": 0.94
}

## Frontend Integration Rules
- Use POST /predict for file uploads.
- Send files using FormData.
- Use the field name "file".
- Display loading status during analysis.
- Handle unsuccessful HTTP responses.
- Display confidence as a percentage.
- Clearly label simulated results.

## Backend Integration Rules
- Validate uploaded files.
- Configure CORS for the frontend origin.
- Call the agreed AI detection function.
- Return the agreed JSON response.
- Delete temporary uploaded files after analysis.
- Do not store uploaded media by default.

## Development Rules
- Mock responses are allowed during development.
- Mock responses must set simulated to true.
- All members must follow this contract.
- Contract changes require team approval.
