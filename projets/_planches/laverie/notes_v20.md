# Laverie v20 — notes de Sami

Rendus réduits dans `rend_v20/` : planche `v20.jpg`, plans W/M/L/C/R/F et ouverture (0s3/0s8/1s1/1s8). Seul `moteur/laverie.py` est modifié. Même commande qu'en v19 : `python3 moteur/laverie.py x 20 --planche v20.png` dans un dossier avec un `drive.npz` factice (beats, env, bass). Rien n'est commité, pas de rendu vidéo complet.

## Ce qui change
1. **« Tiens ? » en W.** Entre 15,7 s et 18,6 s, le téléphone du héros s'allume (on le voit de dos, la lumière déborde autour et éclaire son visage par en dessous). Le héros ouvre les yeux, sourcils levés, et baisse la tête vers l'écran. Le pote à la casquette beige se penche pour regarder, le pote de gauche lâche son téléphone des yeux, celui du vocal s'arrête de parler. Les trois têtes du banc convergent sur un seul point lumineux. La planche prend W à 16,6 s.
2. **W / M / C distinguables.** Le pote de gauche (plan M) porte maintenant un bonnet orange, assorti à ses baskets, et une barbe courte. On ne le confond plus avec le héros (casque, sans bonnet) en C. Tout le reste est inchangé : tout en noir, pas de capuche, coupes `buzz` / `taper`, pas de `boucles_mi`, jambes assises identiques à la v19.
3. **L.** Vérifié : le plieur regarde la mousse de 3/4 (v19), pas la caméra.
4. **F ≠ R.** F devient le contrechamp serré du fumeur (zoom 3,1, net). R montre le pote qui se tourne vers la vitrine, F montre le fumeur qui regarde à l'intérieur. Le pote au vocal n'est pas dessiné en F (il serait coupé au bord gauche).
5. **Bulles de C.** Fini les bulles au hasard : en C, un seul filet régulier de 5 bulles de taille décroissante monte en arc depuis la mousse de gauche, au-dessus de la tête. Elles ne touchent pas le visage. Les autres plans ne changent pas.

## Ce qui reste
- En W, le héros regarde un peu de côté plutôt que franchement vers l'écran (tracé des yeux de `persos.py`).
- En F, beaucoup de rue sombre autour du fumeur, et une bulle isolée flotte devant la vitre.
- En M, le bonnet orange est neuf : il doit passer par Nora et Jade.
- Mouvement et calage son non vérifiés (images fixes, `drive.npz` factice). Pendant 15,7–18,6 s, le héros a les yeux ouverts dans tous les plans.
