"""Smart Cart Assistant - suggests complementary products."""
from models import Product, ProductRelation, CartItem
from extensions import db


def get_cart_suggestions(user_id, limit=4):
    """Get complementary product suggestions based on cart contents."""
    cart_items = CartItem.query.filter_by(user_id=user_id).all()
    if not cart_items:
        return []

    cart_product_ids = {item.product_id for item in cart_items}
    suggested_products = {}

    for item in cart_items:
        # Find complementary products through relations
        relations = ProductRelation.query.filter(
            ProductRelation.product_id == item.product_id,
            ProductRelation.relation_type == 'complementary'
        ).all()

        for rel in relations:
            if rel.related_product_id not in cart_product_ids:
                product = Product.query.get(rel.related_product_id)
                if product and product.is_active and product.stock > 0:
                    score = suggested_products.get(product.id, {}).get('score', 0) + 3
                    suggested_products[product.id] = {
                        'product': product,
                        'score': score,
                        'reason': f"Goes well with {item.product.name}"
                    }

        # Also find products in same category that complement
        product = Product.query.get(item.product_id)
        if product:
            same_cat = Product.query.filter(
                Product.category_id == product.category_id,
                Product.id != product.id,
                ~Product.id.in_(cart_product_ids),
                Product.is_active == True,
                Product.stock > 0
            ).order_by(Product.demand_score.desc()).limit(3).all()

            for sp in same_cat:
                if sp.id not in suggested_products:
                    suggested_products[sp.id] = {
                        'product': sp,
                        'score': 1,
                        'reason': f"Popular in {product.category.name}"
                    }

    # Sort by score and return top suggestions
    sorted_suggestions = sorted(
        suggested_products.values(),
        key=lambda x: x['score'],
        reverse=True
    )[:limit]

    return [
        {
            'product': s['product'],
            'reason': s['reason']
        }
        for s in sorted_suggestions
    ]
