# Contrôle externe (Nora, Opus) — balcon v4

Verdict : REFUSÉ (2 bloquants)

Méthode : planche v4 + les 8 stills 1080x1920 lus en entier, puis zooms 2x/3x (recadrages PIL dans /tmp/claude-0/nora_balcon/) sur : pote assis (W 2x, L 2x et 3x), bras et coudes (M, R, W), mains sur la rambarde (C), téléphone du voisin (M), fumeur (F), murs latéraux et paraboles (W, L, R, F), tête en très gros plan (X). Mesures faites sur les pixels : point de fuite du tapis, luminosité haut du bras / avant-bras, couleur des bandes de la veste, luminosité de X et N.

## Retours de Noë : traité / pas traité (un par un)

1. **Perspective des premiers plans (W, M…), sans casser la DA** : TRAITÉ, avec réserves.
   - W : les bords du tapis fuient vers un point à environ x 545 / y 895. L'horizon de la caméra est à y 942 et les yeux du héros à y 880 : l'écart est faible et cohérent. Le haut des murs latéraux descend bien vers le centre, et on voit le dessus de l'assise du tabouret (normal, elle est sous l'horizon). La façade d'en face est maintenant calée sur le même horizon.
   - M : plan frontal propre, rien à redire.
   - R : les lignes du mur de droite montent au-dessus de l'horizon et descendent en dessous. C'est juste.
   - La DA est intacte : violet nuit, fenêtres jaunes, liserés chauds, papier découpé.
   - Réserves (voir plus bas) : la parabole du pilier tient dans le vide (bloquant 2) et le pote assis est un peu trop petit pour sa place dans W (gênant 3).
2. **Persos assis** (cuisse en raccourci sur l'assise, genou au bord, tibia vertical, pied à plat, rien ne traverse) : TRAITÉ. Pote A est vérifié en 3x dans L et en 2x dans W. Les cuisses sont courtes, en raccourci et posées sur l'assise. Les genoux dépassent juste du bord avant. Les tibias sont verticaux et les baskets rouges à plat. Les pieds arrière du tabouret s'arrêtent à la base de la rambarde et les pieds avant au niveau des baskets, à l'extérieur des tibias. Rien ne traverse le siège.
3. **Lumière / ombres cohérentes, pas d'aplats bizarres, pas d'« anneau au coude »** : TRAITÉ pour les plans visibles. L'anneau au coude n'existe plus : dans R, le haut du bras mesure 25 à 30 en niveau de gris et l'avant-bras 33 à 38, donc aucun saut visible. Dans M, la manche passe en dégradé continu. Les sources tiennent debout : la lanterne murale à droite éclaire le mur et le flanc droit de B, le visage du voisin au téléphone est bleuté et on voit le DOS du téléphone (sens correct), la braise du fumeur est orange, la lueur violette de l'enceinte est posée sur le tapis. Réserve : X et N n'ont pas pu être contrôlés (bloquant 1).
4. **Pas de paroles / sous-titres à l'écran** : TRAITÉ. Seul le cartouche « Artiste – Titre / PARIS · 02:14 » apparaît. Ce n'est pas un sous-titre (voir Gênants et Mineurs pour son placement).

## Bloquants

1. **Plans X et N : impossibles à valider, et N est entièrement noir.**
   - N (lune, toits, guirlande en bokeh) : `still_08_N.png` est noir à 100 % (tous les pixels valent 0).
   - X (très gros plan yeux / écouteurs) : l'image est éteinte, sa valeur maximale est 64 sur 255.
   - Cause probable : les deux images sont prises dans le fondu au noir de fin de clip, ou après la fin de la durée. Dans `solo.py`, le fondu s'applique quand t > DUR − 0,6, et l'enchaînement de `balcon.py` place X puis N en 7e et 8e position.
   - En l'état, le plan « lune » n'existe pas à l'écran, et Noë ne peut pas juger X.
   - **Correction** : regénérer les stills de X et N à un instant hors fondu. Soit avec un extrait assez long, soit en forçant un t au milieu de chaque plan. Vérifier que N s'affiche vraiment (lune, toits, guirlande floue). Vérifier aussi que, dans le montage réel, X et N ne tombent pas dans le fondu final ; sinon, avancer N dans le PATTERN.
   - Une fois X re-rendu, contrôler le halo de la tête : sur l'image actuelle, le liseré beige apparaît décalé d'environ 20 px au-dessus et à gauche des cheveux et des épaules. On voit un double contour, donc un doublon de lumière.
2. **Parabole du pilier gauche qui flotte (W et L).** La tige de fixation part vers la droite et le bas, dans le vide, devant la façade d'en face, à environ 40 px du pilier. Le bras de la tête LNB se termine lui aussi dans le vide. Dans L, c'est un élément nommé par le brief (« parabole du pilier ») et on le voit en grand.
   - **Correction** : retourner la fixation pour que la tige et la patte entrent dans la face du pilier (côté gauche, x < 40 dans W). Le disque doit déborder vers l'intérieur, mais le support doit toucher la pierre.

## Gênants

1. **F, la mise au point est à l'envers.** Le brief demande « voisins d'en face, pote flou devant ». Ici, le pote B en bas est net, alors que le fumeur, la personne au téléphone et les fenêtres sont flous. Le chat n'apparaît pas dans F. **Correction** : flouter la couche du pote (premier plan) et rendre la façade nette ou presque, en gardant le fumeur avec sa braise et la personne au téléphone lisibles. Faire entrer le chat dans le cadre.
2. **F, le flou fait des escaliers.** Le flou obtenu en réduisant l'image par 6 crée des marches de pixels sur le bord de la lune, de la parabole et de la silhouette du fumeur. **Correction** : utiliser un vrai flou gaussien, ou un facteur de réduction plus petit avec un double passage.
3. **W, le pote A est trop petit pour sa profondeur.** Ses pieds sont à y ≈ 1530, contre ≈ 1455 pour les deux debout : il est donc plus près de la caméra et devrait paraître environ 15 % plus grand. Or sa tête est à peu près 7 % plus petite que celle de B. **Correction** : soit reculer le tabouret jusqu'à la ligne de la rambarde (pieds vers y 1470), soit agrandir A d'environ 20 %.
4. **W, persos collés.** La main droite du héros et le coude gauche de B se touchent presque, avec environ 3 px d'écart vers x 730, y 1120. **Correction** : décaler B de 30 à 40 px vers la droite dans W, ou rentrer un peu son coude.
5. **Veste de B avec des bandes blanches.** Deux filets blancs purs (227, 224, 224) d'environ 8 px courent sur les flancs, entre le torse et les avant-bras (R vers x 213 et x 668, W aussi). Le brief dit « veste de survêtement noire (sans bandes) ». **Correction** : supprimer ces filets, ou les passer dans la couleur du liseré chaud, peu opaque, si c'est un effet de lumière.
6. **Jardinière de géraniums illisible (W, L).** Le bac est caché par le dossier ou le haut du siège de A. Les fleurs semblent sortir de son dossier ou de ses épaules, et on ne lit pas « jardinière sur la rambarde ». **Correction** : déplacer la jardinière sur la rambarde, à un endroit dégagé (entre A et le héros, ou à gauche de A), bac visible et posé sur la lisse.
7. **Le cartouche titre masque des éléments.** Dans F, « PARIS · 02:14 » est posé sur les cheveux du pote. Dans W, « Artiste – Titre » cache la moitié de l'enceinte et sa lueur. **Correction** : dans F, remonter le cartouche ou descendre la tête du pote. Dans W, décaler l'enceinte ou le cartouche.

## Mineurs

- Petites pointes noires au coude (jointure du tracé) sur les deux bras du héros dans M, vers (210, 945) et (320, 980–1050). À adoucir (jointure arrondie).
- Pote A : le brief demande une « chaise de bistrot », on a un tabouret rond sans dossier lisible.
- Pote B : pas de nuage de vape sur l'image R (seule la LED bleue est visible). À vérifier sur la vidéo, sinon ajouter une bouffée.
- C : le brief dit « coudes sur la rambarde », ici ce sont les mains posées, bras tendus. C'est acceptable, mais pas conforme au texte.
- M : le héros a la bouche ouverte, comme s'il parlait. Or c'est le pote A qui parle dans le brief.
- F : les ampoules de la guirlande sont des ovales nets sans halo, alors que dans W elles ont un halo. Le brief demande du bokeh.
- F : la potence de la lanterne est tracée horizontale sur un mur en fuite. Elle devrait suivre légèrement la fuite.
- Le seau en zinc et les pots sont vus en élévation pure (pas d'ellipse sur le dessus), tout comme les claquettes et le mug sur le tapis. C'est accepté par la DA papier découpé, mais incohérent avec le tabouret, dont on voit le dessus.
- Un petit reflet clair et rond sur le genou droit de A (W, L), un peu « tache ».
- R : le linge est presque absent (une serviette coupée en haut). Le brief cite le linge pour ce plan.
- Le cartouche affiche encore le texte provisoire « Artiste – Titre ». Prévoir le vrai titre au rendu.

## Points conformes

- La DA est préservée : palette violet / jaune, liserés chauds, papier découpé, ambiance chic.
- Pote assis conforme aux consignes de Noë (vérifié en 3x).
- Plus d'anneau de lumière au coude. Les coudes sont vers l'extérieur (héros bras écartés, B coudes bien ouverts, A coude gauche sorti).
- Aucun objet ne transperce une main : la vape est tenue dans le poing de B et le bout dépasse au-dessus. Pas de tête de profil, pas de capuche portée, pas de logo.
- Le téléphone du voisin est dans le bon sens (dos visible, lumière bleue sur son visage).
- Le décor du brief est présent dans W : rambarde en fer forgé avec rinceaux et boules, façade haussmannienne, toit en zinc avec lucarnes, cheminées et mitrons, antenne râteau, paraboles, fenêtres jaunes, orange, bleu télé et rose, voisins (fumeur avec braise, téléphone, chat), linge, kentia, plante dans le seau en zinc, pots d'herbes, guirlande, pleine lune, étoiles.
- La perspective est correcte dans W (fuite du tapis et des murs cohérente avec l'horizon), M et R (mur latéral juste).
- Les jambes et les proportions sont cohérentes entre les persos. Aucune parole ni sous-titre à l'écran.
