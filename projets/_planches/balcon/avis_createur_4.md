# Tour 4 — avis du réalisateur (Sami), après les retours de Noë (4 déc.)

Rendus : `v4.png` (planche de 8 plans, 4x2 : W M L C R F X N) + `plans_v4/` (01_W … 08_N en 1080x1920).
`final.png` n'est PAS touché.
Seul fichier modifié : `moteur/balcon.py`. Je n'ai touché ni persos.py, ni parking.py, ni solo.py, ni pipeline.py, ni les autres décors.
Rendu : `python3 make_drive.py` dans un dossier de travail, puis `python3 moteur/balcon.py video.mp4 30 --shots` (images `still_0N_<plan>.png`).

**La direction artistique ne change pas** : mêmes couleurs, même façade, linge, guirlande, lune, mêmes persos et mêmes cadrages.

## Retour n°1 de Noë (priorité) : la perspective des premiers plans (W, M, L…)
1. **La façade d'en face ne colle plus à l'horizon.**
   - Le problème : dans les plans zoomés, la façade d'en face était décalée verticalement par rapport au balcon. L'écart allait jusqu'à 250 px en M, L et R. L'horizon de la rue ne tombait donc pas à hauteur des yeux du héros.
   - Ce que j'ai changé : le lointain et le balcon partagent maintenant le même horizon et le même point de fuite (540, HOR) dans tous les plans.
   - Les étages d'en face sont à la bonne hauteur par rapport aux yeux des persos. Le petit décalage latéral entre premier plan et lointain est gardé.
   - Exception : le plan F (les voisins, en contre-plongée). Son cadrage reste comme avant, sinon la tête de B prendrait la moitié de l'image.
2. **Dalle du balcon fermée par deux murs en fuyante.**
   - Le problème : les « piliers » étaient des rectangles plats, posés dans le plan de la rambarde. Le sol du balcon partait sans limite à gauche et à droite.
   - Ce que j'ai changé : ce sont maintenant les deux murs de retour du balcon. Leur chaperon, leur socle et leurs joints de pierre filent vers le même point de fuite que le tapis et les joints du sol. La dalle est donc bornée.
   - Le tuyau de descente et l'applique sont posés sur le mur de droite, en perspective. On le voit bien en R et en F.
3. **Chaise de bistrot en perspective.**
   - L'assise est vue en ellipse, d'au-dessus, avec sa tranche.
   - Les pieds arrière touchent le sol au pied de la rambarde. Les pieds avant touchent le sol plus bas, parce qu'ils sont plus près de nous.
   - La chaise a une ombre au sol.
4. Le seau de la plante tropicale est décalé de 36 px : il ne rentre plus dans le mur de droite.

## Jambes du pote assis (commun n°1), vérifiées zoomées à 3x en W et en L
- Les cuisses sont vues en raccourci (courtes, larges) et posées sur l'assise.
- Le genou est au bord avant de l'assise, avec un simple reflet doux (plus de disque cerclé).
- Le tibia descend à la verticale jusqu'au sol devant la chaise. Le pied est à plat, plus bas que la ligne de la rambarde.
- Rien ne traverse la chaise : les pieds de la chaise passent à l'extérieur des jambes.
- La main gauche est posée sur le genou.

## Lumière / ombres (commun n°2) et « anneau au coude » (commun n°3)
- **Anneau au coude** : il venait du contour des manches, tracé segment par segment. Le bout rond du haut du bras dessinait un cercle sur l'avant-bras.
  - J'ai fait une copie locale de `person()`, branchée pour le balcon seulement. Ce contour intérieur y est effacé : il ne reste que le contour extérieur du bras.
  - L'ombrage latéral est maintenant le même sur l'épaule, le haut du bras et l'avant-bras. Il n'y a plus d'« épaulette » plus sombre, ni d'écart de lumière au coude.
- **Vape de B** : le nuage faisait une auréole blanche derrière sa tête, comme un aplat lumineux. Il dérive maintenant sur le côté, comme un vrai nuage.
- **Applique du mur droit** : sa lueur reste sur le mur (pas de halo qui flotte dans le vide).
- Pas d'autre changement de lumière : la DA (contre-jour chaud des fenêtres, violet qui pulse) est gardée.

## Ambiance (commun n°4 et n°5)
Pas de nouvelle variante de perso ce tour-ci. Je reste sur la perspective et les jambes, comme Noë l'a demandé.
B vape et A parle. Ajouter une clope serait possible plus tard, mais cette nouvelle variante devrait d'abord passer par Nora et Jade.

## Ce qui reste / limites
- Il reste de minuscules ergots d'encre (3 à 4 px) aux aisselles, là où le contour intérieur du bras a été effacé. On ne les voit qu'en zoom.
- La façade d'en face reste dessinée plus grande que la réalité : c'est un choix de DA aimé par Noë, je ne l'ai pas réduite.
- En M, à l'instant rendu, le héros a la bouche entrouverte : c'est un moment où il chante.
- Comme avant, la jardinière est en grande partie cachée par A : seules les fleurs dépassent derrière ses épaules (W, L).
- Aucune vidéo rendue, rien sur TikTok.
