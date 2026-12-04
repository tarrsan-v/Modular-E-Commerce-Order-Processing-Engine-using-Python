import pytest
from models.user import AppConfigSingleton, UserFactory
from models.product import BaseProduct, GiftWrapDecorator, ExpressShippingDecorator
from models.order import OrderBuilder
from services.cart_commands import AddToCartCommand, CartInvoker
from services.validators import StockValidator, FraudValidator
from services.discounts import FestiveDiscount
from services.notifications import EmailNotifier
from services.payment_adapter import RazorpaySDK, RazorpayAdapter
from controllers.checkout_facade import CheckoutFacade

# Module 2: Singleton & Factory
def test_creational_patterns():
    c1 = AppConfigSingleton()
    c2 = AppConfigSingleton()
    assert c1 is c2  # Singleton identity check

    user = UserFactory.create_user("admin", "Tarrs")
    assert user.get_role() == "Admin"

# Module 3: Decorator
def test_decorator_pattern():
    item = BaseProduct("Keyboard", 3000.0)
    decorated = ExpressShippingDecorator(GiftWrapDecorator(item))
    assert decorated.get_cost() == 3170.0
    assert decorated.get_description() == "Keyboard + Gift Wrap + Express Shipping"

# Module 5: Command (Execute & Undo)
def test_command_undo():
    cart = []
    invoker = CartInvoker()
    item = BaseProduct("Mouse", 1500.0)

    invoker.run(AddToCartCommand(cart, item))
    assert len(cart) == 1

    invoker.undo_last()
    assert len(cart) == 0

# Module 5: Chain of Responsibility
def test_chain_of_responsibility():
    user = UserFactory.create_user("customer", "Aarav")
    expensive_item = BaseProduct("Workstation", 150000.0)
    order = OrderBuilder("ORD-999", user).set_items([expensive_item]).build()

    chain = StockValidator(FraudValidator())
    valid, msg = chain.handle(order)
    assert valid is False
    assert "Fraud" in msg or "High-value" in msg

# Module 2, 4, 6: Builder + Strategy + Adapter + Façade + State + Observer
def test_full_checkout_workflow():
    user = UserFactory.create_user("customer", "Aarav")
    item = BaseProduct("Monitor", 10000.0)

    order = (OrderBuilder("ORD-100", user)
             .set_items([item])
             .with_discount(FestiveDiscount())  # 10% off -> 9000.0
             .with_observer(EmailNotifier())
             .build())

    facade = CheckoutFacade(RazorpayAdapter(RazorpaySDK()), StockValidator(FraudValidator()))
    result = facade.place_order(order)

    assert result["success"] is True
    assert result["total"] == 9000.0
    assert result["status"] == "SHIPPED"

    order.advance_status()
    assert order.status == "DELIVERED"
