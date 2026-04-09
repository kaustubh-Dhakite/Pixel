"""Cart routes - add, remove, update, view cart."""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import CartItem, Product
from services.cart_assistant import get_cart_suggestions
from extensions import db

cart_bp = Blueprint('cart', __name__)


@cart_bp.route('/cart')
@login_required
def view_cart():
    """View shopping cart."""
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    total = sum(item.product.display_price * item.quantity for item in cart_items)
    suggestions = get_cart_suggestions(current_user.id, limit=4)

    return render_template('cart.html',
                         cart_items=cart_items,
                         total=total,
                         suggestions=suggestions)


@cart_bp.route('/cart/add/<int:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    """Add a product to cart."""
    product = Product.query.get_or_404(product_id)
    quantity = request.form.get('quantity', 1, type=int)

    if quantity < 1:
        quantity = 1
    if quantity > product.stock:
        flash(f'Only {product.stock} items available.', 'warning')
        quantity = product.stock

    # Check if already in cart
    existing = CartItem.query.filter_by(
        user_id=current_user.id,
        product_id=product_id
    ).first()

    if existing:
        existing.quantity += quantity
        if existing.quantity > product.stock:
            existing.quantity = product.stock
        flash(f'Updated {product.name} quantity in cart.', 'success')
    else:
        cart_item = CartItem(
            user_id=current_user.id,
            product_id=product_id,
            quantity=quantity
        )
        db.session.add(cart_item)
        flash(f'{product.name} added to cart!', 'success')

    db.session.commit()

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        cart_count = CartItem.query.filter_by(user_id=current_user.id).count()
        return jsonify({'success': True, 'cart_count': cart_count})

    return redirect(url_for('cart.view_cart'))


@cart_bp.route('/cart/update/<int:item_id>', methods=['POST'])
@login_required
def update_cart(item_id):
    """Update cart item quantity."""
    cart_item = CartItem.query.get_or_404(item_id)
    if cart_item.user_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('cart.view_cart'))

    quantity = request.form.get('quantity', 1, type=int)
    if quantity < 1:
        db.session.delete(cart_item)
        flash('Item removed from cart.', 'info')
    else:
        if quantity > cart_item.product.stock:
            quantity = cart_item.product.stock
            flash(f'Only {cart_item.product.stock} available.', 'warning')
        cart_item.quantity = quantity

    db.session.commit()

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
        total = sum(i.product.display_price * i.quantity for i in cart_items)
        return jsonify({'success': True, 'total': total, 'cart_count': len(cart_items)})

    return redirect(url_for('cart.view_cart'))


@cart_bp.route('/cart/remove/<int:item_id>', methods=['POST'])
@login_required
def remove_from_cart(item_id):
    """Remove item from cart."""
    cart_item = CartItem.query.get_or_404(item_id)
    if cart_item.user_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('cart.view_cart'))

    product_name = cart_item.product.name
    db.session.delete(cart_item)
    db.session.commit()
    flash(f'{product_name} removed from cart.', 'info')

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        cart_count = CartItem.query.filter_by(user_id=current_user.id).count()
        return jsonify({'success': True, 'cart_count': cart_count})

    return redirect(url_for('cart.view_cart'))
