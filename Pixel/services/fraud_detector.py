"""Fraud Detection Service - Rule-based order fraud flagging."""
from models import Order, User


def check_order_fraud(order_id):
    """
    Basic rule-based fraud detection.
    Returns a dict with 'is_suspicious', 'risk_score', and 'reasons'.
    """
    order = Order.query.get(order_id)
    if not order:
        return {'is_suspicious': False, 'risk_score': 0, 'reasons': []}

    risk_score = 0
    reasons = []

    # Rule 1: Very high order total
    if order.total > 5000:
        risk_score += 30
        reasons.append('Unusually high order total')

    # Rule 2: Customer has no previous orders (first order, high value)
    user = User.query.get(order.user_id)
    if user:
        past_orders = Order.query.filter_by(user_id=user.id).count()
        if past_orders == 1 and order.total > 1000:
            risk_score += 20
            reasons.append('First-time high-value order')

    # Rule 3: Multiple items of the same type (bulk buying)
    if order.item_count > 20:
        risk_score += 15
        reasons.append('Unusually large item count')

    # Rule 4: Empty shipping address
    if not order.shipping_address or len(order.shipping_address.strip()) < 10:
        risk_score += 25
        reasons.append('Invalid or missing shipping address')

    is_suspicious = risk_score >= 40

    return {
        'is_suspicious': is_suspicious,
        'risk_score': risk_score,
        'reasons': reasons,
        'risk_level': 'high' if risk_score >= 60 else 'medium' if risk_score >= 40 else 'low'
    }


def get_fraud_stats():
    """Get aggregated fraud statistics."""
    orders = Order.query.all()
    suspicious = 0
    total = len(orders)

    for order in orders:
        result = check_order_fraud(order.id)
        if result['is_suspicious']:
            suspicious += 1

    return {
        'total_orders': total,
        'suspicious_orders': suspicious,
        'fraud_rate': round((suspicious / total * 100) if total > 0 else 0, 1)
    }
