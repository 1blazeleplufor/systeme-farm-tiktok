# Avis du créateur (Sami) — laverie v13

Planche : `v13.png`. Images par plan dans `plans_v13/` : W, M, L, C, R, F, l'ouverture (0s3, 0s8, 1s1, 1s8), `v13_verif_assis_3x.png` et `v13_verif_fumeur_3x.png`.
Je n'ai modifié que `moteur/laverie.py`. La commande est la même, avec `--planche v13.png`. Les vérifications 3x sont des rendus du décor à l'échelle 3 (banc : x 820-1800, fumeur : x 1990-2250).

## Gênants de Nora
1. **Cartouche et enseigne.** Le cartouche est remonté (232 → 200). Le plan W est recadré plus haut, et les tiges qui montaient au plafond sont remplacées par deux pattes murales courtes. En W, il reste environ 60 px entre le cartouche et l'enseigne. Le cartouche connaît maintenant la caméra : il s'efface si l'enseigne passe à moins de 38 px. Pendant le recul de l'ouverture (vers 1,3-2,5 s), il disparaît donc, puis revient sur W.
2. **Lumière rose.** Elle vient de l'enseigne. Un halo rose couvre le mur sous l'enseigne, le dossier et l'assise du banc, avec une flaque rose au sol devant. Les deux voisins ont un liseré rose discret du côté de l'enseigne. Le voile rose sur le héros est divisé par trois : le visage et la veste reviennent au neutre, et le liseré reste sur les contours hauts.
3. **Mains au téléphone** (héros et casquette verte) : nouvelle prise. La paume est sur une tranche, avec le poignet. Quatre doigts séparés et arqués vont jusqu'à l'autre tranche, et leur bout s'enroule. Le pouce est caché. Les anciens poings dessinés sous les téléphones (la « boule » et le carré de paume) sont supprimés.
4. **Cuisses et genoux** : les bords sont presque parallèles (hanche ±33, genou ±31). Le genou n'est pas plus large que le tibia (±29) et se raccorde à lui d'un seul tenant, sans trait en bas. Le dessus de la cuisse reste plus clair.
5. **Avant-bras levé du fumeur** : il est redessiné par-dessus le buste, avec un noir un peu moins noir et un contour. Il se détache, et le fumeur reste tout noir.
6. **Main basse du fumeur** : le bras pend, et on voit une vraie main. Plus de main en poche (l'ovale noir). Le montant et la barre de la porte sont redessinés : plus de bout de fond collé en rectangle.
7. **Cordon au col du héros** : la chaîne en U est supprimée.

## Pour Jade
- **Couleur des vraies sources sur les persos et le sol.** Rose de l'enseigne sur le trio du banc. Ambre des séchoirs sur le duo et le plieur (L). Vert de la croix sur le pote au vocal (F, R). Le sol a des flaques rose, verte et ambre.
- **Poses moins alignées.** Les deux potes se penchent vers le héros. Celui de gauche lève les yeux de son téléphone et le regarde en souriant. Celui de droite rit en le regardant, une main sur la cuisse : il n'y a plus deux poings alignés.
- **Petite histoire** : le héros chante, les yeux fermés, dans sa bulle (C), et ses deux potes se marrent en le regardant (W, M, R).
- W est plus haut : moins de sol vide.

## Ce qui reste
- Le petit revers rectangulaire au-dessus des baskets assises, et le poing du héros sur son genou.
- Le bras du pote de droite dépasse en bas à gauche de F, comme en v12. L et R coupent encore des persos sur les bords.
- Les têtes et les barbes se ressemblent encore. Calage de l'ouverture sur le son toujours non vérifié (`drive.npz` factice).
