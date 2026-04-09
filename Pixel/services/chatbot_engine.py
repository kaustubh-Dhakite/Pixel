"""Rule-based AI Chatbot Engine for PixelShop."""
from models import Product, Category, CartItem, Order
from extensions import db
import re


# Intent patterns for classification
INTENT_PATTERNS = {
    'greeting': [
        r'\b(hi|hello|hey|howdy|greetings|good\s*(morning|afternoon|evening))\b'
    ],
    'farewell': [
        r'\b(bye|goodbye|see you|later|thanks|thank you|quit|exit)\b'
    ],
    'product_search': [
        r'\b(search|find|show|look for|looking for|where|want|need|buy|get)\b.*\b(product|item|laptop|phone|shoe|headphone|fashion|accessor)',
        r'\b(search|find|show|look)\b\s+(.+)',
        r'\b(any|have|got)\b.*\b(product|item|laptop|phone|shoe|headphone)\b'
    ],
    'price_query': [
        r'\b(price|cost|how much|expensive|cheap|affordable|budget|deal|discount|offer)\b',
        r'\b(smart price|dynamic price|best price)\b'
    ],
    'stock_query': [
        r'\b(stock|available|availability|in stock|out of stock|left|remaining)\b'
    ],
    'cart_help': [
        r'\b(cart|basket|add to cart|remove|checkout|my cart|shopping cart)\b'
    ],
    'order_help': [
        r'\b(order|orders|my order|order status|track|tracking|delivery|shipped)\b'
    ],
    'category_browse': [
        r'\b(category|categories|laptop|phone|shoe|headphone|fashion|accessor|browse)\b'
    ],
    'seller_connect': [
        r'\b(seller|vendor|contact seller|talk to seller|seller info|store)\b'
    ],
    'recommendation': [
        r'\b(recommend|suggestion|suggest|what should|popular|trending|best seller|top)\b'
    ],
    'help': [
        r'\b(help|support|assist|how to|how do|what can|guide)\b'
    ]
}


def classify_intent(message):
    """Classify the user's message into an intent."""
    message_lower = message.lower().strip()

    for intent, patterns in INTENT_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, message_lower):
                return intent

    return 'general'


def extract_search_terms(message):
    """Extract potential product search terms from a message."""
    message_lower = message.lower()
    # Remove common words
    stop_words = {'search', 'find', 'show', 'me', 'a', 'an', 'the', 'for', 'i', 'want',
                  'need', 'looking', 'look', 'please', 'can', 'you', 'do', 'have', 'any',
                  'some', 'buy', 'get', 'where', 'is', 'are', 'to'}
    words = message_lower.split()
    search_terms = [w for w in words if w not in stop_words and len(w) > 2]
    return ' '.join(search_terms)


def search_products_for_chat(query, limit=5):
    """Search products matching the chatbot query."""
    if not query:
        return []
    terms = query.split()
    products = []
    for term in terms:
        results = Product.query.filter(
            Product.is_active == True,
            db.or_(
                Product.name.ilike(f'%{term}%'),
                Product.description.ilike(f'%{term}%')
            )
        ).limit(limit).all()
        for p in results:
            if p not in products:
                products.append(p)
    return products[:limit]


def get_bot_response(message, user_id=None):
    """Generate a chatbot response based on the user's message."""
    intent = classify_intent(message)

    if intent == 'greeting':
        return {
            "text": "Hello! 👋 Welcome to PixelShop! I'm your AI shopping assistant. I can help you find products, check prices, manage your cart, or connect with sellers. What are you looking for today?",
            "intent": intent,
            "products": [],
            "actions": [
                {"label": "Browse Products", "url": "/products"},
                {"label": "View Categories", "url": "/products"},
                {"label": "My Cart", "url": "/cart"}
            ]
        }

    elif intent == 'farewell':
        return {
            "text": "Thank you for shopping with PixelShop! 🛍️ Have a wonderful day! Come back anytime you need help.",
            "intent": intent,
            "products": [],
            "actions": []
        }

    elif intent == 'product_search':
        search_terms = extract_search_terms(message)
        products = search_products_for_chat(search_terms)
        if products:
            product_list = "\n".join([
                f"• **{p.name}** - ${p.display_price:.2f} {'🔥' if p.discount_percent > 0 else ''}"
                for p in products
            ])
            return {
                "text": f"I found these products for you! 🎯\n\n{product_list}\n\nWould you like more details on any of these?",
                "intent": intent,
                "products": [{"id": p.id, "name": p.name, "price": p.display_price, "image": p.image_url} for p in products],
                "actions": [{"label": f"View {p.name[:20]}", "url": f"/product/{p.id}"} for p in products[:3]]
            }
        return {
            "text": f"I couldn't find products matching '{search_terms}'. Try browsing our categories or refining your search! 🔍",
            "intent": intent,
            "products": [],
            "actions": [{"label": "Browse All Products", "url": "/products"}]
        }

    elif intent == 'price_query':
        search_terms = extract_search_terms(message)
        products = search_products_for_chat(search_terms) if search_terms else []
        if products:
            price_info = "\n".join([
                f"• **{p.name}**: Original ${p.price:.2f} → Smart Price ${p.display_price:.2f} {'💰 Save!' if p.discount_percent > 0 else ''}"
                for p in products
            ])
            return {
                "text": f"Here are the prices! 💵\n\n{price_info}\n\nOur Smart Pricing adjusts based on demand and availability.",
                "intent": intent,
                "products": [{"id": p.id, "name": p.name, "price": p.display_price} for p in products],
                "actions": [{"label": f"View {p.name[:20]}", "url": f"/product/{p.id}"} for p in products[:3]]
            }
        return {
            "text": "Our Smart Pricing system dynamically adjusts prices based on demand, stock, and trends. 📈 You might find great deals on products with high stock levels! Browse products to see current prices.",
            "intent": intent,
            "products": [],
            "actions": [{"label": "Browse Deals", "url": "/products"}]
        }

    elif intent == 'stock_query':
        search_terms = extract_search_terms(message)
        products = search_products_for_chat(search_terms) if search_terms else []
        if products:
            stock_info = "\n".join([
                f"• **{p.name}**: {'✅ In Stock' if p.stock > 0 else '❌ Out of Stock'} ({p.stock} available)"
                for p in products
            ])
            return {
                "text": f"Here's the stock status! 📦\n\n{stock_info}",
                "intent": intent,
                "products": [{"id": p.id, "name": p.name, "stock": p.stock} for p in products],
                "actions": []
            }
        return {
            "text": "To check stock availability, please tell me the product name. For example: 'Is the gaming laptop in stock?' 📦",
            "intent": intent,
            "products": [],
            "actions": [{"label": "Browse Products", "url": "/products"}]
        }

    elif intent == 'cart_help':
        if user_id:
            cart_items = CartItem.query.filter_by(user_id=user_id).all()
            if cart_items:
                total = sum(item.product.display_price * item.quantity for item in cart_items)
                return {
                    "text": f"Your cart has {len(cart_items)} item(s) totaling ${total:.2f}. 🛒 Ready to checkout?",
                    "intent": intent,
                    "products": [],
                    "actions": [
                        {"label": "View Cart", "url": "/cart"},
                        {"label": "Checkout", "url": "/checkout"}
                    ]
                }
            return {
                "text": "Your cart is empty! 🛒 Browse our products and add items you like.",
                "intent": intent,
                "products": [],
                "actions": [{"label": "Browse Products", "url": "/products"}]
            }
        return {
            "text": "To manage your cart, please log in first. You can add products from any product page! 🛒",
            "intent": intent,
            "products": [],
            "actions": [
                {"label": "Login", "url": "/login"},
                {"label": "Browse Products", "url": "/products"}
            ]
        }

    elif intent == 'order_help':
        if user_id:
            orders = Order.query.filter_by(user_id=user_id).order_by(Order.created_at.desc()).limit(3).all()
            if orders:
                order_list = "\n".join([
                    f"• Order **{o.order_number}** - {o.status.title()} - ${o.total:.2f}"
                    for o in orders
                ])
                return {
                    "text": f"Here are your recent orders! 📋\n\n{order_list}",
                    "intent": intent,
                    "products": [],
                    "actions": [{"label": "View All Orders", "url": "/orders"}]
                }
            return {
                "text": "You haven't placed any orders yet. Start shopping! 🛍️",
                "intent": intent,
                "products": [],
                "actions": [{"label": "Browse Products", "url": "/products"}]
            }
        return {
            "text": "Please log in to view your orders. 📋",
            "intent": intent,
            "products": [],
            "actions": [{"label": "Login", "url": "/login"}]
        }

    elif intent == 'category_browse':
        categories = Category.query.all()
        cat_list = "\n".join([f"• {c.icon} **{c.name}**" for c in categories])
        return {
            "text": f"Here are our categories! 📂\n\n{cat_list}\n\nClick any category to explore!",
            "intent": intent,
            "products": [],
            "actions": [{"label": c.name, "url": f"/products?category={c.slug}"} for c in categories]
        }

    elif intent == 'seller_connect':
        return {
            "text": "You can contact any seller directly from their product page! 🤝 Look for the 'Contact Seller' button on product details. You'll be able to send messages and track responses.",
            "intent": intent,
            "products": [],
            "actions": [{"label": "Browse Products", "url": "/products"}]
        }

    elif intent == 'recommendation':
        trending = Product.query.filter_by(is_active=True).order_by(
            (Product.demand_score + Product.trend_score).desc()
        ).limit(5).all()
        if trending:
            rec_list = "\n".join([
                f"• **{p.name}** - ${p.display_price:.2f} 🌟"
                for p in trending
            ])
            return {
                "text": f"Here are our top picks! 🏆\n\n{rec_list}",
                "intent": intent,
                "products": [{"id": p.id, "name": p.name, "price": p.display_price, "image": p.image_url} for p in trending],
                "actions": [{"label": f"View {p.name[:20]}", "url": f"/product/{p.id}"} for p in trending[:3]]
            }
        return {
            "text": "Check out our products page for the latest items! 🌟",
            "intent": intent,
            "products": [],
            "actions": [{"label": "Browse Products", "url": "/products"}]
        }

    elif intent == 'help':
        return {
            "text": "I can help you with: 🤖\n\n• 🔍 **Product Search** - 'Find laptops'\n• 💰 **Price Info** - 'How much is the gaming laptop?'\n• 📦 **Stock Check** - 'Is the wireless mouse in stock?'\n• 🛒 **Cart Help** - 'Show my cart'\n• 📋 **Order Status** - 'Where is my order?'\n• 📂 **Categories** - 'Show categories'\n• 🤝 **Seller Contact** - 'How to contact seller?'\n• 🌟 **Recommendations** - 'What's popular?'\n\nJust type your question!",
            "intent": intent,
            "products": [],
            "actions": []
        }

    else:
        # General fallback - try product search
        search_terms = extract_search_terms(message)
        if search_terms:
            products = search_products_for_chat(search_terms)
            if products:
                product_list = "\n".join([
                    f"• **{p.name}** - ${p.display_price:.2f}"
                    for p in products
                ])
                return {
                    "text": f"I found some products that might match: 🔍\n\n{product_list}",
                    "intent": "product_search",
                    "products": [{"id": p.id, "name": p.name, "price": p.display_price, "image": p.image_url} for p in products],
                    "actions": [{"label": f"View {p.name[:20]}", "url": f"/product/{p.id}"} for p in products[:3]]
                }

        return {
            "text": "I'm not sure what you're looking for. 🤔 Try asking about:\n• Products & prices\n• Stock availability\n• Cart & orders\n• Categories\n\nOr type **help** for all options!",
            "intent": "unknown",
            "products": [],
            "actions": [
                {"label": "Browse Products", "url": "/products"},
                {"label": "Help", "url": "#"}
            ]
        }
