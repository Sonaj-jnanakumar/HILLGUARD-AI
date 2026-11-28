HILLGUARD AI - LOCAL PROJECT PACKAGE
====================================

1. Install Python 3.10 or newer.
2. Extract this ZIP to a folder.
3. Open the extracted HILLGUARD_AI folder in VS Code.
4. Open Terminal in VS Code and run:

   python -m venv venv
   .\venv\Scripts\activate
   pip install -r requirements.txt
   python app.py

5. Open this address in your browser:
   http://127.0.0.1:5000

API endpoints:
  /api/health
  /api/villages
  /api/dashboard
  /api/simulate       (POST)
  /api/alerts
  /api/history

Project structure:
  app.py
  database.py
  predictor.py
  requirements.txt
  templates/index.html
  static/css/style.css
  static/js/app.js
  hillguard.db is created automatically on first run.

IMPORTANT:
This is a demonstration prototype. It uses simulated sensor readings and
weighted rule-based risk scores. It is not a trained ML model, a validated
forecasting system, or an official emergency warning service.
