"""
Flask Backend API for Healthcare Anomaly Detection Platform
"""
import sys
import os
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import json

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.config import (
    DATABASE_URL, FLASK_HOST, FLASK_PORT, FLASK_DEBUG, SECRET_KEY
)
from database.models import init_db, Patient, VitalSigns, AnomalyAlert
from utils.helpers import logger

# Initialize Flask app
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
app.config['SECRET_KEY'] = SECRET_KEY
CORS(app)

# Initialize database
engine, Session = init_db()

# ======================== HTML DASHBOARD ========================

DASHBOARD_HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>Anomaly Detection System</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; padding: 20px; }
        header { background: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
        h1 { color: #333; margin-bottom: 5px; }
        .status { color: #666; font-size: 14px; }
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin-bottom: 20px; }
        .card { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
        .card h3 { color: #333; font-size: 14px; text-transform: uppercase; margin-bottom: 10px; opacity: 0.7; }
        .card .value { font-size: 32px; font-weight: bold; color: #2563eb; }
        .table-card { grid-column: 1 / -1; }
        table { width: 100%; border-collapse: collapse; }
        th { text-align: left; padding: 12px; border-bottom: 2px solid #f0f0f0; font-size: 12px; font-weight: 600; text-transform: uppercase; opacity: 0.7; }
        td { padding: 12px; border-bottom: 1px solid #f0f0f0; }
        tr:hover { background: #fafafa; }
        .badge { display: inline-block; padding: 4px 8px; border-radius: 4px; font-size: 12px; font-weight: 500; }
        .badge.critical { background: #fee2e2; color: #991b1b; }
        .badge.warning { background: #fef3c7; color: #92400e; }
        .badge.caution { background: #fcd34d; color: #78350f; }
        .badge.normal { background: #dcfce7; color: #15803d; }
        .error { color: #dc2626; }
        .loading { color: #999; }
        .endpoint { background: #f9fafb; padding: 10px; border-radius: 4px; margin: 8px 0; font-family: monospace; font-size: 12px; }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>Healthcare Anomaly Detection</h1>
            <p class="status">Real-time monitoring system | Last updated: <span id="time">--:--:--</span></p>
        </header>

        <div class="grid">
            <div class="card">
                <h3>Total Patients</h3>
                <div class="value" id="patient-count">0</div>
            </div>
            <div class="card">
                <h3>Recent Vitals</h3>
                <div class="value" id="vital-count">0</div>
            </div>
            <div class="card">
                <h3>Alerts Today</h3>
                <div class="value" id="alert-count">0</div>
            </div>
            <div class="card">
                <h3>Critical Alerts</h3>
                <div class="value" id="critical-count">0</div>
            </div>
        </div>

        <div class="card table-card">
            <h3>Recent Alerts</h3>
            <table id="alerts-table">
                <thead>
                    <tr>
                        <th>Patient</th>
                        <th>Time</th>
                        <th>Severity</th>
                        <th>Score</th>
                        <th>Parameters</th>
                    </tr>
                </thead>
                <tbody id="alerts-body">
                    <tr><td colspan="5" class="loading">Loading...</td></tr>
                </tbody>
            </table>
        </div>

        <div class="card">
            <h3>API Endpoints</h3>
            <div class="endpoint">GET /api/patients</div>
            <div class="endpoint">GET /api/patients/&lt;id&gt;</div>
            <div class="endpoint">GET /api/vitals/&lt;patient_id&gt;</div>
            <div class="endpoint">GET /api/alerts/&lt;patient_id&gt;</div>
            <div class="endpoint">GET /api/stats</div>
        </div>
    </div>

    <script>
        function updateTime() {
            const now = new Date();
            document.getElementById('time').textContent = now.toLocaleTimeString();
        }

        async function loadStats() {
            try {
                const res = await fetch('/api/stats');
                const data = await res.json();
                
                document.getElementById('patient-count').textContent = data.total_patients || 0;
                document.getElementById('vital-count').textContent = data.total_vitals || 0;
                document.getElementById('alert-count').textContent = data.total_alerts || 0;
                document.getElementById('critical-count').textContent = data.critical_alerts || 0;
            } catch (e) {
                console.error('Error loading stats:', e);
            }
        }

        async function loadAlerts() {
            try {
                const res = await fetch('/api/alerts');
                const data = await res.json();
                const tbody = document.getElementById('alerts-body');
                
                if (!data.data || data.data.length === 0) {
                    tbody.innerHTML = '<tr><td colspan="5" class="loading">No alerts</td></tr>';
                    return;
                }

                tbody.innerHTML = data.data.slice(0, 10).map(alert => `
                    <tr>
                        <td>${alert.patient_id}</td>
                        <td>${new Date(alert.timestamp).toLocaleTimeString()}</td>
                        <td><span class="badge ${alert.severity?.toLowerCase() || 'normal'}">${alert.severity || 'N/A'}</span></td>
                        <td>${(alert.anomaly_score || 0).toFixed(2)}</td>
                        <td><small>${alert.affected_parameters || '-'}</small></td>
                    </tr>
                `).join('');
            } catch (e) {
                console.error('Error loading alerts:', e);
                document.getElementById('alerts-body').innerHTML = '<tr><td colspan="5" class="error">Error loading alerts</td></tr>';
            }
        }

        updateTime();
        loadStats();
        loadAlerts();

        setInterval(updateTime, 1000);
        setInterval(loadStats, 5000);
        setInterval(loadAlerts, 5000);
    </script>
</body>
</html>
'''

@app.route('/')
def dashboard():
    """Serve HTML dashboard"""
    return render_template_string(DASHBOARD_HTML)

# ======================== PATIENT ENDPOINTS ========================

@app.route('/api/patients', methods=['GET'])
def get_patients():
    """Get all patients"""
    try:
        session = Session()
        patients = session.query(Patient).filter_by(is_active=True).all()
        session.close()
        
        return jsonify({
            'success': True,
            'count': len(patients),
            'data': [p.to_dict() for p in patients]
        }), 200
    except Exception as e:
        logger.error(f"Error fetching patients: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/patients/<patient_id>', methods=['GET'])
def get_patient(patient_id):
    """Get specific patient"""
    try:
        session = Session()
        patient = session.query(Patient).filter_by(patient_id=patient_id).first()
        session.close()
        
        if not patient:
            return jsonify({'success': False, 'error': 'Patient not found'}), 404
        
        return jsonify({'success': True, 'data': patient.to_dict()}), 200
    except Exception as e:
        logger.error(f"Error fetching patient: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/patients', methods=['POST'])
def create_patient():
    """Create new patient"""
    try:
        data = request.json
        
        session = Session()
        patient = Patient(
            patient_id=data.get('patient_id'),
            first_name=data.get('first_name'),
            last_name=data.get('last_name'),
            age=data.get('age'),
            gender=data.get('gender'),
            medical_conditions=data.get('medical_conditions'),
            contact_email=data.get('contact_email')
        )
        session.add(patient)
        session.commit()
        session.close()
        
        return jsonify({'success': True, 'data': patient.to_dict()}), 201
    except Exception as e:
        logger.error(f"Error creating patient: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ======================== VITAL SIGNS ENDPOINTS ========================

@app.route('/api/vitals/<patient_id>', methods=['GET'])
def get_patient_vitals(patient_id):
    """Get vital signs for a patient"""
    try:
        hours = request.args.get('hours', default=24, type=int)
        session = Session()
        
        # Get vitals from last N hours
        since = datetime.utcnow() - timedelta(hours=hours)
        vitals = session.query(VitalSigns).filter(
            VitalSigns.patient_id == patient_id,
            VitalSigns.timestamp >= since
        ).order_by(VitalSigns.timestamp.desc()).all()
        
        session.close()
        
        return jsonify({
            'success': True,
            'patient_id': patient_id,
            'count': len(vitals),
            'data': [v.to_dict() for v in vitals]
        }), 200
    except Exception as e:
        logger.error(f"Error fetching vitals: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/vitals/latest/<patient_id>', methods=['GET'])
def get_latest_vitals(patient_id):
    """Get latest vital signs"""
    try:
        session = Session()
        latest = session.query(VitalSigns).filter_by(patient_id=patient_id).order_by(
            VitalSigns.timestamp.desc()
        ).first()
        session.close()
        
        if not latest:
            return jsonify({'success': False, 'error': 'No vitals found'}), 404
        
        return jsonify({'success': True, 'data': latest.to_dict()}), 200
    except Exception as e:
        logger.error(f"Error fetching latest vitals: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ======================== ANOMALY ALERT ENDPOINTS ========================

@app.route('/api/alerts/<patient_id>', methods=['GET'])
def get_patient_alerts(patient_id):
    """Get anomaly alerts for a patient"""
    try:
        days = request.args.get('days', default=7, type=int)
        session = Session()
        
        # Get alerts from last N days
        since = datetime.utcnow() - timedelta(days=days)
        alerts = session.query(AnomalyAlert).filter(
            AnomalyAlert.patient_id == patient_id,
            AnomalyAlert.timestamp >= since
        ).order_by(AnomalyAlert.timestamp.desc()).all()
        
        session.close()
        
        return jsonify({
            'success': True,
            'patient_id': patient_id,
            'count': len(alerts),
            'data': [a.to_dict() for a in alerts]
        }), 200
    except Exception as e:
        logger.error(f"Error fetching alerts: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/alerts/critical', methods=['GET'])
def get_critical_alerts():
    """Get all critical alerts across all patients"""
    try:
        days = request.args.get('days', default=1, type=int)
        session = Session()
        
        since = datetime.utcnow() - timedelta(days=days)
        alerts = session.query(AnomalyAlert).filter(
            AnomalyAlert.severity.in_(['WARNING', 'CRITICAL']),
            AnomalyAlert.timestamp >= since
        ).order_by(AnomalyAlert.timestamp.desc()).all()
        
        session.close()
        
        return jsonify({
            'success': True,
            'count': len(alerts),
            'data': [a.to_dict() for a in alerts]
        }), 200
    except Exception as e:
        logger.error(f"Error fetching critical alerts: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/alerts/summary', methods=['GET'])
def get_alerts_summary():
    """Get summary of alerts by severity"""
    try:
        days = request.args.get('days', default=7, type=int)
        session = Session()
        
        since = datetime.utcnow() - timedelta(days=days)
        
        summary = {
            'NORMAL': session.query(AnomalyAlert).filter(
                AnomalyAlert.severity == 'NORMAL',
                AnomalyAlert.timestamp >= since
            ).count(),
            'CAUTION': session.query(AnomalyAlert).filter(
                AnomalyAlert.severity == 'CAUTION',
                AnomalyAlert.timestamp >= since
            ).count(),
            'WARNING': session.query(AnomalyAlert).filter(
                AnomalyAlert.severity == 'WARNING',
                AnomalyAlert.timestamp >= since
            ).count(),
            'CRITICAL': session.query(AnomalyAlert).filter(
                AnomalyAlert.severity == 'CRITICAL',
                AnomalyAlert.timestamp >= since
            ).count(),
        }
        
        session.close()
        
        return jsonify({
            'success': True,
            'days': days,
            'summary': summary,
            'total': sum(summary.values())
        }), 200
    except Exception as e:
        logger.error(f"Error fetching alert summary: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ======================== HEALTH CHECK ========================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'service': 'Healthcare Anomaly Detection API'
    }), 200

# ======================== ERROR HANDLERS ========================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'success': False, 'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors"""
    logger.error(f"Server error: {error}")
    return jsonify({'success': False, 'error': 'Internal server error'}), 500

# ======================== GENERAL ALERTS ENDPOINT ========================

@app.route('/api/alerts', methods=['GET'])
def get_all_alerts():
    """Get recent alerts across all patients"""
    try:
        limit = request.args.get('limit', default=50, type=int)
        session = Session()
        
        alerts = session.query(AnomalyAlert).order_by(
            AnomalyAlert.timestamp.desc()
        ).limit(limit).all()
        
        session.close()
        
        return jsonify({
            'success': True,
            'count': len(alerts),
            'data': [{
                'id': a.id,
                'patient_id': a.patient_id,
                'timestamp': a.timestamp.isoformat() if a.timestamp else None,
                'anomaly_score': a.anomaly_score,
                'severity': a.severity,
                'affected_parameters': a.affected_parameters,
                'explanation': a.explanation
            } for a in alerts]
        }), 200
    except Exception as e:
        logger.error(f"Error fetching alerts: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ======================== UTILITIES ========================

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get platform statistics"""
    try:
        session = Session()
        
        total_patients = session.query(Patient).filter_by(is_active=True).count()
        total_vitals = session.query(VitalSigns).count()
        total_alerts = session.query(AnomalyAlert).count()
        critical_alerts = session.query(AnomalyAlert).filter_by(severity='CRITICAL').count()
        
        session.close()
        
        return jsonify({
            'success': True,
            'total_patients': total_patients,
            'total_vitals': total_vitals,
            'total_alerts': total_alerts,
            'critical_alerts': critical_alerts,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Error fetching stats: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

def main():
    """Run Flask app"""
    logger.info(f"🚀 Starting Flask API server on {FLASK_HOST}:{FLASK_PORT}")
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=FLASK_DEBUG)

if __name__ == '__main__':
    main()
