from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field


PRODUCTS = [
    {"id": 1, "name": "Wireless Mouse", "price": 24.99, "stock": 8},
    {"id": 2, "name": "USB-C Hub", "price": 39.50, "stock": 0},
    {"id": 3, "name": "Laptop Stand", "price": 31.00, "stock": 5},
]


class OrderItem(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0, le=10)


class OrderRequest(BaseModel):
    items: list[OrderItem] = Field(min_length=1)


def create_app() -> FastAPI:
    app = FastAPI(title="Demo Shop API", version="1.0.0")
    orders: dict[int, dict] = {}
    next_order_id = 1

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/products")
    def list_products():
        return {"items": PRODUCTS, "total": len(PRODUCTS)}

    @app.get("/products/{product_id}")
    def get_product(product_id: int):
        product = next((p for p in PRODUCTS if p["id"] == product_id), None)
        if product is None:
            raise HTTPException(status_code=404, detail="Product not found")
        return product

    @app.post("/orders", status_code=status.HTTP_201_CREATED)
    def create_order(payload: OrderRequest):
        nonlocal next_order_id
        lines = []
        total = 0.0
        for item in payload.items:
            product = next((p for p in PRODUCTS if p["id"] == item.product_id), None)
            if product is None:
                raise HTTPException(status_code=404, detail=f"Product {item.product_id} not found")
            if item.quantity > product["stock"]:
                raise HTTPException(status_code=409, detail=f"Insufficient stock for product {item.product_id}")
            line_total = round(product["price"] * item.quantity, 2)
            total += line_total
            lines.append({
                "product_id": product["id"],
                "name": product["name"],
                "quantity": item.quantity,
                "unit_price": product["price"],
                "line_total": line_total,
            })
        order = {
            "id": next_order_id,
            "items": lines,
            "total": round(total, 2),
            "status": "created",
        }
        orders[next_order_id] = order
        next_order_id += 1
        return order

    @app.get("/orders/{order_id}")
    def get_order(order_id: int):
        order = orders.get(order_id)
        if order is None:
            raise HTTPException(status_code=404, detail="Order not found")
        return order

    return app


app = create_app()
