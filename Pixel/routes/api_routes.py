"""API routes - AJAX endpoints for chatbot, recommendations, cart, voice."""
from flask import Blueprint, request, jsonify
from flask_login import current_user
from models import Product, CartItem, ChatbotLog, SellerInquiry
from services.chatbot_engine import get_bot_response
from services.recommendation_engine import get_recommendations
from services.cart_assistant import get_cart_suggestions
from extensions import db

api_bp = Blueprint('api', __name__, url_prefix='/api')


@api_bp.route('/chatbot', methods=['POST'])
def chatbot():
    """Chatbot API endpoint."""
    data = request.get_json()
    message = data.get('message', '').strip()

    if not message:
        return jsonify({'error': 'No message provided'}), 400

    user_id = current_user.id if current_user.is_authenticated else None
    response = get_bot_response(message, user_id=user_id)

    # Log conversation
    if user_id:
        log = ChatbotLog(
            user_id=user_id,
            user_message=message,
            bot_response=response['text']
        )
        db.session.add(log)
        db.session.commit()

    return jsonify(response)


@api_bp.route('/recommendations')
def recommendations():
    """Get product recommendations."""
    user_id = current_user.id if current_user.is_authenticated else None
    products = get_recommendations(user_id=user_id, limit=8)

    return jsonify({
        'products': [{
            'id': p.id,
            'name': p.name,
            'price': p.price,
            'smart_price': p.display_price,
            'image_url': p.image_url,
            'category': p.category.name if p.category else '',
            'discount_percent': p.discount_percent
        } for p in products]
    })


@api_bp.route('/cart/count')
def cart_count():
    """Get current cart item count."""
    if current_user.is_authenticated:
        count = CartItem.query.filter_by(user_id=current_user.id).count()
        return jsonify({'count': count})
    return jsonify({'count': 0})


@api_bp.route('/cart/suggestions')
def cart_suggestions():
    """Get smart cart suggestions."""
    if not current_user.is_authenticated:
        return jsonify({'suggestions': []})

    suggestions = get_cart_suggestions(current_user.id, limit=4)
    return jsonify({
        'suggestions': [{
            'id': s['product'].id,
            'name': s['product'].name,
            'price': s['product'].display_price,
            'image_url': s['product'].image_url,
            'reason': s['reason']
        } for s in suggestions]
    })


@api_bp.route('/search')
def search():
    """Voice/text search endpoint."""
    query = request.args.get('q', '').strip()
    if not query:
        return jsonify({'products': []})

    products = Product.query.filter(
        Product.is_active == True,
        db.or_(
            Product.name.ilike(f'%{query}%'),
            Product.description.ilike(f'%{query}%')
        )
    ).limit(10).all()

    return jsonify({
        'products': [{
            'id': p.id,
            'name': p.name,
            'price': p.price,
            'smart_price': p.display_price,
            'image_url': p.image_url,
            'category': p.category.name if p.category else ''
        } for p in products]
    })


@api_bp.route('/inquiry', methods=['POST'])
def send_inquiry():
    """Send inquiry to seller."""
    if not current_user.is_authenticated:
        return jsonify({'error': 'Please log in to contact seller'}), 401

    data = request.get_json()
    product_id = data.get('product_id')
    seller_id = data.get('seller_id')
    subject = data.get('subject', '').strip()
    message = data.get('message', '').strip()

    if not message or not seller_id:
        return jsonify({'error': 'Message and seller are required'}), 400

    inquiry = SellerInquiry(
        customer_id=current_user.id,
        seller_id=seller_id,
        product_id=product_id,
        subject=subject,
        message=message,
        status='pending'
    )
    db.session.add(inquiry)
    db.session.commit()

    return jsonify({'success': True, 'message': 'Inquiry sent successfully!'})
