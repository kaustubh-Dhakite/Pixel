"""BrowsingHistory and ChatbotLog models."""
from datetime import datetime
from extensions import db


class BrowsingHistory(db.Model):
    """Track user browsing for recommendations."""
    __tablename__ = 'browsing_history'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    viewed_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<BrowsingHistory user={self.user_id} product={self.product_id}>'


class ChatbotLog(db.Model):
    """Store chatbot conversations."""
    __tablename__ = 'chatbot_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    user_message = db.Column(db.Text, nullable=False)
    bot_response = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<ChatbotLog {self.id}>'
