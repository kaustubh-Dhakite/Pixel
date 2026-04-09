"""PixelShop - Main Application Entry Point"""
import os
from flask import Flask, render_template
from flask_login import current_user
from dotenv import load_dotenv

load_dotenv()

from extensions import db, login_manager
from config import config


def create_app(config_name=None):
    """Application factory."""
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    app = Flask(__name__)
    app.config.from_object(config.get(config_name, config['default']))

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)

    # User loader for Flask-Login
    from models import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register Blueprints
    from routes.auth_routes import auth_bp
    from routes.product_routes import products_bp
    from routes.cart_routes import cart_bp
    from routes.order_routes import orders_bp
    from routes.seller_routes import seller_bp
    from routes.admin_routes import admin_bp
    from routes.api_routes import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(seller_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(api_bp)

    # Main routes
    from routes.product_routes import products_bp as pbp
    from models import Product, Category, CartItem
    from services.recommendation_engine import get_recommendations, get_trending_products

    @app.route('/')
    def index():
        """Landing page."""
        featured = Product.query.filter_by(is_active=True)\
            .order_by((Product.demand_score + Product.trend_score).desc()).limit(8).all()
        categories = Category.query.all()

        recommendations = []
        if current_user.is_authenticated:
            recommendations = get_recommendations(user_id=current_user.id, limit=4)

        trending = get_trending_products(limit=4)

        return render_template('index.html',
                             featured=featured,
                             categories=categories,
                             recommendations=recommendations,
                             trending=trending)

    # Register template context processors
    @app.context_processor
    def inject_cart_count():
        if current_user.is_authenticated:
            count = CartItem.query.filter_by(user_id=current_user.id).count()
            return {'cart_count': count}
        return {'cart_count': 0}

    @app.context_processor
    def inject_helpers():
        from utils.helpers import format_currency, time_ago, get_status_badge_class
        return {
            'format_currency': format_currency,
            'time_ago': time_ago,
            'get_status_badge_class': get_status_badge_class
        }

    # Error handlers
    @app.errorhandler(404)
    def not_found(e):
        return render_template('error.html', error_code=404,
                             error_message='Page not found'), 404

    @app.errorhandler(403)
    def forbidden(e):
        return render_template('error.html', error_code=403,
                             error_message='Access forbidden'), 403

    @app.errorhandler(500)
    def server_error(e):
        return render_template('error.html', error_code=500,
                             error_message='Internal server error'), 500

    # Create database tables
    with app.app_context():
        import models  # noqa: F401 - ensures all models are loaded
        db.create_all()

    return app


# Create app instance
app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
