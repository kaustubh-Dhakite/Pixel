"""Product, PriceHistory, and ProductRelation models."""
from datetime import datetime
from extensions import db


class Product(db.Model):
    """Product listing."""
    __tablename__ = 'products'

    id = db.Column(db.Integer, primary_key=True)
    seller_id = db.Column(db.Integer, db.ForeignKey('seller_profiles.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default='')
    price = db.Column(db.Float, nullable=False)
    smart_price = db.Column(db.Float, nullable=True)
    stock = db.Column(db.Integer, default=0)
    image_url = db.Column(db.String(500), default='/static/images/default_product.png')
    demand_score = db.Column(db.Float, default=0.5)
    trend_score = db.Column(db.Float, default=0.5)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    cart_items = db.relationship('CartItem', backref='product', lazy=True)
    order_items = db.relationship('OrderItem', backref='product', lazy=True)
    browsing_history = db.relationship('BrowsingHistory', backref='product', lazy=True)
    price_history = db.relationship('PriceHistory', backref='product', lazy=True)
    relations = db.relationship('ProductRelation', foreign_keys='ProductRelation.product_id', backref='product', lazy=True)

    @property
    def display_price(self):
        """Return smart price if available, else base price."""
        return self.smart_price if self.smart_price else self.price

    @property
    def discount_percent(self):
        """Calculate discount percentage from smart pricing."""
        if self.smart_price and self.smart_price < self.price:
            return round((1 - self.smart_price / self.price) * 100)
        return 0

    @property
    def is_low_stock(self):
        return self.stock < 10

    def __repr__(self):
        return f'<Product {self.name}>'


class PriceHistory(db.Model):
    """Track price changes for products."""
    __tablename__ = 'price_history'

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    old_price = db.Column(db.Float, nullable=False)
    new_price = db.Column(db.Float, nullable=False)
    reason = db.Column(db.String(200), default='')
    changed_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<PriceHistory {self.product_id}: {self.old_price} -> {self.new_price}>'


class ProductRelation(db.Model):
    """Product relationships for recommendations."""
    __tablename__ = 'product_relations'

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    related_product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    relation_type = db.Column(db.String(20), default='complementary')  # complementary, similar, upgrade

    related_product = db.relationship('Product', foreign_keys=[related_product_id], backref='reverse_relations')

    def __repr__(self):
        return f'<ProductRelation {self.product_id} -> {self.related_product_id} ({self.relation_type})>'
