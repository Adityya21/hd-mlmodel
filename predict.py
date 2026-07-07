# -*- coding: utf-8 -*-
"""
Prediction Module — Heart Disease Prediction

Loads the trained model from models/ and provides a reusable prediction
function for new patient data. Does NOT retrain the model.

Usage:
    python predict.py                  # Run demo prediction
    from predict import predict_heart_disease  # Import in your code
"""

import os
import sys
import numpy as np
import pandas as pd
import joblib


# ============================================================
# Paths
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")
MODEL_PATH = os.path.join(MODELS_DIR, "best_model.joblib")
FEATURES_PATH = os.path.join(MODELS_DIR, "feature_names.joblib")
METADATA_PATH = os.path.join(MODELS_DIR, "model_metadata.joblib")


def load_model():
    """Load the saved model, feature names, and metadata.

    Returns:
        tuple: (model, feature_names, metadata)

    Raises:
        FileNotFoundError: If model files are not found. Run ss_10_heartdisease.py first.
    """
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            f"Model file not found at '{MODEL_PATH}'. "
            "Please run ss_10_heartdisease.py first to train and save the model."
        )

    model = joblib.load(MODEL_PATH)
    feature_names = joblib.load(FEATURES_PATH)
    metadata = joblib.load(METADATA_PATH)

    return model, feature_names, metadata


def predict_heart_disease(patient_data, model=None, feature_names=None):
    """Predict heart disease risk for a patient.

    Args:
        patient_data (dict or pd.DataFrame): Patient features. If a dict,
            keys should match the feature names used during training.
        model: Pre-loaded model (optional). If None, loads from disk.
        feature_names: Pre-loaded feature names (optional).

    Returns:
        dict: {
            "prediction": int (0 or 1),
            "label": str ("No Heart Disease" or "Heart Disease"),
            "probability": float (confidence score, 0.0 to 1.0),
            "model_name": str
        }
    """
    if model is None or feature_names is None:
        model, feature_names, metadata = load_model()
    else:
        metadata = joblib.load(METADATA_PATH) if os.path.exists(METADATA_PATH) else {}

    # Convert dict to DataFrame
    if isinstance(patient_data, dict):
        patient_df = pd.DataFrame([patient_data])
    elif isinstance(patient_data, pd.DataFrame):
        patient_df = patient_data.copy()
    else:
        raise ValueError("patient_data must be a dict or pandas DataFrame.")

    # Ensure correct column order
    missing_cols = set(feature_names) - set(patient_df.columns)
    if missing_cols:
        raise ValueError(f"Missing required features: {missing_cols}")

    patient_df = patient_df[feature_names]

    # Predict
    prediction = model.predict(patient_df)[0]
    probability = model.predict_proba(patient_df)[0]

    label = "Heart Disease" if prediction == 1 else "No Heart Disease"
    confidence = probability[1]  # Probability of positive class (heart disease)

    return {
        "prediction": int(prediction),
        "label": label,
        "probability": round(float(confidence), 4),
        "model_name": metadata.get("model_name", "Unknown"),
    }


# ============================================================
# Demo: Example prediction
# ============================================================
if __name__ == "__main__":
    print("=" * 60)
    print("HEART DISEASE PREDICTION — Demo")
    print("=" * 60)

    try:
        model, feature_names, metadata = load_model()
        print(f"\nModel loaded: {metadata.get('model_name', 'Unknown')}")
        print(f"Model ROC-AUC: {metadata.get('roc_auc', 'N/A')}")
        print(f"Features: {feature_names}")

        # Example patient data (typical values from the Framingham dataset)
        sample_patient = {
            "male": 1,
            "age": 55,
            "education": 2,
            "currentSmoker": 1,
            "cigsPerDay": 15,
            "BPMeds": 0,
            "prevalentStroke": 0,
            "prevalentHyp": 1,
            "diabetes": 0,
            "totChol": 260,
            "sysBP": 145,
            "diaBP": 90,
            "BMI": 28.5,
            "heartRate": 78,
            "glucose": 95,
        }

        print(f"\nSample patient data:")
        for key, val in sample_patient.items():
            print(f"  {key}: {val}")

        result = predict_heart_disease(sample_patient, model, feature_names)

        print(f"\n--- Prediction Result ---")
        print(f"  Prediction:  {result['label']}")
        print(f"  Confidence:  {result['probability'] * 100:.1f}%")
        print(f"  Raw class:   {result['prediction']}")
        print(f"  Model used:  {result['model_name']}")

    except FileNotFoundError as e:
        print(f"\nError: {e}")
        sys.exit(1)
