"""Admin routes - dashboard, product/order/user management, analytics."""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import Product, Category, Order, OrderItem, User, SellerProfile
from services.analytics_service import (
    get_dashboard_stats, get_top_selling_products, get_low_stock_products,
    get_recent_orders, get_revenue_by_period, get_category_distribution,
    get_order_status_distribution, get_trending_products
)
from services.pricing_engine import get_pricing_stats, update_all_smart_prices
from utils.decorators import admin_required
from extensions import db

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """Admin main dashboard."""
    stats = get_dashboard_stats()
    top_products = get_top_selling_products(5)
    low_stock = get_low_stock_products(10)
    recent_orders = get_recent_orders(5)
    pricing_stats = get_pricing_stats()
    trending = get_trending_products(5)

    return render_template('admin_dashboard.html',
                         stats=stats,
                         top_products=top_products,
                         low_stock=low_stock,
                         recent_orders=recent_orders,
                         pricing_stats=pricing_stats,
                         trending=trending)


@admin_bp.route('/products')
@login_required
@admin_required
def products():
    """Admin product management."""
    page = request.args.get('page', 1, type=int)
    category_slug = request.args.get('category', '')
    search_query = request.args.get('q', '').strip()

    query = Product.query

    if category_slug:
        category = Category.query.filter_by(slug=category_slug).first()
        if category:
            query = query.filter_by(category_id=category.id)

    if search_query:
        query = query.filter(Product.name.ilike(f'%{search_query}%'))

    pagination = query.order_by(Product.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    categories = Category.query.all()

    return render_template('admin_products.html',
                         products=pagination.items,
                         pagination=pagination,
                         categories=categories,
                         current_category=category_slug,
                         search_query=search_query)


@admin_bp.route('/products/toggle/<int:product_id>', methods=['POST'])
@login_required
@admin_required
def toggle_product(product_id):
    """Toggle product active status."""
    product = Product.query.get_or_404(product_id)
    product.is_active = not product.is_active
    db.session.commit()
    status = 'activated' if product.is_active else 'deactivated'
    flash(f'Product "{product.name}" {status}.', 'success')
    return redirect(url_for('admin.products'))


@admin_bp.route('/orders')
@login_required
@admin_required
def orders():
    """Admin order management."""
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '')

    query = Order.query
    if status_filter:
        query = query.filter_by(status=status_filter)

    pagination = query.order_by(Order.created_at.desc()).paginate(page=page, per_page=20, error_out=False)

    return render_template('admin_orders.html',
                         orders=pagination.items,
                         pagination=pagination,
                         current_status=status_filter)


@admin_bp.route('/orders/update/<int:order_id>', methods=['POST'])
@login_required
@admin_required
def update_order(order_id):
    """Update order status."""
    order = Order.query.get_or_404(order_id)
    new_status = request.form.get('status', order.status)
    order.status = new_status
    db.session.commit()
    flash(f'Order {order.order_number} updated to {new_status}.', 'success')
    return redirect(url_for('admin.orders'))


@admin_bp.route('/analytics')
@login_required
@admin_required
def analytics():
    """Analytics and reports page."""
    stats = get_dashboard_stats()
    revenue_data = get_revenue_by_period(30)
    category_dist = get_category_distribution()
    order_status_dist = get_order_status_distribution()
    top_products = get_top_selling_products(10)
    pricing_stats = get_pricing_stats()

    return render_template('analytics.html',
                         stats=stats,
                         revenue_data=revenue_data,
                         category_dist=category_dist,
                         order_status_dist=order_status_dist,
                         top_products=top_products,
                         pricing_stats=pricing_stats)


@admin_bp.route('/users')
@login_required
@admin_required
def users():
    """User/seller overview."""
    customers = User.query.filter_by(role='customer').all()
    sellers = User.query.filter_by(role='seller').all()
    return render_template('admin_dashboard.html',
                         show_users=True,
                         customers=customers,
                         sellers=sellers,
                         stats=get_dashboard_stats(),
                         top_products=get_top_selling_products(5),
                         low_stock=get_low_stock_products(10),
                         recent_orders=get_recent_orders(5),
                         pricing_stats=get_pricing_stats(),
                         trending=get_trending_products(5))


@admin_bp.route('/update-prices', methods=['POST'])
@login_required
@admin_required
def update_prices():
    """Trigger dynamic price update for all products."""
    updated = update_all_smart_prices()
    flash(f'Smart prices updated for {updated} products.', 'success')
    return redirect(url_for('admin.dashboard'))
