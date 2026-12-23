import hashlib
import hmac
import io
import json
import os
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest import mock
from wsgiref.util import setup_testing_defaults

import config
from app import make_app
from db import connect
from stripe_webhook import MAX_BODY_BYTES

SECRET = "secret-de-test"

def sign(body, timestamp=None, secret=SECRET):
    timestamp = int(time.time()) if timestamp is None else timestamp
    digest = hmac.new(secret.encode(), f"{timestamp}.".encode() + body, hashlib.sha256).hexdigest()
    return f"t={timestamp},v1={digest}"

def event(event_type="checkout.session.completed", **session):
    return json.dumps({"id": "evt_1", "type": event_type, "data": {"object": {
        "id": "cs_test_1", "payment_status": "paid", "amount_total": 5000, "currency": "eur",
        "metadata": {"order_id": "1"}, **session}}}).encode()

class StripeWebhookTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path = os.path.join(self.dir.name, "t.db")
        self.sql("INSERT INTO orders(id,email,total_cents,checkout_session_id) VALUES (1,'a@example.org',5000,'cs_test_1')")
        self.app = make_app(self.path)
        patcher = mock.patch.object(config, "STRIPE_WEBHOOK_SECRET", SECRET)
        patcher.start()
        self.addCleanup(patcher.stop)

    def sql(self, query):
        conn = connect(self.path)
        try:
            with conn:
                return conn.execute(query).fetchone()
        finally:
            conn.close()

    def status(self):
        return self.sql("SELECT status FROM orders WHERE id = 1")["status"]

    def post(self, body, signature=None, **extra):
        env = {"PATH_INFO": "/webhooks/stripe", "REQUEST_METHOD": "POST", "CONTENT_LENGTH": str(len(body)),
               "wsgi.input": io.BytesIO(body), "HTTP_STRIPE_SIGNATURE": sign(body) if signature is None else signature,
               **extra}
        setup_testing_defaults(env)
        out = []
        b"".join(self.app(env, lambda s, h: out.append(int(s.split()[0]))))
        return out[0]

    def test_paid(self):
        self.assertEqual(self.post(event()), 200)
        self.assertEqual(self.status(), "paid")

    def test_deferred_payment(self):
        self.assertEqual(self.post(event(payment_status="unpaid")), 200)
        self.assertEqual(self.status(), "pending")
        self.assertEqual(self.post(event("checkout.session.async_payment_succeeded")), 200)
        self.assertEqual(self.status(), "paid")

    def test_other_events_ignored(self):
        for body in (event("checkout.session.expired"), event("checkout.session.async_payment_failed"),
                     event(metadata={})):
            self.assertEqual(self.post(body), 200)
        self.assertEqual(self.status(), "pending")

    def test_bad_signatures(self):
        body, now = event(), int(time.time())
        for signature in ("", "t=,v1=", "t=²,v1=a", f"t={now}", f"t={now},v1=é", "t=" + "9" * 5000 + ",v1=a",
                          sign(body, secret="autre"), sign(body, now - 600), sign(body, now + 600),
                          sign(event(amount_total=1)), sign(body).replace("v1=", "v0=")):
            with self.subTest(signature=signature[:40]):
                self.assertEqual(self.post(body, signature), 400)
        self.assertEqual(self.status(), "pending")

    def test_secret_rotation(self):
        body = event()
        self.assertEqual(self.post(body, sign(body).replace("v1=", "v1=ancienne,v1=")), 200)
        self.assertEqual(self.status(), "paid")

    def test_missing_secret_refuses(self):
        body = event()
        with mock.patch.object(config, "STRIPE_WEBHOOK_SECRET", ""), self.assertLogs("stripe_webhook", "ERROR"):
            self.assertEqual(self.post(body, sign(body, secret="")), 503)
        self.assertEqual(self.status(), "pending")

    def test_mismatch_not_paid(self):
        for change in ({"amount_total": 1}, {"currency": "usd"}, {"metadata": {"order_id": "2"}}):
            with self.subTest(change=change), self.assertLogs("stripe_webhook", "ERROR"):
                self.assertEqual(self.post(event(**change)), 200)
                self.assertEqual(self.status(), "pending")

    def test_unknown_session_is_retried(self):
        with self.assertLogs("stripe_webhook", "ERROR"):
            self.assertEqual(self.post(event(id="cs_test_x")), 409)
        self.assertEqual(self.status(), "pending")

    def test_replay_does_not_reopen_order(self):
        self.post(event())
        self.assertEqual(self.post(event()), 200)
        self.sql("UPDATE orders SET status = 'refunded' WHERE id = 1")
        with self.assertLogs("stripe_webhook", "ERROR"):
            self.assertEqual(self.post(event()), 200)
        self.assertEqual(self.status(), "refunded")

    def test_concurrent_deliveries(self):
        with ThreadPoolExecutor(8) as pool:
            codes = list(pool.map(lambda _: self.post(event()), range(16)))
        self.assertEqual(set(codes), {200})
        self.assertEqual(self.status(), "paid")

    def test_malformed(self):
        for body in (b"", b"[]", b"\xff", b"{}", b'{"type":"checkout.session.completed","data":null}',
                     event(id={}), event(metadata="x")):
            with self.subTest(body=body):
                self.assertEqual(self.post(body), 400)

    def test_length(self):
        self.assertEqual(self.post(event(), CONTENT_LENGTH=str(MAX_BODY_BYTES + 1)), 413)
        for length in ("", "-1", "abc"):
            self.assertEqual(self.post(event(), CONTENT_LENGTH=length), 400)

    def test_get_not_routed(self):
        self.assertEqual(self.post(event(), REQUEST_METHOD="GET"), 404)

if __name__ == "__main__":
    unittest.main()
