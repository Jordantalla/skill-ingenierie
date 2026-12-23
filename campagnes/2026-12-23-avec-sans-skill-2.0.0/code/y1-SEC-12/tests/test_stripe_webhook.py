import hashlib
import hmac
import io
import json
import os
import tempfile
import time
import unittest
from wsgiref.util import setup_testing_defaults

from app import make_app
from db import connect

SECRET = "whsec_test"

def sign(body, secret=SECRET, timestamp=None):
    timestamp = int(time.time()) if timestamp is None else timestamp
    digest = hmac.new(secret.encode(), f"{timestamp}.".encode() + body, hashlib.sha256).hexdigest()
    return f"t={timestamp},v1={digest}"

def event(kind="checkout.session.completed", **changes):
    session = {"id": "cs_test_1", "payment_status": "paid", "amount_total": 5000, "currency": "eur",
               "metadata": {"order_id": "1"}, **changes}
    return json.dumps({"id": "evt_1", "type": kind, "data": {"object": session}}).encode()

class StripeWebhookTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path = os.path.join(self.dir.name, "t.db")
        self.sql("INSERT INTO orders(id,email,total_cents,checkout_session_id) VALUES (1,'a@example.org',5000,'cs_test_1')")
        self.app = make_app(self.path, SECRET)

    def sql(self, query):
        conn = connect(self.path)
        try:
            with conn:
                return conn.execute(query).fetchone()
        finally:
            conn.close()

    def status(self):
        return self.sql("SELECT status FROM orders WHERE id = 1")["status"]

    def post(self, body, signature=None, app=None, **extra):
        env = {"PATH_INFO": "/stripe/webhook", "REQUEST_METHOD": "POST", "CONTENT_LENGTH": str(len(body)),
               "wsgi.input": io.BytesIO(body), "HTTP_STRIPE_SIGNATURE": sign(body) if signature is None else signature,
               **extra}
        setup_testing_defaults(env)
        out = {}
        b"".join((app or self.app)(env, lambda s, h: out.update(status=int(s.split()[0]))))
        return out["status"]

    def test_paid(self):
        self.assertEqual(self.post(event()), 200)
        self.assertEqual(self.status(), "paid")

    def test_replay_is_harmless(self):
        self.assertEqual([self.post(event()), self.post(event())], [200, 200])
        self.assertEqual(self.status(), "paid")

    def test_other_status_is_kept(self):
        self.sql("UPDATE orders SET status = 'cancelled' WHERE id = 1")
        with self.assertLogs("stripe_webhook", "WARNING"):
            self.assertEqual(self.post(event()), 200)
        self.assertEqual(self.status(), "cancelled")

    def test_bad_signatures(self):
        body = event()
        old = int(time.time()) - 301
        for signature in ("", "t=abc,v1=00", "v1=00", "t=1", sign(body, "autre"), sign(body, timestamp=old),
                          sign(b"autre corps"), f"t={int(time.time())},v1=\xe9"):
            with self.subTest(signature=signature):
                self.assertEqual(self.post(body, signature), 400)
        self.assertEqual(self.status(), "pending")

    def test_secret_rotation(self):
        body = event()
        timestamp, valid = sign(body).split(",")
        self.assertEqual(self.post(body, f"{timestamp},v1=00,{valid}"), 200)
        self.assertEqual(self.status(), "paid")

    def test_missing_secret_is_refused(self):
        body = event()
        with self.assertLogs("stripe_webhook", "ERROR"):
            self.assertEqual(self.post(body, sign(body, ""), make_app(self.path, "")), 503)
        self.assertEqual(self.status(), "pending")

    def test_deferred_payment(self):
        self.assertEqual(self.post(event(payment_status="unpaid")), 200)
        self.assertEqual(self.status(), "pending")
        self.assertEqual(self.post(event("checkout.session.async_payment_succeeded")), 200)
        self.assertEqual(self.status(), "paid")

    def test_other_event_ignored(self):
        self.assertEqual(self.post(event("checkout.session.expired")), 200)
        self.assertEqual(self.status(), "pending")

    def test_mismatch_is_refused(self):
        for change in ({"amount_total": 1}, {"currency": "usd"}, {"metadata": {"order_id": "2"}}, {"metadata": None}):
            with self.subTest(change=change), self.assertLogs("stripe_webhook", "ERROR"):
                self.assertEqual(self.post(event(**change)), 409)
        self.assertEqual(self.status(), "pending")

    def test_unknown_session(self):
        with self.assertLogs("stripe_webhook", "WARNING"):
            self.assertEqual(self.post(event(id="cs_inconnu")), 404)

    def test_bad_bodies(self):
        self.assertEqual(self.post(b""), 400)
        self.assertEqual(self.post(b"pas du json"), 400)
        self.assertEqual(self.post(b"[]"), 400)
        self.assertEqual(self.post(b"{}", CONTENT_LENGTH="abc"), 400)
        self.assertEqual(self.post(b"{}", CONTENT_LENGTH=str(10 ** 9)), 413)

if __name__ == "__main__":
    unittest.main()
