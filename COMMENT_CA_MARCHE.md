# Fabrique de clips « découverte musique »

Tu donnes à Claude : **la musique**, **l'ambiance** (chill ou hype) et **la ville**.
Claude lance la chaîne, vérifie chaque étape et te livre la vidéo dans `Vidéos\slimes\sortie`.

## Les étapes (chacune se contrôle toute seule)
1. **analyse** : sépare la voix du morceau.
2. **decoupe** : choisit l'extrait de 50 à 65 s, qui commence sur une mesure en début de phrase et finit sur une pause. Le **refrain** (passage de la voix qui se répète) doit tenir en entier dedans ; le rapport indique `refrain=entier dans l'extrait` ou `COUPÉ`.
3. **lipsync** : calcule les bouches et les basses. Contrôle : taux de bouche ouverte et nombre de temps plausibles.
4. **plan** : tire aussi le **look** des personnages (coupe de cheveux, couleurs), différent selon la vidéo.  enchaîne intérieur (12 temps), vitre (16), rétro (12), vitre… : plus de ville que d'habitacle. Contrôle : jamais deux vitres ni deux décors identiques d'affilée, au moins 2 pauses cigarette électronique.
5. **apercu** : planche de 8 images. Contrôle : rien de noir, de blanc ou de figé.
6. **rendu** : la vidéo 1080x1920.
7. **controle** : format, 30 images/s, durée de l'image égale à celle du son, son présent, pas d'écran noir au milieu. Fournit aussi une version sans son pour TikTok.

Au premier contrôle raté, tout s'arrête avec la raison. Chaque vidéo a son propre dossier dans `projets\<nom>\`, avec un `rapport.json` qui détaille les vérifications.

## Commandes (lancées par Claude)
    python pipeline.py nouveau <nom> --musique son.mp3 --artiste "..." --morceau "..." --ambiance chill --ville rotterdam
    python pipeline.py tout <nom>
    python pipeline.py <etape> <nom>      (refait une seule étape, et invalide les suivantes)

## Villes disponibles
- rotterdam : pont Erasmus, Markthal et maisons cubes, port, Willemsbrug
- miami, paris, las_vegas : nouvelles villes (2026-12-01)
- los_angeles (`--ville los_angeles`) : downtown, Hollywood (panneau sur la colline), jetée de Santa Monica avec grande roue, observatoire Griffith ; palmiers le long de la route

Pour une nouvelle ville, Claude dessine ses décors une fois (`moteur\<ville>.py`).

## Publier sur TikTok (le son officiel, calé à la milliseconde)
1. `python pipeline.py tout <nom>` donne aussi `<nom>_sans_son.mp4`.
2. Dans TikTok Studio (Chrome), importer la version sans son, ouvrir **Sons**, chercher le morceau et l'ajouter. TikTok impose son propre extrait d'1 min.
3. Capturer (zoom) la forme d'onde de la piste son, puis lancer
   `python calage_tiktok.py onde.png projets/<nom>/chanson.mp3 <durée>`, qui donne le début de l'extrait TikTok (confiance > 0.6).
4. `python pipeline.py tiktok <nom> <début>` refait la vidéo calée pile sur ce passage, fin sur une pause.
5. Remplacer la vidéo dans TikTok Studio (seul geste manuel : choisir le fichier), remettre le son, vérifier le calage avec la même capture, écrire la description, publier.

## Caler le son TikTok AVANT le rendu (recommandé)
Ajouter le son à n'importe quelle vidéo dans TikTok Studio, lire la forme d'onde de la piste (canvas), trouver le début de l'extrait avec `calage_tiktok.py`, puis `python pipeline.py tiktok <nom> <début>` : un seul rendu.
