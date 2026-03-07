"""
Database models for storing patient data, vital signs, and anomaly alerts
"""
from datetime import datetime
from sqlalchemy import Column, String, Float, DateTime, Boolean, Integer, Text, create_engine, Enum
from sqlalchemy.orm import declarative_base, sessionmaker
from config.config import DATABASE_URL
import enum

Base = declarative_base()

class Patient(Base):
    """Patient information model"""
    __tablename__ = 'patients'
    
    patient_id = Column(String(50), primary_key=True)
    first_name = Column(String(100))
    last_name = Column(String(100))
    age = Column(Integer)
    gender = Column(String(10))
    medical_conditions = Column(Text)
    contact_email = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    def to_dict(self):
        return {
            'patient_id': self.patient_id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'age': self.age,
            'gender': self.gender,
            'medical_conditions': self.medical_conditions,
            'contact_email': self.contact_email
        }

class VitalSigns(Base):
    """Vital signs measurements"""
    __tablename__ = 'vital_signs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String(50))
    timestamp = Column(DateTime, default=datetime.utcnow)
    heart_rate = Column(Float)
    spo2 = Column(Float)
    temperature = Column(Float)
    blood_pressure_systolic = Column(Float)
    blood_pressure_diastolic = Column(Float)
    respiratory_rate = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'heart_rate': self.heart_rate,
            'spo2': self.spo2,
            'temperature': self.temperature,
            'blood_pressure_systolic': self.blood_pressure_systolic,
            'blood_pressure_diastolic': self.blood_pressure_diastolic,
            'respiratory_rate': self.respiratory_rate,
        }

class AnomalyAlert(Base):
    """Anomaly detection alerts"""
    __tablename__ = 'anomaly_alerts'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String(50))
    vital_signs_id = Column(Integer)
    timestamp = Column(DateTime, default=datetime.utcnow)
    anomaly_score = Column(Float)
    severity = Column(String(20))  # NORMAL, CAUTION, WARNING, CRITICAL
    affected_parameters = Column(Text)  # JSON string
    explanation = Column(Text)  # JSON string
    alert_sent = Column(Boolean, default=False)
    alert_sent_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        import json
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'anomaly_score': self.anomaly_score,
            'severity': self.severity,
            'affected_parameters': json.loads(self.affected_parameters) if self.affected_parameters else [],
            'explanation': json.loads(self.explanation) if self.explanation else {},
            'alert_sent': self.alert_sent,
        }

class ProcessedVital(Base):
    """Processed and normalized vital signs for ML"""
    __tablename__ = 'processed_vitals'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String(50))
    timestamp = Column(DateTime, default=datetime.utcnow)
    normalized_heart_rate = Column(Float)
    normalized_spo2 = Column(Float)
    normalized_temperature = Column(Float)
    normalized_bp_systolic = Column(Float)
    normalized_bp_diastolic = Column(Float)
    normalized_respiratory_rate = Column(Float)
    feature_vector = Column(Text)  # JSON string
    created_at = Column(DateTime, default=datetime.utcnow)

# Database initialization
def init_db():
    """Initialize database connection and create tables"""
    engine = create_engine(DATABASE_URL)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    return engine, Session

def get_session():
    """Get a database session"""
    engine, Session = init_db()
    return Session()
