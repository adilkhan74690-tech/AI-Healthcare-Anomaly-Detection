import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from utils.helpers import logger

class EmailAlertManager:
    def __init__(self, smtp_server, smtp_port, sender_email, sender_password):
        self.server = smtp_server
        self.port = smtp_port
        self.sender = sender_email
        self.password = sender_password
    
    def send_alert(self, recipient, alert_data):
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"Alert: {alert_data['severity']} for {alert_data['patient_id']}"
            msg['From'] = self.sender
            msg['To'] = recipient
            
            text = self._text_alert(alert_data)
            html = self._html_alert(alert_data)
            
            msg.attach(MIMEText(text, 'plain'))
            msg.attach(MIMEText(html, 'html'))
            
            with smtplib.SMTP(self.server, self.port) as server:
                server.starttls()
                server.login(self.sender, self.password)
                server.send_message(msg)
            
            logger.info(f"Alert sent to {recipient}")
            return True
        
        except Exception as e:
            logger.error(f"Failed to send alert: {e}")
            return False
    
    def _text_alert(self, data):
        return f"""
Healthcare Alert

Patient ID: {data['patient_id']}
Severity: {data['severity']}
Time: {data['timestamp']}
Score: {data.get('score', 'N/A')}

Affected Parameters:
{self._format_params(data.get('affected', []))}
"""
    
    def _html_alert(self, data):
        color_map = {
            'CRITICAL': '#ff4444',
            'WARNING': '#ff9900',
            'CAUTION': '#ffcc00',
            'NORMAL': '#00cc00'
        }
        
        color = color_map.get(data['severity'], '#999999')
        
        return f"""
        <html>
        <body style="font-family: Arial">
        <h2 style="color: {color}">Healthcare Alert - {data['severity']}</h2>
        <p><strong>Patient:</strong> {data['patient_id']}</p>
        <p><strong>Time:</strong> {data['timestamp']}</p>
        <p><strong>Score:</strong> {data.get('score', 'N/A')}</p>
        <h3>Affected Parameters</h3>
        <ul>
        {self._format_html_params(data.get('affected', []))}
        </ul>
        </body>
        </html>
        """
    
    def _format_params(self, params):
        return '\n'.join([
            f"- {p['param']}: {p['value']} ({p.get('range', 'N/A')})"
            for p in params
        ])
    
    def _format_html_params(self, params):
        return ''.join([
            f"<li>{p['param']}: {p['value']} ({p.get('range', 'N/A')})</li>"
            for p in params
        ])


def get_alert_manager():
    """Return a configured EmailAlertManager instance."""
    from config.config import SMTP_SERVER, SMTP_PORT, EMAIL_SENDER, EMAIL_PASSWORD
    return EmailAlertManager(SMTP_SERVER, SMTP_PORT, EMAIL_SENDER, EMAIL_PASSWORD)
