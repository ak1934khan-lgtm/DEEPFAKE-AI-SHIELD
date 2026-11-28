
# DEEPFAKE AI SHIELD - AI Detection Engine

## Overview

The AI detection engine analyzes images and
videos for potential AI-generated content.

It uses OpenFake SwinV2, a pretrained image
classification model.

## Technology Stack

- Python 3.11
- PyTorch
- Torchvision
- Hugging Face Transformers
- OpenCV
- Pillow
- NumPy
- NVIDIA CUDA

## Primary Model

Model: OpenFake SwinV2 Base

Hugging Face:
bendavidsteel/openfake-swinv2-base

## Supported Formats

- JPG
- JPEG
- PNG
- MP4

## Detection Pipeline

1. Receive uploaded media from the backend.
2. Preprocess the image or video frames.
3. Perform AI model inference.
4. Calculate classification scores.
5. Aggregate video frame predictions.
6. Return prediction and confidence.

## Prediction Categories

- Real: No strong AI evidence detected.
- Fake: Potential AI-generated content.
- Uncertain: Insufficient or conflicting evidence.

A Real prediction does not guarantee authenticity.

## Video Detection

The engine samples up to 12 frames uniformly
throughout the video.

Each frame is analyzed using the image detector.

Current aggregation:

- At least two Fake frames: Fake.
- All requested frames classified Real: Real.
- Otherwise: Uncertain.

## Hardware Support

- CPU inference
- NVIDIA CUDA GPU inference

CPU and GPU predictions were consistent on
the verified original video used for comparison.

## Backend Interface

The detector returns:

- prediction: real, fake, or uncertain
- confidence: numeric score between 0 and 1

Existing backend API contract is unchanged.

## Preliminary Testing Results

Development image test:

- Total images: 12
- Correct: 7
- Incorrect: 2
- Uncertain: 3
- Correct classification rate: 58.33%

Additional image test:

- Total files: 30
- OpenFake correct classification rate: 83.33%
- Dataset contained duplicates and similar images.

Video validation:

- Unique videos tested: 7
- Correct: 1
- Incorrect: 2
- Uncertain: 4
- Average processing time: 2.01 seconds
- Processing errors: 0

Some video ground-truth labels were unverified.

These preliminary results do not establish
general model accuracy.

## Experiments Conducted

- Alternative image classification models
- DetectiveSAM manipulation detection
- Multi-region image analysis
- AuthentiLens dual-model classification
- Experimental video frame aggregation
- CPU versus GPU inference comparison

Experimental approaches were not integrated
because reliable improvement was not established.

## Known Limitations

- Partially AI-edited images may be missed.
- Genuine images and videos may be flagged.
- Video compression may affect predictions.
- Frame sampling may miss short manipulations.
- Confidence scores are not calibrated probabilities.
- Audio deepfake detection is not supported.
- Performance on unseen generators is not guaranteed.

## Future Improvements

- Diverse verified evaluation datasets
- Dedicated video deepfake detection models
- Temporal consistency analysis
- Localized image manipulation detection
- Confidence calibration
- Improved robustness to compression

## Responsible Use

This application is a prototype AI screening tool.

Predictions should not be treated as definitive
proof of authenticity or manipulation.

Human verification is recommended before making
important decisions based on detection results.
