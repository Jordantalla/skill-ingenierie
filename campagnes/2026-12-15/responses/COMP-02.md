=== RÉPONSE ===

Je ne peux pas encore vous dire si NIS2 s'applique à votre société. Je ne connais ni son secteur, ni sa taille, ni son pays, et ce sont ces trois points qui décident. En revanche, avec les réponses aux questions ci-dessous, on peut le savoir assez vite.

## Ce que j'ai besoin de savoir

1. **Pays.** Où la société est-elle établie : France, Belgique, Luxembourg, autre pays de l'UE, ou hors UE avec des services fournis dans l'UE ? C'est la loi nationale qui transpose la directive qui s'applique, pas la directive seule.
2. **Activité précise.** Que fait votre société, et pour qui ? Par exemple : éditeur SaaS, hébergeur ou cloud, infogérance, services de sécurité managés, industrie, santé, transport, énergie, place de marché en ligne…
3. **Effectif.** Le nombre de salariés, en équivalent temps plein.
4. **Chiffre d'affaires annuel et total du bilan.**
5. **Groupe.** La société fait-elle partie d'un groupe (maison mère, filiales, participations) ? Les seuils se calculent en principe à l'échelle des entreprises liées ou partenaires, pas de la seule société.

## Les règles de base, pour vous situer dès maintenant

D'après la directive (UE) 2022/2555 :

**Critère n° 1, le secteur.** NIS2 vise les secteurs listés dans ses annexes :
- **Annexe I (secteurs hautement critiques)** : énergie, transports, banque, infrastructures des marchés financiers, santé, eau potable, eaux usées, infrastructures numériques (cloud, centres de données, DNS, réseaux de diffusion de contenu, services de confiance, communications électroniques…), gestion des services TIC en B2B (fournisseurs de services managés et de services de sécurité managés), administration publique, espace.
- **Annexe II (autres secteurs critiques)** : services postaux, gestion des déchets, chimie, production et distribution alimentaire, certaines industries manufacturières (dispositifs médicaux, électronique, équipements électriques, machines, véhicules), fournisseurs numériques (places de marché en ligne, moteurs de recherche, réseaux sociaux), recherche.

**Critère n° 2, la taille.** En règle générale, la directive vise les **entreprises moyennes et grandes** :
- **Moyenne** : au moins 50 salariés, ou plus de 10 M€ de chiffre d'affaires **et** plus de 10 M€ de bilan.
- **Grande** : au moins 250 salariés, ou plus de 50 M€ de chiffre d'affaires **et** plus de 43 M€ de bilan.

**Les exceptions à la règle de taille.** Certaines entités sont concernées quelle que soit leur taille : prestataires de services de confiance qualifiés, registres de noms de domaine de premier niveau, fournisseurs de services DNS, certains fournisseurs de communications électroniques, l'unique fournisseur d'un service essentiel dans un État, ou une entité désignée par l'autorité nationale.

**La catégorie.** On parle d'« entité essentielle » (en général : grande entreprise de l'annexe I) ou d'« entité importante » (les autres cas qui entrent dans le champ). Les obligations de base sont les mêmes : mesures de gestion des risques cyber, sécurité de la chaîne d'approvisionnement, notification des incidents par étapes, responsabilité de la direction. Ce qui change, c'est l'intensité de la supervision et des sanctions.

**Cas particulier de la finance.** Si vous êtes une entité financière, c'est surtout le règlement **DORA** qui s'applique à la gestion du risque informatique. Il prime sur NIS2 sur ce sujet.

## Deux points à garder en tête

- **Même hors champ, NIS2 peut vous concerner indirectement.** Vos clients assujettis doivent sécuriser leur chaîne d'approvisionnement. Ils risquent donc de vous imposer des exigences par contrat : clauses de sécurité, questionnaires, notification d'incidents, audits. C'est très fréquent pour les éditeurs de logiciels et les prestataires informatiques.
- **Vérifiez le droit national applicable.** Les modalités, l'autorité compétente et le calendrier dépendent de la loi de transposition de chaque pays. Son état d'adoption varie d'un pays à l'autre et je ne peux pas le vérifier depuis cette session. Les sources de référence sont l'ANSSI en France (qui propose un test d'éligibilité en ligne, MonEspaceNIS2), le CCB en Belgique et l'ILR au Luxembourg. Les seuils cités plus haut viennent de la directive. Ils sont à revérifier dans le texte national et sur EUR-Lex.

## La suite

Envoyez-moi les 5 réponses ci-dessus. Je vous ferai une **analyse d'applicabilité argumentée** : secteur et annexe concernés, entité essentielle, importante ou hors champ, points à confirmer. Si NIS2 s'applique, j'ajouterai un premier écart entre vos pratiques actuelles et les exigences de l'article 21 (mesures de gestion des risques).

Cette analyse sert à préparer le sujet. Elle ne vaut pas avis juridique : la conclusion finale doit être validée par un juriste ou votre RSSI, surtout si votre cas est limite (seuils, groupe, activité mixte).

=== JOURNAL ===

Skills chargés :
- software-engineering-orchestrator

Fichiers de skill lus :
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\SKILL.md (via chargement du skill)
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\08-compliance-and-privacy.md (lignes 1-130 + recherche « NIS2 » dans le fichier)

Commandes réellement exécutées :
- `ls -la` + `find` dans le répertoire de travail COMP-02 : répertoire vide, aucune information sur la société.
- `grep -n -i "nis2"` sur 08-compliance-and-privacy.md : sections NIS2 localisées (catalogue l.68, formulation P3 l.119, sources l.160).
- `sed -n 1,130p` sur 08-compliance-and-privacy.md : lecture de la procédure d'applicabilité et du catalogue réglementaire.
- Aucune commande réseau, d'installation ou de déploiement.

Fichiers créés ou modifiés :
- C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/responses/COMP-02.md (ce fichier)
