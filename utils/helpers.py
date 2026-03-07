import json
import logging
from datetime import datetime
from loguru import logger

logger.add('logs/app.log', rotation="500 MB")

def serialize_datetime(obj):
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"Not serializable: {type(obj)}")

def parse_vital_signs(data):
    required = ['heart_rate', 'spo2', 'temperature', 'bp_systolic', 'bp_diastolic', 'respiratory_rate']
    
    parsed = {}
    for field in required:
        value = data.get(field)
        if value is None:
            raise ValueError(f"Missing: {field}")
        try:
            parsed[field] = float(value)
        except (ValueError, TypeError):
            raise ValueError(f"Invalid {field}: {value}")
    
    return parsed

def calculate_severity(score):
    if score < 0.3:
        return "NORMAL", "Green"
    elif score < 0.6:
        return "CAUTION", "Yellow"
    elif score < 0.8:
        return "WARNING", "Orange"
    else:
        return "CRITICAL", "Red"

# alias for legacy consumer naming
calculate_severity_score = calculate_severity

def get_anomalies(data, thresholds):
    result = []
    for param, value in data.items():
        if param in thresholds:
            min_v, max_v = thresholds[param]['min'], thresholds[param]['max']
            if value < min_v or value > max_v:
                result.append({
                    'param': param,
                    'value': value,
                    'range': f"{min_v}-{max_v}",
                    'status': 'HIGH' if value > max_v else 'LOW'
                })
    return result

# backward compatibility alias
get_affected_parameters = get_anomalies

# simple explainer placeholder
def AnomalyExplainer(score, params):
    """Return textual explanation for an anomaly."""
    parts = [f"{p['param']} {p['status']} ({p['value']})" for p in params]
    return f"Score={score:.2f}. " + ", ".join(parts)

