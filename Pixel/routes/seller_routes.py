"""Seller routes - dashboard, product management, inquiries."""
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import Product, Category, SellerInquiry, Order, OrderItem
from services.analytics_service import get_seller_stats
from services.pricing_engine import calculate_smart_price
from utils.decorators import seller_required
from extensions import db
from datetime import datetime

seller_bp = Blueprint('seller', __name__, url_prefix='/seller')


@seller_bp.route('/dashboard')
@login_required
@seller_required
def dashboard():
    """Seller dashboard with stats and overview."""
    seller_profile = current_user.seller_profile
    if not seller_profile:
        flash('Seller profile not found.', 'danger')
        return redirect(url_for('main.index'))

    stats = get_seller_stats(seller_profile.id)
    recent_inquiries = SellerInquiry.query.filter_by(
        seller_id=seller_profile.id
    ).order_by(SellerInquiry.created_at.desc()).limit(5).all()

    # Recent orders for seller's products
    product_ids = [p.id for p in seller_profile.products]
    recent_order_items = []
    if product_ids:
        recent_order_items = OrderItem.query.filter(
            OrderItem.product_id.in_(product_ids)
        ).order_by(OrderItem.id.desc()).limit(10).all()

    return render_template('seller_dashboard.html',
                         stats=stats,
                         recent_inquiries=recent_inquiries,
                         recent_order_items=recent_order_items)


@seller_bp.route('/products')
@login_required
@seller_required
def products():
    """Seller product management."""
    seller_profile = current_user.seller_profile
    products = Product.query.filter_by(seller_id=seller_profile.id)\
        .order_by(Product.created_at.desc()).all()
    return render_template('seller_products.html', products=products)


@seller_bp.route('/products/add', methods=['GET', 'POST'])
@login_required
@seller_required
def add_product():
    """Add new product."""
    categories = Category.query.all()

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        price = request.form.get('price', 0, type=float)
        stock = request.form.get('stock', 0, type=int)
        category_id = request.form.get('category_id', 0, type=int)
        image_url = request.form.get('image_url', '').strip()

        if not name or price <= 0 or not category_id:
            flash('Please fill in all required fields.', 'danger')
            return render_template('seller_products.html',
                                 products=Product.query.filter_by(seller_id=current_user.seller_profile.id).all(),
                                 categories=categories, show_add=True)

        product = Product(
            seller_id=current_user.seller_profile.id,
            category_id=category_id,
            name=name,
            description=description,
            price=price,
            stock=stock,
            image_url=image_url or '/static/images/default_product.png',
            demand_score=0.5,
            trend_score=0.5
        )
        product.smart_price = calculate_smart_price(product)
        db.session.add(product)
        db.session.commit()

        flash(f'Product "{name}" added successfully!', 'success')
        return redirect(url_for('seller.products'))

    return render_template('seller_products.html',
                         products=Product.query.filter_by(seller_id=current_user.seller_profile.id).all(),
                         categories=categories, show_add=True)


@seller_bp.route('/products/edit/<int:product_id>', methods=['POST'])
@login_required
@seller_required
def edit_product(product_id):
    """Edit product."""
    product = Product.query.get_or_404(product_id)
    if product.seller_id != current_user.seller_profile.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('seller.products'))

    product.name = request.form.get('name', product.name).strip()
    product.description = request.form.get('description', product.description).strip()
    product.price = request.form.get('price', product.price, type=float)
    product.stock = request.form.get('stock', product.stock, type=int)
    product.category_id = request.form.get('category_id', product.category_id, type=int)
    image_url = request.form.get('image_url', '').strip()
    if image_url:
        product.image_url = image_url
    product.is_active = request.form.get('is_active') == 'on'
    product.smart_price = calculate_smart_price(product)

    db.session.commit()
    flash(f'Product "{product.name}" updated.', 'success')
    return redirect(url_for('seller.products'))


@seller_bp.route('/products/delete/<int:product_id>', methods=['POST'])
@login_required
@seller_required
def delete_product(product_id):
    """Deactivate a product."""
    product = Product.query.get_or_404(product_id)
    if product.seller_id != current_user.seller_profile.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('seller.products'))

    product.is_active = False
    db.session.commit()
    flash(f'Product "{product.name}" has been deactivated.', 'info')
    return redirect(url_for('seller.products'))


@seller_bp.route('/inquiries')
@login_required
@seller_required
def inquiries():
    """View and manage seller inquiries."""
    seller_profile = current_user.seller_profile
    all_inquiries = SellerInquiry.query.filter_by(
        seller_id=seller_profile.id
    ).order_by(SellerInquiry.created_at.desc()).all()
    return render_template('seller_inquiries.html', inquiries=all_inquiries)


@seller_bp.route('/inquiries/respond/<int:inquiry_id>', methods=['POST'])
@login_required
@seller_required
def respond_inquiry(inquiry_id):
    """Respond to a customer inquiry."""
    inquiry = SellerInquiry.query.get_or_404(inquiry_id)
    if inquiry.seller_id != current_user.seller_profile.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('seller.inquiries'))

    response = request.form.get('response', '').strip()
    if not response:
        flash('Please enter a response.', 'danger')
        return redirect(url_for('seller.inquiries'))

    inquiry.response = response
    inquiry.status = 'responded'
    inquiry.responded_at = datetime.utcnow()
    db.session.commit()

    flash('Response sent successfully!', 'success')
    return redirect(url_for('seller.inquiries'))
