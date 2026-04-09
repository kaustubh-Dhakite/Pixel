"""Analytics Service for admin dashboard."""
from models import Product, Order, OrderItem, User, Category, SellerProfile
from extensions import db
from sqlalchemy import func
from datetime import datetime, timedelta


def get_dashboard_stats():
    """Get key metrics for the admin dashboard."""
    total_customers = User.query.filter_by(role='customer').count()
    total_sellers = User.query.filter_by(role='seller').count()
    total_products = Product.query.filter_by(is_active=True).count()
    total_orders = Order.query.count()

    # Revenue
    total_revenue = db.session.query(func.sum(Order.total)).scalar() or 0

    # Today's revenue
    today = datetime.utcnow().date()
    today_start = datetime.combine(today, datetime.min.time())
    today_revenue = db.session.query(func.sum(Order.total)).filter(
        Order.created_at >= today_start
    ).scalar() or 0

    # This week's orders
    week_ago = datetime.utcnow() - timedelta(days=7)
    weekly_orders = Order.query.filter(Order.created_at >= week_ago).count()

    return {
        'total_customers': total_customers,
        'total_sellers': total_sellers,
        'total_products': total_products,
        'total_orders': total_orders,
        'total_revenue': round(total_revenue, 2),
        'today_revenue': round(today_revenue, 2),
        'weekly_orders': weekly_orders
    }


def get_top_selling_products(limit=10):
    """Get top-selling products by order quantity."""
    results = db.session.query(
        Product,
        func.sum(OrderItem.quantity).label('total_sold')
    ).join(OrderItem).group_by(Product.id).order_by(
        func.sum(OrderItem.quantity).desc()
    ).limit(limit).all()

    return [{'product': r[0], 'total_sold': int(r[1])} for r in results]


def get_low_stock_products(threshold=10):
    """Get products with stock below threshold."""
    return Product.query.filter(
        Product.is_active == True,
        Product.stock < threshold
    ).order_by(Product.stock.asc()).all()


def get_recent_orders(limit=10):
    """Get most recent orders."""
    return Order.query.order_by(Order.created_at.desc()).limit(limit).all()


def get_revenue_by_period(days=30):
    """Get daily revenue for the last N days."""
    start_date = datetime.utcnow() - timedelta(days=days)
    orders = Order.query.filter(Order.created_at >= start_date).all()

    daily_revenue = {}
    for order in orders:
        date_key = order.created_at.strftime('%Y-%m-%d')
        daily_revenue[date_key] = daily_revenue.get(date_key, 0) + order.total

    # Fill in missing dates with 0
    result = []
    current = start_date.date()
    end = datetime.utcnow().date()
    while current <= end:
        date_str = current.strftime('%Y-%m-%d')
        result.append({
            'date': date_str,
            'revenue': round(daily_revenue.get(date_str, 0), 2)
        })
        current += timedelta(days=1)

    return result


def get_category_distribution():
    """Get product count per category."""
    results = db.session.query(
        Category.name,
        func.count(Product.id).label('count')
    ).join(Product).filter(Product.is_active == True).group_by(Category.name).all()

    return [{'category': r[0], 'count': r[1]} for r in results]


def get_order_status_distribution():
    """Get order count by status."""
    results = db.session.query(
        Order.status,
        func.count(Order.id).label('count')
    ).group_by(Order.status).all()

    return [{'status': r[0], 'count': r[1]} for r in results]


def get_trending_products(limit=10):
    """Get products with highest demand + trend scores."""
    return Product.query.filter_by(is_active=True).order_by(
        (Product.demand_score + Product.trend_score).desc()
    ).limit(limit).all()


def get_seller_stats(seller_profile_id):
    """Get stats for a specific seller."""
    products = Product.query.filter_by(seller_id=seller_profile_id, is_active=True).all()
    product_ids = [p.id for p in products]

    total_products = len(products)
    total_stock = sum(p.stock for p in products)
    low_stock = sum(1 for p in products if p.stock < 10)

    # Orders containing seller's products
    if product_ids:
        order_items = OrderItem.query.filter(OrderItem.product_id.in_(product_ids)).all()
        total_sold = sum(oi.quantity for oi in order_items)
        total_revenue = sum(oi.price_at_purchase * oi.quantity for oi in order_items)
    else:
        total_sold = 0
        total_revenue = 0

    from models import SellerInquiry
    pending_inquiries = SellerInquiry.query.filter_by(
        seller_id=seller_profile_id, status='pending'
    ).count()

    return {
        'total_products': total_products,
        'total_stock': total_stock,
        'low_stock': low_stock,
        'total_sold': total_sold,
        'total_revenue': round(total_revenue, 2),
        'pending_inquiries': pending_inquiries
    }
