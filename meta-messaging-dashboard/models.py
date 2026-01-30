"""
Database models for Meta Messaging Dashboard
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
    """User model for authentication and profile"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    name = db.Column(db.String(100), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship to Meta connections
    meta_connections = db.relationship('MetaConnection', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    # Relationship to message history
    messages = db.relationship('MessageHistory', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set the user's password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if the provided password matches the hash"""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.email}>'


class MetaConnection(db.Model):
    """Model to store Meta/WhatsApp Business connections"""
    __tablename__ = 'meta_connections'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    
    # Meta OAuth tokens
    access_token = db.Column(db.Text, nullable=True)
    token_expires_at = db.Column(db.DateTime, nullable=True)
    
    # Meta User Info
    meta_user_id = db.Column(db.String(100), nullable=True)
    meta_user_name = db.Column(db.String(200), nullable=True)
    
    # WhatsApp Business Account Info
    whatsapp_business_account_id = db.Column(db.String(100), nullable=True)
    
    # Connected Phone Number
    phone_number_id = db.Column(db.String(100), nullable=True)
    phone_number = db.Column(db.String(50), nullable=True)
    phone_number_display = db.Column(db.String(50), nullable=True)
    phone_number_verified = db.Column(db.Boolean, default=False)
    
    # Connection status
    is_connected = db.Column(db.Boolean, default=False)
    connection_status = db.Column(db.String(50), default='pending')  # pending, connected, disconnected, error
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def is_token_valid(self):
        """Check if the access token is still valid"""
        if not self.access_token or not self.token_expires_at:
            return False
        return datetime.utcnow() < self.token_expires_at
    
    def __repr__(self):
        return f'<MetaConnection user_id={self.user_id} phone={self.phone_number}>'


class MessageTemplate(db.Model):
    """Model to cache WhatsApp message templates"""
    __tablename__ = 'message_templates'
    
    id = db.Column(db.Integer, primary_key=True)
    connection_id = db.Column(db.Integer, db.ForeignKey('meta_connections.id'), nullable=False, index=True)
    
    # Template info from Meta
    template_id = db.Column(db.String(100), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    language = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(50), nullable=True)  # APPROVED, PENDING, REJECTED
    category = db.Column(db.String(100), nullable=True)
    
    # Template components (stored as JSON string)
    components = db.Column(db.Text, nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    connection = db.relationship('MetaConnection', backref=db.backref('templates', lazy='dynamic'))
    
    def __repr__(self):
        return f'<MessageTemplate {self.name} ({self.language})>'


class MessageHistory(db.Model):
    """Model to store sent message history"""
    __tablename__ = 'message_history'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    connection_id = db.Column(db.Integer, db.ForeignKey('meta_connections.id'), nullable=False, index=True)
    
    # Message details
    recipient_phone = db.Column(db.String(50), nullable=False)
    template_name = db.Column(db.String(200), nullable=True)
    message_type = db.Column(db.String(50), nullable=False)  # template, text, media
    
    # Meta API response
    message_id = db.Column(db.String(200), nullable=True)  # WhatsApp message ID
    status = db.Column(db.String(50), default='pending')  # pending, sent, delivered, read, failed
    error_message = db.Column(db.Text, nullable=True)
    
    # Timestamps
    sent_at = db.Column(db.DateTime, default=datetime.utcnow)
    delivered_at = db.Column(db.DateTime, nullable=True)
    read_at = db.Column(db.DateTime, nullable=True)
    
    # Relationship
    connection = db.relationship('MetaConnection', backref=db.backref('messages', lazy='dynamic'))
    
    def __repr__(self):
        return f'<MessageHistory to={self.recipient_phone} status={self.status}>'
