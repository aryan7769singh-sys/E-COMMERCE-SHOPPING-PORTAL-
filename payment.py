from utils import (generate_id, format_currency, format_datetime,
                   get_current_timestamp, PaymentError, InvalidInputError)

PAYMENT_METHODS = ["credit_card", "debit_card", "upi", "net_banking", "cod"]
PAYMENT_METHOD_DISPLAY = {
    "credit_card": "Credit Card", "debit_card": "Debit Card",
    "upi": "UPI", "net_banking": "Net Banking", "cod": "Cash on Delivery",
}

class Payment:
    def __init__(self, order_id, user_id, amount, payment_method, card_number="",
                 payment_id=None, status="pending", transaction_date=None):
        if float(amount) <= 0:
            raise InvalidInputError("amount", "Must be positive")
        m = payment_method.strip().lower()
        if m not in PAYMENT_METHODS:
            raise InvalidInputError("payment_method", f"Must be one of {list(PAYMENT_METHOD_DISPLAY.values())}")
        self._payment_id       = payment_id or generate_id("PAY")
        self._order_id         = order_id
        self._user_id          = user_id
        self._amount           = round(float(amount), 2)
        self.__payment_method  = m
        self.__card_number     = card_number
        self._status           = status.lower()
        self._transaction_date = transaction_date or get_current_timestamp()

    @property
    def payment_id(self):       return self._payment_id
    @property
    def order_id(self):         return self._order_id
    @property
    def user_id(self):          return self._user_id
    @property
    def amount(self):           return self._amount
    @property
    def status(self):           return self._status
    @property
    def transaction_date(self): return self._transaction_date

    def get_payment_method_display(self):
        return PAYMENT_METHOD_DISPLAY.get(self.__payment_method, self.__payment_method)

    def get_masked_card_number(self):
        c = self.__card_number
        if not c: return "N/A"
        return ("*" * (len(c) - 4) + c[-4:]) if len(c) > 4 else "*" * 4 + c

    def process_payment(self):
        if self._status != "pending":
            raise PaymentError(f"Cannot process '{self._status}' payment.")
        self._status = "completed"
        self._transaction_date = get_current_timestamp()
        return True

    def refund_payment(self):
        if self._status != "completed":
            raise PaymentError(f"Cannot refund '{self._status}' payment.")
        self._status = "refunded"
        self._transaction_date = get_current_timestamp()
        return True

    def generate_receipt(self):
        if self._status not in ("completed", "refunded"):
            raise PaymentError("Cannot generate receipt for incomplete payment.")
        lines = [
            "", "=" * 50, "           PAYMENT RECEIPT", "=" * 50,
            f"  Receipt No    : {self._payment_id}",
            f"  Order ID      : {self._order_id}",
            f"  Date          : {format_datetime(self._transaction_date)}",
            "-" * 50,
            f"  Payment Method: {self.get_payment_method_display()}",
            f"  Card/Reference: {self.get_masked_card_number()}",
            f"  Amount Paid   : {format_currency(self._amount)}",
            f"  Status        : {self._status.upper()}",
            "-" * 50,
            "  Thank you for your purchase!", "=" * 50, "",
        ]
        return "\n".join(lines)

    def to_dict(self):
        return {"payment_id": self._payment_id, "order_id": self._order_id,
                "user_id": self._user_id, "amount": self._amount,
                "payment_method": self.__payment_method, "card_number": self.__card_number,
                "status": self._status, "transaction_date": self._transaction_date}

    @staticmethod
    def from_dict(data):
        return Payment(order_id=data["order_id"], user_id=data["user_id"],
                       amount=data["amount"], payment_method=data["payment_method"],
                       card_number=data.get("card_number", ""),
                       payment_id=data.get("payment_id"), status=data.get("status", "pending"),
                       transaction_date=data.get("transaction_date"))

    def __str__(self):
        return (f"Payment {self._payment_id} | Order: {self._order_id} | "
                f"Amount: {format_currency(self._amount)} | Status: {self._status.upper()}")
    def __eq__(self, other): return isinstance(other, Payment) and self._payment_id == other._payment_id
    def __hash__(self): return hash(self._payment_id)
