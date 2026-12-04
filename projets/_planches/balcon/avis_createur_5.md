# Tour 5 — avis du réalisateur (Sami), après Nora (REFUSÉ, 2 bloquants), Jade (6/7/7/5) et Noë

Rendus : `v5.png` (planche de 8 plans, 4x2 : W M L C R F X N) et `plans_v5/` (01_W … 08_N en 1080x1920).
`final.png` n'est PAS touché.
Seul fichier modifié : `moteur/balcon.py`. Je n'ai touché ni persos.py, ni parking.py, ni solo.py, ni pipeline.py, ni scene.py, ni les autres décors.
Commande de rendu : `python3 moteur/balcon.py video.mp4 30 --shots` (drive.npz synthétique de 70 s).

**La DA ne change pas** : violet nuit, fenêtres jaunes, liserés chauds, papier découpé, mêmes cadrages (sauf F, voir plus bas).

## Bloquants de Nora
1. **X et N noirs : corrigé.**
   - La cause : `solo.cuts_for` place les coupes sur tous les temps de drive.npz (70 s) sans regarder la durée demandée. Avec 30 s, X tombait de 28,2 à 31,2 s (dans le fondu final) et N commençait à 31,2 s, donc après la fin.
   - La correction, dans balcon.py (copie locale `cuts_balcon`, branchée à la place de `solo.cuts_for` pour le balcon seulement) :
     - aucune coupe après DUR − 1,5 s ;
     - si la durée est trop courte pour passer une fois par les 8 plans, leurs durées sont réduites en proportion (au moins 4 temps chacun).
   - Résultat à 30 s : W M L C R F X N passent tous. N est le dernier plan (27,2 → 30 s), donc la lune finit dans le fondu, comme une vraie fin. Vérifié à 30, 45 et 70 s : toutes les images de plan sont prises hors fondu. À 15 s, seuls 6 plans tiennent.
   - Mesures : X a un maximum de 255 et une moyenne de 68. N a un maximum de 252 et une moyenne de 60 (avant : 64 et 0).
   - **Halo dédoublé en X : corrigé.** Le liseré de contre-jour était décalé de 5 unités du décor. Au zoom 5,6, ça faisait 28 px, qui recouvraient le haut des cheveux (d'où le double contour). Il est maintenant limité à environ 6 px à l'écran, quel que soit le zoom.
2. **Parabole du pilier gauche qui flotte : corrigé.** Une platine grise avec 4 vis est posée sur la face du mur de retour gauche, dessinée en fuyante. Un bras coudé en sort et porte la parabole, qui déborde vers l'intérieur. Le câble redescend contre le mur. Vérifié zoomé en L : le support entre dans la pierre.

## Gênants de Nora
1. **F, mise au point : corrigé.** La façade d'en face est nette : fumeur et braise, voisine au téléphone, fenêtres. Le premier plan est flou : B en bas à droite, le héros en bas à gauche, la guirlande et le linge en bokeh. Le premier plan est cadré à part du lointain. **Chat** : un 2e chat est assis sur le balcon filant, devant les persiennes. On le voit dans F (yeux jaunes) et aussi en N.
2. **Flou en escaliers : corrigé.** C'est maintenant un vrai flou (3 passes de flou-boîte en numpy, ≈ gaussien). Il remplace l'agrandissement ×6 ou ×8 d'une image réduite, sur tous les plans (C, M, L, R, X, F).
3. **Pote A trop petit en W : corrigé.** Son échelle passe de 0,92 à 1,05, soit environ 13 % plus grand que B. C'est cohérent avec ses pieds, plus bas donc plus près de nous. Les jambes assises n'ont pas changé (règle de Noë).
4. **Main du héros / coude de B : corrigé.** Le héros est décalé de 37 px vers la droite et B de 16 px. La main gauche de B est maintenant dans sa poche, coude rentré. Il reste environ 60 px d'air entre les deux.
5. **Bandes blanches de la veste de B : corrigé.** Il n'y a plus de filets blancs, seulement une couture ton sur ton, très discrète. C'est fait dans la copie locale de `person()` (option `sans_bandes`).
6. **Jardinière cachée : corrigé.** C'est un bac en terre cuite plus court, accroché sur la lisse ENTRE A et le héros : le bac, le rebord, les crochets et les géraniums sont visibles en W et en L.
7. **Cartouche titre : corrigé.**
   - En F, les têtes du premier plan sont sur les côtés et le cartouche ne couvre plus rien.
   - En W, l'enceinte (et sa lueur) passe à droite du tapis. Le mug passe à gauche.

Mineurs traités : le héros ne « chante » plus (bouche fermée, sourire) : c'est A qui parle. Le reflet du genou de A est adouci. Les ampoules de la guirlande sont en bokeh en F.
Mineur non retenu : la potence de la lanterne. Elle est perpendiculaire au mur latéral, donc parallèle à l'écran. Il est donc juste qu'elle soit horizontale.

## Avis de Jade (faire vivre et différencier)
- **A (assis)** : il raconte son truc avec une **clope** à la main (braise et fumée). Il regarde les deux autres. Son **bonnet est rouge**, assorti à ses baskets rouges : on le reconnaît tout de suite. C'est une nouvelle variante, à valider par Nora et Jade.
- **B (debout, vape)** : il regarde A et **se marre**, avec des éclats de rire qui reviennent (yeux plissés, bouche ouverte). Dans R, il souffle sa vape.
- **Héros** : dans sa musique, il hoche la tête, yeux mi-clos, sourire.
- **Lumière sur les persos** : les sources du décor les éclairent, avec une lumière limitée à leurs silhouettes :
  - lumière chaude de la porte-fenêtre (de face) ;
  - applique du mur droit sur B ;
  - braise de A ;
  - lueur violette de l'enceinte sur les basses.
  Ils ne sont plus des aplats gris-noirs.
- **Dernier plan (N)** : il n'est plus noir. La lune, les toits, le fumeur et le chat sont visibles.

## Noë
La DA est gardée. La perspective des premiers plans n'a pas bougé (même horizon et même point de fuite), et la parabole respecte maintenant la fuite du mur. Il n'y a ni paroles, ni logo, ni capuche portée.

## Ce qui reste / limites
- Le cartouche affiche toujours le texte provisoire « Artiste – Titre ».
- En M, le bord de la jardinière apparaît coupé au bord gauche du cadre.
- En R, le linge reste peu présent (une serviette en haut).
- Le seau, les pots, les claquettes et le mug sont toujours vus de face, sans ellipse (choix papier découpé).
- Le bonnet rouge et la clope de A sont de nouvelles variantes : à valider par Nora et Jade.
- Aucune vidéo complète n'est rendue, rien n'est posté sur TikTok.
