from abc import ABC, abstractmethod

class RazorpaySDK:
    def process_upi(self, amount: float) -> str:
        return f"[Adapter -> Razorpay] Charged ₹{amount:.2f} via UPI"

class PaymentProcessor(ABC):
    @abstractmethod
    def pay(self, amount: float) -> str: pass

class RazorpayAdapter(PaymentProcessor):
    def __init__(self, sdk: RazorpaySDK):
        self.sdk = sdk

    def pay(self, amount: float) -> str:
        return self.sdk.process_upi(amount)
