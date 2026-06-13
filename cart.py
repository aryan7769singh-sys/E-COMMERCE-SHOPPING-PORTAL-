from utils import (generate_id, format_currency, get_current_timestamp,
                   CartError, InvalidInputError, InsufficientStockError)

class CartItem:
    def __init__(self, product_id, product_name, price, quantity, category="", added_at=None):
        if int(quantity) < 1:
            raise InvalidInputError("quantity", "Must be at least 1")
        if float(price) <= 0:
            raise InvalidInputError("price", "Must be positive")
        self._product_id   = product_id
        self._product_name = product_name
        self._price        = round(float(price), 2)
        self._quantity     = int(quantity)
        self._category     = category
        self._added_at     = added_at or get_current_timestamp()

    @property
    def product_id(self):   return self._product_id
    @property
    def product_name(self): return self._product_name
    @property
    def price(self):        return self._price
    @property
    def quantity(self):     return self._quantity
    @property
    def category(self):     return self._category
    @property
    def added_at(self):     return self._added_at

    @quantity.setter
    def quantity(self, v):
        if int(v) < 1:
            raise InvalidInputError("quantity", "Must be at least 1")
        self._quantity = int(v)

    def subtotal(self): return round(self._price * self._quantity, 2)

    def to_dict(self):
        return {"product_id": self._product_id, "product_name": self._product_name,
                "price": self._price, "quantity": self._quantity,
                "category": self._category, "added_at": self._added_at}

    @staticmethod
    def from_dict(data):
        return CartItem(product_id=data["product_id"], product_name=data["product_name"],
                        price=data["price"], quantity=data["quantity"],
                        category=data.get("category", ""), added_at=data.get("added_at"))

    def __str__(self):
        return f"{self._product_name} x{self._quantity} @ {format_currency(self._price)}"


class ShoppingCart:
    def __init__(self, user_id=None, cart_id=None, created_at=None, updated_at=None):
        self._cart_id    = cart_id or generate_id("CRT")
        self._user_id    = user_id
        self._items      = []
        self._created_at = created_at or get_current_timestamp()
        self._updated_at = updated_at or get_current_timestamp()

    @property
    def cart_id(self):    return self._cart_id
    @property
    def user_id(self):    return self._user_id
    @property
    def items(self):      return list(self._items)
    @property
    def item_count(self): return len(self._items)
    @property
    def total_quantity(self): return sum(i.quantity for i in self._items)

    def add_product(self, product, quantity=1):
        if quantity < 1:
            raise InvalidInputError("quantity", "Must be at least 1")
        if quantity > product.stock:
            raise InsufficientStockError(product.name, product.stock, quantity)
        existing = self._find_item(product.product_id)
        if existing:
            new_qty = existing.quantity + quantity
            if new_qty > product.stock:
                raise InsufficientStockError(product.name, product.stock, new_qty)
            existing.quantity = new_qty
        else:
            self._items.append(CartItem(product_id=product.product_id,
                                        product_name=product.name,
                                        price=product.price, quantity=quantity,
                                        category=product.category))
        self._updated_at = get_current_timestamp()

    def remove_product(self, product_id):
        item = self._find_item(product_id)
        if not item:
            raise CartError(f"Product '{product_id}' not in cart.")
        self._items.remove(item)
        self._updated_at = get_current_timestamp()

    def update_quantity(self, product_id, new_quantity, available_stock=None):
        item = self._find_item(product_id)
        if not item:
            raise CartError(f"Product '{product_id}' not in cart.")
        if new_quantity < 1:
            raise InvalidInputError("quantity", "Must be at least 1")
        if available_stock is not None and new_quantity > available_stock:
            raise InsufficientStockError(item.product_name, available_stock, new_quantity)
        item.quantity = new_quantity
        self._updated_at = get_current_timestamp()

    def calculate_total(self):
        return round(sum(i.subtotal() for i in self._items), 2)

    def clear_cart(self):
        self._items.clear()
        self._updated_at = get_current_timestamp()

    def is_empty(self): return len(self._items) == 0

    def _find_item(self, product_id):
        matches = [i for i in self._items if i.product_id == product_id]
        return matches[0] if matches else None

    def to_dict(self):
        return {"cart_id": self._cart_id, "user_id": self._user_id,
                "items": [i.to_dict() for i in self._items],
                "created_at": self._created_at, "updated_at": self._updated_at}

    @staticmethod
    def from_dict(data):
        cart = ShoppingCart(user_id=data["user_id"], cart_id=data.get("cart_id"),
                            created_at=data.get("created_at"), updated_at=data.get("updated_at"))
        cart._items = [CartItem.from_dict(i) for i in data.get("items", [])]
        return cart

    def __len__(self): return len(self._items)
    def __contains__(self, product_id): return any(i.product_id == product_id for i in self._items)
