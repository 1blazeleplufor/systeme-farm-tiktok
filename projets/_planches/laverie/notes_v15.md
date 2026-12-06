# Laverie v15 — notes de Sami

Planche : `/tmp/claude-0/rend/laverie/plans_v15/v15.png`. Le dossier contient aussi les plans W, M, L, C, R, F, l'ouverture (0s3, 0s8, 1s1, 1s8) et les vérifications 3x (`v15_verif_assis_3x`, `v15_verif_fumeur_3x`, `v15_verif_phone_3x`).
Seul `moteur/laverie.py` est modifié. Même commande qu'avant, avec `--planche v15.png` et un `drive.npz` factice. Rien n'est commité.

## Ce qui change
1. **Liseré de lumière** : il est rose (néon) du côté de l'enseigne et bleu froid de l'autre côté, sur tous les persos de l'intérieur. Il suit les épaules, les bras et les jambes. Sa largeur et sa force varient le long du corps (il s'interrompt par endroits), et il s'éteint vers le sol. Il n'est plus posé sur les ombres au sol, et le liseré vert et ambre uniforme a disparu.
2. **Main du héros au téléphone** (et celle de la casquette verte) : l'avant-bras s'affine jusqu'à une manchette étroite et ouverte. Elle n'a pas de contour au bout, seulement un fondu plus clair et une ombre dans l'ouverture. Le poignet est une bande de largeur constante qui rentre dans la manche. La boule et la pointe de peau sous l'auriculaire ont disparu. Les trous entre le bras, l'avant-bras et le buste sont comblés.
3. **Cuisses assises** : le bord extérieur est bombé, la rotule arrondie et le pli du tissu marqué. Sous le genou, la cuisse suit la pente du tibia, avec la même largeur et le même trait. Le décrochement a disparu.
4. **Haut des manches** : tous les clips rectangulaires sont remplacés par des fondus verticaux. Cela vaut pour le bras devant le buste, le bras redessiné sur les genoux et le bras du téléphone.
5. **Fumeur** : la lumière chaude ne touche plus que la braise, la main et le bas du visage, sans bande orange. Il a un liseré rose à gauche et bleu à droite, varié. Il est un peu plus petit et décalé, pour que son bras ne soit plus coupé par le cadre. La poignée de porte est descendue à hauteur de main et ne touche plus le visage.
6. **Recadrages** : aucun perso, seau ou objet n'est coupé sur les côtés en W, M, L et R. Les bords de cadre passent dans des vides mesurés, avec au moins 14 px de décor. Pour cela, quelques persos et objets ont un peu bougé :
   - le duo de profil, le plieur et les potes du banc ;
   - le pote au vocal (il a maintenant le bras libre le long du corps) ;
   - le seau, le panier, le sac à carreaux et le chariot grille.
   Nouveaux cadres :
   - **W** : large, du pote qui scrolle au pote au vocal.
   - **M** : le pote qui scrolle et le héros.
   - **R** : le héros, le pote qui rit et le pote au vocal, avec le seau entier.
   - **F** : plan taille du pote au vocal, avec le fumeur entier.
7. **Casque** : le héros porte un vrai casque blanc (arceau et oreillettes), sans fil. Le brief disait « écouteurs filaires », mais la consigne était de retirer le fil.
8. **Cartouche « Artiste – Titre »** : retiré des plans de planche et de l'ouverture. Dans la vidéo, il est plus petit (72 %) et plus transparent.

## Ce qui reste
- En R, le bas du tableau TARIFS est coupé au bord haut : impossible de l'éviter sans couper l'enseigne. En F, le bas du corps du pote au vocal est coupé (plan taille).
- W est plus large qu'en v14, donc le héros y est plus petit. M, C et R le montrent en grand.
- Une très légère différence de ton reste au creux du coude (pote qui rit), visible seulement à 3x.
- Le calage sur le son n'est pas vérifié (`drive.npz` factice).
