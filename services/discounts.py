from abc import ABC, abstractmethod

class DiscountStrategy(ABC):
    @abstractmethod
    def apply_discount(self, amount: float) -> float: pass

class NoDiscount(DiscountStrategy):
    def apply_discount(self, amount: float) -> float:
        return amount

class FestiveDiscount(DiscountStrategy):
    def apply_discount(self, amount: float) -> float:
        return amount * 0.90  # 10% off
