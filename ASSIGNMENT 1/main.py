from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import Optional
import uvicorn

app = FastAPI(title="Shopping Cart API", docs_url="/docs")

products = {
    1: {"product_id": 1, "product_name": "Wireless Mouse", "price": 499, "in_stock": True},
    2: {"product_id": 2, "product_name": "Notebook", "price": 99, "in_stock": True},
    3: {"product_id": 3, "product_name": "USB Hub", "price": 299, "in_stock": False},
    4: {"product_id": 4, "product_name": "Pen Set", "price": 49, "in_stock": True},
}

cart: dict[int, dict] = {}
orders: list[dict] = []


class CheckoutRequest(BaseModel):
    customer_name: str
    delivery_address: str


@app.get("/products")
def list_products():
    return {"products": list(products.values())}


@app.post("/cart/add")
def add_to_cart(product_id: int = Query(...), quantity: int = Query(...)):
    if product_id not in products:
        raise HTTPException(status_code=404, detail="Product not found")

    product = products[product_id]

    if not product["in_stock"]:
        raise HTTPException(status_code=400, detail=f"{product['product_name']} is out of stock")

    if product_id in cart:
        cart[product_id]["quantity"] += quantity
        cart[product_id]["subtotal"] = cart[product_id]["quantity"] * product["price"]
        message = "Cart updated"
    else:
        cart[product_id] = {
            "product_id": product_id,
            "product_name": product["product_name"],
            "quantity": quantity,
            "unit_price": product["price"],
            "subtotal": quantity * product["price"],
        }
        message = "Added to cart"

    return {
        "message": message,
        "product_id": cart[product_id]["product_id"],
        "product_name": cart[product_id]["product_name"],
        "quantity": cart[product_id]["quantity"],
        "unit_price": cart[product_id]["unit_price"],
        "subtotal": cart[product_id]["subtotal"],
    }


@app.get("/cart")
def get_cart():
    items = list(cart.values())
    item_count = len(items)
    grand_total = sum(item["subtotal"] for item in items)
    return {
        "items": items,
        "item_count": item_count,
        "grand_total": grand_total,
    }


@app.delete("/cart/{product_id}")
def remove_from_cart(product_id: int):
    if product_id not in cart:
        raise HTTPException(status_code=404, detail="Product not found in cart")
    removed = cart.pop(product_id)
    return {"message": f"{removed['product_name']} removed from cart"}


@app.post("/cart/checkout")
def checkout(request: CheckoutRequest):
    if not cart:
        raise HTTPException(status_code=400, detail="Cart is empty")

    orders_placed = []
    for item in cart.values():
        order = {
            "order_id": len(orders) + 1,
            "customer_name": request.customer_name,
            "delivery_address": request.delivery_address,
            "product_id": item["product_id"],
            "product_name": item["product_name"],
            "quantity": item["quantity"],
            "unit_price": item["unit_price"],
            "subtotal": item["subtotal"],
        }
        orders.append(order)
        orders_placed.append(order)

    cart.clear()

    return {
        "message": "Checkout successful",
        "orders_placed": orders_placed,
    }


@app.get("/orders")
def get_orders():
    return {"orders": orders}


uvicorn.run(app, host="0.0.0.0", port=8000)
