from kafka import KafkaConsumer
import json

def detect_anomaly(data):
    severity = "NORMAL"

    if data.get('heart_rate', 0) > 120:
        severity = "HIGH HEART RATE"
    elif data.get('heart_rate', 0) < 50:
        severity = "LOW HEART RATE"
    elif data.get('spo2', 100) < 90:      # ✅ FIXED HERE
        severity = "LOW OXYGEN"
    elif data.get('temperature', 0) > 101:
        severity = "HIGH TEMPERATURE"
    elif data.get('blood_pressure', 0) > 150:
        severity = "HIGH BLOOD PRESSURE"

    return severity


consumer = KafkaConsumer(
    'patient_vitals',
    bootstrap_servers='localhost:9092',
    auto_offset_reset='earliest',
    enable_auto_commit=True,
    value_deserializer=lambda m: json.loads(m.decode('utf-8'))
)

print("🔥 Consumer started...\n")

for message in consumer:
    data = message.value
    status = detect_anomaly(data)

    print("====================================")
    print("Received Data:")
    print(data)
    print("🚨 Status:", status)
    print("====================================\n")