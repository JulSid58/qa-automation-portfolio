from collections import Counter
from contextlib import asynccontextmanager
import sqlite3
from threading import RLock

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field


# Integer cents keep totals exact. Seed data is entirely fictional.
PRODUCTS = [
    (1, "Wireless Mouse", 2499, 8),
    (2, "USB-C Hub", 3950, 0),
    (3, "Laptop Stand", 3100, 5),
]


class OrderItem(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0, le=10)


class OrderRequest(BaseModel):
    items: list[OrderItem] = Field(min_length=1)


def create_app(database_path=":memory:") -> FastAPI:
    """Each default app instance has its own database; tests may use a file."""
    db = sqlite3.connect(database_path, check_same_thread=False, uri=True)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            price_cents INTEGER NOT NULL CHECK (price_cents >= 0),
            stock INTEGER NOT NULL CHECK (stock >= 0)
        );
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY,
            total_cents INTEGER NOT NULL,
            status TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS order_items (
            order_id INTEGER NOT NULL REFERENCES orders(id),
            product_id INTEGER NOT NULL REFERENCES products(id),
            name TEXT NOT NULL,
            quantity INTEGER NOT NULL CHECK (quantity > 0),
            unit_price_cents INTEGER NOT NULL,
            line_total_cents INTEGER NOT NULL,
            PRIMARY KEY (order_id, product_id)
        );
    """)
    with db:
        db.executemany(
            "INSERT OR IGNORE INTO products VALUES (?, ?, ?, ?)", PRODUCTS
        )
    lock = RLock()

    @asynccontextmanager
    async def lifespan(_app):
        yield
        db.close()

    app = FastAPI(title="Demo Shop API", version="1.1.0", lifespan=lifespan)

    def product_body(row):
        return {
            "id": row["id"],
            "name": row["name"],
            "price": row["price_cents"] / 100,
            "stock": row["stock"],
        }

    def order_body(order_id):
        order = db.execute(
            "SELECT * FROM orders WHERE id = ?", (order_id,)
        ).fetchone()
        if order is None:
            raise HTTPException(status_code=404, detail="Order not found")
        items = db.execute(
            "SELECT * FROM order_items WHERE order_id = ? ORDER BY rowid",
            (order_id,),
        ).fetchall()
        return {
            "id": order_id,
            "items": [
                {
                    "product_id": item["product_id"],
                    "name": item["name"],
                    "quantity": item["quantity"],
                    "unit_price": item["unit_price_cents"] / 100,
                    "line_total": item["line_total_cents"] / 100,
                }
                for item in items
            ],
            "total": order["total_cents"] / 100,
            "status": order["status"],
        }

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/products")
    def list_products():
        with lock:
            rows = db.execute("SELECT * FROM products ORDER BY id").fetchall()
            return {"items": [product_body(row) for row in rows], "total": len(rows)}

    @app.get("/products/{product_id}")
    def get_product(product_id: int):
        with lock:
            product = db.execute(
                "SELECT * FROM products WHERE id = ?", (product_id,)
            ).fetchone()
            if product is None:
                raise HTTPException(status_code=404, detail="Product not found")
            return product_body(product)

    @app.post("/orders", status_code=status.HTTP_201_CREATED)
    def create_order(payload: OrderRequest):
        # Aggregate duplicate lines before checking inventory. The transaction
        # reserves stock and persists all order lines together, or none at all.
        quantities = Counter()
        for item in payload.items:
            quantities[item.product_id] += item.quantity

        with lock, db:
            db.execute("BEGIN IMMEDIATE")
            lines = []
            total_cents = 0
            for product_id, quantity in quantities.items():
                product = db.execute(
                    "SELECT * FROM products WHERE id = ?", (product_id,)
                ).fetchone()
                if product is None:
                    raise HTTPException(
                        status_code=404, detail=f"Product {product_id} not found"
                    )
                if quantity > product["stock"]:
                    raise HTTPException(
                        status_code=409,
                        detail=f"Insufficient stock for product {product_id}",
                    )
                line_total = product["price_cents"] * quantity
                total_cents += line_total
                lines.append((product_id, product["name"], quantity,
                              product["price_cents"], line_total))

            order_id = db.execute(
                "INSERT INTO orders (total_cents, status) VALUES (?, ?)",
                (total_cents, "created"),
            ).lastrowid
            for product_id, name, quantity, price, subtotal in lines:
                db.execute(
                    "UPDATE products SET stock = stock - ? WHERE id = ?",
                    (quantity, product_id),
                )
                db.execute(
                    """INSERT INTO order_items
                    (order_id, product_id, name, quantity,
                     unit_price_cents, line_total_cents)
                    VALUES (?, ?, ?, ?, ?, ?)""",
                    (order_id, product_id, name, quantity, price, subtotal),
                )
            return order_body(order_id)

    @app.get("/orders/{order_id}")
    def get_order(order_id: int):
        with lock:
            return order_body(order_id)

    return app


app = create_app()
