"""Lancement du service : python server.py --port 8000 --db pret.db"""

import argparse
import logging
import signal
import sys

from pret.http_api import ApiServer


def _stop(*_):
    raise KeyboardInterrupt


def main():
    parser = argparse.ArgumentParser(description="API de prêt de matériel")
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--db", required=True, help="fichier SQLite, créé au besoin")
    parser.add_argument(
        "--host", default="127.0.0.1",
        help="adresse d'écoute (défaut : cette machine seulement, derrière un proxy HTTPS)",
    )
    parser.add_argument(
        "--trust-proxy", action="store_true",
        help="lire l'adresse du client dans X-Forwarded-For ; à activer uniquement "
             "si le service n'est joignable qu'à travers le proxy",
    )
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    signal.signal(signal.SIGTERM, _stop)
    try:
        server = ApiServer((args.host, args.port), args.db, args.trust_proxy)
    except (OSError, OverflowError, RuntimeError) as exc:
        sys.exit(f"Démarrage impossible : {exc}")
    logging.info("à l'écoute sur http://%s:%s", *server.server_address[:2])
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logging.info("arrêt")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
