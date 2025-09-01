from flask_sqlalchemy import SQLAlchemy
import uuid
from datetime import datetime

db = SQLAlchemy()

class Payment(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    transaction_id = db.Column(db.String(100), unique=True, nullable=False)
    schedule_id = db.Column(db.String(36), nullable=False)  # Reference to schedule
    user_id = db.Column(db.String(36), nullable=False)  # Reference to user
    amount = db.Column(db.Float, nullable=False)
    currency = db.Column(db.String(3), default='BRL')
    payment_method = db.Column(db.String(50), nullable=False)  # credit_card, debit_card, pix, cash
    status = db.Column(db.String(20), default='pending')  # pending, processing, success, failed, refunded
    gateway_response = db.Column(db.Text)  # Store gateway response for debugging
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    processed_at = db.Column(db.DateTime)

    def __repr__(self):
        return f'<Payment {self.transaction_id} - {self.amount} {self.currency}>'

    def to_dict(self):
        return {
            'id': self.id,
            'transaction_id': self.transaction_id,
            'schedule_id': self.schedule_id,
            'user_id': self.user_id,
            'amount': self.amount,
            'currency': self.currency,
            'payment_method': self.payment_method,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'processed_at': self.processed_at.isoformat() if self.processed_at else None
        }

class PaymentMethod(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(50), unique=True, nullable=False)
    display_name = db.Column(db.String(100), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    processing_fee_percent = db.Column(db.Float, default=0.0)  # Processing fee percentage
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<PaymentMethod {self.name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'display_name': self.display_name,
            'is_active': self.is_active,
            'processing_fee_percent': self.processing_fee_percent,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

