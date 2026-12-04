from abc import ABC, abstractmethod

class AppConfigSingleton:
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.currency = "₹"
        return cls._instance

class User(ABC):
    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def get_role(self) -> str: pass

class Customer(User):
    def get_role(self) -> str: return "Customer"

class Admin(User):
    def get_role(self) -> str: return "Admin"

class UserFactory:
    @staticmethod
    def create_user(role: str, name: str) -> User:
        if role.lower() == "admin": return Admin(name)
        return Customer(name)
