"""
Kafka Consumer for Healthcare Vital Signs
Receives vital signs, detects anomalies using ML, and sends alerts
"""
import sys
import os
import json
import time
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# Kafka may not be installed in demo environments
try:
    from kafka import KafkaConsumer
    from kafka.errors import NoBrokersAvailable
    KAFKA_AVAILABLE = True
except ImportError:
    KafkaConsumer = None
    NoBrokersAvailable = Exception
    KAFKA_AVAILABLE = False

from config.config import KAFKA_BOOTSTRAP_SERVERS, KAFKA_TOPIC_VITALS, ANOMALY_THRESHOLD, ALERT_THRESHOLDS
from database.models import init_db, VitalSigns, AnomalyAlert
from models.anomaly_model import create_default_model, AnomalyDetectionModel
from alerts.email_alerts import get_alert_manager
from utils.helpers import logger, get_affected_parameters, calculate_severity_score, AnomalyExplainer
import numpy as np

class AnomalyDetectionConsumer:
    """Consumer for anomaly detection in real-time"""
    
    def __init__(self):
        """Initialize consumer with ML model and database"""
        self.model = self._load_or_create_model()
        self.engine, self.Session = init_db()
        self.alert_manager = get_alert_manager()
        self.patient_email_cache = {}
        
    def _load_or_create_model(self):
        """Load existing model or create a new one"""
        try:
            model = AnomalyDetectionModel.load('./models/anomaly_model.pkl')
            logger.info("✅ Loaded pre-trained anomaly detection model")
            return model
        except FileNotFoundError:
            logger.info("📊 Creating new anomaly detection model...")
            # Generate synthetic training data
            np.random.seed(42)
            n_samples = 1000
            training_data = np.random.normal(
                loc=[70, 97, 98.6, 120, 80, 16],
                scale=[10, 2, 0.5, 10, 8, 2],
                size=(n_samples, 6)
            )
            
            model = create_default_model(training_data)
            model.save('./models/anomaly_model.pkl')
            logger.info("✅ Created and saved new model")
            return model
    
    def get_patient_email(self, patient_id):
        """Get patient email from database (with caching)"""
        if patient_id in self.patient_email_cache:
            return self.patient_email_cache[patient_id]
        
        # For demo, generate email based on patient ID
        # In production, fetch from database
        email = f"patient.{patient_id.lower()}@example.com"
        self.patient_email_cache[patient_id] = email
        return email
    
    def process_vital_signs(self, vital_data):
        """
        Process vital signs and detect anomalies
        
        Args:
            vital_data: Dictionary with vital signs
            
        Returns:
            Processing result
        """
        try:
            patient_id = vital_data.get('patient_id', 'UNKNOWN')
            
            # Create feature vector
            features = [
                vital_data.get('heart_rate', 0),
                vital_data.get('spo2', 0),
                vital_data.get('temperature', 0),
                vital_data.get('blood_pressure_systolic', 0),
                vital_data.get('blood_pressure_diastolic', 0),
                vital_data.get('respiratory_rate', 0),
            ]
            
            # ML-based anomaly detection
            anomaly_score = self.model.predict(features)
            
            # Rule-based detection (thresholds)
            affected_params = get_affected_parameters(
                {
                    'heart_rate': vital_data.get('heart_rate', 0),
                    'spo2': vital_data.get('spo2', 0),
                    'temperature': vital_data.get('temperature', 0),
                    'blood_pressure_systolic': vital_data.get('blood_pressure_systolic', 0),
                    'blood_pressure_diastolic': vital_data.get('blood_pressure_diastolic', 0),
                    'respiratory_rate': vital_data.get('respiratory_rate', 0),
                },
                ALERT_THRESHOLDS
            )
            
            # Determine severity
            severity, color = calculate_severity_score(anomaly_score)
            
            # Store vital signs
            session = self.Session()
            vital_record = VitalSigns(
                patient_id=patient_id,
                timestamp=datetime.fromisoformat(vital_data.get('timestamp', datetime.now().isoformat())),
                heart_rate=vital_data.get('heart_rate', 0),
                spo2=vital_data.get('spo2', 0),
                temperature=vital_data.get('temperature', 0),
                blood_pressure_systolic=vital_data.get('blood_pressure_systolic', 0),
                blood_pressure_diastolic=vital_data.get('blood_pressure_diastolic', 0),
                respiratory_rate=vital_data.get('respiratory_rate', 0),
            )
            session.add(vital_record)
            session.commit()
            
            # Store alert if anomaly detected
            alert_record = None
            if anomaly_score > ANOMALY_THRESHOLD or len(affected_params) > 0:
                explanation = AnomalyExplainer.explain_anomaly(vital_data, anomaly_score)
                
                alert_record = AnomalyAlert(
                    patient_id=patient_id,
                    vital_signs_id=vital_record.id,
                    timestamp=vital_record.timestamp,
                    anomaly_score=anomaly_score,
                    severity=severity,
                    affected_parameters=json.dumps(affected_params),
                    explanation=json.dumps(explanation),
                )
                session.add(alert_record)
                session.commit()
                
                # Send email alert for critical cases
                if anomaly_score > ANOMALY_THRESHOLD:
                    patient_email = self.get_patient_email(patient_id)
                    alert_data = {
                        'severity': severity,
                        'anomaly_score': anomaly_score,
                        'timestamp': vital_data.get('timestamp', datetime.now().isoformat()),
                        'affected_parameters': affected_params
                    }
                    self.alert_manager.send_alert(patient_email, patient_id, alert_data)
                    alert_record.alert_sent = True
                    alert_record.alert_sent_at = datetime.now()
                    session.commit()
            
            session.close()
            
            return {
                'patient_id': patient_id,
                'anomaly_score': anomaly_score,
                'severity': severity,
                'is_anomaly': anomaly_score > ANOMALY_THRESHOLD,
                'affected_parameters': affected_params,
                'alert_sent': alert_record and alert_record.alert_sent if alert_record else False,
                'timestamp': vital_data.get('timestamp')
            }
            
        except Exception as e:
            logger.error(f"Error processing vital signs: {e}")
            return None

def main():
    """Main consumer loop"""
    if not KAFKA_AVAILABLE:
        logger.warning("Kafka not available; consumer will run in offline demo mode and exit.")
        return
    try:
        # attempt to connect to Kafka
        consumer = KafkaConsumer(
            KAFKA_TOPIC_VITALS,
            bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
            auto_offset_reset='latest',
            enable_auto_commit=True,
            group_id='anomaly_detection_group',
            value_deserializer=lambda m: json.loads(m.decode('utf-8'))
        )
        
        detector = AnomalyDetectionConsumer()
        logger.info(f"✅ Consumer connected to Kafka at {KAFKA_BOOTSTRAP_SERVERS}")
        logger.info(f"📥 Listening to topic: {KAFKA_TOPIC_VITALS}\n")
        logger.info("🚀 Starting anomaly detection...\n")
        
        message_count = 0
        
        for message in consumer:
            try:
                vital_data = message.value
                message_count += 1
                
                # Process vital signs
                result = detector.process_vital_signs(vital_data)
                
                if result:
                    # Format output
                    patient_id = result['patient_id']
                    score = result['anomaly_score']
                    severity = result['severity']
                    is_anomaly = result['is_anomaly']
                    
                    # Color coding
                    color_map = {
                        'NORMAL': '✅',
                        'CAUTION': '⚠️',
                        'WARNING': '🟠',
                        'CRITICAL': '🚨'
                    }
                    icon = color_map.get(severity, '❓')
                    
                    logger.info(f"\n[{message_count}] {icon} {patient_id}")
                    logger.info(f"   Anomaly Score: {score:.1%} | Severity: {severity}")
                    logger.info(f"   HR={vital_data.get('heart_rate', 0):.0f} "
                               f"SpO2={vital_data.get('spo2', 0):.1f}% "
                               f"Temp={vital_data.get('temperature', 0):.1f}°F "
                               f"BP={vital_data.get('blood_pressure_systolic', 0):.0f}/{vital_data.get('blood_pressure_diastolic', 0):.0f}")
                    
                    if is_anomaly:
                        logger.info(f"   🔴 ANOMALY DETECTED - Affected Parameters: {len(result['affected_parameters'])}")
                        if result['alert_sent']:
                            logger.info(f"   📧 Alert email sent")
            
            except Exception as e:
                logger.error(f"Error processing message: {e}")
    
    except NoBrokersAvailable as e:
        logger.error(f"Kafka broker not available: {e}")
    except KeyboardInterrupt:
        logger.info("\n📴 Consumer stopped by user")
    except Exception as e:
        logger.error(f"Consumer error: {e}")
    finally:
        if 'consumer' in locals():
            consumer.close()
            logger.info("Consumer connection closed")

if __name__ == "__main__":
    main()