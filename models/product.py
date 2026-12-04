from abc import ABC, abstractmethod

class Product(ABC):
    @abstractmethod
    def get_description(self) -> str: pass

    @abstractmethod
    def get_cost(self) -> float: pass

class BaseProduct(Product):
    def __init__(self, name: str, price: float):
        self.name = name
        self.price = price

    def get_description(self) -> str: return self.name
    def get_cost(self) -> float: return self.price

class ProductDecorator(Product):
    def __init__(self, product: Product):
        self._product = product

class GiftWrapDecorator(ProductDecorator):
    def get_description(self) -> str: return f"{self._product.get_description()} + Gift Wrap"
    def get_cost(self) -> float: return self._product.get_cost() + 50.0

class ExpressShippingDecorator(ProductDecorator):
    def get_description(self) -> str: return f"{self._product.get_description()} + Express Shipping"
    def get_cost(self) -> float: return self._product.get_cost() + 120.0
