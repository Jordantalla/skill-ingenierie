import hashlib
import hmac
import io
import json
import os
import tempfile
import time
import unittest
from unittest import mock
from wsgiref.util import setup_testing_defaults

import config
from app import make_app
from db import connect

SECRET = "whsec_valeur_de_test"

def sign(body, secret=SECRET, timestamp=None):
    timestamp = int(time.time()) if timestamp is None else timestamp
    digest = hmac.new(secret.encode(), f"{timestamp}.".encode() + body, hashlib.sha256).hexdigest()
    return f"t={timestamp},v1={digest}"

def event(type="checkout.session.completed", **session):
    obj = {"id": "cs_test_1", "payment_status": "paid", "amount_total": 5000, "currency": "eur",
           "metadata": {"order_id": "1"}, **session}
    return json.dumps({"id": "evt_1", "type": type, "data": {"object": obj}}).encode()

class StripeWebhookTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        patcher = mock.patch.object(config, "STRIPE_WEBHOOK_SECRET", SECRET)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.path = os.path.join(directory.name, "t.db")
        self.sql("INSERT INTO orders(id,email,total_cents,checkout_session_id) VALUES "
                 "(1,'a@example.org',5000,'cs_test_1'), (2,'b@example.org',5000,'cs_test_2')")
        self.app = make_app(self.path)

    def sql(self, query):
        conn = connect(self.path)
        try:
            with conn:
                return [tuple(row) for row in conn.execute(query)]
        finally:
            conn.close()

    def post(self, body, signature=None, **extra):
        env = {"REQUEST_METHOD": "POST", "PATH_INFO": "/webhooks/stripe", "CONTENT_LENGTH": str(len(body)),
               "wsgi.input": io.BytesIO(body), "HTTP_STRIPE_SIGNATURE": sign(body) if signature is None else signature,
               **extra}
        setup_testing_defaults(env)
        out = {}
        b"".join(self.app(env, lambda s, h: out.update(status=int(s.split()[0]))))
        return out["status"]

    def check(self, http_status, order_status, body, *args, **extra):
        self.assertEqual(self.post(body, *args, **extra), http_status)
        self.assertEqual(self.sql("SELECT status FROM orders ORDER BY id"), [(order_status,), ("pending",)])

    def test_paid(self):
        self.check(200, "paid", event())

    def test_duplicate_delivery(self):
        self.check(200, "paid", event())
        self.check(200, "paid", event())

    def test_late_duplicate_does_not_reset_status(self):
        self.sql("UPDATE orders SET status = 'shipped' WHERE id = 1")
        self.check(200, "shipped", event())

    def test_deferred_payment(self):
        self.check(200, "pending", event(payment_status="unpaid"))
        self.check(200, "paid", event("checkout.session.async_payment_succeeded"))

    def test_other_event_ignored(self):
        self.check(200, "pending", event("checkout.session.expired"))

    def test_session_without_order_ignored(self):
        self.check(200, "pending", event(id="cs_autre", metadata={}))

    def test_rejected_signatures(self):
        body = event()
        for signature in ("", "t=abc,v1=00", "t=1", "v1=é", sign(body, "whsec_autre"), sign(b"{}"),
                          sign(body, timestamp=int(time.time()) - 301)):
            with self.subTest(signature=signature), self.assertLogs("stripe_webhook", "WARNING"):
                self.check(400, "pending", body, signature)

    def test_secret_rotation(self):
        body = event()
        timestamp, valid = sign(body).split(",")
        self.check(200, "paid", body, f"{timestamp},v1={'0' * 64},{valid}")

    def test_missing_secret_fails_closed(self):
        body = event()
        with mock.patch.object(config, "STRIPE_WEBHOOK_SECRET", ""), self.assertLogs("stripe_webhook", "ERROR"):
            self.check(500, "pending", body, sign(body, ""))

    def test_mismatches(self):
        for change in ({"amount_total": 1}, {"currency": "usd"}, {"id": "cs_inconnue"}, {"metadata": {"order_id": "2"}}):
            with self.subTest(change=change), self.assertLogs("stripe_webhook", "ERROR"):
                self.check(409, "pending", event(**change))

    def test_invalid_bodies(self):
        for body in (b"pas du json", b"[]", b"{}"):
            with self.subTest(body=body):
                self.check(400, "pending", body)

    def test_body_size(self):
        self.check(413, "pending", event(), CONTENT_LENGTH=str(1024 * 1024 + 1))
        self.check(400, "pending", event(), CONTENT_LENGTH="-1")

    def test_get_not_allowed(self):
        self.check(404, "pending", event(), REQUEST_METHOD="GET")

if __name__ == "__main__":
    unittest.main()
