from abc import ABC

class ValidationHandler(ABC):
    def __init__(self, next_handler=None):
        self._next = next_handler

    def handle(self, order) -> tuple[bool, str]:
        if self._next:
            return self._next.handle(order)
        return True, "All validations passed."

class StockValidator(ValidationHandler):
    def handle(self, order) -> tuple[bool, str]:
        if not order.items:
            return False, "Validation Failed: Cart is empty."
        return super().handle(order)

class FraudValidator(ValidationHandler):
    def handle(self, order) -> tuple[bool, str]:
        if order.calculate_total() > 100000:
            return False, "Validation Failed: High-value order (> ₹1,00,000) flagged."
        return super().handle(order)
