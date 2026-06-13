import os
from utils import (load_json, save_json, write_csv, format_currency,
                   calculate_tax, log_action, DataPersistenceError, ECommerceError)
from user import User
from product import Product, Electronics, Clothing
from cart import ShoppingCart, CartItem
from wishlist import Wishlist
from order import Order
from payment import Payment
from invoice import Invoice

BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
DATA_DIR    = os.path.join(BASE_DIR, "data")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
USERS_FILE    = os.path.join(DATA_DIR, "users.json")
PRODUCTS_FILE = os.path.join(DATA_DIR, "products.json")
ORDERS_FILE   = os.path.join(DATA_DIR, "orders.json")
CARTS_FILE    = os.path.join(DATA_DIR, "carts.json")

class Store:
    def __init__(self, store_name="ShopEasy E-Commerce Portal"):
        self._store_name = store_name
        self._users      = {}
        self._products   = {}
        self._orders     = {}
        self._carts      = {}
        self._payments   = {}
        self._invoices   = {}
        self._wishlists  = {}
        os.makedirs(DATA_DIR, exist_ok=True)
        os.makedirs(REPORTS_DIR, exist_ok=True)

    @property
    def store_name(self): return self._store_name

    def _get_or_create_cart(self, user_id):
        if user_id not in self._carts:
            self._carts[user_id] = ShoppingCart(user_id=user_id)
        return self._carts[user_id]

    def _get_or_create_wishlist(self, user_id):
        if user_id not in self._wishlists:
            self._wishlists[user_id] = Wishlist(user_id=user_id)
        return self._wishlists[user_id]

    @log_action
    def save_data(self):
        save_json(USERS_FILE,    [u.to_dict() for u in self._users.values()])
        save_json(PRODUCTS_FILE, [p.to_dict() for p in self._products.values()])
        save_json(ORDERS_FILE,   [o.to_dict() for o in self._orders.values()])
        save_json(CARTS_FILE,    {uid: c.to_dict() for uid, c in self._carts.items()})

    @log_action
    def load_data(self):
        users_data = load_json(USERS_FILE)
        if isinstance(users_data, list):
            for d in users_data:
                try:
                    u = User.from_dict(d)
                    self._users[u.user_id] = u
                except Exception:
                    pass

        products_data = load_json(PRODUCTS_FILE)
        if isinstance(products_data, list):
            for d in products_data:
                try:
                    p = Product.from_dict(d)
                    self._products[p.product_id] = p
                except Exception:
                    pass

        orders_data = load_json(ORDERS_FILE)
        if isinstance(orders_data, list):
            for d in orders_data:
                try:
                    o = Order.from_dict(d)
                    self._orders[o.order_id] = o
                except Exception:
                    pass

        carts_data = load_json(CARTS_FILE)
        if isinstance(carts_data, dict):
            for uid, d in carts_data.items():
                try:
                    self._carts[uid] = ShoppingCart.from_dict(d)
                except Exception:
                    pass

    @staticmethod
    def generate_sales_statistics(orders):
        if not orders:
            return {"total_orders": 0, "total_revenue": 0.0, "average_order_value": 0.0,
                    "completed_orders": 0, "cancelled_orders": 0, "pending_orders": 0}
        active = [o for o in orders if o.status != "cancelled"]
        revenue = sum(o.total_amount for o in active)
        return {
            "total_orders":        len(orders),
            "total_revenue":       round(revenue, 2),
            "average_order_value": round(revenue / len(active), 2) if active else 0.0,
            "completed_orders":    sum(1 for o in orders if o.status == "delivered"),
            "cancelled_orders":    sum(1 for o in orders if o.status == "cancelled"),
            "pending_orders":      sum(1 for o in orders if o.status == "pending"),
        }

    def generate_sales_report(self):
        path = os.path.join(REPORTS_DIR, "sales_report.csv")
        headers = ["Order ID", "User ID", "Date", "Items", "Subtotal", "Tax", "Total", "Status", "Payment"]
        rows = [[o.order_id, o.user_id, o.created_at[:10], str(o.item_count),
                 str(o.subtotal), str(o.tax), str(o.total_amount), o.status, o.payment_id or "Unpaid"]
                for o in self._orders.values()]
        write_csv(path, headers, rows)

    def generate_inventory_report(self):
        path = os.path.join(REPORTS_DIR, "inventory_report.csv")
        headers = ["Product ID", "Name", "Type", "Category", "Price", "Stock", "Value", "Status"]
        rows = [[p.product_id, p.name, p.__class__.__name__, p.category,
                 str(p.price), str(p.stock), str(round(p.price * p.stock, 2)),
                 "In Stock" if p.is_in_stock() else "Out of Stock"]
                for p in self._products.values()]
        write_csv(path, headers, rows)

    def generate_order_report(self):
        path = os.path.join(REPORTS_DIR, "order_report.csv")
        headers = ["Order ID", "User ID", "Date", "Item Count", "Total Qty", "Total Amount", "Status", "Address"]
        rows = [[o.order_id, o.user_id, o.created_at[:10], str(o.item_count),
                 str(o.total_quantity), str(o.total_amount), o.status, o.shipping_address[:30]]
                for o in self._orders.values()]
        write_csv(path, headers, rows)

    def __str__(self):
        return (f"{self._store_name} | Users: {len(self._users)} | "
                f"Products: {len(self._products)} | Orders: {len(self._orders)}")
