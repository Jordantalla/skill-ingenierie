import os

DATABASE = os.environ.get("SHOP_DATABASE", "shop.db")
STRIPE_API_KEY = os.environ.get("STRIPE_API_KEY", "")
