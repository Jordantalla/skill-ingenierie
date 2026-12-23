"""Démarre un vrai serveur HTTP sur une base temporaire."""

import http.client
import json
import logging
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

from pret import db, security
from pret.config import Settings
from pret.web import create_server

PASSWORD = "mot-de-passe-de-test"
CHEAP_DUMMY = "scrypt$16$8$1$00$" + "00" * 64


class ApiTestCase(unittest.TestCase):
    settings = Settings(signups_per_hour=1000)

    def setUp(self):
        logging.getLogger("pret").setLevel(logging.CRITICAL)
        # Le vrai coût (test_password_hash_cost) rendrait la suite dix fois plus lente.
        cheap = mock.patch.multiple(security, _N=16, _P=1, DUMMY_HASH=CHEAP_DUMMY)
        cheap.start()
        self.addCleanup(cheap.stop)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.db_path = str(self.folder / "test.db")
        db.migrate(self.db_path)
        self.server = create_server("127.0.0.1", 0, self.db_path, self.settings)
        self.port = self.server.server_address[1]
        thread = threading.Thread(target=self.server.serve_forever, args=(0.02,))
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def raw(self, method, path, body=None, token=None, headers=None):
        """Renvoie (statut, en-têtes, octets)."""
        headers = dict(headers or {})
        if token:
            headers["Authorization"] = f"Bearer {token}"
        if body is not None and not isinstance(body, bytes):
            body = json.dumps(body).encode()
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=20)
        try:
            conn.request(method, path, body, headers)
            response = conn.getresponse()
            return response.status, response.headers, response.read()
        finally:
            conn.close()

    def call(self, method, path, body=None, token=None, expect=None):
        status, _, data = self.raw(method, path, body, token)
        if expect is not None:
            self.assertEqual(status, expect, data)
        return json.loads(data)

    def login(self, email):
        body = {"email": email, "password": PASSWORD}
        return self.call("POST", "/login", body, expect=200)["token"]

    def association(self, prefix):
        """Crée une association ; renvoie le jeton de son administrateur."""
        email = f"admin@{prefix}.example"
        body = {"association": prefix, "email": email, "password": PASSWORD}
        self.call("POST", "/signup", body, expect=201)
        return self.login(email)

    def member(self, admin, email, role="member"):
        body = {"email": email, "password": PASSWORD, "role": role}
        self.call("POST", "/members", body, admin, expect=201)
        return self.login(email)

    def item(self, admin, quantity=5, name="Tente"):
        body = {"name": name, "quantity": quantity}
        return self.call("POST", "/items", body, admin, expect=201)["id"]

    def loan(self, token, item_id, quantity=1, start="2030-06-10", end="2030-06-12"):
        body = {"item_id": item_id, "quantity": quantity, "start": start, "end": end}
        return self.call("POST", "/loans", body, token, expect=201)["id"]

    def act(self, token, loan_id, action, expect=200):
        return self.call("POST", f"/loans/{loan_id}/{action}", token=token, expect=expect)
