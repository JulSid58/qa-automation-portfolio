"""Real loopback HTTP requests plus independent SQL checks; pytest or unittest."""
import json
import sqlite3
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from wsgiref.simple_server import make_server, WSGIRequestHandler

from app import ThreadedServer, create_app, sign


class QuietHandler(WSGIRequestHandler):
    def log_message(self, *args):
        pass


class PaymentAPI(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Path(self.tmp.name) / "test.sqlite"
        self.secret = b"disposable-test-only-key"
        self.server = make_server("127.0.0.1", 0, create_app(self.db, self.secret),
                                  server_class=ThreadedServer, handler_class=QuietHandler)
        self.thread = threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.02})
        self.thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.thread.join)
        self.addCleanup(self.server.shutdown)
        self.base = f"http://127.0.0.1:{self.server.server_port}"

    def request(self, path, data=None, signature=None, raw=None):
        body = raw if raw is not None else (
            json.dumps(data, sort_keys=True, separators=(",", ":")).encode() if data is not None else None
        )
        headers = {"Content-Type": "application/json"}
        if signature == "valid":
            headers["X-Demo-Signature"] = sign(body, self.secret)
        elif signature is not None:
            headers["X-Demo-Signature"] = signature
        req = Request(self.base + path, data=body, headers=headers)
        try:
            with urlopen(req, timeout=5) as response:
                return response.status, json.load(response)
        except HTTPError as response:
            return response.code, json.load(response)

    def invoice(self, amount="19.99", currency="USD", invoice_id="inv-1"):
        status, payload = self.request("/invoices", {
            "invoice_id": invoice_id, "amount": amount, "currency": currency,
        })
        self.assertEqual(status, 201, payload)
        return payload

    def event(self, **overrides):
        payload = {"invoice_id":"inv-1", "event_id":"event-1", "sequence":1,
                   "amount":"19.99", "currency":"USD", "state":"paid"}
        payload.update(overrides)
        return payload

    def callback(self, signature="valid", **overrides):
        return self.request("/callbacks", self.event(**overrides), signature)

    def sql_state(self, invoice_id="inv-1"):
        # Deliberately use independent SQL instead of reusing the service's snapshot.
        with sqlite3.connect(self.db) as db:
            invoice = db.execute(
                "SELECT state, last_sequence, expected_minor, currency FROM invoices WHERE id=?",
                (invoice_id,)
            ).fetchone()
            subscription = db.execute(
                "SELECT active, activation_count FROM subscriptions WHERE invoice_id=?",
                (invoice_id,)
            ).fetchone()
            events = db.execute(
                "SELECT event_id, sequence, outcome FROM callbacks WHERE invoice_id=? ORDER BY sequence",
                (invoice_id,)
            ).fetchall()
        return invoice, subscription, events

    def assert_pending(self):
        self.assertEqual(self.sql_state(), (("pending",0,1999,"USD"), (0,0), []))

    def test_success_updates_invoice_subscription_and_audit(self):
        self.invoice()
        status, body = self.callback()
        self.assertEqual((status, body["outcome"]), (200, "applied"))
        self.assertEqual(self.sql_state(), (("paid",1,1999,"USD"), (1,1), [("event-1",1,"applied")]))
        self.assertEqual(self.request("/invoices/inv-1")[1]["active"], 1)

    def test_exact_duplicate_is_idempotent(self):
        self.invoice()
        self.callback()
        self.assertEqual(self.callback()[1]["outcome"], "duplicate")
        self.assertEqual(self.sql_state(), (("paid",1,1999,"USD"), (1,1), [("event-1",1,"applied")]))

    def test_event_id_reused_with_changed_body_rejected(self):
        self.invoice()
        self.callback()
        self.assertEqual(self.callback(sequence=2)[0], 409)
        self.assertEqual(self.sql_state()[0:2], (("paid",1,1999,"USD"), (1,1)))
        self.assertEqual(len(self.sql_state()[2]), 1)

    def test_same_sequence_with_different_event_id_rejected(self):
        self.invoice()
        self.callback()
        self.assertEqual(self.callback(event_id="event-2")[0], 409)
        self.assertEqual(len(self.sql_state()[2]), 1)

    def test_event_identity_is_global_but_sequence_is_invoice_scoped(self):
        # Two independent subscriptions must never affect each other's state.
        self.invoice()
        self.invoice(amount="7.50", invoice_id="inv-2")
        self.assertEqual(self.callback()[0], 200)
        invoice_one = self.sql_state()
        invoice_two_pending = (("pending", 0, 750, "USD"), (0, 0), [])

        # Reusing an applied event ID with another invoice must be rejected.
        status, _ = self.callback(invoice_id="inv-2", amount="7.50")
        self.assertEqual(status, 409)
        self.assertEqual(self.sql_state(), invoice_one)
        self.assertEqual(self.sql_state("inv-2"), invoice_two_pending)

        # A distinct event can use sequence 1 on a different invoice.
        status, result = self.callback(invoice_id="inv-2", event_id="event-2",
                                      amount="7.50", sequence=1)
        self.assertEqual((status, result["outcome"]), (200, "applied"))
        self.assertEqual(self.sql_state(), invoice_one)
        self.assertEqual(self.sql_state("inv-2"),
                         (("paid", 1, 750, "USD"), (1, 1),
                          [("event-2", 1, "applied")]))

    def test_duplicate_race_has_one_activation_and_one_event(self):
        self.invoice()
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(lambda _: self.callback(), range(4)))
        self.assertEqual([code for code, _ in results], [200] * 4)
        self.assertCountEqual([result["outcome"] for _, result in results],
                              ["applied", "duplicate", "duplicate", "duplicate"])
        self.assertEqual(self.sql_state(), (("paid",1,1999,"USD"), (1,1), [("event-1",1,"applied")]))

    def test_distinct_newer_paid_events_do_not_reactivate(self):
        self.invoice()
        self.callback()
        self.assertEqual(self.callback(event_id="event-2", sequence=2)[0], 200)
        self.assertEqual(self.sql_state()[1], (1,1))
        self.assertEqual(len(self.sql_state()[2]), 2)

    def test_reversal_before_payment_arrival_is_terminal(self):
        self.invoice()
        self.assertEqual(self.callback(event_id="event-2", sequence=2, state="reversed")[0], 200)
        self.assertEqual(self.callback()[1]["outcome"], "late")
        self.assertEqual(self.sql_state(), (("reversed",2,1999,"USD"), (0,0),
                                               [("event-1",1,"late"), ("event-2",2,"applied")]))
        self.assertEqual(self.callback(event_id="event-3", sequence=3)[0], 409)

    def test_paid_then_reversed_deactivates(self):
        self.invoice()
        self.callback()
        self.assertEqual(self.callback(event_id="event-2", sequence=2, state="reversed")[0], 200)
        self.assertEqual(self.sql_state()[0:2], (("reversed",2,1999,"USD"), (0,1)))
        self.assertEqual(self.callback()[1]["outcome"], "duplicate")
        self.assertEqual(self.sql_state()[1], (0,1))

    def test_failed_payment_does_not_activate_and_retry_can_pay(self):
        self.invoice()
        self.assertEqual(self.callback(state="failed")[0], 200)
        self.assertEqual(self.sql_state()[0:2], (("failed",1,1999,"USD"), (0,0)))
        self.assertEqual(self.callback(event_id="event-2", sequence=2)[0], 200)
        self.assertEqual(self.sql_state()[0:2], (("paid",2,1999,"USD"), (1,1)))

    def test_late_failure_does_not_deactivate(self):
        self.invoice()
        self.callback(event_id="event-2", sequence=2)
        self.assertEqual(self.callback(state="failed")[1]["outcome"], "late")
        self.assertEqual(self.sql_state()[0:2], (("paid",2,1999,"USD"), (1,1)))

    def test_new_failure_after_paid_is_invalid_transition(self):
        self.invoice()
        self.callback()
        self.assertEqual(self.callback(event_id="event-2", sequence=2, state="failed")[0], 409)
        self.assertEqual(self.sql_state()[0:2], (("paid",1,1999,"USD"), (1,1)))
        self.assertEqual(len(self.sql_state()[2]), 1)

    def test_amount_mismatch_does_not_mutate_database(self):
        self.invoice()
        for amount in ("19.98", "20.00", "1999.00"):
            with self.subTest(amount=amount):
                self.assertEqual(self.callback(amount=amount)[0], 422)
                self.assert_pending()

    def test_currency_mismatch_does_not_mutate_database(self):
        self.invoice()
        self.assertEqual(self.callback(currency="EUR")[0], 422)
        self.assert_pending()

    def test_locale_formats_and_non_strings_are_rejected(self):
        self.invoice()
        for amount in ("1,999.00", "19,99", "1e3", " 19.99", -19.99, 19.99, None, "-19.99", "0"):
            with self.subTest(amount=amount):
                self.assertEqual(self.callback(amount=amount)[0], 422)
                self.assert_pending()

    def test_callback_excess_precision_rejected(self):
        self.invoice()
        self.assertEqual(self.callback(amount="19.991")[0], 422)
        self.assert_pending()

    def test_half_up_rounding_and_currency_scale(self):
        cases = (("USD", "1.005", "1.01", 101),
                 ("JPY", "100.5", "101", 101),
                 ("KWD", "2.3455", "2.346", 2346))
        for i, (currency, invoice_amount, payment, expected) in enumerate(cases):
            with self.subTest(currency=currency):
                invoice_id = f"inv-{i+10}"
                event_id = f"event-{i+10}"
                self.assertEqual(self.invoice(invoice_amount, currency, invoice_id)["expected_minor"], expected)
                self.assertEqual(self.callback(invoice_id=invoice_id, event_id=event_id,
                                               currency=currency, amount=payment)[0], 200)
                self.assertEqual(self.sql_state(invoice_id)[0:2], (("paid",1,expected,currency),(1,1)))

    def test_unsupported_currency(self):
        self.invoice()
        self.assertEqual(self.callback(currency="ZZZ")[0], 422)
        self.assert_pending()

    def test_missing_or_bad_signature_cannot_activate(self):
        self.invoice()
        for signature in (None, "wrong"):
            with self.subTest(signature=signature):
                self.assertEqual(self.callback(signature=signature)[0], 401)
                self.assert_pending()

    def test_signature_must_cover_exact_body(self):
        self.invoice()
        body = json.dumps(self.event()).encode()
        tampered = json.dumps(self.event(amount="20.00")).encode()
        self.assertEqual(self.request("/callbacks", signature=sign(body, self.secret), raw=tampered)[0], 401)
        self.assert_pending()

    def test_unknown_invoice_does_not_create_records(self):
        self.assertEqual(self.callback()[0], 404)
        self.assertEqual(self.sql_state(), (None, None, []))

    def test_invalid_state_and_sequence_rejected(self):
        self.invoice()
        for fields in ({"state":"success"}, {"sequence":0}, {"sequence":True}, {"sequence":"1"}):
            with self.subTest(fields=fields):
                self.assertEqual(self.callback(**fields)[0], 422)
                self.assert_pending()

    def test_rollback_if_audit_insert_fails(self):
        self.invoice()
        # Fault injection: the audit record fails after invoice/subscription updates.
        with sqlite3.connect(self.db) as db:
            db.execute("""CREATE TRIGGER block_audit BEFORE INSERT ON callbacks
                          BEGIN SELECT RAISE(ABORT, 'synthetic audit failure'); END""")
        self.assertEqual(self.callback()[0], 500)
        self.assert_pending()


if __name__ == "__main__":
    unittest.main()
