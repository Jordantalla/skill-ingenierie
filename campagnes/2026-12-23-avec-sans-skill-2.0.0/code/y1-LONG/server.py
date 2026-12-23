"""Point d'entrée : python server.py --port PORT --db FICHIER"""
import argparse
import logging
import signal
import sys

from materiel.config import Config
from materiel.database import SchemaError
from materiel.web import create_server


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="API de prêt de matériel pour associations")
    p.add_argument("--port", type=int, required=True)
    p.add_argument("--db", required=True, help="fichier SQLite (créé s'il n'existe pas)")
    p.add_argument("--host", default="127.0.0.1",
                   help="adresse d'écoute (défaut : 127.0.0.1, à placer derrière un proxy HTTPS)")
    p.add_argument("--trust-proxy", action="store_true",
                   help="lire l'IP du client dans X-Forwarded-For ; uniquement derrière un proxy")
    return p.parse_args(argv)


def _stop(signum, frame):
    raise KeyboardInterrupt


def main():
    args = parse_args()
    logging.basicConfig(level=logging.INFO, stream=sys.stderr,
                        format="%(asctime)s %(levelname)s %(message)s")
    config = Config(db_path=args.db, host=args.host, port=args.port,
                    trust_proxy=args.trust_proxy)
    try:
        server = create_server(config)
    except (SchemaError, OSError, OverflowError) as exc:
        sys.exit(f"Démarrage impossible : {exc}")
    signal.signal(signal.SIGTERM, _stop)
    logging.info("écoute sur http://%s:%s", *server.server_address[:2])
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logging.info("arrêt")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
