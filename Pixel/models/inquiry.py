"""SellerInquiry model."""
from datetime import datetime
from extensions import db


class SellerInquiry(db.Model):
    """Customer-to-seller direct inquiry."""
    __tablename__ = 'seller_inquiries'

    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    seller_id = db.Column(db.Integer, db.ForeignKey('seller_profiles.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=True)
    subject = db.Column(db.String(200), default='')
    message = db.Column(db.Text, nullable=False)
    response = db.Column(db.Text, default='')
    status = db.Column(db.String(20), default='pending')  # pending, responded, closed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    responded_at = db.Column(db.DateTime, nullable=True)

    # Relationship to product
    product = db.relationship('Product', backref='inquiries', lazy=True)

    def __repr__(self):
        return f'<SellerInquiry {self.id} status={self.status}>'
