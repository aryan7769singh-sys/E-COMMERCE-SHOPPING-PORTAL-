import json, csv, os, uuid, hashlib, re
from datetime import datetime
from functools import wraps

# ── Exceptions ────────────────────────────────────────────────────────────────
class ECommerceError(Exception):
    def __init__(self, message="An e-commerce error occurred."):
        self.message = message
        super().__init__(message)

class AuthenticationError(ECommerceError): pass
class AuthorizationError(ECommerceError): pass
class ProductNotFoundError(ECommerceError): pass
class InsufficientStockError(ECommerceError):
    def __init__(self, product_name="", available=0, requested=0):
        super().__init__(f"Insufficient stock for '{product_name}'. Available: {available}, Requested: {requested}.")
class InvalidInputError(ECommerceError):
    def __init__(self, field="", reason=""):
        super().__init__(f"Invalid '{field}': {reason}." if field else "Invalid input.")
class PaymentError(ECommerceError): pass
class OrderError(ECommerceError): pass
class CartError(ECommerceError): pass
class WishlistError(ECommerceError): pass
class DataPersistenceError(ECommerceError): pass

# ── Validators ────────────────────────────────────────────────────────────────
def is_valid_email(email):
    return bool(re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email))

def is_valid_password(password):
    return (len(password) >= 6 and any(c.isupper() for c in password)
            and any(c.isdigit() for c in password))

def is_valid_username(username):
    return bool(re.match(r'^[a-zA-Z0-9_]{3,20}$', username))

# ── Crypto ────────────────────────────────────────────────────────────────────
SALT = "ecommerce_portal_salt_2024"
def hash_password(password):
    return hashlib.sha256(f"{SALT}{password}{SALT}".encode()).hexdigest()

def verify_password(password, hashed):
    return hash_password(password) == hashed

# ── IDs / Time ────────────────────────────────────────────────────────────────
def generate_id(prefix=""):
    part = uuid.uuid4().hex[:8]
    return f"{prefix}-{part}" if prefix else part

def get_current_timestamp():
    return datetime.now().isoformat()

# ── Formatting ────────────────────────────────────────────────────────────────
def format_currency(amount):
    return f"Rs.{float(amount):,.2f}"

def format_datetime(dt_string):
    try:
        return datetime.fromisoformat(dt_string).strftime("%d %b %Y, %I:%M %p")
    except Exception:
        return str(dt_string)

# ── Tax ───────────────────────────────────────────────────────────────────────
def calculate_tax(amount, rate=0.18):
    return round(float(amount) * rate, 2)

def calculate_total_with_tax(amount, rate=0.18):
    return round(float(amount) + calculate_tax(amount, rate), 2)

# ── File I/O ──────────────────────────────────────────────────────────────────
def load_json(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []

def save_json(filepath, data):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False, default=str)

def write_csv(filepath, headers, rows):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)

# ── Helpers ───────────────────────────────────────────────────────────────────
def paginate_items(items, page_size=5):
    for i in range(0, len(items), page_size):
        yield items[i:i + page_size]

def filter_in_stock(products):
    return [p for p in products if p.get("stock", 0) > 0]

def recursive_category_search(products, category, index=0, results=None):
    if results is None:
        results = []
    if index >= len(products):
        return results
    if products[index].get("category", "").lower() == category.lower():
        results.append(products[index])
    return recursive_category_search(products, category, index + 1, results)

def log_action(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper
