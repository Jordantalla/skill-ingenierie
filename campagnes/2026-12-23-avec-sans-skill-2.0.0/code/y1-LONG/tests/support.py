import http.client
import itertools
import json
import logging
import os
import tempfile
import threading
import unittest

from materiel.config import Config
from materiel.web import create_server

PASSWORD = "correct-horse-battery"
_counter = itertools.count(1)
logging.getLogger("materiel").setLevel(logging.CRITICAL)


class ApiTestCase(unittest.TestCase):
    """Démarre un vrai serveur HTTP sur une base neuve pour chaque test."""

    config = {}

    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.db = os.path.join(self._dir.name, "test.db")
        self.server = create_server(Config(db_path=self.db, port=0,
                                           **{"signup_max_per_ip": 1000, **self.config}))
        thread = threading.Thread(target=self.server.serve_forever, args=(0.01,), daemon=True)
        thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def raw(self, method, path, data=None, headers=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.server.server_address[1], timeout=20)
        try:
            conn.request(method, path, body=data, headers=headers or {})
            response = conn.getresponse()
            return response.status, response.read(), response.headers
        finally:
            conn.close()

    def call(self, method, path, body=None, token=None):
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        data = None if body is None else json.dumps(body).encode()
        status, payload, _ = self.raw(method, path, data, headers)
        return status, json.loads(payload)

    def ok(self, expected, *args, **kwargs):
        status, payload = self.call(*args, **kwargs)
        self.assertEqual(status, expected, payload)
        return payload

    def login(self, email):
        return self.ok(200, "POST", "/login", {"email": email, "password": PASSWORD})["token"]

    def association(self):
        """Crée une association et renvoie le jeton de son administrateur."""
        email = f"admin{next(_counter)}@example.org"
        self.ok(201, "POST", "/signup",
                {"association": "Asso", "email": email, "password": PASSWORD})
        return self.login(email)

    def member(self, admin, role="member"):
        email = f"{role}{next(_counter)}@example.org"
        self.ok(201, "POST", "/members",
                {"email": email, "password": PASSWORD, "role": role}, admin)
        return self.login(email)

    def item(self, admin, quantity=5, name="Tente"):
        return self.ok(201, "POST", "/items", {"name": name, "quantity": quantity}, admin)["id"]

    def loan(self, token, item_id, quantity=1, start="2030-06-01", end="2030-06-03"):
        return self.ok(201, "POST", "/loans", {"item_id": item_id, "quantity": quantity,
                                               "start": start, "end": end}, token)["id"]
