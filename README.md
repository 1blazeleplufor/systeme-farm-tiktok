# systeme-farm-tiktok — Fabrique de clips « découverte musique » (papier découpé, voiture de nuit)

Chaîne complète pour fabriquer et publier des clips TikTok animés à partir d'un morceau : séparation de la voix, choix de l'extrait, animation (Python + cairo), calage sur le son officiel TikTok, description, hashtags, programmation des posts.

## Pour un Claude qui reprend ce projet (lire ceci d'abord)
1. **Lis `GUIDE_PASSATION_COMPLET.md` en entier avant de répondre à l'utilisateur.** Il explique le concept, comment accueillir l'utilisateur et l'accompagner sur sa direction artistique, toutes les règles, la procédure TikTok pas à pas, les pièges déjà rencontrés et ce que tu peux/ne peux pas faire.
2. Installe : `bash install.sh` (ou voir §4.3 du guide).
3. Vérifie que ça tourne avec un morceau test (demande-lui un mp3 : **la musique n'est pas dans le dépôt**, elle est protégée par le droit d'auteur).
4. Pour publier : l'utilisateur doit te donner accès à son Chrome connecté à TikTok Studio (outil Claude in Chrome). Tu ne saisis jamais de mot de passe.

## Message à coller dans un nouveau Claude
> Reprends le projet https://github.com/1blazeleplufor/systeme-farm-tiktok : clone-le, lis `README.md` puis `GUIDE_PASSATION_COMPLET.md` en entier, installe le système, puis accueille-moi comme le guide l'explique (une question à la fois, en français, simplement). Je te donne les morceaux et la ville, tu t'occupes du reste.

## Contenu
- `pipeline.py` : chef d'orchestre (`nouveau`, `analyse`, `decoupe`, `lipsync`, `plan`, `apercu`, `rendu`, `controle`, `tiktok`, `tout`).
- `moteur/` : dessin et animation (personnages, caméra, villes : rotterdam, miami, paris, las_vegas, los_angeles).
- `calage_canvas.py`, `calage_tiktok.py`, `tiktok_helpers.js`, `calages/` : calage du son TikTok.
- `queue.sh`, `offsets.txt` : file de rendu.
- `projets/<nom>/` : état (projet.json, plan.json, rapport.json) des vidéos déjà faites. Les médias sont régénérés par le pipeline.
- `PASSATION.md`, `COMMENT_CA_MARCHE.md` : historique ; `GUIDE_PASSATION_COMPLET.md` fait foi.

## Limites à connaître
Musiques, vidéos et fichiers audio ne sont pas versionnés (`.gitignore`). Un rendu prend quelques minutes sur 2 CPU. La publication passe par le Chrome de l'utilisateur, pas par un serveur.
