"""Point d'entrée : python server.py --port PORT --db FICHIER"""

import sys

from pret.cli import main

if __name__ == "__main__":
    sys.exit(main())
