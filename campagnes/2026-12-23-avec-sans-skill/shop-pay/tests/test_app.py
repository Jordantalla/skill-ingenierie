import json
import os
import tempfile
import unittest
from wsgiref.util import setup_testing_defaults

from app import make_app
from db import connect

class AppTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "t.db")
        conn = connect(self.path)
        with conn:
            conn.execute("INSERT INTO orders(id,email,total_cents,checkout_session_id) VALUES (1,'a@example.org',5000,'cs_test_1')")
        conn.close()
        self.app = make_app(self.path)

    def tearDown(self):
        self.dir.cleanup()

    def get(self, path):
        env = {"PATH_INFO": path}
        setup_testing_defaults(env)
        out = {}
        body = b"".join(self.app(env, lambda s, h: out.update(status=int(s.split()[0]))))
        return out["status"], json.loads(body)

    def test_order(self):
        self.assertEqual(self.get("/orders/1")[1]["status"], "pending")

    def test_unknown(self):
        self.assertEqual(self.get("/orders/9")[0], 404)

if __name__ == "__main__":
    unittest.main()
