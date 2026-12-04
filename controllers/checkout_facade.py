from models.order import Order
from services.payment_adapter import PaymentProcessor
from services.validators import ValidationHandler

class CheckoutFacade:
    def __init__(self, payment: PaymentProcessor, validator: ValidationHandler):
        self.payment = payment
        self.validator = validator

    def place_order(self, order: Order) -> dict:
        valid, msg = self.validator.handle(order)
        order.logs.append(f"[Chain of Responsibility] {msg}")
        if not valid:
            return {"success": False, "logs": order.logs}

        total = order.calculate_total()
        order.logs.append(self.payment.pay(total))
        order.advance_status()
        return {
            "success": True,
            "order_id": order.order_id,
            "status": order.status,
            "total": total,
            "logs": order.logs
        }
