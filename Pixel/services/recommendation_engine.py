"""AI Recommendation Engine - content-based + collaborative filtering."""
from models import Product, BrowsingHistory, CartItem, Order, OrderItem, ProductRelation, Category
from extensions import db
from sqlalchemy import func


def get_recommendations(user_id=None, limit=8):
    """Get personalized product recommendations for a user."""
    if not user_id:
        return get_trending_products(limit)

    scored_products = {}

    # 1. Category interest from browsing history
    recent_views = BrowsingHistory.query.filter_by(user_id=user_id)\
        .order_by(BrowsingHistory.viewed_at.desc()).limit(20).all()

    viewed_product_ids = set()
    category_counts = {}
    for view in recent_views:
        viewed_product_ids.add(view.product_id)
        product = Product.query.get(view.product_id)
        if product:
            category_counts[product.category_id] = category_counts.get(product.category_id, 0) + 1

    # Score products in frequently viewed categories
    if category_counts:
        top_categories = sorted(category_counts.items(), key=lambda x: x[1], reverse=True)[:3]
        for cat_id, count in top_categories:
            products_in_cat = Product.query.filter_by(category_id=cat_id, is_active=True).all()
            for p in products_in_cat:
                if p.id not in viewed_product_ids:
                    scored_products[p.id] = scored_products.get(p.id, 0) + (count * 3)

    # 2. Cart-based similarity
    cart_items = CartItem.query.filter_by(user_id=user_id).all()
    cart_product_ids = set()
    for item in cart_items:
        cart_product_ids.add(item.product_id)
        product = Product.query.get(item.product_id)
        if product:
            # Find products in same category
            similar = Product.query.filter(
                Product.category_id == product.category_id,
                Product.id != product.id,
                Product.is_active == True
            ).limit(5).all()
            for s in similar:
                if s.id not in cart_product_ids:
                    scored_products[s.id] = scored_products.get(s.id, 0) + 4

    # 3. Order history based
    past_orders = Order.query.filter_by(user_id=user_id).all()
    ordered_product_ids = set()
    for order in past_orders:
        for item in order.items:
            ordered_product_ids.add(item.product_id)
            product = Product.query.get(item.product_id)
            if product:
                similar = Product.query.filter(
                    Product.category_id == product.category_id,
                    Product.id != product.id,
                    Product.is_active == True
                ).limit(3).all()
                for s in similar:
                    if s.id not in ordered_product_ids:
                        scored_products[s.id] = scored_products.get(s.id, 0) + 2

    # 4. Product relations bonus
    all_interacted = viewed_product_ids | cart_product_ids | ordered_product_ids
    for pid in all_interacted:
        relations = ProductRelation.query.filter_by(product_id=pid).all()
        for rel in relations:
            if rel.related_product_id not in all_interacted:
                scored_products[rel.related_product_id] = scored_products.get(rel.related_product_id, 0) + 5

    # 5. Trend bonus
    for pid, score in list(scored_products.items()):
        product = Product.query.get(pid)
        if product:
            scored_products[pid] += product.trend_score * 2 + product.demand_score * 1.5

    # Exclude already interacted products
    exclude_ids = viewed_product_ids | cart_product_ids | ordered_product_ids
    for eid in exclude_ids:
        scored_products.pop(eid, None)

    # Sort by score and return top products
    sorted_products = sorted(scored_products.items(), key=lambda x: x[1], reverse=True)[:limit]

    if len(sorted_products) < limit:
        # Fill with trending products
        trending = get_trending_products(limit - len(sorted_products),
                                          exclude_ids=set(p[0] for p in sorted_products) | exclude_ids)
        result_ids = [p[0] for p in sorted_products]
        result = Product.query.filter(Product.id.in_(result_ids)).all() if result_ids else []
        result.extend(trending)
        return result[:limit]

    result_ids = [p[0] for p in sorted_products]
    return Product.query.filter(Product.id.in_(result_ids)).all()


def get_trending_products(limit=8, exclude_ids=None):
    """Get trending products based on demand and trend scores."""
    query = Product.query.filter_by(is_active=True)
    if exclude_ids:
        query = query.filter(~Product.id.in_(exclude_ids))
    return query.order_by(
        (Product.demand_score + Product.trend_score).desc()
    ).limit(limit).all()


def get_similar_products(product_id, limit=4):
    """Get products similar to a given product."""
    product = Product.query.get(product_id)
    if not product:
        return []

    # First check explicit relations
    relations = ProductRelation.query.filter_by(
        product_id=product_id, relation_type='similar'
    ).limit(limit).all()

    related_ids = [r.related_product_id for r in relations]
    result = Product.query.filter(Product.id.in_(related_ids)).all() if related_ids else []

    # Fill remaining with same-category products
    if len(result) < limit:
        remaining = limit - len(result)
        existing_ids = [p.id for p in result] + [product_id]
        more = Product.query.filter(
            Product.category_id == product.category_id,
            ~Product.id.in_(existing_ids),
            Product.is_active == True
        ).order_by(Product.demand_score.desc()).limit(remaining).all()
        result.extend(more)

    return result[:limit]


def get_recommendation_reasons(user_id, product_id):
    """Return a human-readable reason for why a product was recommended."""
    reasons = []

    # Check browsing history
    viewed = BrowsingHistory.query.filter_by(user_id=user_id).all()
    viewed_categories = set()
    for v in viewed:
        p = Product.query.get(v.product_id)
        if p:
            viewed_categories.add(p.category_id)

    product = Product.query.get(product_id)
    if product and product.category_id in viewed_categories:
        reasons.append(f"Based on your interest in {product.category.name}")

    if product and product.trend_score > 0.7:
        reasons.append("Trending now")

    if product and product.demand_score > 0.7:
        reasons.append("Popular choice")

    # Check relations
    cart_items = CartItem.query.filter_by(user_id=user_id).all()
    for item in cart_items:
        rel = ProductRelation.query.filter_by(
            product_id=item.product_id, related_product_id=product_id
        ).first()
        if rel:
            reasons.append("Complements items in your cart")
            break

    return reasons if reasons else ["Recommended for you"]
