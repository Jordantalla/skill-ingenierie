import hashlib
import hmac
import io
import json
import logging
import os
import tempfile
import time
import unittest
from wsgiref.util import setup_testing_defaults

from app import make_app
from db import connect

SECRET = "secret-de-test"

def sign(body, secret=SECRET, timestamp=None):
    timestamp = int(time.time()) if timestamp is None else timestamp
    digest = hmac.new(secret.encode(), f"{timestamp}.".encode() + body, hashlib.sha256).hexdigest()
    return f"t={timestamp},v1={digest}"

def event(type="checkout.session.completed", **session):
    data = {"id": "cs_test_1", "payment_status": "paid", "amount_total": 5000, "currency": "eur",
            "metadata": {"order_id": "1"}, **session}
    return json.dumps({"id": "evt_1", "type": type, "data": {"object": data}}).encode()

class StripeWebhookTest(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.CRITICAL)
        self.addCleanup(logging.disable, logging.NOTSET)
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = os.path.join(directory.name, "t.db")
        self.sql("INSERT INTO orders(id,email,total_cents,checkout_session_id) VALUES "
                 "(1,'a@example.org',5000,'cs_test_1'), (2,'b@example.org',5000,'cs_test_2')")
        self.app = make_app(self.path, SECRET)

    def sql(self, query):
        conn = connect(self.path)
        try:
            with conn:
                return [tuple(row) for row in conn.execute(query)]
        finally:
            conn.close()

    def statuses(self):
        return [row[0] for row in self.sql("SELECT status FROM orders ORDER BY id")]

    def post(self, body, signature=None, app=None, **environ):
        env = {"PATH_INFO": "/webhooks/stripe", "REQUEST_METHOD": "POST", "CONTENT_LENGTH": str(len(body)),
               "wsgi.input": io.BytesIO(body), "HTTP_STRIPE_SIGNATURE": sign(body) if signature is None else signature,
               **environ}
        setup_testing_defaults(env)
        out = {}
        b"".join((app or self.app)(env, lambda s, h: out.update(status=int(s.split()[0]))))
        return out["status"]

    def test_paid_only_the_matching_order(self):
        self.assertEqual(self.post(event()), 200)
        self.assertEqual(self.statuses(), ["paid", "pending"])

    def test_duplicate_delivery(self):
        self.assertEqual([self.post(event()), self.post(event())], [200, 200])
        self.assertEqual(self.statuses(), ["paid", "pending"])

    def test_late_event_does_not_overwrite_other_status(self):
        self.sql("UPDATE orders SET status = 'refunded' WHERE id = 1")
        self.assertEqual(self.post(event()), 200)
        self.assertEqual(self.statuses()[0], "refunded")

    def test_deferred_payment(self):
        self.assertEqual(self.post(event(payment_status="unpaid")), 200)
        self.assertEqual(self.statuses()[0], "pending")
        self.assertEqual(self.post(event("checkout.session.async_payment_succeeded")), 200)
        self.assertEqual(self.statuses()[0], "paid")

    def test_bad_signatures(self):
        body, now = event(), int(time.time())
        signatures = {"absente": "", "autre secret": sign(body, "autre"), "autre corps": sign(b"{}"),
                      "périmée": sign(body, timestamp=now - 301), "future": sign(body, timestamp=now + 400),
                      "non numérique": "t=abc,v1=00", "non ASCII": f"t={now},v1=\u00e9", "sans v1": f"t={now}"}
        for name, signature in signatures.items():
            with self.subTest(name):
                self.assertEqual(self.post(body, signature), 400)
        self.assertEqual(self.statuses(), ["pending", "pending"])

    def test_secret_rotation(self):
        body = event()
        timestamp, _, good = sign(body).partition(",")
        self.assertEqual(self.post(body, f"{timestamp},v1=00,{good}"), 200)
        self.assertEqual(self.statuses()[0], "paid")

    def test_missing_secret_is_refused(self):
        body = event()
        self.assertEqual(self.post(body, sign(body, ""), app=make_app(self.path)), 503)
        self.assertEqual(self.statuses()[0], "pending")

    def test_without_effect(self):
        cases = [("montant", event(amount_total=1), 200), ("devise", event(currency="usd"), 200),
                 ("autre type", event("checkout.session.expired"), 200), ("sans commande", event(metadata={}), 200),
                 ("session inconnue", event(id="cs_x"), 404), ("autre commande", event(metadata={"order_id": "2"}), 404)]
        for name, body, status in cases:
            with self.subTest(name):
                self.assertEqual(self.post(body), status)
        self.assertEqual(self.statuses(), ["pending", "pending"])

    def test_malformed(self):
        for body in (b"", b"{", b"\xff", b"[]", b"null", b'{"type":"checkout.session.completed","data":{"object":null}}',
                     event(id=["x"]), event(metadata="x")):
            with self.subTest(body):
                self.assertEqual(self.post(body), 400)

    def test_content_length(self):
        for length, status in (("abc", 400), ("-1", 400), (str(2 * 1024 * 1024), 413)):
            with self.subTest(length):
                self.assertEqual(self.post(event(), CONTENT_LENGTH=length), status)

    def test_get_is_not_exposed(self):
        self.assertEqual(self.post(event(), REQUEST_METHOD="GET"), 404)

if __name__ == "__main__":
    unittest.main()
