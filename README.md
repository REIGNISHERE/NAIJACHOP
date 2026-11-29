# 🍲 NAIJACHOP API

A RESTful API built with **Python and FastAPI** for managing meals and customer food orders. NAIJACHOP allows users to view available meals, search and filter meals, create new meals, place food orders, calculate order totals, update orders, and cancel orders.

## 📌 Project Overview

NAIJACHOP API is a food ordering backend application designed to simplify meal management and food ordering.

The API provides two main functionalities:

- **Meal Management:** Create, retrieve, update, delete, search, and filter meals.
- **Order Management:** Create customer orders, calculate total prices, retrieve orders, update order information, and cancel orders.

## 🚀 Features

### Meal Management
- View all available meals.
- Retrieve a single meal by its ID.
- Add new meals.
- Update existing meal information.
- Delete meals.
- Filter meals by category.
- Filter meals by availability.
- Search meals by name.

### Order Management
- Create customer food orders.
- Store customer details and delivery addresses.
- Add multiple meals to an order.
- Specify meal quantities.
- Automatically calculate total order amounts.
- Validate meal availability before accepting orders.
- Retrieve all orders.
- Retrieve a specific order by ID.
- Filter orders by status.
- Search orders using customer email.
- Update customer, address, items, and payment information.
- Cancel existing orders.

### Data Validation
- Uses Pydantic models for request validation.
- Validates email addresses.
- Ensures meal prices are greater than zero.
- Ensures meal quantities are positive.
- Validates required customer and delivery information.
- Returns appropriate HTTP error responses.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| FastAPI | Building RESTful APIs |
| Pydantic | Data validation and serialization |
| Uvicorn | Running the FastAPI application |
| EmailStr | Validating email addresses |

## 📂 Project Structure

```text
NAIJACHOP/
│
├── main.py
│
└── README.md
```

`main.py` contains the FastAPI application, Pydantic models, sample meal data, order storage, helper functions, and API endpoints.

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone <your-repository-url>
```

### 2. Navigate into the project folder

```bash
cd NAIJACHOP
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

```cmd
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install fastapi uvicorn "pydantic[email]"
```

### 6. Run the application

```bash
uvicorn main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

## 📖 API Documentation

FastAPI automatically generates interactive API documentation.

Once the application is running, visit:

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

You can use these interfaces to test all API endpoints without building a frontend.

## 🔗 API Endpoints

### 1. General Endpoints

| HTTP Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome message |
| GET | `/health` | Check API health |

### 2. Meal Management Endpoints

| HTTP Method | Endpoint | Description |
|---|---|---|
| GET | `/meals` | Retrieve all meals |
| GET | `/meals/{meal_id}` | Retrieve a specific meal |
| POST | `/meals` | Add a new meal |
| PUT | `/meals/{meal_id}` | Update a meal |
| DELETE | `/meals/{meal_id}` | Delete a meal |

#### Meal filtering and searching

You can filter meals using query parameters.

Filter by category:

```text
/meals?category=local
```

Filter by availability:

```text
/meals?is_available=true
```

Search meals by name:

```text
/meals?search=jollof
```

Combine filters:

```text
/meals?category=local&is_available=true
```

#### Example: Create a Meal (`POST /meals`)

```json
{
    "name": "Jollof Rice",
    "description": "Delicious Nigerian party jollof rice served with chicken.",
    "category": "local",
    "price": 4500,
    "is_available": true
}
```

### 3. Order Management Endpoints

| HTTP Method | Endpoint | Description |
|---|---|---|
| GET | `/orders` | Retrieve all orders |
| GET | `/orders/{order_id}` | Retrieve a specific order |
| POST | `/orders` | Create a new order |
| PUT | `/orders/{order_id}` | Update an existing order |
| DELETE | `/orders/{order_id}` | Cancel an order |

#### Order filtering

Filter orders by status:

```text
/orders?status=pending
```

Filter orders by customer email:

```text
/orders?customer_email=customer@example.com
```

#### Example: Create an Order (`POST /orders`)

```json
{
    "customer": {
        "name": "John Doe",
        "email": "customer@example.com",
        "phone": "08012345678"
    },
    "delivery_address": {
        "street": "12 Allen Avenue",
        "city": "Ikeja",
        "state": "Lagos"
    },
    "items": [
        {
            "meal_id": 1,
            "quantity": 2
        },
        {
            "meal_id": 3,
            "quantity": 1
        }
    ],
    "payment_method": "cash"
}
```

The API automatically calculates the total order amount based on the selected meals and their quantities.

## 💰 Order Calculation

The application calculates order totals automatically.

**Formula:**

```text
Total Amount = Meal Price × Quantity
```

For multiple meals:

```text
Total Amount = Sum of (Meal Price × Quantity)
```

Example:

| Meal | Price | Quantity | Subtotal |
|---|---:|---:|---:|
| Jollof Rice & Chicken | ₦4,500 | 2 | ₦9,000 |
| Ewa Agoyin | ₦2,500 | 1 | ₦2,500 |
| **Total** | | | **₦11,500** |

The API also checks that:
- Every ordered meal exists.
- Every ordered meal is available.
- Every quantity is greater than zero.

An order cannot be created if a requested meal does not exist or is unavailable.

## 📦 Data Models

The application uses Pydantic models to validate incoming data.

| Model | Description |
|---|---|
| `CreateMeal` | Validates new meal information |
| `UpdateMeal` | Validates meal updates |
| `MealResponse` | Defines meal response structure |
| `Customer` | Validates customer details |
| `Address` | Validates delivery address |
| `OrderedMeal` | Validates meal IDs and quantities |
| `CreateOrder` | Validates new orders |
| `UpdateOrder` | Validates order updates |
| `OrderResponse` | Defines order response structure |

## ⚠️ HTTP Status Codes

The API uses appropriate HTTP status codes to communicate request results.

| Status Code | Meaning |
|---|---|
| 200 | Request successful |
| 201 | Resource created successfully |
| 400 | Bad request or invalid business operation |
| 404 | Requested resource not found |
| 422 | Request validation failed |

## 🗄️ Data Storage

This version of NAIJACHOP uses in-memory Python lists to store meals and orders.

This means:
- Data is stored temporarily while the application runs.
- Newly created meals and orders are accessible through the API.
- Data is lost when the application restarts.

A database such as MySQL or PostgreSQL can be integrated in a future version for permanent storage.

## 🔮 Future Improvements

- Integrate MySQL for persistent storage.
- Implement customer registration and login.
- Add authentication and authorization.
- Integrate online payment processing.
- Add meal image uploads.
- Implement delivery tracking.
- Add pagination for meal and order listings.
- Add automated API tests.

## 👨‍💻 Author

Developed as a Python FastAPI backend project.

## 📄 License

This project is intended for educational and development purposes.
