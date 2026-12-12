# Charte IA — règles du projet

Ce fichier dit à l'assistant IA ce qu'il n'a pas le droit de faire dans ce dépôt.
Il est lu avant chaque intervention.

## Le projet

- Nom : 2-LegioFlow
- Ce qui est versionné, ce qui ne l'est pas : `.env` et les bases locales restent hors du dépôt.

## Commandes et gestes interdits (règles explicites)

- Ne jamais lancer `rm -rf` sans avoir cité les chemins exacts et obtenu un accord.
- Ne jamais utiliser `sudo` : si une action l'exige, s'arrêter et l'expliquer.
- Ne jamais écrire un secret (clé, mot de passe, jeton) dans un fichier versionné ;
  tout secret vit dans `.env` (ignoré par Git) et sa clé vide dans `.env.example`.
- Ne jamais faire un commit sans annoncer le message, les fichiers touchés et ce qui a été vérifié.

## Avant de livrer

- Lancer les tests, dire ce qui a été mesuré et ce qui reste incertain.
- Toute écoute réseau reste sur `127.0.0.1` sauf décision explicite documentée.
