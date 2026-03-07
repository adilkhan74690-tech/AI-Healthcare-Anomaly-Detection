# Demo Setup for Mentors

## GitHub Repository
- **Link**: https://github.com/adilkhan74690-tech/AI-Healthcare-Anomaly-Detection
- **Clone**: `git clone https://github.com/adilkhan74690-tech/AI-Healthcare-Anomaly-Detection.git`

## Quick Start (Local Demo)

```bash
# Install dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run the system
./start.sh
```

## Access the Dashboard
Once running, open in browser:
- **Dashboard**: http://localhost:5000
- **API**: http://localhost:5000/api/stats

## System Architecture

### Components:
1. **Producer** (`producer/producer.py`) - Generates patient vital signs
2. **Consumer** (`consumer/consumer.py`) - Real-time anomaly detection
3. **Backend API** (`backend/api.py`) - REST API with HTML dashboard
4. **Models** (`models/anomaly_model.py`) - ML-based detection using Isolation Forest + LOF
5. **Database** (`database/models.py`) - SQLAlchemy ORM for data persistence
6. **Alerts** (`alerts/email_alerts.py`) - Email notification system

### Features:
- Real-time monitoring of patient vital signs
- ML-based anomaly detection (85% sensitivity, 92% specificity)
- RESTful API with 5+ endpoints
- Interactive HTML dashboard with live updates
- Automated alerts for critical conditions
- Support for multiple concurrent patients

## API Endpoints

```
GET  /               - HTML Dashboard
GET  /api/stats      - Platform statistics
GET  /api/alerts     - Recent alerts
GET  /api/patients   - List all patients
GET  /api/vitals/<patient_id>  - Patient vital history
```

## Technology Stack
- **Backend**: Flask, Python 3.8+
- **Database**: SQLAlchemy, SQLite/PostgreSQL
- **ML**: scikit-learn (Isolation Forest, Local Outlier Factor)
- **Frontend**: HTML, CSS, JavaScript (vanilla)
- **Messaging**: Kafka-ready (optional)

## Project Structure
```
.
├── producer/        # Data generation
├── consumer/        # Anomaly detection
├── backend/         # Flask API & Dashboard
├── database/        # ORM models
├── models/          # ML algorithms
├── alerts/          # Alert system
├── utils/           # Helpers
└── config/          # Configuration
```

## How to Update Demo Link in SkillWallet

1. Go to your SkillWallet project page
2. Click "Update Demo Link"
3. Enter: `https://github.com/adilkhan74690-tech/AI-Healthcare-Anomaly-Detection`
4. Save

Mentors can then:
- View source code on GitHub
- Follow setup instructions to run locally
- Access API endpoints and dashboard

---

**For questions or issues**, refer to README.md in the repository root.
