"""Product routes - listing, search, filter, detail."""
from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import current_user
from models import Product, Category, BrowsingHistory
from services.recommendation_engine import get_recommendations, get_similar_products
from services.pricing_engine import get_price_insight
from extensions import db

products_bp = Blueprint('products', __name__)


@products_bp.route('/products')
def product_list():
    """Product listing with search and category filtering."""
    page = request.args.get('page', 1, type=int)
    per_page = 12
    category_slug = request.args.get('category', '')
    search_query = request.args.get('q', '').strip()
    sort_by = request.args.get('sort', 'newest')

    query = Product.query.filter_by(is_active=True)

    # Category filter
    if category_slug:
        category = Category.query.filter_by(slug=category_slug).first()
        if category:
            query = query.filter_by(category_id=category.id)

    # Search filter
    if search_query:
        query = query.filter(
            db.or_(
                Product.name.ilike(f'%{search_query}%'),
                Product.description.ilike(f'%{search_query}%')
            )
        )

    # Sorting
    if sort_by == 'price_low':
        query = query.order_by(Product.smart_price.asc())
    elif sort_by == 'price_high':
        query = query.order_by(Product.smart_price.desc())
    elif sort_by == 'popular':
        query = query.order_by((Product.demand_score + Product.trend_score).desc())
    else:  # newest
        query = query.order_by(Product.created_at.desc())

    # Paginate
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    products = pagination.items
    categories = Category.query.all()

    return render_template('products.html',
                         products=products,
                         categories=categories,
                         pagination=pagination,
                         current_category=category_slug,
                         search_query=search_query,
                         sort_by=sort_by)


@products_bp.route('/product/<int:product_id>')
def product_detail(product_id):
    """Single product detail page."""
    product = Product.query.get_or_404(product_id)

    # Track browsing history
    if current_user.is_authenticated:
        history = BrowsingHistory(
            user_id=current_user.id,
            product_id=product_id
        )
        db.session.add(history)
        db.session.commit()

    # Get price insight
    price_insight = get_price_insight(product)

    # Get similar products
    similar_products = get_similar_products(product_id, limit=4)

    return render_template('product_detail.html',
                         product=product,
                         price_insight=price_insight,
                         similar_products=similar_products)
