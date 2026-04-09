import sys
sys.path.insert(0, 'd:/Pixel')
from app import app
from models import Order, User, Product, CartItem
import os

ctx = app.app_context()
ctx.push()

print('=== DATABASE PERSISTENCE CHECK ===')
print('Users:', User.query.count())
print('Products:', Product.query.count())
print('Orders:', Order.query.count())

orders = Order.query.all()
for o in orders:
    print('  Order', o.order_number, '-> User:', o.user.username, '| Status:', o.status, '| Total: $'+str(round(o.total,2)))

print()
print('=== ATTRIBUTE VALIDATION ===')
products = Product.query.all()
errors = []
for p in products:
    try:
        _ = p.display_price
        _ = p.discount_percent
        _ = p.is_low_stock
    except Exception as e:
        errors.append('Product ' + str(p.id) + ': ' + str(e))
print('Product errors:', errors if errors else 'None - all good')

order_errors = []
for o in orders:
    try:
        _ = o.item_count
        _ = o.order_number
        for item in o.items:
            _ = item.subtotal
    except Exception as e:
        order_errors.append('Order ' + str(o.id) + ': ' + str(e))
print('Order errors:', order_errors if order_errors else 'None - all good')

db_uri = app.config.get('SQLALCHEMY_DATABASE_URI', '')
print()
print('DB URI:', db_uri)
for path in ['./instance/pixelshop.db', './pixelshop.db', 'instance/pixelshop.db']:
    if os.path.exists(path):
        size = os.path.getsize(path)
        print('SQLite file found:', path, '(' + str(size) + ' bytes)')
