from abc import ABC, abstractmethod
from models.product import Product

class CartCommand(ABC):
    @abstractmethod
    def execute(self): pass

    @abstractmethod
    def undo(self): pass

class AddToCartCommand(CartCommand):
    def __init__(self, cart: list, item: Product):
        self.cart, self.item = cart, item

    def execute(self):
        self.cart.append(self.item)

    def undo(self):
        if self.item in self.cart:
            self.cart.remove(self.item)

class CartInvoker:
    def __init__(self):
        self.history: list[CartCommand] = []

    def run(self, cmd: CartCommand):
        cmd.execute()
        self.history.append(cmd)

    def undo_last(self) -> bool:
        if self.history:
            self.history.pop().undo()
            return True
        return False
