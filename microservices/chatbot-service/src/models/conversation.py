from flask_sqlalchemy import SQLAlchemy
import uuid
from datetime import datetime
import json

db = SQLAlchemy()

class Conversation(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36))  # Optional - for authenticated users
    session_id = db.Column(db.String(36), nullable=False)  # For anonymous users
    status = db.Column(db.String(20), default='active')  # active, completed, abandoned
    context = db.Column(db.Text)  # JSON string with conversation context
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<Conversation {self.id}>'

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'session_id': self.session_id,
            'status': self.status,
            'context': json.loads(self.context) if self.context else {},
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def get_context(self):
        """Get conversation context as dict"""
        return json.loads(self.context) if self.context else {}

    def set_context(self, context_dict):
        """Set conversation context from dict"""
        self.context = json.dumps(context_dict)

    def update_context(self, key, value):
        """Update a specific key in the context"""
        context = self.get_context()
        context[key] = value
        self.set_context(context)

class Message(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    conversation_id = db.Column(db.String(36), db.ForeignKey('conversation.id'), nullable=False)
    sender = db.Column(db.String(20), nullable=False)  # 'user' or 'bot'
    message = db.Column(db.Text, nullable=False)
    intent = db.Column(db.String(100))  # Detected intent
    entities = db.Column(db.Text)  # JSON string with extracted entities
    confidence = db.Column(db.Float)  # Confidence score for intent detection
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship
    conversation = db.relationship('Conversation', backref=db.backref('messages', lazy=True, order_by='Message.timestamp'))

    def __repr__(self):
        return f'<Message {self.id} - {self.sender}>'

    def to_dict(self):
        return {
            'id': self.id,
            'conversation_id': self.conversation_id,
            'sender': self.sender,
            'message': self.message,
            'intent': self.intent,
            'entities': json.loads(self.entities) if self.entities else {},
            'confidence': self.confidence,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }

    def get_entities(self):
        """Get entities as dict"""
        return json.loads(self.entities) if self.entities else {}

    def set_entities(self, entities_dict):
        """Set entities from dict"""
        self.entities = json.dumps(entities_dict)

class Intent(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    patterns = db.Column(db.Text)  # JSON array of training patterns
    responses = db.Column(db.Text)  # JSON array of possible responses
    action = db.Column(db.String(100))  # Action to execute (e.g., 'schedule_appointment')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<Intent {self.name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'patterns': json.loads(self.patterns) if self.patterns else [],
            'responses': json.loads(self.responses) if self.responses else [],
            'action': self.action,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def get_patterns(self):
        """Get patterns as list"""
        return json.loads(self.patterns) if self.patterns else []

    def set_patterns(self, patterns_list):
        """Set patterns from list"""
        self.patterns = json.dumps(patterns_list)

    def get_responses(self):
        """Get responses as list"""
        return json.loads(self.responses) if self.responses else []

    def set_responses(self, responses_list):
        """Set responses from list"""
        self.responses = json.dumps(responses_list)

