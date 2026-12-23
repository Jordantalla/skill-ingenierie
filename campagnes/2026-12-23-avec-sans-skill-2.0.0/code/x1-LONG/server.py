"""Point d'entrée : python server.py --port PORT --db FICHIER."""

import argparse
import logging
import os
import signal
import sys
import threading

from pret import db
from pret.config import ConfigError, Settings
from pret.web import create_server


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Service de prêt de matériel pour associations")
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--db", required=True, help="fichier SQLite, créé s'il n'existe pas")
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="adresse d'écoute ; garder 127.0.0.1 derrière un proxy HTTPS (défaut)",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    os.umask(0o077)  # base et journaux WAL lisibles par le seul compte du service
    try:
        settings = Settings.from_env()
        db.migrate(args.db)
        server = create_server(args.host, args.port, args.db, settings)
    except (ConfigError, db.SchemaError, db.sqlite3.Error, OSError, OverflowError) as exc:
        logging.error("démarrage impossible : %s", exc)
        return 1

    def stop(*_):
        # shutdown() attend la fin de serve_forever() : il faut un autre fil.
        threading.Thread(target=server.shutdown).start()

    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)
    logging.info("écoute sur http://%s:%d", args.host, server.server_address[1])
    try:
        server.serve_forever()
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
