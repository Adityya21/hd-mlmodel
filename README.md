<<<<<<< HEAD
# CardioInsight — Heart Disease Prediction Web App

A modern, AI-powered healthcare web application that predicts the 10-year risk of coronary heart disease (CHD). This project features a premium UI built with Tailwind CSS, integrated with a machine learning backend trained on the Framingham Heart Study dataset.

## Features

- **Premium UI**: Clean, minimal, and responsive interface inspired by modern SaaS applications.
- **Instant Risk Assessment**: Enter 15 clinical parameters to get an immediate probability score.
- **Data Transparency**: View model performance metrics and embedded data visualizations directly on the site.
- **Privacy-First**: No data is stored; all inputs are processed entirely in memory and discarded.

## Tech Stack

### Frontend
- HTML5 / Vanilla JavaScript
- Tailwind CSS (via CDN) with a custom healthcare color palette
- Chart.js for data visualization
- Lucide Icons

### Backend
- **Framework**: Flask
- **Machine Learning**: Scikit-Learn pipeline (Logistic Regression), Joblib
- **Data Processing**: Pandas, Numpy, Imbalanced-Learn

## Deployment

This application is ready for deployment on platforms like Render or Heroku.

### Prerequisites
- Python 3.8+

### Local Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd "Heart Disease Model"
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Train the model (Optional, best_model is already provided)**
   If you want to re-train the model or regenerate the plots:
   ```bash
   python ss_10_heartdisease.py
   ```

4. **Start the web application**
   ```bash
   python app.py
   ```
   The application will be available at `http://127.0.0.1:5000`

### Render Deployment Instructions

1. Connect your GitHub repository to Render.
2. Select **New Web Service**.
3. **Build Command**: `pip install -r requirements.txt`
4. **Start Command**: `gunicorn app:app`
5. Click **Create Web Service**.

## About the Model

The predictive model is a hyperparameter-tuned `Logistic Regression` pipeline. It was chosen after evaluating 7 different algorithms because it achieved the highest ROC-AUC score while maintaining the best recall — a critical metric for medical screening to ensure positive cases are not missed.

- **Dataset**: Framingham Heart Study (4,240 records, 15 features)
- **Class Imbalance**: Handled using RandomOverSampler.
- **Missing Values**: Handled via SimpleImputer.

## Project Structure
```
CardioInsight/
├── app.py                      # Flask web server and API endpoints
├── ss_10_heartdisease.py       # ML training pipeline (generates models/ & plots/)
├── predict.py                  # Standalone prediction logic used by Flask
├── Procfile                    # Render deployment configuration
├── requirements.txt            # Python dependencies
├── models/                     # Saved model artifacts (.joblib)
├── plots/                      # Generated ML visualizations
├── static/                     # Frontend assets
│   ├── css/style.css
│   └── js/app.js
└── templates/                  # HTML templates
    └── index.html
```

## Disclaimer
This project is an educational and research tool. It provides a statistical probability based on historical data, not a clinical diagnosis. Always consult with a qualified healthcare professional for medical advice.
