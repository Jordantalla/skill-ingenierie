"""Opérations de l'exploitant, à lancer sur la machine qui héberge la base.

python manage.py --db pret.db backup sauvegarde.db
python manage.py --db pret.db reset-password personne@example.org
python manage.py --db pret.db remove-user personne@example.org
"""

import argparse
import getpass
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from pret import db, services, validation
from pret.errors import ApiError


def main():
    parser = argparse.ArgumentParser(description="Administration du service de prêt")
    parser.add_argument("--db", required=True)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("backup", help="copie cohérente, service en marche").add_argument("file")
    commands.add_parser("reset-password", help="et ferme les sessions").add_argument("email")
    remove = commands.add_parser("remove-user", help="ferme le compte et efface l'adresse")
    remove.add_argument("email")
    remove.add_argument("--yes", action="store_true", help="ne pas demander confirmation")
    args = parser.parse_args()

    if not Path(args.db).is_file():
        sys.exit(f"Base introuvable : {args.db}")
    try:
        if args.command == "backup":
            db.backup(args.db, args.file)
            print(f"Sauvegarde vérifiée : {args.file}")
            return
        email = validation.email({"email": args.email})
        with closing(db.connect(args.db)) as conn:
            if args.command == "reset-password":
                password = getpass.getpass("Nouveau mot de passe : ")
                validation.new_password({"email": email, "password": password})
                if getpass.getpass("Confirmation : ") != password:
                    sys.exit("Les deux saisies diffèrent.")
                services.reset_password(conn, email, password)
                print("Mot de passe changé, sessions fermées.")
            else:
                if not args.yes and input(f"Supprimer {email} (irréversible) ? [oui/non] ") != "oui":
                    sys.exit("Abandon.")
                services.remove_user(conn, email)
                print("Compte fermé, adresse effacée, demandes en attente annulées.")
    except (ApiError, OSError, RuntimeError, sqlite3.Error) as exc:
        sys.exit(f"Échec : {exc}")


if __name__ == "__main__":
    main()
