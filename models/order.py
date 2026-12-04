from abc import ABC, abstractmethod
from models.product import Product
from models.user import User

class OrderState(ABC):
    @abstractmethod
    def next(self, order): pass

class PendingState(OrderState):
    def next(self, order): order.set_state(ShippedState(), "SHIPPED")

class ShippedState(OrderState):
    def next(self, order): order.set_state(DeliveredState(), "DELIVERED")

class DeliveredState(OrderState):
    def next(self, order): order.logs.append("[State] Order already delivered.")

class Order:
    def __init__(self, order_id: str, user: User):
        self.order_id = order_id
        self.user = user
        self.items: list[Product] = []
        self.discount_strategy = None
        self.observers = []
        self.state: OrderState = PendingState()
        self.status = "PENDING"
        self.logs: list[str] = []

    def set_state(self, state: OrderState, status: str):
        self.state, self.status = state, status
        for obs in self.observers:
            obs.update(self.order_id, self.status, self.logs)

    def advance_status(self):
        self.state.next(self)

    def calculate_total(self) -> float:
        subtotal = sum(i.get_cost() for i in self.items)
        if self.discount_strategy:
            return round(self.discount_strategy.apply_discount(subtotal), 2)
        return round(subtotal, 2)

class OrderBuilder:
    def __init__(self, order_id: str, user: User):
        self._order = Order(order_id, user)

    def set_items(self, items: list[Product]):
        self._order.items = list(items)
        return self

    def with_discount(self, strategy):
        self._order.discount_strategy = strategy
        return self

    def with_observer(self, obs):
        self._order.observers.append(obs)
        return self

    def build(self) -> Order:
        return self._order
