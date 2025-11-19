from .db import db
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSON

class Conversation(db.Model):
    __tablename__ = 'conversations'
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(100), unique=True, nullable=False)
    user_type = db.Column(db.String(50), default='visitor')
    start_time = db.Column(db.DateTime, default=datetime.utcnow)
    end_time = db.Column(db.DateTime, nullable=True)
    message_count = db.Column(db.Integer, default=0)
    satisfaction_rating = db.Column(db.Integer, nullable=True)

    messages = db.relationship('Message', backref='conversation', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'session_id': self.session_id,
            'user_type': self.user_type,
            'start_time': self.start_time.isoformat(),
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'message_count': self.message_count,
            'satisfaction_rating': self.satisfaction_rating
        }

class Message(db.Model):
    __tablename__ = 'messages'
    id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(db.Integer, db.ForeignKey('conversations.id'), nullable=False)
    sender = db.Column(db.String(10), nullable=False)  # user or bot
    message_text = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    intent_name = db.Column(db.String(150), nullable=True)
    intent_display_name = db.Column(db.String(150), nullable=True)
    confidence_score = db.Column(db.Float, nullable=True)
    is_fallback = db.Column(db.Boolean, default=False)
    parameters = db.Column(JSON, nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'conversation_id': self.conversation_id,
            'sender': self.sender,
            'message_text': self.message_text,
            'timestamp': self.timestamp.isoformat(),
            'intent_name': self.intent_name,
            'intent_display_name': self.intent_display_name,
            'confidence_score': self.confidence_score,
            'is_fallback': self.is_fallback,
            'parameters': self.parameters
        }

class FAQ(db.Model):
    __tablename__ = 'faqs'
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(50), nullable=False)
    question = db.Column(db.Text, nullable=False)
    answer = db.Column(db.Text, nullable=False)
    keywords = db.Column(db.Text, default='')
    is_active = db.Column(db.Boolean, default=True)
    view_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'category': self.category,
            'question': self.question,
            'answer': self.answer,
            'keywords': self.keywords,
            'is_active': self.is_active,
            'view_count': self.view_count,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class AdminUser(db.Model):
    __tablename__ = 'admin_users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    last_login = db.Column(db.DateTime, nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'is_active': self.is_active,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }
