"""Commandes d'exploitation, à lancer sur le serveur.

python manage.py backup --db pret.db --to sauvegardes/pret-2026-01-31.db
python manage.py set-password --db pret.db --email membre@example.org
"""

import argparse
import getpass
import os
import sys

from pret import accounts, db
from pret.errors import ApiError


def main() -> int:
    parser = argparse.ArgumentParser(description="Exploitation du service de prêt")
    commands = parser.add_subparsers(dest="command", required=True)
    backup = commands.add_parser("backup", help="copie cohérente, service en marche")
    backup.add_argument("--to", required=True)
    password = commands.add_parser(
        "set-password", help="change un mot de passe et ferme les sessions du compte"
    )
    password.add_argument("--email", required=True)
    for command in (backup, password):
        command.add_argument("--db", required=True)
    args = parser.parse_args()

    if not os.path.isfile(args.db):
        print(f"base introuvable : {args.db}", file=sys.stderr)
        return 1
    os.umask(0o077)
    try:
        if args.command == "backup":
            db.backup(args.db, args.to)
            print(f"sauvegarde vérifiée : {args.to}")
        else:
            # Lu au clavier (ou sur l'entrée standard) : jamais en argument,
            # où il resterait dans l'historique du shell.
            if sys.stdin.isatty():
                secret = getpass.getpass("Nouveau mot de passe : ")
            else:
                secret = sys.stdin.readline().rstrip("\r\n")
            with db.connection(args.db) as conn:
                accounts.set_password(conn, args.email, secret)
            print("mot de passe changé, sessions fermées")
    except (ApiError, db.SchemaError, db.sqlite3.Error, OSError) as exc:
        print(f"échec : {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
