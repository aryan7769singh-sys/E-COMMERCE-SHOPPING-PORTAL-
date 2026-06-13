import os
from utils import (generate_id, format_currency, format_datetime,
                   get_current_timestamp, calculate_tax, calculate_total_with_tax,
                   InvalidInputError, DataPersistenceError)

class Invoice:
    def __init__(self, order_id, user_id, username, items, subtotal,
                 payment_method="", payment_id="", shipping_address="",
                 invoice_id=None, generated_at=None, tax=None, total=None):
        if not items:
            raise InvalidInputError("items", "Invoice must have at least one item")
        self._invoice_id      = invoice_id or generate_id("INV")
        self._order_id        = order_id
        self._user_id         = user_id
        self._username        = username
        self._items           = items
        self._subtotal        = round(float(subtotal), 2)
        self._tax             = tax if tax is not None else calculate_tax(subtotal)
        self._total           = total if total is not None else calculate_total_with_tax(subtotal)
        self._payment_method  = payment_method
        self._payment_id      = payment_id
        self._shipping_address = shipping_address
        self._generated_at    = generated_at or get_current_timestamp()

    @property
    def invoice_id(self):      return self._invoice_id
    @property
    def order_id(self):        return self._order_id
    @property
    def user_id(self):         return self._user_id
    @property
    def username(self):        return self._username
    @property
    def items(self):           return list(self._items)
    @property
    def subtotal(self):        return self._subtotal
    @property
    def tax(self):             return self._tax
    @property
    def total(self):           return self._total
    @property
    def payment_method(self):  return self._payment_method
    @property
    def payment_id(self):      return self._payment_id
    @property
    def shipping_address(self): return self._shipping_address
    @property
    def generated_at(self):    return self._generated_at

    def generate_invoice(self):
        w = 62
        lines = [
            "", "+" + "=" * w + "+",
            "|" + "INVOICE".center(w) + "|",
            "+" + "=" * w + "+", "|" + " " * w + "|",
            "|" + f"  Invoice No  : {self._invoice_id}".ljust(w) + "|",
            "|" + f"  Order ID    : {self._order_id}".ljust(w) + "|",
            "|" + f"  Date        : {format_datetime(self._generated_at)}".ljust(w) + "|",
            "|" + " " * w + "|",
            "|" + f"  Customer    : {self._username}".ljust(w) + "|",
            "|" + f"  Address     : {self._shipping_address[:40]}".ljust(w) + "|",
            "|" + " " * w + "|",
            "+" + "-" * w + "+",
            "|" + "  ITEM DETAILS".ljust(w) + "|",
            "+" + "-" * w + "+",
            "|" + f"  {'#':<4}{'Product':<22}{'Price':>10}{'Qty':>6}{'Subtotal':>12}  ".ljust(w) + "|",
        ]
        for i, item in enumerate(self._items):
            line = (f"  {i+1:<4}{item.get('product_name','N/A')[:20]:<22}"
                    f"{format_currency(item.get('price',0)):>10}"
                    f"{item.get('quantity',0):>6}"
                    f"{format_currency(item.get('price',0)*item.get('quantity',0)):>12}  ")
            lines.append("|" + line.ljust(w) + "|")
        lines += [
            "+" + "-" * w + "+",
            "|" + f"{'Subtotal:':>48} {format_currency(self._subtotal):>12}  ".ljust(w) + "|",
            "|" + f"{'Tax (18% GST):':>48} {format_currency(self._tax):>12}  ".ljust(w) + "|",
            "+" + "-" * w + "+",
            "|" + f"{'TOTAL:':>48} {format_currency(self._total):>12}  ".ljust(w) + "|",
            "+" + "=" * w + "+", "|" + " " * w + "|",
            "|" + f"  Payment Method : {self._payment_method}".ljust(w) + "|",
            "|" + f"  Payment ID     : {self._payment_id}".ljust(w) + "|",
            "|" + " " * w + "|",
            "|" + "  Thank you for shopping with us!".center(w) + "|",
            "|" + " " * w + "|",
            "+" + "=" * w + "+", "",
        ]
        return "\n".join(lines)

    def export_invoice(self, filepath):
        try:
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(self.generate_invoice())
        except OSError as e:
            raise DataPersistenceError(f"Failed to export invoice: {e}")

    def to_dict(self):
        return {"invoice_id": self._invoice_id, "order_id": self._order_id,
                "user_id": self._user_id, "username": self._username,
                "items": self._items, "subtotal": self._subtotal,
                "tax": self._tax, "total": self._total,
                "payment_method": self._payment_method, "payment_id": self._payment_id,
                "shipping_address": self._shipping_address, "generated_at": self._generated_at}

    @staticmethod
    def from_dict(data):
        return Invoice(order_id=data["order_id"], user_id=data["user_id"],
                       username=data.get("username", "Unknown"),
                       items=data["items"], subtotal=data["subtotal"],
                       payment_method=data.get("payment_method", ""),
                       payment_id=data.get("payment_id", ""),
                       shipping_address=data.get("shipping_address", ""),
                       invoice_id=data.get("invoice_id"),
                       generated_at=data.get("generated_at"),
                       tax=data.get("tax"), total=data.get("total"))

    def __str__(self):
        return (f"Invoice {self._invoice_id} | Order: {self._order_id} | "
                f"Total: {format_currency(self._total)}")
    def __eq__(self, other): return isinstance(other, Invoice) and self._invoice_id == other._invoice_id
    def __hash__(self): return hash(self._invoice_id)
