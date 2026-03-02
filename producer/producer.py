from kafka import KafkaProducer
import json
import time
import random
from datetime import datetime

producer = KafkaProducer(
    bootstrap_servers='localhost:9092',
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

topic = "patient_vitals"

print("Producer started...")

while True:
    data = {
        "timestamp": str(datetime.now()),
        "heart_rate": random.randint(60, 140),
        "spo2": random.uniform(85, 100),
        "temperature": random.uniform(95, 104),
        "blood_pressure": random.uniform(80, 180)
    }

    producer.send(topic, value=data)
    print("Sent:", data)

    time.sleep(2)