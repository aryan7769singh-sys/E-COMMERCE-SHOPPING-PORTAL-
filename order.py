from utils import (generate_id, format_currency, format_datetime,
                   get_current_timestamp, calculate_tax, calculate_total_with_tax,
                   OrderError, InvalidInputError)

class Order:
    def __init__(self, user_id, items, subtotal, shipping_address,
                 order_id=None, status="pending", payment_id="",
                 created_at=None, updated_at=None, tax=None, total_amount=None):
        if not items:
            raise OrderError("Cannot create an order with no items.")
        if not shipping_address or not shipping_address.strip():
            raise InvalidInputError("shipping_address", "Cannot be empty")
        self._order_id        = order_id or generate_id("ORD")
        self._user_id         = user_id
        self._items           = items
        self._subtotal        = round(float(subtotal), 2)
        self._tax             = tax if tax is not None else calculate_tax(subtotal)
        self._total_amount    = (total_amount if total_amount is not None
                                 else calculate_total_with_tax(subtotal))
        self._status          = status.lower()
        self._shipping_address = shipping_address.strip()
        self._payment_id      = payment_id
        self._created_at      = created_at or get_current_timestamp()
        self._updated_at      = updated_at or get_current_timestamp()

    @property
    def order_id(self):         return self._order_id
    @property
    def user_id(self):          return self._user_id
    @property
    def items(self):            return list(self._items)
    @property
    def subtotal(self):         return self._subtotal
    @property
    def tax(self):              return self._tax
    @property
    def total_amount(self):     return self._total_amount
    @property
    def status(self):           return self._status
    @property
    def shipping_address(self): return self._shipping_address
    @property
    def payment_id(self):       return self._payment_id
    @property
    def created_at(self):       return self._created_at
    @property
    def updated_at(self):       return self._updated_at
    @property
    def item_count(self):       return len(self._items)
    @property
    def total_quantity(self):   return sum(i.get("quantity", 0) for i in self._items)

    @payment_id.setter
    def payment_id(self, v): self._payment_id = v

    def confirm_order(self):
        if self._status != "pending":
            raise OrderError(f"Cannot confirm '{self._status}' order.")
        self._status = "confirmed"
        self._updated_at = get_current_timestamp()

    def ship_order(self):
        if self._status != "confirmed":
            raise OrderError(f"Cannot ship '{self._status}' order.")
        self._status = "shipped"
        self._updated_at = get_current_timestamp()

    def deliver_order(self):
        if self._status != "shipped":
            raise OrderError(f"Cannot deliver '{self._status}' order.")
        self._status = "delivered"
        self._updated_at = get_current_timestamp()

    def cancel_order(self):
        if self._status in ("shipped", "delivered", "cancelled"):
            raise OrderError(f"Cannot cancel '{self._status}' order.")
        self._status = "cancelled"
        self._updated_at = get_current_timestamp()
        return True

    def to_dict(self):
        return {"order_id": self._order_id, "user_id": self._user_id,
                "items": self._items, "subtotal": self._subtotal,
                "tax": self._tax, "total_amount": self._total_amount,
                "status": self._status, "shipping_address": self._shipping_address,
                "payment_id": self._payment_id,
                "created_at": self._created_at, "updated_at": self._updated_at}

    @staticmethod
    def from_dict(data):
        return Order(user_id=data["user_id"], items=data["items"],
                     subtotal=data["subtotal"], shipping_address=data["shipping_address"],
                     order_id=data.get("order_id"), status=data.get("status", "pending"),
                     payment_id=data.get("payment_id", ""),
                     created_at=data.get("created_at"), updated_at=data.get("updated_at"),
                     tax=data.get("tax"), total_amount=data.get("total_amount"))

    def __str__(self):
        return (f"Order {self._order_id} | Status: {self._status.upper()} | "
                f"Total: {format_currency(self._total_amount)}")
    def __eq__(self, other): return isinstance(other, Order) and self._order_id == other._order_id
    def __hash__(self): return hash(self._order_id)
