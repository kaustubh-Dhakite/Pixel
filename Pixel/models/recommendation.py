"""Recommendation model - for caching computed recommendations."""
from datetime import datetime
from extensions import db


class Recommendation(db.Model):
    """Cached recommendation for a user."""
    __tablename__ = 'recommendations'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    score = db.Column(db.Float, default=0.0)
    reason = db.Column(db.String(200), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    product = db.relationship('Product', backref='recommendations', lazy=True)

    def __repr__(self):
        return f'<Recommendation user={self.user_id} product={self.product_id} score={self.score}>'
