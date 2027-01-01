"""Synthetic payment API. Standard library only; never connects to a provider."""
from __future__ import annotations

import hashlib
import hmac
import json
import re
import sqlite3
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from wsgiref.simple_server import make_server
from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIServer

PRECISION = {"USD": 2, "EUR": 2, "JPY": 0, "KWD": 3}
STATES = {"paid", "failed", "reversed"}
DECIMAL_TEXT = re.compile(r"^[0-9]{1,10}(?:\.[0-9]{1,8})?$")
ID_TEXT = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
SCHEMA = """
CREATE TABLE IF NOT EXISTS invoices (
    id TEXT PRIMARY KEY, currency TEXT NOT NULL, expected_minor INTEGER NOT NULL,
    state TEXT NOT NULL DEFAULT 'pending', last_sequence INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS subscriptions (
    invoice_id TEXT PRIMARY KEY REFERENCES invoices(id), active INTEGER NOT NULL DEFAULT 0,
    activation_count INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS callbacks (
    event_id TEXT PRIMARY KEY, invoice_id TEXT NOT NULL REFERENCES invoices(id),
    sequence INTEGER NOT NULL, state TEXT NOT NULL, amount_minor INTEGER NOT NULL,
    currency TEXT NOT NULL, digest TEXT NOT NULL, outcome TEXT NOT NULL,
    UNIQUE(invoice_id, sequence)
);
"""


class Problem(Exception):
    def __init__(self, code: int, detail: str):
        self.code, self.detail = code, detail


class ThreadedServer(ThreadingMixIn, WSGIServer):
    daemon_threads = True


def connect(db_path: Path | str):
    db = sqlite3.connect(db_path, timeout=5, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def init_db(db_path: Path | str):
    with connect(db_path) as db:
        db.executescript(SCHEMA)


def money_minor(value, currency, *, round_invoice=False):
    """Decimal strings only; no locale coercion or floating-point money."""
    if currency not in PRECISION:
        raise Problem(422, "unsupported currency")
    if type(value) is not str or not DECIMAL_TEXT.fullmatch(value):
        raise Problem(422, "amount must be a decimal string")
    try:
        number = Decimal(value)
        factor = Decimal(10) ** PRECISION[currency]
        scaled = number * factor
        integer = scaled.quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    except InvalidOperation:
        raise Problem(422, "invalid amount")
    if not round_invoice and scaled != integer:
        raise Problem(422, "callback amount has excess precision")
    if not 0 < integer <= 10**13:
        raise Problem(422, "amount outside supported range")
    return int(integer)


def identifier(value):
    if type(value) is not str or not ID_TEXT.fullmatch(value):
        raise Problem(422, "invalid identifier")
    return value


def sign(body: bytes, secret: bytes) -> str:
    return hmac.new(secret, body, hashlib.sha256).hexdigest()


def snapshot(db, invoice_id):
    row = db.execute(
        """SELECT i.*, s.active, s.activation_count FROM invoices i
           JOIN subscriptions s ON s.invoice_id = i.id WHERE i.id = ?""",
        (invoice_id,),
    ).fetchone()
    if row is None:
        raise Problem(404, "invoice not found")
    return dict(row)


def create_invoice(db, payload):
    invoice_id = identifier(payload.get("invoice_id"))
    currency = payload.get("currency")
    if not isinstance(currency, str):
        raise Problem(422, "invalid currency")
    expected = money_minor(payload.get("amount"), currency, round_invoice=True)
    db.execute("BEGIN IMMEDIATE")
    if db.execute("SELECT 1 FROM invoices WHERE id = ?", (invoice_id,)).fetchone():
        raise Problem(409, "invoice already exists")
    db.execute(
        "INSERT INTO invoices (id, currency, expected_minor) VALUES (?, ?, ?)",
        (invoice_id, currency, expected),
    )
    db.execute("INSERT INTO subscriptions (invoice_id) VALUES (?)", (invoice_id,))
    result = snapshot(db, invoice_id)
    db.commit()
    return 201, result


def process_callback(db, body, payload):
    event = identifier(payload.get("event_id"))
    invoice_id = identifier(payload.get("invoice_id"))
    state = payload.get("state")
    sequence = payload.get("sequence")
    currency = payload.get("currency")
    if not isinstance(state, str) or state not in STATES:
        raise Problem(422, "unsupported state")
    if type(sequence) is not int or not 1 <= sequence < 2**63:
        raise Problem(422, "invalid sequence")
    if not isinstance(currency, str):
        raise Problem(422, "invalid currency")
    amount = money_minor(payload.get("amount"), currency)
    digest = hashlib.sha256(body).hexdigest()

    db.execute("BEGIN IMMEDIATE")
    current = snapshot(db, invoice_id)
    previous = db.execute("SELECT digest FROM callbacks WHERE event_id = ?", (event,)).fetchone()
    if previous is not None:
        if previous["digest"] != digest:
            raise Problem(409, "event ID reused with different payload")
        db.commit()
        return 200, {"outcome": "duplicate", "invoice": current}

    if db.execute(
        "SELECT 1 FROM callbacks WHERE invoice_id = ? AND sequence = ?",
        (invoice_id, sequence),
    ).fetchone():
        raise Problem(409, "sequence reused by a different event")
    if currency != current["currency"] or amount != current["expected_minor"]:
        raise Problem(422, "currency or amount does not match invoice")

    outcome = "late" if sequence <= current["last_sequence"] else "applied"
    if outcome == "applied":
        # A reversal is terminal; payment retries after a failure remain possible.
        if current["state"] == "reversed" and state != "reversed":
            raise Problem(409, "reversed invoice cannot be reopened")
        if current["state"] == "paid" and state == "failed":
            raise Problem(409, "paid invoice cannot become failed")
        db.execute(
            "UPDATE invoices SET state = ?, last_sequence = ? WHERE id = ?",
            (state, sequence, invoice_id),
        )
        if state == "paid":
            db.execute(
                """UPDATE subscriptions SET activation_count = activation_count + (active = 0),
                   active = 1 WHERE invoice_id = ?""",
                (invoice_id,),
            )
        else:
            db.execute("UPDATE subscriptions SET active = 0 WHERE invoice_id = ?", (invoice_id,))

    db.execute(
        """INSERT INTO callbacks
           (event_id, invoice_id, sequence, state, amount_minor, currency, digest, outcome)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (event, invoice_id, sequence, state, amount, currency, digest, outcome),
    )
    result = snapshot(db, invoice_id)
    db.commit()
    return 200, {"outcome": outcome, "invoice": result}


def create_app(db_path: Path | str, secret: bytes):
    """WSGI application backed by a fresh SQLite connection per request."""
    if not secret:
        raise ValueError("a test signing secret must be supplied")
    init_db(db_path)

    def app(environ, start_response):
        db = connect(db_path)
        try:
            method, path = environ["REQUEST_METHOD"], environ["PATH_INFO"]
            if method == "GET" and path.startswith("/invoices/"):
                status, result = 200, snapshot(db, identifier(path.split("/")[-1]))
            elif method == "POST" and path in {"/invoices", "/callbacks"}:
                try:
                    length = int(environ.get("CONTENT_LENGTH") or "0")
                except ValueError:
                    raise Problem(400, "invalid content length")
                if not 0 < length <= 8192:
                    raise Problem(400, "invalid body length")
                body = environ["wsgi.input"].read(length)
                if path == "/callbacks":
                    provided = environ.get("HTTP_X_DEMO_SIGNATURE", "")
                    if not hmac.compare_digest(sign(body, secret), provided):
                        raise Problem(401, "invalid signature")
                try:
                    payload = json.loads(body)
                except (ValueError, UnicodeDecodeError):
                    raise Problem(400, "invalid JSON")
                if not isinstance(payload, dict):
                    raise Problem(400, "expected JSON object")
                status, result = (
                    create_invoice(db, payload) if path == "/invoices" else process_callback(db, body, payload)
                )
            else:
                raise Problem(404, "not found")
        except Problem as exc:
            db.rollback()
            status, result = exc.code, {"error": exc.detail}
        except sqlite3.Error:
            db.rollback()
            status, result = 500, {"error": "database operation failed"}
        finally:
            db.close()
        reason = {200:"OK",201:"Created",400:"Bad Request",401:"Unauthorized",404:"Not Found",
                  409:"Conflict",422:"Unprocessable Entity",500:"Internal Server Error"}
        encoded = json.dumps(result, sort_keys=True).encode()
        start_response(f"{status} {reason[status]}", [
            ("Content-Type", "application/json"), ("Content-Length", str(len(encoded)))
        ])
        return [encoded]
    return app


if __name__ == "__main__":
    import os
    secret = os.environ.get("PAYMENT_LAB_SIGNING_SECRET")
    if not secret:
        raise SystemExit("Set PAYMENT_LAB_SIGNING_SECRET to a disposable local test value.")
    db_path = Path(os.environ.get("PAYMENT_LAB_DB", "payment-lab.sqlite"))
    with make_server("127.0.0.1", 8080, create_app(db_path, secret.encode()), server_class=ThreadedServer) as server:
        print("Synthetic API listening on http://127.0.0.1:8080")
        server.serve_forever()
