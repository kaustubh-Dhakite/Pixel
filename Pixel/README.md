# 🛍️ PixelShop — AI-Powered Intelligent Commerce Platform

> **Hackathon MVP** | Full-Stack | AI-Driven | Voice-Enabled | Multi-Role

PixelShop transforms e-commerce from a static transactional system into a **dynamic AI-driven decision platform** with smart recommendations, dynamic pricing, voice search, personalized chatbot, seller connectivity, and intelligent automation.

---

## ✨ AI Feature Highlights

| Feature | Description |
|---|---|
| 🧠 **Smart Recommendations** | Personalized based on browsing, cart, orders & product relations |
| ⚡ **Dynamic Pricing** | Real-time adjustments using stock, demand & trend scores |
| 🤖 **AI Chatbot** | Product-aware rule-based assistant with intent classification |
| 🎙️ **Voice Search** | Web Speech API — "Search laptops", "Open cart", etc. |
| 🛒 **Smart Cart Assistant** | Complementary product suggestions from product relations |
| 🤝 **Seller Connect** | Direct customer-to-seller inquiry system with response tracking |
| 🧾 **Auto Invoice** | Printable invoices generated automatically after checkout |
| 📊 **Analytics Dashboard** | Revenue charts, top products, stock alerts, pricing stats |

---

## 🚀 Quick Start (Local)

### Prerequisites
- Python 3.10+
- pip

### 1. Install Dependencies
```bash
cd d:\Pixel
pip install -r requirements.txt
```

### 2. Configure Environment (Optional)
```bash
cp .env.example .env
# Edit .env if you want MySQL or a custom secret key
```

### 3. Seed the Database
```bash
python seed_data.py
```
This creates all tables, sample products, users, orders, browsing history, and product relations.

### 4. Run the App
```bash
python app.py
```

Visit: **http://127.0.0.1:5000**

---

## 🔑 Demo Accounts

| Role | Email | Password |
|---|---|---|
| 👑 **Admin** | admin@pixelshop.com | admin123 |
| 🛍️ **Customer** | customer@pixelshop.com | customer123 |
| 🏪 **Seller** | seller@pixelshop.com | seller123 |

> 💡 The **Login page** has a **one-click demo fill** panel for quick testing!

---

## 🗂️ Project Structure

```
PixelShop/
├── app.py                   # Flask app factory & main entry point
├── config.py                # Dev/Prod/SQLite/MySQL configurations
├── extensions.py            # SQLAlchemy & Flask-Login setup
├── seed_data.py             # Demo data seeder (21 products, 7 users)
├── schema.sql               # MySQL-compatible schema reference
├── requirements.txt
├── .env.example
│
├── models/                  # SQLAlchemy ORM models
│   ├── user.py             # User, SellerProfile
│   ├── product.py          # Product, PriceHistory, ProductRelation
│   ├── category.py         # Category
│   ├── cart.py             # CartItem
│   ├── order.py            # Order, OrderItem
│   ├── history.py          # BrowsingHistory, ChatbotLog
│   ├── inquiry.py          # SellerInquiry
│   └── recommendation.py   # (Extended recommendation tracking)
│
├── routes/                  # Flask Blueprints
│   ├── auth_routes.py      # Login, register, logout
│   ├── product_routes.py   # Listing, search, detail
│   ├── cart_routes.py      # Cart CRUD
│   ├── order_routes.py     # Checkout, orders, invoice
│   ├── seller_routes.py    # Seller dashboard & management
│   ├── admin_routes.py     # Admin panel
│   └── api_routes.py       # AJAX: chatbot, recommendations, search
│
├── services/                # AI & Business Logic
│   ├── recommendation_engine.py  # Multi-signal recommendations
│   ├── pricing_engine.py         # Dynamic smart pricing
│   ├── chatbot_engine.py         # Rule-based intent chatbot
│   ├── cart_assistant.py         # Complementary suggestions
│   ├── analytics_service.py      # Dashboard stats & charts
│   ├── invoice_service.py        # Invoice data generation
│   └── fraud_detector.py         # Basic fraud flagging
│
├── templates/               # Jinja2 HTML templates (19 pages)
├── static/
│   ├── css/style.css       # Complete design system (~2400 lines)
│   └── js/
│       ├── main.js         # Core UI interactions
│       ├── chatbot.js      # Chatbot widget controller
│       ├── voice.js        # Web Speech API voice search
│       └── seller_connect.js  # Inquiry modal
└── utils/
    ├── helpers.py          # Currency format, time_ago, badge classes
    └── decorators.py       # role_required, seller_required, admin_required
```

---

## 🗄️ Database

### Default: SQLite (zero setup)
The app uses SQLite by default — no database installation needed.

### Optional: MySQL
Set the `DATABASE_URL` environment variable:
```env
DATABASE_URL=mysql+pymysql://user:password@localhost/pixelshop
```

Then install: `pip install PyMySQL`

---

## 🌐 Replit Deployment

1. Fork this project on Replit
2. Add secrets in Replit: `SECRET_KEY=your-secret-key`
3. In the Shell tab: `pip install -r requirements.txt && python seed_data.py`
4. Click **Run** — the app starts on port 5000
5. Replit exposes a public URL automatically

---

## 🎨 Design System

**Color Palette:**
- `#6F4A8E` — Deep Amethyst Purple (Primary)
- `#B47FA2` — Soft Wisteria Pink (Secondary)
- `#E6E6E6` — Light Cool Gray (Backgrounds)
- `#E8D3B5` — Warm Beige / Sand (Hero)
- `#7A76A8` — Muted Twilight Blue-Purple (Accents)

**Design Principles:**
- Glassmorphism hero cards
- Smooth CSS transitions & micro-animations
- Floating chatbot widget
- Voice search with real-time feedback
- Responsive (mobile → desktop)

---

## 📊 Database Tables

| Table | Purpose |
|---|---|
| `users` | All user accounts (customer/seller/admin) |
| `seller_profiles` | Seller store info |
| `categories` | Product categories |
| `products` | Products with smart pricing fields |
| `cart_items` | Shopping cart |
| `orders` | Order headers |
| `order_items` | Order line items |
| `browsing_history` | User product views (for recommendations) |
| `chatbot_logs` | Chatbot conversation logs |
| `price_history` | Dynamic pricing change log |
| `product_relations` | Product relationships (similar/complementary) |
| `seller_inquiries` | Customer-to-seller messages |

---

## 🤖 AI Engine Explanations

### Recommendation Engine
Multi-signal scoring:
1. **Browsing history** → Category interest (×3 per view)
2. **Cart contents** → Same-category products (×4)
3. **Order history** → Related categories (×2)
4. **Product relations** → Explicit complementary/similar links (×5)
5. **Trend/demand bonus** → Score × (trend + demand × 1.5)

### Dynamic Pricing Formula
```
adjustment = stock_factor + demand_factor + trend_factor
stock_factor  = (50 - stock) / 500  [capped ±10%→+15%]
demand_factor = demand_score × 8%
trend_factor  = trend_score × 5%
smart_price   = base_price × (1 + adjustment)  [cap: 50%→130%]
```

### Chatbot
Intent classification using regex patterns → product-aware responses with action buttons and product card links.

---

## 📣 Hackathon Pitch Summary

> "PixelShop is not just another e-commerce site — it's an intelligent commerce **decision engine**. Every product view, cart action, and purchase trains its AI to surface the right product at the right price at the right time. Voice commands, direct seller communication, and a 24/7 AI assistant make shopping as natural as conversation."

**Key Demo Points:**
1. Login as customer → see personalized recommendations
2. Browse products → see dynamic pricing badges
3. Use voice search → speak a product name
4. Open chatbot → ask for "trending laptops"
5. Go to product detail → contact seller
6. Add to cart → see smart cart suggestions
7. Checkout → view printable invoice
8. Login as admin → see analytics charts + trigger smart price update
9. Login as seller → see dashboard + respond to inquiry

---

## 📋 Requirements

```
Flask==3.0.0
Flask-SQLAlchemy==3.1.1
Flask-Login==0.6.3
Werkzeug==3.0.1
python-dotenv==1.0.0
SQLAlchemy==2.0.23
```

---

*Built for hackathon demo. MIT License.*
