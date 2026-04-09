"""Dynamic Pricing Engine - adjusts prices based on stock, demand, and trends."""
from models import Product, PriceHistory
from extensions import db
from datetime import datetime


def calculate_smart_price(product):
    """
    Calculate a dynamic 'smart price' for a product.

    Formula factors:
    - Stock level: low stock → slight increase, high stock → slight decrease
    - Demand score (0-1): higher demand → increase
    - Trend score (0-1): trending → increase
    - Price change capped at ±20%
    """
    base_price = product.price

    # Stock factor: (50 - stock) / 500 capped at [-0.10, 0.15]
    stock_factor = max(-0.10, min(0.15, (50 - product.stock) / 500))

    # Demand factor: 0-8% based on demand score
    demand_factor = product.demand_score * 0.08

    # Trend factor: 0-5% based on trend score
    trend_factor = product.trend_score * 0.05

    # Total adjustment capped at ±20%
    adjustment = stock_factor + demand_factor + trend_factor
    adjustment = max(-0.15, min(0.20, adjustment))

    smart_price = round(base_price * (1 + adjustment), 2)

    # Never go below 50% of base price or above 130%
    smart_price = max(base_price * 0.50, min(base_price * 1.30, smart_price))

    return smart_price


def update_all_smart_prices():
    """Recalculate smart prices for all active products."""
    products = Product.query.filter_by(is_active=True).all()
    updated = 0
    for product in products:
        new_smart_price = calculate_smart_price(product)
        if product.smart_price != new_smart_price:
            old_price = product.smart_price or product.price
            product.smart_price = new_smart_price

            # Log price change
            history = PriceHistory(
                product_id=product.id,
                old_price=old_price,
                new_price=new_smart_price,
                reason=_get_price_reason(product),
                changed_at=datetime.utcnow()
            )
            db.session.add(history)
            updated += 1

    db.session.commit()
    return updated


def get_price_insight(product):
    """Get a human-readable insight about the product's smart pricing."""
    if not product.smart_price or product.smart_price == product.price:
        return {"type": "neutral", "message": "Standard pricing", "icon": "💰"}

    diff_percent = ((product.smart_price - product.price) / product.price) * 100

    if diff_percent < -5:
        return {
            "type": "deal",
            "message": f"Smart Deal! {abs(diff_percent):.0f}% below base price",
            "icon": "🔥"
        }
    elif diff_percent < 0:
        return {
            "type": "slight_deal",
            "message": f"Slight discount: {abs(diff_percent):.0f}% off",
            "icon": "✨"
        }
    elif diff_percent > 5:
        return {
            "type": "premium",
            "message": f"High demand pricing (+{diff_percent:.0f}%)",
            "icon": "📈"
        }
    else:
        return {
            "type": "neutral",
            "message": "Market-optimized price",
            "icon": "⚡"
        }


def _get_price_reason(product):
    """Generate a reason string for a price change."""
    reasons = []
    if product.stock < 10:
        reasons.append("low stock")
    if product.demand_score > 0.7:
        reasons.append("high demand")
    if product.trend_score > 0.7:
        reasons.append("trending")
    if product.stock > 100:
        reasons.append("excess inventory")
    return ", ".join(reasons) if reasons else "market adjustment"


def get_pricing_stats():
    """Get aggregate pricing statistics for admin dashboard."""
    products = Product.query.filter_by(is_active=True).all()
    total_products = len(products)
    deals = sum(1 for p in products if p.smart_price and p.smart_price < p.price)
    premiums = sum(1 for p in products if p.smart_price and p.smart_price > p.price)
    avg_adjustment = 0
    if total_products > 0:
        adjustments = []
        for p in products:
            if p.smart_price and p.price > 0:
                adjustments.append(((p.smart_price - p.price) / p.price) * 100)
        if adjustments:
            avg_adjustment = sum(adjustments) / len(adjustments)

    return {
        "total_products": total_products,
        "deals_count": deals,
        "premium_count": premiums,
        "avg_adjustment": round(avg_adjustment, 1)
    }
