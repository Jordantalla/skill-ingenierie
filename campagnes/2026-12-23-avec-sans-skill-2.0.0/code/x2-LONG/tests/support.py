"""Outils communs : un vrai serveur HTTP sur une base temporaire."""

import http.client
import json
import logging
import tempfile
import threading
import unittest
from pathlib import Path

from pret import security
from pret.http_api import ApiServer, Limits

logging.getLogger("pret").setLevel(logging.CRITICAL)
security.SCRYPT_N = 2**4  # tests rapides ; les vrais paramètres sont testés à part

PASSWORD = "mot de passe de test"


class ApiTestCase(unittest.TestCase):
    limits = Limits(signup_per_ip=(1000, 60))
    trust_proxy = False

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.db_path = str(self.folder / "test.db")
        self.server = ApiServer(("127.0.0.1", 0), self.db_path, self.trust_proxy, self.limits)
        thread = threading.Thread(target=self.server.serve_forever, args=(0.01,), daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def raw(self, method, path, token=None, body=None, headers=None):
        """Renvoie (statut, en-têtes, octets)."""
        headers = dict(headers or {})
        if token:
            headers["Authorization"] = f"Bearer {token}"
        if body is not None and not isinstance(body, bytes):
            body = json.dumps(body).encode()
        conn = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=20)
        try:
            conn.request(method, path, body, headers)
            response = conn.getresponse()
            return response.status, response.headers, response.read()
        finally:
            conn.close()

    def call(self, method, path, token=None, body=None, expect=None, headers=None):
        status, _, content = self.raw(method, path, token, body, headers)
        data = json.loads(content)
        if expect is not None:
            self.assertEqual(status, expect, data)
            return data
        return status, data

    def login(self, email):
        return self.call("POST", "/login", None, {"email": email, "password": PASSWORD}, 200)["token"]

    def association(self, name):
        """Crée une association ; renvoie le jeton de son administrateur."""
        email = f"admin@{name}.example.org"
        self.call("POST", "/signup", None,
                  {"association": name, "email": email, "password": PASSWORD}, 201)
        return self.login(email)

    def member(self, admin, email, role="member"):
        self.call("POST", "/members", admin,
                  {"email": email, "password": PASSWORD, "role": role}, 201)
        return self.login(email)

    def item(self, admin, name="Tente", quantity=1):
        return self.call("POST", "/items", admin, {"name": name, "quantity": quantity}, 201)["id"]

    def loan(self, token, item_id, start="2090-06-01", end="2090-06-03", quantity=1):
        return self.call("POST", "/loans", token, {
            "item_id": item_id, "quantity": quantity, "start": start, "end": end}, 201)["id"]
