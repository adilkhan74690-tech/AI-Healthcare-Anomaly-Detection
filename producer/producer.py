try:
    from kafka import KafkaProducer
    KAFKA_AVAILABLE = True
except ImportError:
    KAFKA_AVAILABLE = False

import json
import time
import random
import numpy as np
from datetime import datetime
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.config import KAFKA_BOOTSTRAP_SERVERS, KAFKA_TOPIC_VITALS
from utils.helpers import logger

class PatientDataGenerator:
    def __init__(self):
        self.patients = self._create_patients()
        self.states = {}
        
    def _create_patients(self):
        patients = []
        for i in range(1, 6):
            patients.append({
                'patient_id': f'PAT{i:05d}',
                'name': f'Patient {i}',
                'age': random.randint(40, 80),
                'gender': random.choice(['M', 'F']),
                'condition': random.choice(['Hypertension', 'Diabetes', 'Heart Disease', 'Healthy'])
            })
        return patients
    
    def generate_vital_signs(self, patient_id):
        if patient_id not in self.states:
            self.states[patient_id] = {
                'heart_rate': random.randint(60, 100),
                'spo2': random.uniform(95, 99),
                'temperature': random.uniform(98, 98.6),
                'bp_systolic': random.randint(110, 130),
                'bp_diastolic': random.randint(70, 85),
                'respiratory_rate': random.randint(14, 18)
            }
        
        state = self.states[patient_id]
        
        vitals = {
            'patient_id': patient_id,
            'timestamp': datetime.now().isoformat(),
            'heart_rate': float(np.clip(state['heart_rate'] + np.random.normal(0, 2), 40, 150)),
            'spo2': float(np.clip(state['spo2'] + np.random.normal(0, 0.3), 85, 100)),
            'temperature': float(np.clip(state['temperature'] + np.random.normal(0, 0.1), 95, 104)),
            'bp_systolic': float(np.clip(state['bp_systolic'] + np.random.normal(0, 3), 80, 180)),
            'bp_diastolic': float(np.clip(state['bp_diastolic'] + np.random.normal(0, 2), 50, 120)),
            'respiratory_rate': float(np.clip(state['respiratory_rate'] + np.random.normal(0, 0.5), 10, 30))
        }
        
        state['heart_rate'] = vitals['heart_rate']
        state['spo2'] = vitals['spo2']
        state['temperature'] = vitals['temperature']
        state['bp_systolic'] = vitals['bp_systolic']
        state['bp_diastolic'] = vitals['bp_diastolic']
        state['respiratory_rate'] = vitals['respiratory_rate']
        
        if random.random() < 0.05:
            anomaly = random.choice(['high_hr', 'low_spo2', 'high_temp', 'high_bp'])
            if anomaly == 'high_hr':
                vitals['heart_rate'] = random.uniform(140, 180)
            elif anomaly == 'low_spo2':
                vitals['spo2'] = random.uniform(80, 88)
            elif anomaly == 'high_temp':
                vitals['temperature'] = random.uniform(103, 105)
            elif anomaly == 'high_bp':
                vitals['bp_systolic'] = random.uniform(160, 200)
        
        return vitals

def main():
    try:
        if not KAFKA_AVAILABLE:
            logger.warning("Kafka not available - demo mode")
            run_demo_mode()
            return
        
        producer = KafkaProducer(
            bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
            value_serializer=lambda v: json.dumps(v).encode('utf-8'),
            acks='all',
            retries=3
        )
        
        generator = PatientDataGenerator()
        logger.info(f"Connected to Kafka at {KAFKA_BOOTSTRAP_SERVERS}")
        
        count = 0
        while True:
            for patient in generator.patients:
                vitals = generator.generate_vital_signs(patient['patient_id'])
                producer.send(KAFKA_TOPIC_VITALS, value=vitals)
                count += 1
                logger.info(f"[{count}] {vitals['patient_id']}: HR={vitals['heart_rate']:.0f} SpO2={vitals['spo2']:.1f}%")
            
            time.sleep(5)
    
    except KeyboardInterrupt:
        logger.info("Producer stopped")
    except Exception as e:
        logger.error(f"Error: {e}")
    finally:
        if 'producer' in locals():
            producer.close()

def run_demo_mode():
    generator = PatientDataGenerator()
    count = 0
    
    try:
        with open('vitals_data.jsonl', 'a') as f:
            while True:
                for patient in generator.patients:
                    vitals = generator.generate_vital_signs(patient['patient_id'])
                    f.write(json.dumps(vitals) + '\n')
                    f.flush()
                    count += 1
                    logger.info(f"[{count}] {vitals['patient_id']}: HR={vitals['heart_rate']:.0f} SpO2={vitals['spo2']:.1f}%")
                
                time.sleep(5)
    
    except KeyboardInterrupt:
        logger.info(f"Generated {count} records")

if __name__ == "__main__":
    main()
