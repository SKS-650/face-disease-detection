# FACE Disease Detection

## Overview

This project includes an AI-based face and skin disease detection module that analyzes uploaded or captured images of the skin and provides a preliminary assessment of possible skin conditions. The system is designed as a screening tool for dermatology-related issues such as acne, eczema, fungal infections, melanoma-related moles, and other visible skin abnormalities.

The feature is implemented as a complete workflow covering:

- image upload or camera capture from the frontend
- image preprocessing and normalization
- deep learning-based inference
- result interpretation with confidence, urgency, and care suggestions
- offline-friendly operation for practical deployment

---

## Architecture

The skin disease detection system is composed of three main layers:

### 1. Frontend Layer
The user-facing interface is implemented in Streamlit and allows users to:

- upload an image from local storage
- capture an image using the device camera
- preview the selected image before analysis
- view the predicted condition and care recommendations

### 2. Backend Layer
A FastAPI backend receives image requests and routes them to the skin analysis service.

This layer handles:

- image upload handling
- request validation
- service invocation
- response formatting for the frontend

### 3. AI Inference Layer
The inference layer performs the actual image classification using a trained deep learning model.

It includes:

- image conversion to RGB
- preprocessing with normalization
- PyTorch-based inference
- prediction output with confidence and urgency mapping
- care step generation

---

## What Has Been Implemented

### 1. Face Image Analysis Interface
A dedicated Streamlit page was built for the skin disease analyzer.

Features include:

- image upload from the device
- camera capture support
- image preview before analysis
- result display after inference
- care recommendation section
- visual reference guide for common skin conditions
- model explanation section for users

### 2. Backend API for Skin Analysis
A FastAPI endpoint was created to receive uploaded images and return analysis results.

Endpoint:

- POST /api/v1/skin/analyze

This route accepts an image file and forwards it to the skin analysis service.

### 3. AI Inference Service
A dedicated skin analysis service was implemented to process images and run the trained model.

The service:

- reads the uploaded image bytes
- converts the image to RGB
- applies image preprocessing and normalization
- runs inference using the trained MobileNetV3 model
- returns the predicted condition, confidence, urgency, and care suggestions

### 4. Deep Learning Model for Skin Disease Detection
The project uses a fine-tuned MobileNetV3-based convolutional neural network for skin image classification.

Model details:

- architecture: MobileNetV3-Large
- input size: 224 × 224 RGB images
- number of classes: 19
- training approach: transfer learning + fine-tuning
- preprocessing: ImageNet-style normalization
- deployment: local inference using PyTorch

### 5. Training Pipeline
A training script was created to train the skin detection model from image datasets.

The training workflow includes:

- dataset loading from train and test folders
- image augmentation such as flipping, rotation, and color jitter
- model initialization using a pretrained MobileNetV3 backbone
- fine-tuning of the last layers for dermatology image classification
- saving the trained weights to disk
- saving the class labels mapping file

### 6. Dataset Support
The project includes a skin disease dataset structure for training and testing.

Dataset locations:

- datasets/skin_disease/train
- datasets/skin_disease/test

The model training and class mapping are based on folder-based image categories from this dataset.

### 7. Offline and Fallback Functionality
The system was designed to work even when the backend is unavailable.

If live inference cannot run, the UI can show a demo result and display basic care guidance so the experience remains useful.

### 8. Result Interpretation and Care Guidance
The inference result is not only a label; it also returns:

- detected condition
- confidence score
- urgency level
- care steps for the user
- status of the analysis

This makes the system more practical for first-level screening and user guidance.

### 9. Testing Support
A basic test file was created for the skin detection feature.

---

## Project Files Related to Skin/Face Disease Detection

### Frontend

- app/frontend/skin_detector.py
  - Main user interface for uploading or capturing images
  - Displays prediction results and care recommendations

### Backend Routes

- app/backend/routes/skin_routes.py
  - Exposes the image analysis API endpoint

### Backend Service

- app/backend/services/skin_service.py
  - Handles image preprocessing, model inference, and result generation

### Model Training

- models/skin_detection/train.py
  - Fine-tunes the MobileNetV3-based model for skin disease recognition

### Model Artifacts

- models/skin_detection/mobilenet_skin.pt
  - Trained PyTorch weights for the skin classifier

- models/skin_detection/classes.txt
  - Class labels used by the inference pipeline

### Dataset

- datasets/skin_disease/train
- datasets/skin_disease/test

### Tests

- tests/test_skin.py
  - Placeholder test support for the skin detection feature

---

## Usage

### User Flow

1. The user opens the skin analyzer interface from the application.
2. An image is uploaded or captured using the device camera.
3. The frontend sends the image to the backend API.
4. The backend passes the image to the inference service.
5. The trained model predicts the likely condition.
6. The results are displayed with:
   - predicted skin condition
   - confidence score
   - urgency level
   - recommended care steps
7. The user can review the output as a preliminary screening suggestion.

### Example Use Cases

- checking visible skin abnormalities from a photograph
- screening for common dermatological issues
- providing basic guidance before visiting a medical professional
- supporting community health applications with lightweight AI screening

---

## Supported Use Case

The current implementation focuses on image-based screening of visible skin conditions, especially those that can be captured in a photograph.

Examples of the kinds of conditions supported by the system include:

- acne and rosacea
- eczema
- fungal infections such as ringworm or tinea
- melanoma-related moles or suspicious lesions
- other common visible skin abnormalities

---

## Model and Training Summary

The skin disease detection module was built around a deep learning approach using PyTorch and torchvision.

Key training choices:

- pretrained MobileNetV3 backbone
- fine-tuning for medical image classification
- augmentation to improve robustness
- 224 × 224 image input size
- output classes generated from dataset categories

This makes the system suitable for an early-stage AI-based dermatology screening workflow.

---

## Current Status

The project currently includes a working prototype for skin and face image-based disease detection with:

- a frontend interface
- a backend API
- a trained deep learning model
- preprocessing and inference logic
- result explanation and care guidance

It is intended as a preliminary screening tool and should not be treated as a replacement for medical diagnosis by a qualified physician or dermatologist.

---

## Future Improvements

The current implementation provides a strong foundation for skin disease screening, and several improvements can be added in the future:

- expand the model to support a larger and more diverse dermatology dataset
- improve classification accuracy for rare and subtle skin conditions
- add explainable AI features to show which image regions influenced the prediction
- support multi-image or video-based analysis for better screening
- integrate patient history and symptom context for more accurate triage
- add more robust medical safety and disclaimer layers
- improve offline deployment performance for low-resource devices

---

## Notes

This module is focused only on skin and face disease detection and does not cover unrelated project features such as symptom checking, emergency detection, voice assistant, or reminders.
