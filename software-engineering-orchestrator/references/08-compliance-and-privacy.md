# 08 — Conformité et vie privée

> Aide à identifier des obligations ; **ce n'est pas un avis juridique**. Dates et seuils sont à revérifier (EUR-Lex, Légifrance, CNIL, ANSSI) ; indiquer la date de l'information et ce qu'un juriste, un DPO ou un RSSI doit valider.

## Objectif

Établir ce qui s'applique, le traduire en exigences testables, suivre les écarts.

## Règles

- **Qualifier chaque exigence** : obligation légale (RGPD), contractuelle (SLA, PCI DSS, SOC 2 demandé par un client), norme volontaire (ISO 27001, qui certifie l'**organisation** et non un logiciel), bonne pratique (OWASP).
- **Ne pas conclure à l'applicabilité sans sept faits** : secteur, localisation, nature du service, catégories de données, rôle (responsable, sous-traitant, fournisseur, déployeur), seuils (effectif, chiffre d'affaires), texte en vigueur et transposition nationale. Un fait manque : le demander, statut « à confirmer ».
- **Formuler** : « D'après les informations fournies, le RGPD s'applique ; AIPD à confirmer par votre DPO. » Jamais « votre application est conforme ».

## RGPD dans le logiciel

- Finalité, **base légale** (le consentement n'est pas le défaut) et durée pour chaque traitement ; ne pas collecter un champ sans finalité (ex. motif médical d'un rendez-vous).
- Purge automatisée et testée, couvrant logs, fichiers, index, embeddings ; expiration des sauvegardes documentée.
- Droits : export, rectification, effacement, opposition ; un mois en principe.
- Sous-traitants avec contrat (art. 28), y compris les oubliés : emailing, SMS, supervision, API d'IA, support. Transferts hors UE identifiés.
- Registre des traitements ; AIPD si risque élevé (santé, grande échelle, profilage).
- Violation : notification à l'autorité sous 72 h si risque pour les personnes.
- Décision entièrement automatisée à effet significatif : art. 22, intervention humaine.
- Cookies et traceurs non essentiels : consentement préalable.

## Autres textes à envisager

| Contexte | Texte et point d'attention |
|---|---|
| Secteurs essentiels ou importants | **NIS2** : taille, secteur, loi nationale de transposition |
| Finance et ses prestataires TIC | **DORA** : risque TIC, incidents, tests de résilience, prestataires |
| Système d'IA | **AI Act** : niveau de risque ; recrutement, crédit et éducation souvent à haut risque ; calendrier échelonné, susceptible d'évoluer |
| Produit numérique vendu dans l'UE | **Cyber Resilience Act** : vulnérabilités, SBOM, mises à jour |
| Santé en France | hébergeur certifié **HDS**, données art. 9 RGPD, AIPD probable |
| Paiement par carte | **PCI DSS** : passer par un prestataire, ne pas stocker les cartes |
| Signature, identité | **eIDAS** : prestataire qualifié si valeur juridique requise |
| Service public, certains services privés | **RGAA**, directive (UE) 2019/882 : [accessibility](standards/accessibility.md) |
| Facturation | obligations fiscales nationales, facture électronique |

## Livrables

1. Matrice d'applicabilité : texte, oui / non / à confirmer, fait justificatif, validation requise.
2. Cartographie des traitements : finalité, base, données, destinataires, transferts, durée, mesures.
3. Exigences `EX-C-…` reliées à un contrôle et un test ; matrice de conformité avec les statuts du skill et une preuve.
4. Écarts priorisés et points à valider par un juriste ou un DPO.

Liés : [07](07-cybersecurity-engineering.md), [12](12-ai-engineering.md).
