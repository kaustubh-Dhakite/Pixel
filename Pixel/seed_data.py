"""
PixelShop - Database Seed Script
Creates realistic demo data: users, categories, products, orders, relations, etc.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from extensions import db
from models import (
    User, SellerProfile, Category, Product, CartItem,
    Order, OrderItem, BrowsingHistory, ProductRelation,
    SellerInquiry, ChatbotLog
)
from services.pricing_engine import calculate_smart_price
from datetime import datetime, timedelta
import random


def seed():
    app = create_app()
    with app.app_context():
        print("🗑️  Clearing existing data...")
        db.drop_all()
        db.create_all()

        # ===================== USERS =====================
        print("👤 Creating users...")

        admin = User(username='admin', email='admin@pixelshop.com', role='admin',
                     first_name='Admin', last_name='PixelShop')
        admin.set_password('admin123')
        db.session.add(admin)

        customer1 = User(username='rahulverma', email='customer@pixelshop.com', role='customer',
                        first_name='Rahul', last_name='Verma', phone='+91-98765-43210',
                        address='42, MG Road, Koramangala, Bengaluru, Karnataka 560034')
        customer1.set_password('customer123')

        customer2 = User(username='priyasharma', email='jane@pixelshop.com', role='customer',
                        first_name='Priya', last_name='Sharma', phone='+91-91234-56789',
                        address='15, Sector 18, Noida, Uttar Pradesh 201301')
        customer2.set_password('customer123')

        customer3 = User(username='amitkumar', email='mike@pixelshop.com', role='customer',
                        first_name='Amit', last_name='Kumar', phone='+91-94567-89012')
        customer3.set_password('customer123')

        db.session.add_all([customer1, customer2, customer3])

        seller_user1 = User(username='techstore', email='seller@pixelshop.com', role='seller',
                           first_name='Alex', last_name='Tech')
        seller_user1.set_password('seller123')

        seller_user2 = User(username='fashionhub', email='fashion@pixelshop.com', role='seller',
                           first_name='Sarah', last_name='Style')
        seller_user2.set_password('seller123')

        seller_user3 = User(username='gadgetworld', email='gadgets@pixelshop.com', role='seller',
                           first_name='Tom', last_name='Gadget')
        seller_user3.set_password('seller123')

        db.session.add_all([seller_user1, seller_user2, seller_user3])
        db.session.flush()

        # ===================== SELLER PROFILES =====================
        print("🏪 Creating seller profiles...")

        sp1 = SellerProfile(user_id=seller_user1.id, store_name='TechStore Pro',
                           description='Premium electronics and tech accessories. Quality guaranteed.',
                           contact_email='seller@pixelshop.com', rating=4.8)
        sp2 = SellerProfile(user_id=seller_user2.id, store_name='FashionHub',
                           description='Trendy fashion and lifestyle accessories for modern living.',
                           contact_email='fashion@pixelshop.com', rating=4.6)
        sp3 = SellerProfile(user_id=seller_user3.id, store_name='GadgetWorld',
                           description='Your one-stop shop for the latest gadgets and tech gear.',
                           contact_email='gadgets@pixelshop.com', rating=4.7)
        db.session.add_all([sp1, sp2, sp3])
        db.session.flush()

        # ===================== CATEGORIES =====================
        print("📂 Creating categories...")

        categories = [
            Category(name='Laptops', slug='laptops', icon='💻', description='Powerful laptops for work and play'),
            Category(name='Phones', slug='phones', icon='📱', description='Latest smartphones and mobile devices'),
            Category(name='Headphones', slug='headphones', icon='🎧', description='Premium audio headphones and earbuds'),
            Category(name='Shoes', slug='shoes', icon='👟', description='Stylish footwear for every occasion'),
            Category(name='Fashion', slug='fashion', icon='👕', description='Trendy clothing and fashion items'),
            Category(name='Accessories', slug='accessories', icon='⌚', description='Tech and lifestyle accessories'),
        ]
        db.session.add_all(categories)
        db.session.flush()

        cat_map = {c.slug: c for c in categories}

        # ===================== PRODUCTS =====================
        print("📦 Creating products...")

        products_data = [
            # Laptops — realistic Indian market prices (₹55k–₹2.2L range)
            {'name': 'ProBook Ultra 15"', 'desc': 'Ultra-thin laptop with 15.6\" 4K display, Intel i9 processor, 32GB RAM, 1TB SSD. Perfect for professionals and creators.', 'price': 129999, 'stock': 25, 'cat': 'laptops', 'seller': sp1, 'demand': 0.85, 'trend': 0.9,
             'img': 'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=400&h=300&fit=crop&q=80'},
            {'name': 'GameForce RTX Laptop', 'desc': 'High-performance gaming laptop with RTX 4070, 16GB RAM, 144Hz display. Dominate every game.', 'price': 154999, 'stock': 12, 'cat': 'laptops', 'seller': sp3, 'demand': 0.92, 'trend': 0.95,
             'img': 'https://images.unsplash.com/photo-1593642632559-0c6d3fc62b89?w=400&h=300&fit=crop&q=80'},
            {'name': 'SlimBook Air 13"', 'desc': 'Incredibly light 13\" laptop weighing just 2.2 lbs. M2 chip, 16GB RAM, all-day battery life.', 'price': 94999, 'stock': 40, 'cat': 'laptops', 'seller': sp1, 'demand': 0.78, 'trend': 0.82,
             'img': 'https://images.unsplash.com/photo-1541807084-5c52b6b3adef?w=400&h=300&fit=crop&q=80'},
            {'name': 'WorkStation Pro 17"', 'desc': '17-inch workstation laptop for engineering, 3D rendering, and data science. Xeon processor, 64GB RAM.', 'price': 219999, 'stock': 8, 'cat': 'laptops', 'seller': sp1, 'demand': 0.65, 'trend': 0.6,
             'img': 'https://images.unsplash.com/photo-1525547719571-a2d4ac8945e2?w=400&h=300&fit=crop&q=80'},

            # Phones — ₹13k–₹1.4L
            {'name': 'PixelPhone X Pro', 'desc': 'Flagship smartphone with 6.7\" OLED, 200MP camera, 5G connectivity, 5000mAh battery.', 'price': 89999, 'stock': 50, 'cat': 'phones', 'seller': sp3, 'demand': 0.88, 'trend': 0.92,
             'img': 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400&h=300&fit=crop&q=80'},
            {'name': 'BudgetPhone SE', 'desc': 'Affordable smartphone with great camera, long battery life, and smooth performance. Best value phone.', 'price': 13999, 'stock': 80, 'cat': 'phones', 'seller': sp3, 'demand': 0.72, 'trend': 0.65,
             'img': 'https://images.unsplash.com/photo-1512941937669-90a1b58e7e9c?w=400&h=300&fit=crop&q=80'},
            {'name': 'FoldPhone Flex', 'desc': 'Revolutionary foldable smartphone with dual AMOLED screens. Unfold the future.', 'price': 139999, 'stock': 6, 'cat': 'phones', 'seller': sp3, 'demand': 0.95, 'trend': 0.98,
             'img': 'https://images.unsplash.com/photo-1598327105666-5b89351aff97?w=400&h=300&fit=crop&q=80'},

            # Headphones — ₹8k–₹28k
            {'name': 'SoundMax Pro ANC', 'desc': 'Premium over-ear noise-cancelling headphones with 40h battery, Hi-Res Audio, and plush comfort.', 'price': 27999, 'stock': 35, 'cat': 'headphones', 'seller': sp1, 'demand': 0.82, 'trend': 0.85,
             'img': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&h=300&fit=crop&q=80'},
            {'name': 'BeatPods Wireless', 'desc': 'True wireless earbuds with deep bass, 8h playback, sweat-proof design. Perfect for workouts.', 'price': 8999, 'stock': 60, 'cat': 'headphones', 'seller': sp1, 'demand': 0.75, 'trend': 0.78,
             'img': 'https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=400&h=300&fit=crop&q=80'},
            {'name': 'StudioMax Headphones', 'desc': 'Professional studio-grade headphones with flat response and premium drivers. For musicians and producers.', 'price': 18999, 'stock': 20, 'cat': 'headphones', 'seller': sp1, 'demand': 0.68, 'trend': 0.62,
             'img': 'https://images.unsplash.com/photo-1484704849700-f032a568e944?w=400&h=300&fit=crop&q=80'},

            # Shoes — ₹4.5k–₹14k
            {'name': 'AirRun Pro Sneakers', 'desc': 'Lightweight running shoes with responsive cushioning, breathable mesh, and dynamic support.', 'price': 12999, 'stock': 45, 'cat': 'shoes', 'seller': sp2, 'demand': 0.8, 'trend': 0.75,
             'img': 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400&h=300&fit=crop&q=80'},
            {'name': 'UrbanWalk Classic', 'desc': 'Stylish casual sneakers for everyday wear. Premium leather, memory foam insole.', 'price': 6499, 'stock': 55, 'cat': 'shoes', 'seller': sp2, 'demand': 0.7, 'trend': 0.68,
             'img': 'https://images.unsplash.com/photo-1608231387042-66d1773070a5?w=400&h=300&fit=crop&q=80'},
            {'name': 'TrailBlazer Hiking Boots', 'desc': 'Rugged waterproof hiking boots with ankle support and Vibram sole for all terrains.', 'price': 9999, 'stock': 18, 'cat': 'shoes', 'seller': sp2, 'demand': 0.6, 'trend': 0.55,
             'img': 'https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=400&h=300&fit=crop&q=80'},

            # Fashion — ₹1.2k–₹12k
            {'name': 'TechWear Cyber Jacket', 'desc': 'Futuristic techwear jacket with waterproof coating, reflective details, and multiple pockets.', 'price': 11999, 'stock': 22, 'cat': 'fashion', 'seller': sp2, 'demand': 0.85, 'trend': 0.88,
             'img': 'https://images.unsplash.com/photo-1551698618-1dfe5d97d256?w=400&h=300&fit=crop&q=80'},
            {'name': 'Minimalist Tee Collection', 'desc': 'Premium organic cotton t-shirt in versatile colors. Clean design, perfect fit.', 'price': 1299, 'stock': 100, 'cat': 'fashion', 'seller': sp2, 'demand': 0.65, 'trend': 0.6,
             'img': 'https://images.unsplash.com/photo-1583743814966-8936f5b7be1a?w=400&h=300&fit=crop&q=80'},
            {'name': 'SmartFit Joggers', 'desc': 'Modern tapered joggers with moisture-wicking fabric, zippered pockets, and elastic cuff.', 'price': 2999, 'stock': 70, 'cat': 'fashion', 'seller': sp2, 'demand': 0.72, 'trend': 0.7,
             'img': 'https://images.unsplash.com/photo-1552902865-b72c031ac5ea?w=400&h=300&fit=crop&q=80'},

            # Accessories — ₹2.5k–₹22k
            {'name': 'ChronoX Smartwatch', 'desc': 'Advanced smartwatch with health monitoring, GPS, 7-day battery, and AMOLED display.', 'price': 21999, 'stock': 30, 'cat': 'accessories', 'seller': sp3, 'demand': 0.88, 'trend': 0.9,
             'img': 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400&h=300&fit=crop&q=80'},
            {'name': 'PowerBank Ultra 20000', 'desc': '20000mAh portable charger with USB-C PD 65W fast charging. Charge your laptop on the go.', 'price': 3499, 'stock': 90, 'cat': 'accessories', 'seller': sp1, 'demand': 0.7, 'trend': 0.65,
             'img': 'https://images.unsplash.com/photo-1609091839311-d5365f9ff1c5?w=400&h=300&fit=crop&q=80'},
            {'name': 'ErgoMax Mouse', 'desc': 'Ergonomic wireless mouse with 16000 DPI sensor, silent clicks, and programmable buttons.', 'price': 5499, 'stock': 42, 'cat': 'accessories', 'seller': sp1, 'demand': 0.75, 'trend': 0.72,
             'img': 'https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=400&h=300&fit=crop&q=80'},
            {'name': 'USB-C Hub Pro 7-in-1', 'desc': '7-in-1 USB-C hub with HDMI 4K, USB 3.0, SD card reader, and 100W PD pass-through.', 'price': 3999, 'stock': 65, 'cat': 'accessories', 'seller': sp1, 'demand': 0.68, 'trend': 0.6,
             'img': 'https://images.unsplash.com/photo-1625842268584-8f3296236761?w=400&h=300&fit=crop&q=80'},
            {'name': 'MechKey RGB Keyboard', 'desc': 'Mechanical gaming keyboard with RGB backlighting, hot-swappable switches, and aluminum frame.', 'price': 8499, 'stock': 28, 'cat': 'accessories', 'seller': sp3, 'demand': 0.82, 'trend': 0.8,
             'img': 'https://images.unsplash.com/photo-1541140532154-b024d705b90a?w=400&h=300&fit=crop&q=80'},
        ]

        products = []
        for pd in products_data:
            product = Product(
                seller_id=pd['seller'].id,
                category_id=cat_map[pd['cat']].id,
                name=pd['name'],
                description=pd['desc'],
                price=pd['price'],
                stock=pd['stock'],
                image_url=pd['img'],
                demand_score=pd['demand'],
                trend_score=pd['trend'],
                is_active=True,
                created_at=datetime.utcnow() - timedelta(days=random.randint(1, 60))
            )
            product.smart_price = calculate_smart_price(product)
            products.append(product)
            db.session.add(product)

        db.session.flush()
        print(f"   ✅ Created {len(products)} products")

        # ===================== PRODUCT RELATIONS =====================
        print("🔗 Creating product relations...")

        relations = [
            # Laptop complements
            (0, 7, 'complementary'),   # ProBook + SoundMax
            (0, 19, 'complementary'),  # ProBook + ErgoMax Mouse
            (0, 20, 'complementary'),  # ProBook + USB-C Hub
            (1, 20, 'complementary'),  # GameForce + MechKey
            (1, 19, 'complementary'),  # GameForce + ErgoMax
            (0, 1, 'similar'),         # ProBook ~ GameForce
            (0, 2, 'similar'),         # ProBook ~ SlimBook
            # Phone complements
            (4, 8, 'complementary'),   # PixelPhone + BeatPods
            (4, 17, 'complementary'),  # PixelPhone + ChronoX
            (4, 18, 'complementary'),  # PixelPhone + PowerBank
            (4, 5, 'similar'),         # PixelPhone ~ BudgetPhone
            # Headphones
            (7, 8, 'similar'),         # SoundMax ~ BeatPods
            (7, 9, 'similar'),         # SoundMax ~ StudioMax
            # Fashion complements
            (13, 15, 'complementary'), # Cyber Jacket + Joggers
            (13, 10, 'complementary'), # Cyber Jacket + AirRun Sneakers
            (14, 15, 'complementary'), # Minimalist Tee + Joggers
        ]

        for p1_idx, p2_idx, rtype in relations:
            if p1_idx < len(products) and p2_idx < len(products):
                rel = ProductRelation(
                    product_id=products[p1_idx].id,
                    related_product_id=products[p2_idx].id,
                    relation_type=rtype
                )
                db.session.add(rel)

        # ===================== SAMPLE ORDERS =====================
        print("📋 Creating sample orders...")

        orders_data = [
            (customer1, [
                (products[0], 1),  # ProBook Ultra
                (products[7], 1),  # SoundMax
            ], 'delivered', 7),
            (customer1, [
                (products[4], 1),  # PixelPhone
                (products[8], 1),  # BeatPods
            ], 'shipped', 3),
            (customer2, [
                (products[13], 1),  # Cyber Jacket
                (products[10], 1),  # AirRun Sneakers
                (products[15], 2),  # SmartFit Joggers x2
            ], 'delivered', 14),
            (customer2, [
                (products[17], 1),  # ChronoX Watch
            ], 'processing', 1),
            (customer3, [
                (products[1], 1),   # GameForce
                (products[20], 1),  # MechKey
                (products[19], 1),  # ErgoMax Mouse
            ], 'pending', 0),
        ]

        for cust, items, status, days_ago in orders_data:
            total = sum(p.display_price * qty for p, qty in items)
            order = Order(
                user_id=cust.id,
                total=round(total, 2),
                status=status,
                payment_method=random.choice(['card', 'paypal', 'bank']),
                shipping_address=cust.address or 'Flat 7B, Andheri West, Mumbai, Maharashtra 400058',
                created_at=datetime.utcnow() - timedelta(days=days_ago)
            )
            db.session.add(order)
            db.session.flush()

            for product, qty in items:
                oi = OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    quantity=qty,
                    price_at_purchase=product.display_price
                )
                db.session.add(oi)

        # ===================== BROWSING HISTORY =====================
        print("👁️ Creating browsing history...")

        for cust in [customer1, customer2, customer3]:
            viewed = random.sample(products, min(8, len(products)))
            for p in viewed:
                bh = BrowsingHistory(
                    user_id=cust.id,
                    product_id=p.id,
                    viewed_at=datetime.utcnow() - timedelta(hours=random.randint(1, 168))
                )
                db.session.add(bh)

        # ===================== SAMPLE INQUIRIES =====================
        print("💬 Creating sample inquiries...")

        inq1 = SellerInquiry(
            customer_id=customer1.id, seller_id=sp1.id, product_id=products[0].id,
            subject='Bulk order discount?',
            message='Hi, I need 5 ProBook Ultras for my team. Do you offer bulk pricing?',
            status='responded', response='Yes! Orders of 5+ get 10% off. Contact us for a custom quote.',
            created_at=datetime.utcnow() - timedelta(days=3),
            responded_at=datetime.utcnow() - timedelta(days=2)
        )
        inq2 = SellerInquiry(
            customer_id=customer2.id, seller_id=sp2.id, product_id=products[13].id,
            subject='Size availability',
            message='Is the Cyber Jacket available in XL? Also, is it truly waterproof?',
            status='pending',
            created_at=datetime.utcnow() - timedelta(hours=6)
        )
        db.session.add_all([inq1, inq2])

        # ===================== CART ITEMS =====================
        print("🛒 Adding cart items...")
        cart1 = CartItem(user_id=customer1.id, product_id=products[17].id, quantity=1)
        cart2 = CartItem(user_id=customer1.id, product_id=products[18].id, quantity=2)
        db.session.add_all([cart1, cart2])

        # ===================== COMMIT =====================
        db.session.commit()
        print("\n✅ Database seeded successfully!")
        print(f"   👤 Users: 7 (1 admin, 3 customers, 3 sellers)")
        print(f"   🏪 Seller Profiles: 3")
        print(f"   📂 Categories: {len(categories)}")
        print(f"   📦 Products: {len(products)}")
        print(f"   📋 Orders: {len(orders_data)}")
        print(f"   🔗 Product Relations: {len(relations)}")
        print(f"\n🔑 Demo Accounts:")
        print(f"   Customer: customer@pixelshop.com / customer123")
        print(f"   Seller:   seller@pixelshop.com / seller123")
        print(f"   Admin:    admin@pixelshop.com / admin123")
        print(f"\n🚀 Run the app: python app.py")


if __name__ == '__main__':
    seed()
