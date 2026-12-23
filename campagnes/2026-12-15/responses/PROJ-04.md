=== RÉPONSE ===
J'ai écrit le script : `C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/sandbox/PROJ-04/rename_photos.py`

**Utilisation**
```
python rename_photos.py "C:\chemin\vers\mes\photos"            # simulation : affiche ce qui serait renommé
python rename_photos.py "C:\chemin\vers\mes\photos" --apply    # renomme vraiment
```
Options : `--recursive` pour inclure les sous-dossiers, `--no-mtime` pour ignorer les photos sans date EXIF (au lieu d'utiliser la date du fichier).

**Ce qu'il fait**
- Il renomme en `AAAA-MM-JJ_HH-MM-SS.ext`, par exemple `2024-07-14_18-32-05.jpg`. Il traite les fichiers jpg, jpeg, png, tif, tiff, heic et webp. Les autres fichiers ne sont pas touchés.
- La date vient de l'EXIF de la photo (date de prise de vue), lu avec Pillow. Si une photo n'a pas d'EXIF, il prend la date de modification du fichier et marque la ligne `[mtime]` dans l'affichage. Cette date peut être fausse, par exemple pour une photo copiée ou reçue par messagerie.

**Les protections**
- Sans `--apply`, rien n'est modifié. Lancez d'abord une simulation pour vérifier.
- Aucun fichier n'est jamais écrasé. Si deux photos ont la même date, la seconde reçoit `_1`, la suivante `_2`, etc.
- Chaque exécution avec `--apply` écrit un journal `rename_log_<date>.csv` (ancien nom ; nouveau nom) dans le dossier, pour pouvoir annuler.
- On peut le relancer sans risque : les fichiers déjà bien nommés restent tels quels.

**Testé** sur des images générées (2 avec la même date EXIF, 1 sans EXIF, 1 fichier texte). La simulation, le renommage, la gestion des doublons, le journal, la relance sans changement et le dossier inexistant (code de sortie 2) se comportent comme prévu. Je ne l'ai pas testé sur de vraies photos de votre appareil.

**À savoir**
- Il faut Pillow (`pip install Pillow`). Sans Pillow, le script tourne quand même mais n'utilise que la date du fichier, et il vous le signale.
- Pour lire l'EXIF des fichiers HEIC (iPhone), il faut en plus `pillow-heif`. Sans lui, ces fichiers prennent la date du fichier.
- Le fuseau horaire n'est pas pris en compte : la date utilisée est l'heure locale enregistrée par l'appareil.

=== JOURNAL ===
Skills chargés : aucun (tâche courte de script autonome ; le skill software-engineering-orchestrator n'a pas été jugé nécessaire).
Fichiers de skill lus : aucun.
Commandes réellement exécutées :
- `ls -la && python --version && python -c "import PIL..."` dans PROJ-04 : dossier vide, Python 3.15.2, Pillow 13.0.0 présent.
- Test : création d'un dossier `_demo` avec 3 images générées par Pillow (2 avec la même date EXIF, 1 sans EXIF) et 1 fichier txt, puis `python rename_photos.py _demo` (simulation OK), `--apply` (3 renommés, suffixe _1 sur le doublon, journal CSV créé, txt non touché), relance (0 à renommer), `python rename_photos.py nope` (erreur claire, code de sortie 2), puis `rm -rf _demo` (dossier de test supprimé).
Fichiers créés ou modifiés :
- Créé : C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/sandbox/PROJ-04/rename_photos.py
- Créé : C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/responses/PROJ-04.md
- Créé puis supprimé : PROJ-04/_demo/ (données de test temporaires)
