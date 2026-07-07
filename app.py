# -*- coding: utf-8 -*-
"""
CardioInsight — Heart Disease Prediction Web Application

Flask application that serves the frontend and provides API endpoints
for heart disease risk prediction using the existing ML backend.
"""

import os
from flask import Flask, render_template, request, jsonify, send_from_directory
from predict import load_model, predict_heart_disease

# ============================================================
# App Configuration
# ============================================================
app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PLOTS_DIR = os.path.join(BASE_DIR, "plots")

# Load model once at startup — no retraining during inference
model, feature_names, metadata = load_model()

# Feature groups for the prediction form
FEATURE_GROUPS = [
    {
        "name": "Personal Information",
        "icon": "user",
        "fields": [
            {
                "id": "male", "label": "Gender", "type": "select",
                "options": [
                    {"value": "", "label": "Select gender"},
                    {"value": "1", "label": "Male"},
                    {"value": "0", "label": "Female"},
                ],
            },
            {
                "id": "age", "label": "Age", "type": "number",
                "min": 20, "max": 100, "step": 1, "placeholder": "e.g., 55",
                "unit": "years",
            },
            {
                "id": "education", "label": "Education Level", "type": "select",
                "options": [
                    {"value": "", "label": "Select level"},
                    {"value": "1", "label": "Some High School"},
                    {"value": "2", "label": "High School / GED"},
                    {"value": "3", "label": "Some College"},
                    {"value": "4", "label": "College Graduate"},
                ],
            },
        ],
    },
    {
        "name": "Lifestyle",
        "icon": "heart-pulse",
        "fields": [
            {
                "id": "currentSmoker", "label": "Current Smoker", "type": "select",
                "options": [
                    {"value": "", "label": "Select"},
                    {"value": "0", "label": "No"},
                    {"value": "1", "label": "Yes"},
                ],
            },
            {
                "id": "cigsPerDay", "label": "Cigarettes Per Day", "type": "number",
                "min": 0, "max": 70, "step": 1, "placeholder": "e.g., 10",
                "unit": "per day",
            },
        ],
    },
    {
        "name": "Medical History",
        "icon": "clipboard-list",
        "fields": [
            {
                "id": "BPMeds", "label": "On BP Medication", "type": "select",
                "options": [
                    {"value": "", "label": "Select"},
                    {"value": "0", "label": "No"},
                    {"value": "1", "label": "Yes"},
                ],
            },
            {
                "id": "prevalentStroke", "label": "History of Stroke", "type": "select",
                "options": [
                    {"value": "", "label": "Select"},
                    {"value": "0", "label": "No"},
                    {"value": "1", "label": "Yes"},
                ],
            },
            {
                "id": "prevalentHyp", "label": "Hypertension", "type": "select",
                "options": [
                    {"value": "", "label": "Select"},
                    {"value": "0", "label": "No"},
                    {"value": "1", "label": "Yes"},
                ],
            },
            {
                "id": "diabetes", "label": "Diabetes", "type": "select",
                "options": [
                    {"value": "", "label": "Select"},
                    {"value": "0", "label": "No"},
                    {"value": "1", "label": "Yes"},
                ],
            },
        ],
    },
    {
        "name": "Clinical Measurements",
        "icon": "activity",
        "fields": [
            {
                "id": "totChol", "label": "Total Cholesterol", "type": "number",
                "min": 100, "max": 600, "step": 1, "placeholder": "e.g., 240",
                "unit": "mg/dL",
            },
            {
                "id": "sysBP", "label": "Systolic Blood Pressure", "type": "number",
                "min": 80, "max": 300, "step": 0.5, "placeholder": "e.g., 130",
                "unit": "mmHg",
            },
            {
                "id": "diaBP", "label": "Diastolic Blood Pressure", "type": "number",
                "min": 40, "max": 150, "step": 0.5, "placeholder": "e.g., 85",
                "unit": "mmHg",
            },
            {
                "id": "BMI", "label": "Body Mass Index", "type": "number",
                "min": 15, "max": 60, "step": 0.01, "placeholder": "e.g., 26.5",
                "unit": "kg/m²",
            },
            {
                "id": "heartRate", "label": "Resting Heart Rate", "type": "number",
                "min": 40, "max": 200, "step": 1, "placeholder": "e.g., 75",
                "unit": "bpm",
            },
            {
                "id": "glucose", "label": "Glucose Level", "type": "number",
                "min": 40, "max": 400, "step": 1, "placeholder": "e.g., 85",
                "unit": "mg/dL",
            },
        ],
    },
]

# Available analysis plots
ANALYSIS_PLOTS = [
    {"file": "roc_curves.png", "title": "ROC Curves", "desc": "Receiver Operating Characteristic curves comparing all models' discrimination ability."},
    {"file": "model_comparison.png", "title": "Model Comparison", "desc": "Side-by-side performance metrics across all evaluated models."},
    {"file": "confusion_matrix.png", "title": "Confusion Matrix", "desc": "Prediction accuracy breakdown showing true/false positives and negatives."},
    {"file": "correlation_heatmap.png", "title": "Correlation Heatmap", "desc": "Feature correlations revealing relationships between clinical variables."},
    {"file": "class_distribution.png", "title": "Class Distribution", "desc": "Distribution of heart disease cases vs healthy patients in the dataset."},
    {"file": "feature_distributions.png", "title": "Feature Distributions", "desc": "Statistical distributions of all clinical and demographic features."},
]


# ============================================================
# Routes
# ============================================================
@app.route("/")
def index():
    """Serve the main single-page application."""
    return render_template(
        "index.html",
        metadata=metadata,
        feature_groups=FEATURE_GROUPS,
        plots=ANALYSIS_PLOTS,
    )


@app.route("/api/predict", methods=["POST"])
def api_predict():
    """Accept patient data and return heart disease prediction."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided."}), 400

        # Validate and convert all features
        patient_data = {}
        for feature in feature_names:
            if feature not in data or data[feature] == "" or data[feature] is None:
                return jsonify({"error": f"Missing required field: {feature}"}), 400
            try:
                patient_data[feature] = float(data[feature])
            except (ValueError, TypeError):
                return jsonify({"error": f"Invalid value for {feature}."}), 400

        # Call existing prediction function (no retraining)
        result = predict_heart_disease(patient_data, model, feature_names)

        # Add risk level classification
        prob = result["probability"]
        if prob < 0.3:
            result["risk_level"] = "Low"
            result["risk_color"] = "sage"
        elif prob < 0.6:
            result["risk_level"] = "Moderate"
            result["risk_color"] = "gold"
        else:
            result["risk_level"] = "High"
            result["risk_color"] = "coral"

        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/model-info")
def api_model_info():
    """Return model metadata and performance metrics."""
    return jsonify({
        "model_name": metadata.get("model_name", "Unknown"),
        "accuracy": round(metadata.get("accuracy", 0), 4),
        "precision": round(metadata.get("precision", 0), 4),
        "recall": round(metadata.get("recall", 0), 4),
        "f1_score": round(metadata.get("f1_score", 0), 4),
        "roc_auc": round(metadata.get("roc_auc", 0), 4),
        "feature_count": len(feature_names),
        "features": feature_names,
    })


@app.route("/plots/<path:filename>")
def serve_plot(filename):
    """Serve training analysis plots."""
    return send_from_directory(PLOTS_DIR, filename)


# ============================================================
# Entry Point
# ============================================================
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, host="0.0.0.0", port=port)
