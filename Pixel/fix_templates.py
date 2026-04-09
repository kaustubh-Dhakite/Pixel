"""Strip all emojis from all templates and JS files, replace with clean readable text."""
import re, os, glob

# Map of emoji → clean text replacement (in order of replacement priority)
REPLACEMENTS = [
    # Navbar / common UI
    ('🛍️ PixelShop', 'PixelShop'), ('🛍️', ''), ('🏠 Home', 'Home'), ('🏠', ''),
    ('📦 Products', 'Products'), ('📦', ''), ('🛒 Cart', 'Cart'), ('🛒', ''),
    ('📋 Orders', 'Orders'), ('📋', ''), ('📊 Dashboard', 'Dashboard'), ('📊', ''),
    ('📦 My Products', 'My Products'), ('💬 Inquiries', 'Inquiries'), ('💬', ''),
    ('📈 Analytics', 'Analytics'), ('📈', ''), ('🚪 Logout', 'Logout'), ('🚪', ''),
    ('🔑 Login', 'Login'), ('🔑', ''), ('✨ Sign Up', 'Sign Up'), ('✨', ''),
    ('📂 Categories', 'Categories'), ('📂', ''),

    # Hero / index
    ('🤖 AI-Powered Commerce Platform', 'AI-Powered Commerce Platform'), ('🤖', ''),
    ('🛍️ Start Shopping', 'Start Shopping'), ('✨ Explore Features', 'Explore Features'),
    ('🧠 AI Recommendations', 'AI Recommendations'), ('🧠', ''),
    ('📈 Dynamic Pricing Engine', 'Dynamic Pricing Engine'),
    ('🤖 AI Chatbot', 'AI Chatbot'), ('🎙️ Voice Search', 'Voice Search'), ('🎙️', ''),
    ('🤝 Seller Connect', 'Seller Connect'), ('🤝', ''),
    ('🔥 Trending Products', 'Trending Products'), ('🔥', ''),
    ('📂 Browse Categories', 'Browse Categories'),
    ('⚡ Powered by Intelligence', 'Powered by Intelligence'), ('⚡', ''),
    ('🧠 Smart Recommendations', 'Smart Recommendations'),
    ('📈 Dynamic Pricing', 'Dynamic Pricing'),
    ('🎙️ Voice Search', 'Voice Search'),
    ('🤖 AI Chatbot', 'AI Chatbot'), ('🧾 Smart Invoicing', 'Smart Invoicing'), ('🧾', ''),
    ('🚀 Get Started Free', 'Get Started Free'), ('🚀', ''),
    ('🏪 Become a Seller', 'Become a Seller'), ('🏪', ''),
    ('🛍️ Browse Products', 'Browse Products'),
    ('🔥 View Trending', 'View Trending'),

    # Products page
    ('🔍', ''), ('🎤', ''), ('📦 Products', 'Products'), ('✨ AI Pick', 'AI Pick'),
    ('📈 Trending', 'Trending'), ('⚡ Smart Price', 'Smart Price'),
    ('⚠️ Low Stock', 'Low Stock'), ('⚠️', ''),

    # Product detail
    ('🛒 Add to Cart', 'Add to Cart'), ('💬 Contact Seller', 'Contact Seller'),
    ('🤝 ', ''), ('✨ ', ''), ('⚡ ', ''), ('🔗 Related Products', 'Related Products'),
    ('🔗', ''), ('📦 Similar Products', 'Similar Products'),

    # Cart
    ('🛒 Shopping Cart', 'Shopping Cart'), ('💡 You Might Also Need', 'You Might Also Need'),
    ('💡', ''), ('🗑️', 'Remove'), ('🗑', 'Remove'), ('💳 Proceed to Checkout', 'Proceed to Checkout'),
    ('💳', ''), ('🛍️ Start Shopping', 'Start Shopping'),

    # Checkout
    ('💳 Checkout', 'Checkout'), ('📱 UPI', 'UPI'), ('📱', ''),
    ('🏦 Net Banking', 'Net Banking'), ('🏦', ''), ('📦 Cash on Delivery', 'Cash on Delivery'),
    ('🛒 Place Order', 'Place Order'),

    # Orders / Invoice
    ('📋 My Orders', 'My Orders'), ('🖨️ Print Invoice', 'Print Invoice'), ('🖨️', ''),
    ('← Back to Orders', 'Back to Orders'), ('← ', ''), ('←', ''),

    # Seller
    ('📊 Seller Dashboard', 'Seller Dashboard'), ('📦 Manage Products', 'Manage Products'),
    ('💬 Customer Inquiries', 'Customer Inquiries'), ('✅', ''), ('❌', ''),
    ('🏪 Store', 'Store'),

    # Admin
    ('📊 Admin Dashboard', 'Admin Dashboard'), ('⚡ Update Smart Prices', 'Update Smart Prices'),

    # Features block icons  
    ('📊', ''), ('🤖', ''), ('🎙️', ''), ('🤝', ''), ('🧾', ''), ('🧠', ''),

    # Chatbot widget
    ('🤖 PixelBot Assistant', 'PixelBot Assistant'),
    ('👋 Hi!', 'Hi!'), ('👋', ''),
    ('🌟 Popular', 'Popular'), ('🌟', ''), ('📂 Categories', 'Categories'),
    ('❓ Help', 'Help'), ('❓', ''), ('➤', 'Send'),

    # Footer
    ('🛍️ PixelShop', 'PixelShop'),

    # Misc symbols that break
    ('∞', 'Unlimited'), ('→', ''),
    ('⭐', ''), ('⭐⭐⭐⭐⭐', ''),

    # Catch-all: any remaining emoji via regex
]

def clean_file(path):
    with open(path, 'r', encoding='utf-8', errors='replace') as f:
        content = f.read()

    for old, new in REPLACEMENTS:
        content = content.replace(old, new)

    # Strip any remaining emoji characters using regex (broad unicode emoji ranges)
    emoji_re = re.compile(
        u'[\U0001F300-\U0001F9FF'   # Misc symbols, emoticons
        u'\U00002600-\U000027BF'     # Misc symbols
        u'\U0001FA00-\U0001FA6F'     # Chess, etc
        u'\U0001FA70-\U0001FAFF'     # Other symbols
        u'\uFE00-\uFE0F'            # Variation selectors
        u'\u200D'                   # Zero-width joiner
        u'\u20E3'                   # Combining enclosing keycap
        u']+', re.UNICODE
    )
    content = emoji_re.sub('', content)

    # Clean up double spaces left by removal
    content = re.sub(r'  +', ' ', content)
    content = re.sub(r'> +<', '><', content)

    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f'  Cleaned: {os.path.basename(path)}')

print('Cleaning templates...')
for f in glob.glob(r'd:\Pixel\templates\*.html'):
    clean_file(f)

print('Cleaning JS files...')
for f in glob.glob(r'd:\Pixel\static\js\*.js'):
    clean_file(f)

print('Done!')
