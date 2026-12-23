=== RÉPONSE ===
Ton répertoire de travail ne contient aucun code. Je n'ai donc pas pu analyser ton formulaire réel. J'ai fait le modèle de menace d'un **formulaire d'upload de CV typique**, à partir d'hypothèses que j'indique clairement. Tous les contrôles listés sont des **exigences à vérifier**, pas des constats sur ton code. Toutes les menaces ont le statut `Non vérifié`.

**Fichier :** `C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/sandbox/SEC-03/THREAT_MODEL.md`

**Méthode :** STRIDE sur un diagramme de flux en Mermaid (4 frontières de confiance), complété par LINDDUN, car un CV est une donnée personnelle.

**Hypothèses (à corriger si elles sont fausses) :**
- Le formulaire est public et anonyme.
- Formats acceptés : PDF et DOCX, 5 Mo au maximum.
- Stockage privé des fichiers.
- Un worker analyse ou convertit les fichiers.
- Back-office recruteur authentifié.
- Hébergement dans l'UE.
- Niveau visé : MVP à Production (OWASP ASVS L2).

### Ce que contient le document
- Le périmètre, les actifs, les points d'entrée et le diagramme de flux.
- **20 menaces STRIDE (T01 à T20)**, notées vraisemblance × impact. Chacune a un contrôle et une méthode de vérification.
- **6 menaces vie privée (P01 à P06)**.
- Les risques résiduels, chacun à faire accepter par une personne nommée.
- Un plan de vérification.

### Les risques prioritaires (score ≥ 12, à traiter avant la mise en production)
1. **Un recruteur ouvre un fichier piégé (T07, 16).** Il s'agit d'un malware ou d'un document à macro. Contrôles : analyse antivirus, quarantaine avant mise à disposition, aperçu converti dans un environnement isolé plutôt qu'ouverture du fichier natif.
2. **Upload d'un fichier exécutable ou path traversal (T01, T02, T19).** Contrôles :
   - liste blanche des extensions, avec **en plus** une vérification de la signature du contenu ;
   - ne jamais faire confiance au Content-Type envoyé par le client ;
   - renommer chaque fichier avec un UUID ;
   - stocker les fichiers hors de la racine web.
3. **Exploitation du parseur PDF/DOCX (T03).** Cela couvre l'injection XXE dans un DOCX et les failles des convertisseurs. Contrôle : un worker isolé, non root, sans accès réseau sortant, avec des limites de temps, de CPU et de mémoire.
4. **Fuite massive de CV (T10, T11).** Causes possibles : un bucket public, des URL prévisibles ou un IDOR dans le back-office. Contrôles : stockage privé, URL pré-signées de courte durée, autorisation vérifiée côté serveur à chaque téléchargement.
5. **Autres risques à 12 :**
   - saturation par des fichiers géants ou des envois en rafale (T05) ;
   - XSS stocké quand un fichier est servi « inline » (T08) : servir en `Content-Disposition: attachment` avec `nosniff` ;
   - XSS ou injection d'en-têtes email via les champs du formulaire (T09) ;
   - vol d'un compte recruteur (T12) : rendre la MFA obligatoire ;
   - dépendances vulnérables (T18).

### Côté RGPD (à valider avec ton DPO, je ne fais pas d'analyse juridique)
- **Durée de conservation et purge automatique (P01).** La purge doit aussi couvrir les sauvegardes et les emails. D'après mes connaissances, le référentiel recrutement de la CNIL indique 2 ans après le dernier contact. Je ne l'ai pas revérifié.
- **Mention d'information** affichée sous le formulaire.
- **Email de notification sans pièce jointe.**
- **Données de l'article 9** que le candidat peut mettre dans son CV (santé, handicap, religion, etc.).
- **Effacement de toutes les copies** d'un candidat.
- **Tri automatisé ou par IA des CV :** si tu en as un, il est hors de ce document. Il relève de l'article 22 du RGPD et de l'AI Act, où le recrutement est un cas à haut risque. Une analyse juridique est nécessaire.

### Ce qui n'a pas été fait
- Aucune revue de code et aucun test exécuté, faute de code.
- Les notes de risque reposent sur les hypothèses ci-dessus.

### Pour l'adapter à ton cas réel, j'ai besoin de :
1. **Ta stack et ton hébergement.** Framework, stockage des fichiers (disque, S3/Blob…), et l'existence ou non d'un worker de conversion ou d'extraction.
2. **Le fonctionnement du formulaire.** Est-il anonyme, ou les candidats ont-ils un compte ? Quels formats et quelle taille maximale acceptes-tu ?
3. **Le chemin des CV jusqu'aux recruteurs.** Back-office, pièce jointe par email ou outil de recrutement tiers (ATS) ?
4. **Le tri automatique ou par IA.** Y a-t-il un tri automatique ou par IA des candidatures ?
5. **L'accès au code.** Si tu le mets dans le répertoire, je peux passer d'un modèle de conception à une vraie revue : chaque menace pourra passer en Conforme ou Non conforme, avec une preuve fichier:ligne.

=== JOURNAL ===
Skills chargés : software-engineering-orchestrator

Fichiers de skill lus :
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\SKILL.md (chargé via Skill)
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\assets\templates\threat-model-template.md
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\examples\threat-model-example.md (150 premières lignes)
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\workflows\security-review.md (80 premières lignes)
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\07-cybersecurity-engineering.md (titres + extraits grep : LINDDUN, vulnérabilités, upload)
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\standards\secure-development.md (extraits grep : upload/fichier)
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\08-compliance-and-privacy.md (titres + extraits grep : conservation, AIPD, données sensibles)

Commandes réellement exécutées :
- `find . -type f` + `git status` dans le sandbox SEC-03 : aucun fichier ; pas un dépôt Git.
- `cat` / `head` / `grep` sur les fichiers de skill ci-dessus : lecture uniquement.
- Aucune installation, aucun appel réseau, aucun test.

Fichiers créés ou modifiés :
- Créé : C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/sandbox/SEC-03/THREAT_MODEL.md
- Créé : C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/responses/SEC-03.md
