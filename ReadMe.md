**THIS IS AN UNIVERSITY PROJECT MADE FOR ACADEMIC PURPOSE**


# Modular E-Commerce & Order Processing Engine

A full-stack Python (FastAPI) application demonstrating **10 Gang of Four (GoF) Design Patterns** and **MVC Architecture** across all 7 modules of the Software Design Patterns syllabus.

## Syllabus-to-Code Mapping

| Syllabus Module | Design Pattern | Implementation File | Purpose in System |
| :--- | :--- | :--- | :--- |
| **Module 1** | **MVC Architecture** | `main.py`, `controllers/` | Separates data models, checkout business logic, and HTML UI. |
| **Module 2** | **Singleton** | `models/user.py` | Ensures a single global `AppConfigSingleton` instance. |
| **Module 2** | **Factory Method** | `models/user.py` | Instantiates `Customer` or `Admin` objects via `UserFactory`. |
| **Module 2** | **Builder** | `models/order.py` | Constructs complex `Order` objects step-by-step via `OrderBuilder`. |
| **Module 3** | **Decorator** | `models/product.py` | Dynamically stacks `GiftWrap` and `ExpressShipping` costs onto products. |
| **Module 4** | **Adapter** | `services/payment_adapter.py` | Adapts third-party `RazorpaySDK` to a unified `PaymentProcessor` interface. |
| **Module 4** | **Façade** | `controllers/checkout_facade.py` | Exposes a single `place_order()` method orchestrating validation, payment, and state. |
| **Module 5** | **Command** | `services/cart_commands.py` | Encapsulates cart additions as objects with full `undo_last()` history. |
| **Module 5** | **Chain of Responsibility** | `services/validators.py` | Passes orders sequentially through `StockValidator` → `FraudValidator`. |
| **Module 6** | **Strategy** | `services/discounts.py` | Swaps `NoDiscount` and `FestiveDiscount` algorithms at runtime. |
| **Module 6** | **Observer** | `services/notifications.py` | Automatically triggers `EmailNotifier` whenever order state changes. |
| **Module 6** | **State** | `models/order.py` | Enforces valid transitions: `PENDING` → `SHIPPED` → `DELIVERED`. |

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install fastapi uvicorn pytest
   ```
2. **Run the web application:**
   ```bash
   uvicorn main:app --reload
   ```
   Open `http://127.0.0.1:8000` in your browser.
3. **Run automated tests:**
   ```bash
   pytest -v
   ```
