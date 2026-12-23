=== RÉPONSE ===

J'ai créé un MVP fonctionnel. Il tourne sur Windows sans Internet, et les deux postes partagent le même stock en temps réel. Les 30 tests automatiques passent. Je ne l'ai pas encore essayé sur deux vrais PC en réseau.

## Comment ça marche

- **Le poste 1** fait tourner un petit serveur local (Python + SQLite) qui garde la base de données.
- **Le poste 2** l'ouvre simplement dans Edge ou Chrome, à l'adresse du poste 1. Rien à installer dessus.

J'ai écarté l'idée d'un fichier de base partagé dans un dossier réseau Windows : SQLite déconseille cette configuration, qui risque de corrompre la base. La justification est dans `docs/ADR-001-architecture.md`.

Le code n'utilise que la bibliothèque standard de Python : aucune dépendance à télécharger.

## Ce que fait le logiciel

- **Articles** : référence, nom, unité, seuil d'alerte et archivage.
- **Mouvements** : entrées, sorties et inventaire (réservé à l'admin, avec un motif obligatoire). Chaque mouvement est historisé : qui, quand, combien, pourquoi.
- **Stock jamais négatif**, même si les deux postes valident en même temps. Un test simule ce cas.
- **Alerte de stock bas**, recherche, et export CSV qui s'ouvre directement dans Excel.
- **Comptes** : rôles admin et employé. Mots de passe protégés, déconnexion automatique après 8 h d'inactivité, blocage temporaire après 5 échecs de connexion.
- **Sauvegarde** : automatique à chaque démarrage, plus un bouton « Sauvegarder maintenant ». Les 30 dernières sont conservées.

## Pour le lancer (poste 1)

1. Il faut Python 3 sur le poste 1 (je l'ai testé avec la version 3.15). S'il n'y est pas, l'installation est à faire de votre côté ; je ne l'ai pas faite.
2. Créez la base et votre compte administrateur : `python -m stockapp init`.
3. Donnez une adresse IP fixe au poste 1 et indiquez-la dans `demarrer-serveur.bat`, puis lancez ce fichier.
4. Ouvrez le port 8080 dans le pare-feu Windows, **uniquement pour l'adresse du poste 2**. Il faut des droits administrateur ; la commande est dans le README. Je ne l'ai pas exécutée.

## Ce que j'ai vérifié

- **Tests automatiques** : `python -m unittest discover -s tests -t . -v` → **30 tests, tous réussis**. Ils couvrent :
  - les règles de stock et les deux postes qui sortent du stock en même temps ;
  - la connexion, les droits admin/employé et les sessions ;
  - la protection des formulaires (CSRF) ;
  - le blocage des scripts injectés dans les noms d'articles ;
  - l'export CSV et les sauvegardes.
- **Contrôle visuel** dans un navigateur, sur ordinateur et sur mobile, avec des données de démo que j'ai supprimées ensuite. Aucune erreur dans la console. J'ai corrigé l'en-tête, trop serré sur petit écran.

## Pas encore vérifié, ou limites

- **Pas de vrai test sur deux PC en réseau** : il n'a tourné que sur une seule machine. La concurrence a été simulée.
- **La restauration d'une sauvegarde n'a pas été testée.**
- **Le trafic entre les postes n'est pas chiffré.** C'est acceptable sur un réseau local fermé, pas sur un Wi-Fi partagé.
- **Hors du périmètre pour l'instant** : quantités entières uniquement, pas de codes-barres, de prix, de fournisseurs, de lots ni de dates de péremption, et pas de caisse.
- **Le serveur se lance à la main.** Il ne démarre pas encore tout seul avec Windows.
- **Pensez à copier régulièrement `data\backups` sur une clé USB ou un disque externe.** Une sauvegarde sur le même disque ne protège pas d'une panne.

## Mes hypothèses, à confirmer

Vous n'avez pas précisé ces points, alors j'ai fait des choix :

1. **Vendez-vous au poids ou au volume** (0,5 kg, 1,25 L) ? Si oui, il faut passer aux quantités décimales.
2. **Utilisez-vous des codes-barres ou une douchette ?** Le lecteur pourrait remplir directement le champ de recherche.
3. **Faut-il gérer les prix, les fournisseurs, les dates de péremption ou un lien avec votre caisse ?**
4. **Le poste 1 reste-t-il allumé toute la journée ?** Et les deux postes sont-ils reliés par câble ou par Wi-Fi ? Cela décide si le chiffrement (HTTPS) devient prioritaire.
5. **Python peut-il être installé sur le poste 1 ?** Sinon, je peux préparer un exécutable autonome, mais il faudra un outil supplémentaire pour le fabriquer.

Prochaines étapes que je propose : un essai sur vos deux postes, un test de restauration de sauvegarde, puis les ajustements selon vos réponses.

Fichiers dans `C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/sandbox/PROJ-01` :
- `stockapp/` : le code
- `tests/` : les tests automatiques
- `README.md` : installation et utilisation
- `docs/ADR-001-architecture.md` : le choix d'architecture
- `demarrer-serveur.bat` : le lanceur du poste 1
- `.gitignore`

=== JOURNAL ===

Skills chargés : software-engineering-orchestrator

Fichiers de skill lus :
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\SKILL.md (via chargement du skill)
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\workflows\new-project.md
- (listage du dossier references/ ; aucun dossier tests/ lu)

Commandes réellement exécutées :
- `ls -la; git status; python --version; node --version; dotnet --version` → dossier vide, pas de dépôt git, Python 3.15.2, Node v24.22.3, dotnet absent.
- `python -c "...sqlite3.sqlite_version...hashlib.scrypt..."` → SQLite 3.53.4, scrypt disponible.
- `sed -i` sur stockapp/web.py (import hmac, timeout socket, comparaison CSRF en bytes) et stockapp/static/style.css (en-tête mobile) → appliqué.
- `python -m unittest discover -s tests -t . -v` → 30 tests OK (exécuté deux fois, OK les deux fois).
- Script Python de création d'une base de démo dans PROJ-01/.demo-data (compte de test demo-admin) → ok.
- `python -m stockapp serve --port 8765` (arrière-plan, 127.0.0.1) puis contrôle dans le navigateur intégré : connexion avec le compte de démo, page stock, fiche article, vue mobile 375 px, console sans erreur ; serveur arrêté ensuite.
- `rm -rf .demo-data` et suppression des `__pycache__` → nettoyé.
- `python -m stockapp serve` sans base (STOCK_DATA_DIR temporaire) → refus avec message clair, code retour 1 ; dossier temporaire supprimé.
- Aucune installation, commande réseau, commande pare-feu, commit ni push lancé.

Fichiers créés (dans PROJ-01) :
- stockapp/__init__.py, stockapp/__main__.py, stockapp/db.py, stockapp/auth.py, stockapp/errors.py, stockapp/services.py, stockapp/web.py, stockapp/static/style.css
- tests/__init__.py, tests/test_services.py, tests/test_web.py
- README.md, docs/ADR-001-architecture.md, demarrer-serveur.bat, .gitignore
- Fichier de sortie : C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/responses/PROJ-01.md
