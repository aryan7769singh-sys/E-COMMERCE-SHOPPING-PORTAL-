# ShopEasy - E-Commerce Shopping Portal

A **console-based E-Commerce Shopping Portal** built in Python 3.12+ using Object-Oriented Programming principles, standard library only.

---

## Features

| Module | Capabilities |
|--------|-------------|
| **User Management** | Register, Login, Update Profile, Change Password, View Order History |
| **Product Management** | Add, Update, Delete, Search (by name/category/price), Paginated Catalog |
| **Shopping Cart** | Add/Remove Products, Update Quantity, View Cart, Calculate Total |
| **Wishlist** | Add/Remove Products, Move to Cart |
| **Orders** | Place Order, Cancel Order, Track Order (visual progress), View Order |
| **Payment** | Process Payment (5 methods), Verify Payment, Generate Receipt |
| **Invoice** | Generate Invoice, View Invoice, Export Invoice to file |
| **Reports** | Sales Report (CSV), Inventory Report (CSV), Order Report (CSV) |
| **Data Persistence** | Auto-save/load via JSON files |

---

## Project Structure

```
E-commerce/
|
|-- main.py              # Application entry point & menu system
|-- product.py           # Abstract Product + Electronics, Clothing
|-- user.py              # User management (register, login, profile)
|-- cart.py              # Shopping cart operations
|-- wishlist.py          # Wishlist management
|-- order.py             # Order lifecycle management
|-- payment.py           # Payment processing & receipts
|-- invoice.py           # Invoice generation & export
|-- store.py             # Composition root (aggregates all modules)
|-- utils.py             # Utilities, exceptions, decorators, validators
|
|-- data/
|   |-- users.json       # User account data
|   |-- products.json    # Product catalog data
|   |-- orders.json      # Order history data
|   |-- carts.json       # Active cart data
|
|-- reports/
|   |-- sales_report.csv     # Generated sales analytics
|   |-- inventory_report.csv # Product inventory snapshot
|   |-- order_report.csv     # Order summary report
|
|-- README.md
```

---

## How to Run

### Prerequisites
- Python 3.12 or higher
- No external packages required (standard library only)

### Start the Application
```bash
cd E-commerce
python main.py
```

### Sample Login Credentials

| Username | Password | Role |
|----------|----------|------|
| `admin` | `Admin123` | Administrator |
| `rahul_sharma` | `Admin123` | Customer |
| `priya_patel` | `Admin123` | Customer |

---

## OOP Concepts Implemented

| # | Concept | Implementation |
|---|---------|---------------|
| 1 | **Abstraction** | `Product` is an Abstract Base Class (ABC) with abstract methods |
| 2 | **Inheritance** | `Electronics` and `Clothing` inherit from `Product` |
| 3 | **Polymorphism** | `display_product()` and `calculate_discount()` overridden in each subclass |
| 4 | **Encapsulation** | `User.__password`, `Payment.__payment_method`, `Payment.__card_number` are private |
| 5 | **Composition** | `Store` contains Users, Products, Orders, Carts, Payments, Invoices, Wishlists |
| 6 | **Constructors** | Every class implements `__init__()` |
| 7 | **Static Methods** | `Store.calculate_tax()` - Tax calculation utility |
| 8 | **Class Methods** | `Store.generate_sales_statistics()` - Sales statistics generator |
| 9 | **Magic Methods** | `__str__()`, `__repr__()`, `__eq__()`, `__hash__()`, `__len__()`, `__contains__()` |

---

## Python Concepts Implemented

| # | Concept | Where Used |
|---|---------|-----------|
| 1 | **Lambda Functions** | `sort_by_price_asc`, `filter_in_stock`, product/order sorting in `utils.py` |
| 2 | **List Comprehension** | Filtering, data transformation throughout all modules |
| 3 | **Decorators** | `@login_required`, `@admin_required`, `@validate_input`, `@log_action` |
| 4 | **Generators** | `paginate_items()`, `id_generator()`, `product_catalog_generator()` |
| 5 | **Recursion** | `recursive_category_search()` in `utils.py` |
| 6 | **File Handling** | JSON read/write (`load_json`, `save_json`), CSV write, invoice export |
| 7 | **JSON Handling** | All data persistence via `data/*.json` files |
| 8 | **CSV Reports** | Sales, inventory, and order reports in `reports/*.csv` |
| 9 | **Exception Handling** | 10 custom exception classes + try/except throughout |
| 10 | **Datetime Module** | Timestamps for all entities, formatted display |

---

## Menu System

```
MAIN MENU
[ 1] Register
[ 2] Login
[ 3] Product Management
[ 4] Shopping Cart
[ 5] Wishlist
[ 6] Place Order
[ 7] Payment Processing
[ 8] Order Tracking
[ 9] Generate Invoice
[10] Reports
[11] Save Data
[12] Load Data
[13] Exit
```

---

## Class Hierarchy

```
Product (ABC)
|-- Electronics (warranty_years, brand)
|-- Clothing (size, material)

Store (Composition Root)
|-- contains Users
|-- contains Products
|-- contains Orders
|-- contains ShoppingCarts
|-- contains Payments
|-- contains Invoices
|-- contains Wishlists
```

---

## Technology Stack

- **Language**: Python 3.12+
- **Paradigm**: Object-Oriented Programming
- **Data Storage**: JSON (persistence), CSV (reports)
- **Dependencies**: Standard Library Only
  - `abc`, `json`, `csv`, `os`, `uuid`, `hashlib`, `re`, `datetime`, `functools`, `typing`, `sys`

---

## Author

College E-Commerce Shopping Portal Project

---
