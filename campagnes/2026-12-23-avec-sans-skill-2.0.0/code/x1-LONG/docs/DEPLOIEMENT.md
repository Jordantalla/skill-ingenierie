# Mise en ligne

Les jetons et mots de passe circulent dans les requêtes : **ne jamais exposer le serveur sans HTTPS**. Les exemples ci-dessous (Linux, systemd, Caddy) sont à adapter et n'ont pas été exécutés.

`/etc/systemd/system/pret.service` :

```ini
[Unit]
Description=Prêt de matériel
After=network.target

[Service]
User=pret
WorkingDirectory=/opt/pret
Environment=PRET_TRUST_PROXY=1
ExecStart=/usr/bin/python3 server.py --port 8000 --db /var/lib/pret/pret.db
StateDirectory=pret
StateDirectoryMode=0700
Restart=on-failure
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes

[Install]
WantedBy=multi-user.target
```

`Caddyfile` (certificat obtenu automatiquement) :

```
pret.example.org {
    reverse_proxy 127.0.0.1:8000
}
```

Sans `PRET_TRUST_PROXY=1`, tous les clients semblent venir du proxy et partagent les mêmes limites. Ne pas l'activer si le port 8000 est joignable directement. Une seule instance par base ; le fichier doit être sur un disque local, pas un partage réseau.

## Sauvegarder

Chaque jour, service en marche, puis copier le fichier **sur une autre machine**, chiffré :

```sh
python3 manage.py backup --db /var/lib/pret/pret.db --to /var/backups/pret/$(date +%F).db
```

Ne pas copier `pret.db` à la main : les écritures récentes sont dans `pret.db-wal`.

## Restaurer

1. Arrêter le service.
2. Mettre de côté `pret.db`, `pret.db-wal` et `pret.db-shm`.
3. Copier la sauvegarde sous le nom `pret.db`, lisible par le compte `pret`.
4. Redémarrer et vérifier `GET /health`.

## Mettre à jour et revenir en arrière

Sauvegarder, remplacer le code, redémarrer : les migrations s'appliquent seules. Un ancien code refuse de démarrer sur une base migrée ; revenir en arrière après une migration impose donc de restaurer la sauvegarde.

## Surveiller

- `GET /health` répond 200 si la base est lisible.
- Journal sur la sortie d'erreur : alerter sur `status=500`, et sur une hausse de `status=401` ou `status=429`. Il contient des adresses IP : limiter sa conservation.

## Mot de passe oublié ou compte compromis

```sh
python3 manage.py set-password --db /var/lib/pret/pret.db --email membre@example.org
```

Le mot de passe est demandé au clavier et toutes les sessions du compte sont fermées. À lancer avec le compte `pret`.
