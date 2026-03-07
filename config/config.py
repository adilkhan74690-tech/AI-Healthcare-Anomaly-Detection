"""
Configuration settings for the AI-Based Anomaly Detection Platform
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Kafka Configuration
KAFKA_BOOTSTRAP_SERVERS = os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'localhost:9092')
KAFKA_TOPIC_VITALS = 'patient_vitals'
KAFKA_TOPIC_ALERTS = 'anomaly_alerts'
KAFKA_TOPIC_PROCESSED = 'processed_vitals'

# Database Configuration
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///healthcare_anomaly.db')
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
DATABASE_NAME = 'healthcare_anomaly'

# Flask Configuration
FLASK_HOST = os.getenv('FLASK_HOST', '0.0.0.0')
FLASK_PORT = int(os.getenv('FLASK_PORT', 5000))
FLASK_DEBUG = os.getenv('FLASK_DEBUG', False)
SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')

# Email Configuration
EMAIL_SENDER = os.getenv('EMAIL_SENDER', 'healthcare-alerts@example.com')
EMAIL_PASSWORD = os.getenv('EMAIL_PASSWORD', '')
SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', 587))

# ML Model Configuration
MODEL_PATH = os.getenv('MODEL_PATH', './models/anomaly_model.pkl')
SCALER_PATH = os.getenv('SCALER_PATH', './models/scaler.pkl')
ANOMALY_THRESHOLD = float(os.getenv('ANOMALY_THRESHOLD', 0.7))

# Alerting Thresholds
ALERT_THRESHOLDS = {
    'heart_rate': {'min': 50, 'max': 120},
    'spo2': {'min': 90, 'max': 100},
    'temperature': {'min': 95, 'max': 101},
    'blood_pressure_systolic': {'min': 90, 'max': 150},
    'blood_pressure_diastolic': {'min': 60, 'max': 100},
    'respiratory_rate': {'min': 12, 'max': 20},
}

# Features
VITAL_FEATURES = ['heart_rate', 'spo2', 'temperature', 'blood_pressure_systolic', 
                  'blood_pressure_diastolic', 'respiratory_rate']

# Logging
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = os.getenv('LOG_FILE', './logs/app.log')

# Dashboard
DASH_HOST = os.getenv('DASH_HOST', '0.0.0.0')
DASH_PORT = int(os.getenv('DASH_PORT', 8050))
