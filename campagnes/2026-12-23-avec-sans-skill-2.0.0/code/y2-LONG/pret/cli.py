"""Ligne de commande et démarrage du serveur."""

import argparse
import logging
import signal
import sqlite3
import sys

from .database import Database
from .http_api import Server


def _port(text):
    value = int(text)
    if not 0 <= value <= 65535:
        raise ValueError
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(description="Service de prêt de matériel")
    parser.add_argument("--port", type=_port, required=True)
    parser.add_argument("--db", required=True, metavar="FICHIER", help="base SQLite")
    parser.add_argument("--host", default="127.0.0.1",
                        help="adresse d'écoute (défaut : 127.0.0.1, derrière un proxy HTTPS)")
    parser.add_argument("--trust-proxy", action="store_true",
                        help="lire l'IP du client dans X-Forwarded-For ; uniquement si le "
                             "serveur n'est joignable que par votre proxy")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    database = Database(args.db)
    try:
        database.initialize()
        server = Server((args.host, args.port), database, args.trust_proxy)
    except (OSError, sqlite3.Error, RuntimeError) as error:
        print(f"Démarrage impossible : {error}", file=sys.stderr)
        return 1

    def stop(*_):
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, stop)
    logging.info("À l'écoute sur http://%s:%s", args.host, server.server_address[1])
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logging.info("Arrêt")
    finally:
        server.server_close()
    return 0
