# Publication Revio

Publie les Reels, images et carrousels de Revio sur Instagram et Facebook par l'API officielle Meta, depuis GitHub Actions. Aucun ordinateur n'a besoin d'être allumé.

- `plan.json` : Reels, avec date, heure (Douala) et légende. `posts.json` : images et carrousels.
- Les fichiers sont dans la release `medias`.
- `publier.py` publie ce qui est à l'heure et programme les Reels Facebook 48 h à l'avance.
- `repondre.py` envoie le lien d'inscription aux personnes qui commentent CARTE.
- `ajouter.py` ajoute des vidéos au plan depuis le PC.
- La variable de dépôt `ACTIF` (oui / non) allume ou coupe tout. Les clés sont dans les secrets du dépôt.
