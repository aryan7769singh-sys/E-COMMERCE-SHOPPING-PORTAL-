from abc import ABC, abstractmethod
from datetime import datetime
from utils import generate_id, format_currency, InvalidInputError

class Product(ABC):
    def __init__(self, name, price, stock, category="", description="",
                 product_id=None, created_at=None):
        if not name or not name.strip():
            raise InvalidInputError("name", "Cannot be empty")
        if float(price) <= 0:
            raise InvalidInputError("price", "Must be positive")
        if int(stock) < 0:
            raise InvalidInputError("stock", "Cannot be negative")
        self._product_id  = product_id or generate_id("PRD")
        self._name        = name.strip()
        self._price       = round(float(price), 2)
        self._stock       = int(stock)
        self._category    = category.strip()
        self._description = description.strip()
        self._created_at  = created_at or datetime.now().isoformat()

    @property
    def product_id(self):   return self._product_id
    @property
    def name(self):         return self._name
    @property
    def price(self):        return self._price
    @property
    def stock(self):        return self._stock
    @property
    def category(self):     return self._category
    @property
    def description(self):  return self._description
    @property
    def created_at(self):   return self._created_at

    @name.setter
    def name(self, v):
        if not v or not v.strip():
            raise InvalidInputError("name", "Cannot be empty")
        self._name = v.strip()

    @price.setter
    def price(self, v):
        if float(v) <= 0:
            raise InvalidInputError("price", "Must be positive")
        self._price = round(float(v), 2)

    @stock.setter
    def stock(self, v):
        if int(v) < 0:
            raise InvalidInputError("stock", "Cannot be negative")
        self._stock = int(v)

    @description.setter
    def description(self, v): self._description = v.strip()

    def is_in_stock(self):  return self._stock > 0

    def reduce_stock(self, qty):
        if qty <= 0:
            raise InvalidInputError("quantity", "Must be positive")
        if qty > self._stock:
            raise InvalidInputError("quantity", f"Only {self._stock} in stock, requested {qty}")
        self._stock -= qty

    def increase_stock(self, qty):
        if qty <= 0:
            raise InvalidInputError("quantity", "Must be positive")
        self._stock += qty

    @abstractmethod
    def display_product(self): pass

    @abstractmethod
    def calculate_discount(self, discount_percent=0.0): pass

    def to_dict(self):
        return {"type": self.__class__.__name__, "product_id": self._product_id,
                "name": self._name, "price": self._price, "stock": self._stock,
                "category": self._category, "description": self._description,
                "created_at": self._created_at}

    @staticmethod
    def from_dict(data):
        t = data.get("type", "")
        if t == "Electronics":
            return Electronics(name=data["name"], price=data["price"], stock=data["stock"],
                               category=data.get("category", "electronics"),
                               description=data.get("description", ""),
                               product_id=data.get("product_id"),
                               created_at=data.get("created_at"),
                               warranty_years=data.get("warranty_years", 1),
                               brand=data.get("brand", "Generic"))
        elif t == "Clothing":
            return Clothing(name=data["name"], price=data["price"], stock=data["stock"],
                            category=data.get("category", "clothing"),
                            description=data.get("description", ""),
                            product_id=data.get("product_id"),
                            created_at=data.get("created_at"),
                            size=data.get("size", "M"),
                            material=data.get("material", "Cotton"))
        raise InvalidInputError("type", f"Unknown product type '{t}'")

    def __str__(self):
        return f"{self._name} ({self._category}) - {format_currency(self._price)} | Stock: {self._stock}"
    def __eq__(self, other): return isinstance(other, Product) and self._product_id == other._product_id
    def __hash__(self): return hash(self._product_id)


class Electronics(Product):
    def __init__(self, name, price, stock, category="electronics", description="",
                 product_id=None, created_at=None, warranty_years=1, brand="Generic"):
        super().__init__(name, price, stock, category, description, product_id, created_at)
        if int(warranty_years) < 0:
            raise InvalidInputError("warranty_years", "Cannot be negative")
        self._warranty_years = int(warranty_years)
        self._brand = brand.strip()

    @property
    def warranty_years(self): return self._warranty_years
    @property
    def brand(self): return self._brand

    @warranty_years.setter
    def warranty_years(self, v):
        if int(v) < 0:
            raise InvalidInputError("warranty_years", "Cannot be negative")
        self._warranty_years = int(v)

    @brand.setter
    def brand(self, v): self._brand = v.strip()

    def calculate_discount(self, discount_percent=0.0):
        if not (0 <= discount_percent <= 100):
            raise InvalidInputError("discount_percent", "Must be 0-100")
        discounted = self._price * (1 - discount_percent / 100)
        if self._price > 50000:
            discounted *= 0.98
        return round(discounted, 2)

    def display_product(self):
        return (f"[Electronics] {self._name} | Brand: {self._brand} | "
                f"Price: {format_currency(self._price)} | Stock: {self._stock} | "
                f"Warranty: {self._warranty_years}yr")

    def to_dict(self):
        d = super().to_dict()
        d["warranty_years"] = self._warranty_years
        d["brand"] = self._brand
        return d

    def __str__(self):
        return (f"[E] {self._name} by {self._brand} - {format_currency(self._price)} | "
                f"Warranty: {self._warranty_years}yr | Stock: {self._stock}")


class Clothing(Product):
    VALID_SIZES = ["XS", "S", "M", "L", "XL", "XXL"]

    def __init__(self, name, price, stock, category="clothing", description="",
                 product_id=None, created_at=None, size="M", material="Cotton"):
        super().__init__(name, price, stock, category, description, product_id, created_at)
        s = size.strip().upper()
        if s not in self.VALID_SIZES:
            raise InvalidInputError("size", f"Must be one of {self.VALID_SIZES}")
        self._size     = s
        self._material = material.strip()

    @property
    def size(self): return self._size
    @property
    def material(self): return self._material

    @size.setter
    def size(self, v):
        v = v.strip().upper()
        if v not in self.VALID_SIZES:
            raise InvalidInputError("size", f"Must be one of {self.VALID_SIZES}")
        self._size = v

    @material.setter
    def material(self, v): self._material = v.strip()

    def calculate_discount(self, discount_percent=0.0):
        if not (0 <= discount_percent <= 100):
            raise InvalidInputError("discount_percent", "Must be 0-100")
        eff = discount_percent
        if 20 < discount_percent <= 50:
            eff += 5
        elif discount_percent > 50:
            eff = 60
        return round(max(self._price * (1 - eff / 100), 0), 2)

    def display_product(self):
        return (f"[Clothing] {self._name} | Size: {self._size} | Material: {self._material} | "
                f"Price: {format_currency(self._price)} | Stock: {self._stock}")

    def to_dict(self):
        d = super().to_dict()
        d["size"]     = self._size
        d["material"] = self._material
        return d

    def __str__(self):
        return (f"[C] {self._name} ({self._size}, {self._material}) - "
                f"{format_currency(self._price)} | Stock: {self._stock}")
