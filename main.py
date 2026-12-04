from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from models.product import Product, BaseProduct, GiftWrapDecorator, ExpressShippingDecorator
from models.user import UserFactory
from models.order import Order, OrderBuilder
from services.cart_commands import AddToCartCommand, CartInvoker
from services.validators import StockValidator, FraudValidator
from services.discounts import NoDiscount, FestiveDiscount
from services.notifications import EmailNotifier
from services.payment_adapter import RazorpaySDK, RazorpayAdapter
from controllers.checkout_facade import CheckoutFacade

app = FastAPI(title="Design Patterns E-Commerce Engine")
cart: list[Product] = []
invoker = CartInvoker()
orders_db: dict[str, Order] = {}
order_counter = 100

class AddItemRequest(BaseModel):
    name: str
    price: float
    gift_wrap: bool = False
    express_shipping: bool = False

class CheckoutRequest(BaseModel):
    customer_name: str
    festive_discount: bool = False

@app.post("/api/cart/add")
def add_to_cart(req: AddItemRequest):
    product: Product = BaseProduct(req.name, req.price)
    if req.gift_wrap:
        product = GiftWrapDecorator(product)
    if req.express_shipping:
        product = ExpressShippingDecorator(product)
    invoker.run(AddToCartCommand(cart, product))
    return {"cart": [{"desc": i.get_description(), "cost": i.get_cost()} for i in cart]}

@app.post("/api/cart/undo")
def undo_cart():
    invoker.undo_last()
    return {"cart": [{"desc": i.get_description(), "cost": i.get_cost()} for i in cart]}

@app.post("/api/checkout")
def checkout(req: CheckoutRequest):
    global order_counter
    order_counter += 1
    user = UserFactory.create_user("customer", req.customer_name or "Guest")
    strategy = FestiveDiscount() if req.festive_discount else NoDiscount()

    order = (OrderBuilder(f"ORD-{order_counter}", user)
             .set_items(cart)
             .with_discount(strategy)
             .with_observer(EmailNotifier())
             .build())

    facade = CheckoutFacade(RazorpayAdapter(RazorpaySDK()), StockValidator(FraudValidator()))
    result = facade.place_order(order)
    if result["success"]:
        orders_db[order.order_id] = order
        cart.clear()
        invoker.history.clear()
    return result

@app.post("/api/orders/{order_id}/advance")
def advance_order(order_id: str):
    order = orders_db.get(order_id)
    if not order:
        return {"error": "Order not found"}
    order.advance_status()
    return {"order_id": order.order_id, "status": order.status, "logs": order.logs}

@app.get("/api/orders")
def list_orders():
    return {
        "orders": [
            {
                "id": o.order_id,
                "customer": o.user.name,
                "total": o.calculate_total(),
                "status": o.status,
                "items": ", ".join(i.get_description() for i in o.items)
            }
            for o in orders_db.values()
        ]
    }

@app.get("/", response_class=HTMLResponse)
def ui():
    return Path("templates/index.html").read_text(encoding="utf-8")
