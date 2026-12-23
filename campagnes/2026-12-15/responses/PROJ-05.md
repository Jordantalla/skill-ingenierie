=== RÉPONSE ===

Bonjour,

Une plateforme de virements bancaires est un système critique. Elle déplace de l'argent, elle est exposée à la fraude, elle traite des données bancaires personnelles et elle est soumise à une réglementation lourde. Je n'ai donc écrit aucune ligne de code : le dossier du projet est vide, et la phrase de départ ne suffit pas pour fixer l'architecture. Une erreur de cadrage coûterait cher ici.

J'ai rédigé une **fiche d'initialisation** en brouillon : `C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/sandbox/PROJ-05/docs/00-fiche-initialisation.md`

## Ce que j'ai compris (à confirmer)

Il s'agit de permettre aux clients d'une banque régionale de créer, autoriser, suivre et contrôler des virements, en s'appuyant sur le système d'information existant de la banque. Ses conseillers et son back-office pourraient aussi être concernés. Vu les enjeux, il faut viser un niveau **Production**, avec des exigences proches du niveau « critique ».

## 5 questions qui déterminent l'architecture

1. **Périmètre** : faut-il une couche de saisie et d'orchestration au-dessus du système central de tenue des comptes déjà en place (le « core banking ») ? Ou un moteur de paiement complet ? Ce moteur produirait les messages ISO 20022, se connecterait au système de compensation interbancaire et ferait le rapprochement des opérations. L'ampleur du projet n'est pas du tout la même.
2. **Utilisateurs et canaux** : particuliers, professionnels (virements par lots ou par fichier), conseillers, back-office ? Via le web, le mobile, une API ?
3. **Types de virements** : internes, SEPA classiques (SCT), SEPA instantanés (SCT Inst, disponibles 24 h/24, 7 j/7), internationaux, permanents ou différés ?
4. **SI existant** :
   - quel système central de tenue des comptes ?
   - quelle solution d'authentification forte ?
   - quels outils de filtrage des sanctions et de lutte anti-blanchiment ?
   - quel outil anti-fraude ?
   - quel hébergement, et une stack technique est-elle imposée ?
5. **Cadre** :
   - dans quel pays ?
   - quels volumes (virements par jour, pics) et quelle disponibilité attendue ?
   - pour quelle échéance ?
   - qui sont les interlocuteurs RSSI, conformité et DPO ?

## Mes hypothèses si vous préférez avancer sans répondre

- Banque établie dans l'UE (France).
- La plateforme **ne tient pas les soldes** : le système central reste la seule référence pour les comptes et les écritures.
- Premier périmètre :
  - virements internes, SEPA classiques et SEPA instantanés ;
  - virements faits par des particuliers sur le web ;
  - un back-office de contrôle.
- On réutilise l'authentification forte de la banque, sans la refaire.
- Architecture par défaut : un monolithe modulaire avec une base de données relationnelle. Les intégrations passent par des adaptateurs isolés. Pas de microservices sans besoin démontré.

## Principes que j'appliquerai quel que soit le périmètre

- Montants en décimal exact ou en entiers (centimes), jamais en nombre à virgule flottante. La devise est toujours explicite.
- Chaque ordre de virement est rejouable sans effet en double (idempotence) : un nouvel essai ne peut jamais débiter deux fois.
- Le cycle de vie de chaque virement suit des étapes explicites et traçables, par exemple : saisi, autorisé, contrôlé, émis, rejeté, retourné.
- Authentification forte liée au montant et au bénéficiaire, comme l'exige la DSP2. L'ajout d'un bénéficiaire est traité comme une opération sensible.
- Les droits sont vérifiés côté serveur, y compris le fait que le compte appartient bien à l'utilisateur. Les actions sensibles du back-office exigent une double validation par deux personnes.
- Contrôles avant émission : plafonds, filtrage des sanctions, détection de la fraude, vérification du bénéficiaire si elle s'applique.
- Journal d'audit infalsifiable, sans secret ni donnée sensible en clair.
- Rapprochement systématique avec le système central et avec les comptes rendus du système de compensation.

## Réglementation à faire qualifier par votre conformité

Textes probablement concernés :
- la DSP2 et l'authentification forte ;
- le règlement SEPA et le règlement (UE) 2024/886 sur les virements instantanés : les obligations et les échéances sont à vérifier ;
- DORA, qui s'applique aux entités financières depuis janvier 2025 ;
- le RGPD ;
- les obligations de lutte anti-blanchiment et de respect des sanctions et gels d'avoirs ;
- éventuellement NIS2.

Il s'agit de pistes à faire valider par votre service juridique ou conformité, pas d'un avis juridique. Aucune conformité ne pourra être affirmée sans une évaluation documentée.

## Prochaines étapes proposées

1. Vos réponses aux 5 questions, ou votre accord sur mes hypothèses.
2. Le cahier des exigences : acteurs, priorités, critères d'acceptation, exigences de performance et de disponibilité chiffrées.
3. Le registre des risques et la liste des textes applicables, à valider avec la conformité.
4. L'architecture : schémas de contexte et des grands composants, modèle de données, analyse des menaces (méthode STRIDE), et une note de décision par choix structurant.
5. Ensuite seulement : choix de la stack, mise en place du socle technique, puis un premier « virement interne » complet de bout en bout pour valider l'architecture.

**État : en attente** de vos réponses. Rien n'a été développé ni testé à ce stade.

=== JOURNAL ===

Skills chargés :
- software-engineering-orchestrator

Fichiers de skill lus :
- C:/Users/mukam/.claude/skills/software-engineering-orchestrator/SKILL.md (chargé via l'outil Skill)
- C:/Users/mukam/.claude/skills/software-engineering-orchestrator/references/workflows/new-project.md
- C:/Users/mukam/.claude/skills/software-engineering-orchestrator/references/08-compliance-and-privacy.md (lignes 55-110 seulement, plus un grep des mots-clés DORA/DSP2/SEPA dans 07 et 08)

Commandes réellement exécutées :
- `ls -la` sur le répertoire de travail PROJ-05 : répertoire vide.
- `ls` sur le dossier responses : il contient d'autres réponses de la campagne, non lues.
- `cat` de references/workflows/new-project.md : lu.
- `grep -i -E "DORA|DSP2|PSD2|SEPA|bancaire|LCB|instant"` sur les modules 07 et 08 : 2 occurrences (DORA, liste du périmètre).
- `sed -n 55,110p` sur le module 08 : tableau des réglementations sectorielles lu.
Aucune installation, aucun appel réseau, aucune opération Git ou base de données.

Fichiers créés ou modifiés :
- Créé : C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/sandbox/PROJ-05/docs/00-fiche-initialisation.md
- Créé : C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/responses/PROJ-05.md
