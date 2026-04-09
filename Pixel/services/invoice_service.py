"""Invoice Service for generating order invoices."""
from models import Order, OrderItem
from datetime import datetime


def get_invoice_data(order_id, user_id=None):
    """Generate invoice data for an order."""
    order = Order.query.get(order_id)
    if not order:
        return None
    if user_id and order.user_id != user_id:
        return None

    items = []
    for item in order.items:
        items.append({
            'name': item.product.name if item.product else 'Product Unavailable',
            'quantity': item.quantity,
            'unit_price': item.price_at_purchase,
            'subtotal': item.quantity * item.price_at_purchase,
            'seller': item.product.seller.store_name if item.product and item.product.seller else 'N/A'
        })

    subtotal = sum(i['subtotal'] for i in items)
    tax = round(subtotal * 0.08, 2)  # 8% tax
    total = round(subtotal + tax, 2)

    return {
        'order_number': order.order_number,
        'order_date': order.created_at.strftime('%B %d, %Y'),
        'customer_name': order.user.full_name,
        'customer_email': order.user.email,
        'shipping_address': order.shipping_address or 'N/A',
        'payment_method': order.payment_method,
        'status': order.status,
        'items': items,
        'subtotal': subtotal,
        'tax': tax,
        'total': total,
        'invoice_number': f'INV-{order.id:06d}',
        'generated_at': datetime.utcnow().strftime('%B %d, %Y %I:%M %p')
    }
