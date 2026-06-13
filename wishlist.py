from utils import (generate_id, format_currency, get_current_timestamp,
                   WishlistError, InvalidInputError)

class WishlistItem:
    def __init__(self, product_id, product_name, price, category="", added_at=None):
        self._product_id   = product_id
        self._product_name = product_name
        self._price        = round(float(price), 2)
        self._category     = category
        self._added_at     = added_at or get_current_timestamp()

    @property
    def product_id(self):   return self._product_id
    @property
    def product_name(self): return self._product_name
    @property
    def price(self):        return self._price
    @property
    def category(self):     return self._category
    @property
    def added_at(self):     return self._added_at

    def to_dict(self):
        return {"product_id": self._product_id, "product_name": self._product_name,
                "price": self._price, "category": self._category, "added_at": self._added_at}

    @staticmethod
    def from_dict(data):
        return WishlistItem(product_id=data["product_id"], product_name=data["product_name"],
                            price=data["price"], category=data.get("category", ""),
                            added_at=data.get("added_at"))

    def __str__(self): return f"{self._product_name} - {format_currency(self._price)}"


class Wishlist:
    def __init__(self, user_id=None, wishlist_id=None, created_at=None, updated_at=None):
        self._wishlist_id = wishlist_id or generate_id("WSH")
        self._user_id     = user_id
        self._items       = []
        self._created_at  = created_at or get_current_timestamp()
        self._updated_at  = updated_at or get_current_timestamp()

    @property
    def wishlist_id(self): return self._wishlist_id
    @property
    def user_id(self):     return self._user_id
    @property
    def items(self):       return list(self._items)
    @property
    def item_count(self):  return len(self._items)

    def add_product(self, product):
        if any(i.product_id == product.product_id for i in self._items):
            raise WishlistError(f"'{product.name}' is already in your wishlist.")
        self._items.append(WishlistItem(product_id=product.product_id,
                                        product_name=product.name,
                                        price=product.price, category=product.category))
        self._updated_at = get_current_timestamp()

    def remove_product(self, product_id):
        item = self._find_item(product_id)
        if not item:
            raise WishlistError(f"Product '{product_id}' not in wishlist.")
        self._items.remove(item)
        self._updated_at = get_current_timestamp()

    def move_to_cart(self, product_id, cart, product, quantity=1):
        item = self._find_item(product_id)
        if not item:
            raise WishlistError(f"Product '{product_id}' not in wishlist.")
        cart.add_product(product, quantity)
        self._items.remove(item)
        self._updated_at = get_current_timestamp()

    def is_empty(self): return len(self._items) == 0

    def _find_item(self, product_id):
        matches = [i for i in self._items if i.product_id == product_id]
        return matches[0] if matches else None

    def to_dict(self):
        return {"wishlist_id": self._wishlist_id, "user_id": self._user_id,
                "items": [i.to_dict() for i in self._items],
                "created_at": self._created_at, "updated_at": self._updated_at}

    @staticmethod
    def from_dict(data):
        wl = Wishlist(user_id=data["user_id"], wishlist_id=data.get("wishlist_id"),
                      created_at=data.get("created_at"), updated_at=data.get("updated_at"))
        wl._items = [WishlistItem.from_dict(i) for i in data.get("items", [])]
        return wl

    def __len__(self): return len(self._items)
    def __contains__(self, product_id): return any(i.product_id == product_id for i in self._items)
