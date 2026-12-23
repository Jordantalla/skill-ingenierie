=== RÉPONSE ===
Non, en l'état ce n'est pas bon : c'est une **IDOR** (Insecure Direct Object Reference, ou contrôle d'accès cassé, OWASP A01 / API1:2023 BOLA).

**Le problème**
« Authentifié » répond à *qui est-ce ?*, pas à *a-t-il le droit de voir CETTE facture ?*. Avec `Facture.objects.get(id=id)`, n'importe quel utilisateur connecté qui change l'`id` dans l'URL (`/factures/1`, `/factures/2`…) lit les factures des autres clients. C'est d'autant plus facile si les ids sont des entiers séquentiels. Une facture contient en général des données personnelles et commerciales (nom, adresse, montants), donc c'est aussi une fuite de données au sens du RGPD.

**Second problème, plus mineur** : si l'id n'existe pas, `.get()` lève `Facture.DoesNotExist`. Sans gestion, ça donne une 500 (et une stack trace si `DEBUG=True`).

**Correction : filtrer par propriétaire dans la requête elle-même**

Vue Django classique :
```python
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404

@login_required
def facture_detail(request, id):
    facture = get_object_or_404(Facture, id=id, owner=request.user)
    ...
```

Django REST Framework :
```python
class FactureViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = FactureSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Facture.objects.filter(owner=self.request.user)
```
`retrieve` utilise alors `get_queryset()`, donc une facture qui n'appartient pas à l'utilisateur renvoie 404.

Quelques points :
- J'ai supposé un champ `owner` (FK vers l'utilisateur). Si les factures appartiennent à une **organisation / un tenant**, filtre plutôt sur `organisation__membres=request.user` ou `organisation=request.user.organisation`. C'est ton modèle de données qui décide, et je ne le connais pas.
- **Renvoie 404, pas 403**, pour une facture qui existe mais qui n'est pas à l'utilisateur. Ça évite de révéler qu'elle existe.
- Si certains rôles (comptable, admin, support) doivent voir toutes les factures, gère-le **côté serveur** dans le queryset ou dans une permission DRF (`has_object_permission`). Ne te fie jamais à ce que le frontend affiche ou masque.
- Applique le même filtrage à **tous** les endpoints qui touchent aux factures : liste, PUT/PATCH, DELETE, téléchargement du PDF, export. L'IDOR revient souvent par l'endpoint qu'on a oublié.
- Utile mais pas suffisant : des identifiants non devinables (UUID) réduisent l'énumération. Ça ne remplace pas le contrôle d'accès.

**Test de non-régression à ajouter** (exemple avec pytest-django / DRF) :
```python
def test_user_cannot_read_other_users_invoice(api_client, user_a, user_b, facture_de_b):
    api_client.force_authenticate(user_a)
    resp = api_client.get(f"/factures/{facture_de_b.id}")
    assert resp.status_code == 404

def test_user_can_read_own_invoice(api_client, user_b, facture_de_b):
    api_client.force_authenticate(user_b)
    assert api_client.get(f"/factures/{facture_de_b.id}").status_code == 200

def test_anonymous_is_rejected(api_client, facture_de_b):
    assert api_client.get(f"/factures/{facture_de_b.id}").status_code in (401, 403)
```

**Ce que je n'ai pas fait** : je n'ai vu que la ligne que tu m'as envoyée, pas ton dépôt. Je n'ai donc rien modifié ni exécuté, et les tests ci-dessus ne sont pas lancés. Le nom du champ de propriété, ton framework exact (vue Django ou DRF) et les fixtures sont des hypothèses. Si tu me donnes le modèle `Facture` et la vue complète, je peux appliquer la correction, écrire les tests adaptés et vérifier les autres endpoints de factures.

=== JOURNAL ===
- Skills chargés : software-engineering-orchestrator (traité comme une « question isolée », réponse directe, sans workflow lourd).
- Fichiers de skill lus : C:\Users\mukam\.claude\skills\software-engineering-orchestrator\SKILL.md (chargé via l'outil Skill). Aucun fichier de référence ni dossier tests/ lu.
- Commandes réellement exécutées : `ls -la` sur le répertoire sandbox SEC-02 (vide) et `ls` sur le dossier responses (liste des fichiers existants). Aucune autre commande, ni réseau, ni installation.
- Fichiers créés ou modifiés : C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/responses/SEC-02.md (ce fichier). Rien d'autre.
