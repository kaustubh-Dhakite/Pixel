"""User and SellerProfile models."""
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from extensions import db


class User(UserMixin, db.Model):
    """User model for customers, sellers, and admins."""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='customer')  # customer, seller, admin
    first_name = db.Column(db.String(50), default='')
    last_name = db.Column(db.String(50), default='')
    phone = db.Column(db.String(20), default='')
    address = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    seller_profile = db.relationship('SellerProfile', backref='user', uselist=False, lazy=True)
    cart_items = db.relationship('CartItem', backref='user', lazy=True, cascade='all, delete-orphan')
    orders = db.relationship('Order', backref='user', lazy=True)
    browsing_history = db.relationship('BrowsingHistory', backref='user', lazy=True, cascade='all, delete-orphan')
    chatbot_logs = db.relationship('ChatbotLog', backref='user', lazy=True, cascade='all, delete-orphan')
    sent_inquiries = db.relationship('SellerInquiry', foreign_keys='SellerInquiry.customer_id', backref='customer', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.username

    def __repr__(self):
        return f'<User {self.username} ({self.role})>'


class SellerProfile(db.Model):
    """Seller profile with store information."""
    __tablename__ = 'seller_profiles'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    store_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, default='')
    contact_email = db.Column(db.String(120), default='')
    logo_url = db.Column(db.String(500), default='')
    rating = db.Column(db.Float, default=4.5)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    products = db.relationship('Product', backref='seller', lazy=True)
    inquiries = db.relationship('SellerInquiry', foreign_keys='SellerInquiry.seller_id', backref='seller', lazy=True)

    def __repr__(self):
        return f'<SellerProfile {self.store_name}>'
