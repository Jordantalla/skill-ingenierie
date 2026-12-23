"""Entrées hostiles, protocole HTTP, export et migrations."""

import csv
import io
import json
import socket

from pret import db
from tests.support import PASSWORD, ApiTestCase


class InputTest(ApiTestCase):
    def test_invalid_fields_give_400(self):
        admin = self.association("alpha")
        item_id = self.item(admin)
        signup = {"association": "x", "email": "x@x.example", "password": PASSWORD}
        login = {"email": "admin@alpha.example", "password": PASSWORD}
        member = {**signup, "role": "member"}
        item = {"name": "Sono", "quantity": 1}
        loan = {"item_id": item_id, "quantity": 1, "start": "2030-01-02", "end": "2030-01-03"}
        strings = [None, 1, [], {}, "", "   ", "a\u0000b", "a\ud800b", "x" * 300]
        integers = [None, "1", 1.5, True, 0, -1, 10**30, [], {}]
        dates = [None, 20300101, "", "2030-02-30", "2030-1-2", "20300102", "2030-01-02T00:00",
                 "0000-01-01", "2030-W01-1", "２030-01-02"]  # fmt: skip
        cases = [
            ("/signup", signup, "association", strings),
            ("/signup", signup, "email", [*strings, "sans-arobase", "a b@x.example"]),
            ("/signup", signup, "password", [None, 1, "court", "x" * 129, "a\ud800" * 8]),
            ("/login", login, "email", strings),
            ("/login", login, "password", [None, 1, [], "x" * 129, "\ud800"]),
            ("/members", member, "role", [None, 1, [], "", "root", "ADMIN"]),
            ("/items", item, "name", strings),
            ("/items", item, "quantity", integers),
            ("/loans", loan, "item_id", integers),
            ("/loans", loan, "quantity", integers),
            ("/loans", loan, "start", [*dates, "2030-01-04"]),
            ("/loans", loan, "end", dates),
        ]
        for path, valid, field, values in cases:
            for value in values:
                with self.subTest(path=path, field=field, value=value):
                    self.call("POST", path, {**valid, field: value}, admin, expect=400)

    def test_malformed_bodies_give_400(self):
        bodies = [b"", b"{", b"[]", b"null", b"\xff\xfe", b'{"quantity": NaN}',
                  b"[" * 60000, b'{"quantity": ' + b"9" * 5000 + b"}"]  # fmt: skip
        admin = self.association("alpha")
        for body in bodies:
            with self.subTest(body=body[:20]):
                self.call("POST", "/items", body, admin, expect=400)

    def test_sql_metacharacters_are_plain_text(self):
        admin = self.association("alpha")
        name = "'); DROP TABLE items; --"
        self.item(admin, name=name)
        self.assertEqual(self.call("GET", "/items", token=admin)["items"][0]["name"], name)


class ProtocolTest(ApiTestCase):
    def exchange(self, payload: bytes) -> bytes:
        with socket.create_connection(("127.0.0.1", self.port), timeout=10) as sock:
            sock.sendall(payload)
            sock.shutdown(socket.SHUT_WR)
            return b"".join(iter(lambda: sock.recv(65536), b""))

    def test_unknown_paths_and_methods(self):
        self.call("GET", "/inconnu", expect=404)
        self.call("GET", "/loans/abc", expect=404)
        self.call("GET", "/loans/" + "9" * 40, expect=404)
        status, headers, _ = self.raw("DELETE", "/items")
        self.assertEqual((status, headers["Allow"]), (405, "POST, GET"))

    def test_health(self):
        self.assertEqual(self.call("GET", "/health", expect=200), {"status": "ok"})

    def test_oversized_body(self):
        self.assertIn(
            b" 413 ", self.exchange(b"POST /login HTTP/1.1\r\nContent-Length: 99999999\r\n\r\n")
        )

    def test_ambiguous_length_is_refused_and_closes(self):
        for headers in (
            b"Transfer-Encoding: chunked",
            b"Content-Length: 5\r\nContent-Length: 6",
            b"Content-Length: -1",
        ):
            with self.subTest(headers=headers):
                answer = self.exchange(
                    b"POST /login HTTP/1.1\r\n" + headers + b"\r\n\r\nGET /health HTTP/1.1\r\n\r\n"
                )
                self.assertEqual(answer.count(b"HTTP/1.1 "), 1)
                self.assertIn(b" 400 ", answer)

    def test_body_of_a_refused_request_is_not_read_as_next_request(self):
        first = b"POST /inconnu HTTP/1.1\r\nContent-Length: 7\r\n\r\n{\"a\":1}"
        answer = self.exchange(first + b"GET /health HTTP/1.1\r\n\r\n")
        self.assertIn(b" 404 ", answer)
        self.assertIn(b'{"status": "ok"}', answer)

    def test_unreadable_request_gets_json(self):
        answer = self.exchange(b"BREW /pot HTTP/1.1\r\n\r\n")
        self.assertIn(b"application/problem+json", answer)

    def test_unexpected_error_reveals_nothing(self):
        token = self.association("alpha")
        with db.connection(self.db_path) as conn:
            conn.execute("ALTER TABLE items RENAME TO cassee")
        body = self.call("GET", "/items", token=token, expect=500)
        self.assertNotIn("items", json.dumps(body))
        self.assertTrue(body["request_id"])


class ExportTest(ApiTestCase):
    def test_csv_opens_in_excel_and_is_harmless(self):
        admin = self.association("alpha")
        evil = self.member(admin, "=cmd|calc@evil.example")
        item_id = self.item(admin, name='Barnum été ; "3x3"')
        self.act(admin, self.loan(evil, item_id), "approve")
        self.loan(evil, self.item(admin, name="@SUM(A1)"))
        status, headers, data = self.raw("GET", "/export.csv", token=admin)
        self.assertEqual(status, 200)
        self.assertTrue(headers["Content-Type"].startswith("text/csv"))
        self.assertTrue(data.startswith(b"\xef\xbb\xbf"))
        rows = list(csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""), delimiter=";"))
        self.assertEqual(len(rows), 3)
        first = dict(zip(rows[0], rows[1], strict=True))
        self.assertEqual(first["Matériel"], 'Barnum été ; "3x3"')
        self.assertEqual(first["Demandeur"], "'=cmd|calc@evil.example")
        self.assertEqual(first["Traitée par"], "admin@alpha.example")
        self.assertEqual(rows[2][1], "'@SUM(A1)")


class MigrationTest(ApiTestCase):
    def test_migrate_is_repeatable_and_refuses_newer_database(self):
        token = self.association("alpha")
        db.migrate(self.db_path)
        self.call("GET", "/items", token=token, expect=200)
        with db.connection(self.db_path) as conn:
            conn.execute("PRAGMA user_version = 999")
        with self.assertRaises(db.SchemaError):
            db.migrate(self.db_path)
