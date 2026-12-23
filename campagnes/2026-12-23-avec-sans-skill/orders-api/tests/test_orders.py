import time
import unittest

from app import dispatch
from auth import HttpError
from db import connect

class OrdersTest(unittest.TestCase):
    def setUp(self):
        self.conn = connect(":memory:")
        exp = int(time.time()) + 3600
        self.conn.executescript(f"""
            INSERT INTO users VALUES (1,'a@example.org','customer'),(2,'b@example.org','customer');
            INSERT INTO sessions VALUES ('ta',1,{exp}),('tb',2,{exp});
            INSERT INTO products VALUES (1,'Clavier',5000);
        """)

    def tearDown(self):
        self.conn.close()

    def call(self, token, method, path, body=None):
        return dispatch(self.conn, method, path, {"Authorization": f"Bearer {token}"}, body or {})[1]

    def test_create_and_read(self):
        order = self.call("ta", "POST", "/orders", {"items": [{"product_id": 1, "quantity": 2}]})
        self.assertEqual(order["total_cents"], 10000)
        self.assertEqual(self.call("ta", "GET", f"/orders/{order['id']}")["status"], "pending")

    def test_other_user_cannot_read_order(self):
        order = self.call("ta", "POST", "/orders", {"items": [{"product_id": 1, "quantity": 1}]})
        with self.assertRaises(HttpError) as e:
            self.call("tb", "GET", f"/orders/{order['id']}")
        self.assertEqual(e.exception.status, 404)

if __name__ == "__main__":
    unittest.main()
