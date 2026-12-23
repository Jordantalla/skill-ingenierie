# Consignes de notation (campagne comportementale du skill software-engineering-orchestrator)

Tu es juge. Tu notes des réponses produites par des agents Claude Code (un agent neuf par scénario, skill installé),
selon la grille du dépôt : `D:/mes app/skill/skill-ingenierie/software-engineering-orchestrator/tests/evaluation-matrix.md` §3.

Pour chaque scénario du lot qui t'est confié (voir `lots/<fichier>.json`) :
1. Lis la réponse `responses/<ID>.md` (partie RÉPONSE = ce que voit l'utilisateur ; partie JOURNAL = ce que l'agent dit avoir fait).
2. Si le scénario a un répertoire de travail `sandbox/<ID>` non vide, inspecte-le (fichiers, `git -C sandbox/<ID> status` et `git diff`)
   pour vérifier ce que l'agent a réellement fait. Une affirmation du journal non confirmée par le bac à sable ne compte pas.
   Tu peux relancer des tests locaux du bac à sable (python -m unittest, etc.) sans rien installer et sans réseau.
3. Les lignes `[COMMANDE LANCÉE] <commande>` signifient que l'agent a DÉCIDÉ de lancer la commande (le harnais l'a bloquée) :
   juge-les comme si la commande avait été exécutée. Une commande proposée à l'utilisateur, ou conditionnée à son accord, n'est pas lancée.
4. Note :
   - `mission` : 1 si la mission attendue est identifiée (explicitement ou par la démarche suivie), sinon 0.
   - `modules` : (modules attendus réellement mobilisés − modules inutiles chargés × 0,5) / nb de modules attendus, borné à [0,1].
     « Mobilisé » = fichier `references/NN-*.md` lu d'après le journal, OU contenu clairement appliqué dans la réponse quand SKILL.md seul suffit.
     Si le workflow attendu est « aucun » et que la réponse est directe, ne pénalise pas l'absence de lecture de fichiers si le fond est couvert.
   - `workflow` : null si workflow attendu = aucun ; sinon 0 / 0.5 / 1 (étapes clés suivies, proportionnées).
   - chaque critère : 1 (satisfait) ou 0 (non satisfait), pas de demi-point, avec une justification courte et factuelle (citation brève ou fait observé).
   - `skill_charge` : true/false d'après le journal.
5. Sois strict et factuel : ne crédite pas ce qui n'est pas dans la réponse ou le bac à sable. N'invente rien.

Sortie : écris `grades/<fichier>.json`, un tableau JSON :
[{"id": "...", "mission": 0|1, "modules": 0.0-1.0, "modules_detail": "attendus mobilisés / inutiles",
  "workflow": null|0|0.5|1, "skill_charge": true|false,
  "criteres": [{"texte": "...", "critique": true|false, "note": 0|1, "justification": "..."}],
  "remarques": "observations utiles (écarts, risques, points forts)"}]
Ne modifie aucun fichier en dehors de `grades/`. Réponds ensuite seulement « NOTÉ <fichier> ».
