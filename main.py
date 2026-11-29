from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional

app = FastAPI(title="NAIJACHOP API")

# -------------------- PYDANTIC MODELS --------------------

class CreateMeal(BaseModel):
    name: str = Field(min_length=2)
    description: str = Field(min_length=1)
    category: str = Field(min_length=1)
    price: float = Field(gt=0)
    is_available: bool = True


class UpdateMeal(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2)
    description: Optional[str] = Field(default=None, min_length=1)
    category: Optional[str] = Field(default=None, min_length=1)
    price: Optional[float] = Field(default=None, gt=0)
    is_available: Optional[bool] = None


class MealResponse(BaseModel):
    id: int
    name: str
    description: str
    category: str
    price: float
    is_available: bool


class Customer(BaseModel):
    name: str = Field(min_length=2)
    email: EmailStr
    phone: str = Field(min_length=7)


class Address(BaseModel):
    street: str = Field(min_length=1)
    city: str = Field(min_length=1)
    state: str = Field(min_length=1)


class OrderedMeal(BaseModel):
    meal_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


class CreateOrder(BaseModel):
    customer: Customer
    delivery_address: Address
    items: List[OrderedMeal] = Field(min_length=1)
    payment_method: str = Field(min_length=1)


class UpdateOrder(BaseModel):
    customer: Optional[Customer] = None
    delivery_address: Optional[Address] = None
    items: Optional[List[OrderedMeal]] = Field(default=None, min_length=1)
    payment_method: Optional[str] = None
    status: Optional[str] = None


class OrderResponse(BaseModel):
    order_id: int
    customer: Customer
    delivery_address: Address
    items: List[OrderedMeal]
    total_amount: float
    payment_method: str
    status: str


# -------------------- IN-MEMORY STORAGE --------------------

meals = [
    {
        "id": 1,
        "name": "Smoky Jollof Rice & Grilled Chicken",
        "description": "Classic Nigerian party jollof rice served with spiced grilled chicken and fried plantain.",
        "price": 4500.00,
        "category": "local",
        "is_available": True,
    },
    {
        "id": 2,
        "name": "Pounded Yam & Egusi Soup",
        "description": "Smooth pounded yam paired with rich melon seed soup cooked with assorted meat and stockfish.",
        "price": 5500.00,
        "category": "local",
        "is_available": True,
    },
    {
        "id": 3,
        "name": "Ewa Agoyin & Agege Bread",
        "description": "Soft mashed honey beans topped with spicy caramelized pepper sauce, served with fresh Agege bread.",
        "price": 2500.00,
        "category": "local",
        "is_available": True,
    },
    {
        "id": 4,
        "name": "Beef Suya Platter",
        "description": "Thinly sliced spicy grilled beef skewers garnished with fresh onions, tomatoes, and yaji spice.",
        "price": 3000.00,
        "category": "snacks",
        "is_available": False,
    },
    {
        "id": 5,
        "name": "Stir-Fry Spaghetti & Turkey",
        "description": "Savory pasta tossed with mixed vegetables, soy sauce, and peppered fried turkey wings.",
        "price": 5000.00,
        "category": "continental",
        "is_available": True,
    },
]

orders = []

next_meal_id = len(meals) + 1
next_order_id = 1


# -------------------- GENERAL ENDPOINTS --------------------

@app.get("/")
def read_root():
    return {"message": "Welcome to NAIJACHOP"}


@app.get("/health")
def get_health():
    return {"status": "healthy", "version": "1.0"}


# -------------------- MEAL MANAGEMENT ENDPOINTS --------------------

@app.get("/meals", response_model=List[MealResponse])
def get_meals(
    category: Optional[str] = None,
    is_available: Optional[bool] = None,
    search: Optional[str] = None,
):
    result = meals

    if category:
        result = [meal for meal in result if meal["category"].lower() == category.lower()]

    if is_available is not None:
        result = [meal for meal in result if meal["is_available"] == is_available]

    if search:
        result = [meal for meal in result if search.lower() in meal["name"].lower()]

    return result


@app.get("/meals/{meal_id}", response_model=MealResponse)
def retrieve_meal(meal_id: int):
    for meal in meals:
        if meal["id"] == meal_id:
            return meal
    raise HTTPException(status_code=404, detail="Meal not found")


@app.post("/meals", status_code=status.HTTP_201_CREATED)
def add_meal(meal: CreateMeal):
    global next_meal_id
    new_meal = meal.model_dump()
    new_meal["id"] = next_meal_id
    next_meal_id += 1
    meals.append(new_meal)
    return {
        "message": "Meal added successfully",
        "meal": new_meal,
    }


@app.put("/meals/{meal_id}", response_model=MealResponse)
def update_meal(meal_id: int, updated_data: UpdateMeal):
    for meal in meals:
        if meal["id"] == meal_id:
            update_dict = updated_data.model_dump(exclude_unset=True)
            meal.update(update_dict)
            return meal
    raise HTTPException(status_code=404, detail="Meal not found")


@app.delete("/meals/{meal_id}")
def remove_meal(meal_id: int):
    for meal in meals:
        if meal["id"] == meal_id:
            meals.remove(meal)
            return {"message": "Meal deleted successfully"}
    raise HTTPException(status_code=404, detail="Meal not found")


# -------------------- ORDER HELPER FUNCTION --------------------

def validate_and_calculate_order(items: List[OrderedMeal]) -> float:
    """
    Validates that every ordered meal exists and is available,
    then calculates and returns the total order cost.
    """
    if not items:
        raise HTTPException(
            status_code=400,
            detail="Order must contain at least one meal.",
        )

    total_amount = 0.0

    for item in items:
        meal = next((m for m in meals if m["id"] == item.meal_id), None)

        if meal is None:
            raise HTTPException(
                status_code=404,
                detail=f"Meal with ID {item.meal_id} not found.",
            )

        if not meal["is_available"]:
            raise HTTPException(
                status_code=400,
                detail=f"Meal '{meal['name']}' (ID: {item.meal_id}) is currently unavailable.",
            )

        total_amount += meal["price"] * item.quantity

    return round(total_amount, 2)


# -------------------- ORDER MANAGEMENT ENDPOINTS --------------------

@app.get("/orders", response_model=List[OrderResponse])
def get_orders(
    status: Optional[str] = None,
    customer_email: Optional[str] = None,
):
    result = orders

    if status:
        result = [order for order in result if order["status"].lower() == status.lower()]

    if customer_email:
        result = [
            order for order in result
            if order["customer"]["email"].lower() == customer_email.lower()
        ]

    return result


@app.get("/orders/{order_id}", response_model=OrderResponse)
def retrieve_order(order_id: int):
    for order in orders:
        if order["order_id"] == order_id:
            return order
    raise HTTPException(status_code=404, detail="Order not found")


@app.post("/orders", status_code=status.HTTP_201_CREATED, response_model=OrderResponse)
def create_order(order: CreateOrder):
    global next_order_id

    total_amount = validate_and_calculate_order(order.items)

    new_order = {
        "order_id": next_order_id,
        "customer": order.customer.model_dump(),
        "delivery_address": order.delivery_address.model_dump(),
        "items": [item.model_dump() for item in order.items],
        "total_amount": total_amount,
        "payment_method": order.payment_method,
        "status": "pending",
    }

    next_order_id += 1
    orders.append(new_order)
    return new_order


@app.put("/orders/{order_id}", response_model=OrderResponse)
def update_order(order_id: int, updated_order: UpdateOrder):
    for order in orders:
        if order["order_id"] == order_id:
            if order["status"] == "cancelled":
                raise HTTPException(
                    status_code=400,
                    detail="Cannot update an order that has already been cancelled.",
                )

            update_dict = updated_order.model_dump(exclude_unset=True)

            # Recalculate total_amount if items are updated
            if updated_order.items is not None:
                order["total_amount"] = validate_and_calculate_order(updated_order.items)

            # Merge nested dictionaries cleanly if partial customer/address fields are sent
            if "customer" in update_dict and update_dict["customer"] is not None:
                order["customer"].update(update_dict.pop("customer"))

            if "delivery_address" in update_dict and update_dict["delivery_address"] is not None:
                order["delivery_address"].update(update_dict.pop("delivery_address"))

            order.update(update_dict)
            return order

    raise HTTPException(status_code=404, detail="Order not found")


@app.delete("/orders/{order_id}")
def cancel_order(order_id: int):
    for order in orders:
        if order["order_id"] == order_id:
            if order["status"] == "cancelled":
                raise HTTPException(
                    status_code=400,
                    detail="Order is already cancelled.",
                )
            order["status"] = "cancelled"
            return {
                "message": "Order cancelled successfully",
                "order": order,
            }

    raise HTTPException(status_code=404, detail="Order not found")
