from abc import ABC, abstractmethod

class OrderObserver(ABC):
    @abstractmethod
    def update(self, order_id: str, status: str, logs: list): pass

class EmailNotifier(OrderObserver):
    def update(self, order_id: str, status: str, logs: list):
        logs.append(f"[Observer -> Email] Order #{order_id} moved to {status}")
