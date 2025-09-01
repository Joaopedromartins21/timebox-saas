from flask_sqlalchemy import SQLAlchemy
import uuid
from datetime import datetime

db = SQLAlchemy()

class Notification(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), nullable=False)  # Reference to user
    type = db.Column(db.String(50), nullable=False)  # email, sms, push
    subject = db.Column(db.String(200))
    message = db.Column(db.Text, nullable=False)
    recipient = db.Column(db.String(200), nullable=False)  # email address or phone number
    status = db.Column(db.String(20), default='pending')  # pending, sent, failed, delivered
    event_type = db.Column(db.String(50))  # schedule_created, schedule_cancelled, payment_processed, etc.
    event_data = db.Column(db.Text)  # JSON data related to the event
    sent_at = db.Column(db.DateTime)
    delivered_at = db.Column(db.DateTime)
    error_message = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<Notification {self.id} - {self.type} to {self.recipient}>'

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'type': self.type,
            'subject': self.subject,
            'message': self.message,
            'recipient': self.recipient,
            'status': self.status,
            'event_type': self.event_type,
            'sent_at': self.sent_at.isoformat() if self.sent_at else None,
            'delivered_at': self.delivered_at.isoformat() if self.delivered_at else None,
            'error_message': self.error_message,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class NotificationTemplate(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(100), unique=True, nullable=False)
    event_type = db.Column(db.String(50), nullable=False)
    notification_type = db.Column(db.String(20), nullable=False)  # email, sms, push
    subject_template = db.Column(db.String(200))
    message_template = db.Column(db.Text, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<NotificationTemplate {self.name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'event_type': self.event_type,
            'notification_type': self.notification_type,
            'subject_template': self.subject_template,
            'message_template': self.message_template,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

