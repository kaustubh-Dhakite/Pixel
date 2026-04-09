"""Order routes - checkout, order history, invoice."""
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import CartItem, Order, OrderItem, Product
from services.invoice_service import get_invoice_data
from extensions import db

orders_bp = Blueprint('orders', __name__)


@orders_bp.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    """Checkout page and order placement."""
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()

    if not cart_items:
        flash('Your cart is empty.', 'warning')
        return redirect(url_for('products.product_list'))

    if request.method == 'POST':
        shipping_address = request.form.get('shipping_address', '').strip()
        payment_method = request.form.get('payment_method', 'card')

        if not shipping_address:
            flash('Please enter a shipping address.', 'danger')
            total = sum(item.product.display_price * item.quantity for item in cart_items)
            return render_template('checkout.html', cart_items=cart_items, total=total)

        # Calculate total and create order
        total = 0
        order = Order(
            user_id=current_user.id,
            total=0,
            status='pending',
            payment_method=payment_method,
            shipping_address=shipping_address
        )
        db.session.add(order)
        db.session.flush()

        for item in cart_items:
            price = item.product.display_price
            order_item = OrderItem(
                order_id=order.id,
                product_id=item.product_id,
                quantity=item.quantity,
                price_at_purchase=price
            )
            total += price * item.quantity
            db.session.add(order_item)

            # Reduce stock
            item.product.stock = max(0, item.product.stock - item.quantity)
            # Increase demand score slightly
            item.product.demand_score = min(1.0, item.product.demand_score + 0.02)

        order.total = round(total, 2)

        # Clear cart
        CartItem.query.filter_by(user_id=current_user.id).delete()
        db.session.commit()

        flash(f'Order {order.order_number} placed successfully!', 'success')
        return redirect(url_for('orders.invoice', order_id=order.id))

    total = sum(item.product.display_price * item.quantity for item in cart_items)
    return render_template('checkout.html', cart_items=cart_items, total=total)


@orders_bp.route('/orders')
@login_required
def order_list():
    """Order history for customer."""
    orders = Order.query.filter_by(user_id=current_user.id)\
        .order_by(Order.created_at.desc()).all()
    return render_template('orders.html', orders=orders)


@orders_bp.route('/invoice/<int:order_id>')
@login_required
def invoice(order_id):
    """View order invoice."""
    invoice_data = get_invoice_data(order_id, user_id=current_user.id)
    if not invoice_data:
        flash('Invoice not found.', 'danger')
        return redirect(url_for('orders.order_list'))
    return render_template('invoice.html', invoice=invoice_data)
