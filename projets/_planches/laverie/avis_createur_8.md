# Avis du créateur (Sami) — laverie v8 (tour 3 sur 5)

Planche : `v8.png` ; images par plan : `plans_v8/` (W, M, L, C, R, F + `v8_ouverture_0s7.png` et `v8_ouverture_1s1.png`).
Seul fichier modifié : `moteur/laverie.py` (persos.py, parking.py, solo.py, pipeline.py, scene.py : pas touchés).
Commande : `cd /tmp/claude-0/rend/laverie && python3 /home/claude/systeme-farm-tiktok/moteur/laverie.py x 20 --planche v8.png`

Rappel : la coupe `boucles_mi` est INTERDITE. Elle n'est utilisée par aucun perso de la laverie.

## Bloquants de Nora (contrôle v7)
1. **Anneau au coude (pote au téléphone, F/W/ouverture)** : corrigé.
   - La cause : persos.py trace le contour de chaque morceau de bras séparément, donc le bout arrondi du haut du bras laisse un cercle au coude.
   - J'ai fait une **copie locale de `person`** dans laverie.py. Chaque bras (haut + avant-bras) a maintenant un seul contour, rempli par-dessus. Les avant-bras devant le buste sont soudés au haut du bras. Il n'y a plus de cercle ni de demi-cercle au coude, et toute la manche a la même couleur.
   - Ça vaut pour tous les persos de la laverie (hero, potes du banc, plieur, pote au vocal, fumeur dehors). Les mains sur les genoux (`knee_hands`) sont redessinées sans trait au coude.
   - Vérifié zoomé en F (gros plan), W et M.
2. **Taches de lumière au sol sans source (L/M/W/R)** : corrigé.
   - J'ai supprimé les trapèzes et les bandes à bord net (`floor_streaks`), ainsi que le cône de lumière sous les tubes (`tubes_glow`).
   - Sous chaque néon, il y a maintenant un reflet flou, sans bord net, aligné sous le tube et qui part du pied du mur.
   - Sous le banc : une ombre portée sombre (on ne voit plus de lumière dessous).
   - Devant la vitrine : une tache bleutée floue qui part du bas de la vitrine vers l'avant.
   - Les lueurs ambre et bleues des hublots restent, ce sont aussi des taches douces.

## Gênants de Nora
3. **Clope à l'intérieur** : corrigé. Le pote au bonnet rouge tient maintenant une **canette** (sans marque), et il n'y a plus de fumée dans la laverie. Le fumeur est **dehors** : un nouveau pote au bonnet bleu fume sur le trottoir, sous le lampadaire. On le voit à travers la vitrine en F, plus sombre et plus flou (derrière la vitre). Le montant de la vitrine passe devant lui. On garde donc l'ambiance « des mecs qui fument » de Noë, sans incohérence avec le picto.
4. **Lueur du téléphone du pote qui scrolle** : corrigé. Sa lueur bleutée éclaire ses mains, son torse et le bas de son visage, en permanence et aussi dans le noir de l'ouverture (un peu plus faible que celle du hero). J'ai aussi ajouté un léger reflet sous le menton du hero.
5. **Bras trop long en F** : corrigé. Il **envoie un vocal** : le téléphone est debout sous son menton, le dos de l'appareil vers nous et l'écran vers lui, qui éclaire son visage. Le coude est imposé, donc le haut du bras et l'avant-bras ont presque la même longueur (environ 93 et 99). L'autre main pend, et on la voit.
6. **Coudes qui se touchent** : corrigé. Le pote qui scrolle est décalé vers la gauche (980 → 955) et il y a un vrai écart entre son coude et celui du hero (vérifié en M et W).
7. **Barbe du plieur (masque gris)** : corrigé, le plieur est rasé de près (plus d'aplat gris).
8. **Sac à carreaux qui fait « marque »** : corrigé. C'est maintenant un **cabas rectangulaire souple**, avec de gros carreaux écossais bleu/blanc (des bandes qui se croisent, plus de damier) et un fin filet rouge. Il a deux anses plates.
9. **Cadrage R** : recadré à droite. On voit le pote qui rit, le changeur (MONNAIE, INSÉREZ VOS BILLETS, 5/10/20), la vitrine avec la croix verte, le pote au vocal au fond et le **chariot grille** au premier plan. Le tableau TARIFS n'y est plus, il est en W.

Mineurs traités :
- les fils de l'enseigne LAVERIE sont accrochés dans le haut des lettres ;
- F est recadré : plus de bout de banc à gauche, et le mur de droite est moins vide (le fumeur dehors) ;
- le rire du pote à la casquette se fait bouche mi-ouverte : on ne dirait plus qu'il crie.

## Jade (n°1 : faire vivre les gars)
- **Poses variées sur le banc** (on n'a plus la « photo de classe ») :
  - le pote qui scrolle est **affalé** : buste plus bas, genoux très écartés, un pied avancé, tête penchée sur son téléphone ;
  - le hero est **adossé** : tête un peu en arrière, un pied avancé, l'autre ramené sous le banc ;
  - le pote qui rit a **la jambe croisée** : cheville gauche posée sur le genou droit, tibia à l'horizontale devant le blouson, basket rouge de profil, une main sur le genou levé et l'autre sur la cheville.
  - Les règles de Noë restent respectées : cuisse posée sur l'assise, genou au bord, tibia vertical, pied à plat, rien ne traverse le banc. Vérifié zoomé.
- **Tenues différenciées** :
  - les noirs sont variés : doudoune noir bleuté (scroll), sweat anthracite (rieur), coupe-vent noir olive (vocal), survêt noir brun (plieur), noir pur (hero) ;
  - accessoires : **chaîne argentée** sur le hero, **sacoche en bandoulière** sur le pote au vocal, canette, bonnets rouge et bleu, casquettes verte et beige.
- **Éclairage de nuit avec ombres** :
  - chaque perso reçoit la lumière des néons par le haut (tête et épaules un peu plus claires et froides) et les jambes s'assombrissent vers le sol ;
  - il y a des ombres au sol sous les pieds et une vraie ombre sous le banc ;
  - les lueurs de téléphone sont cohérentes (hero, pote qui scrolle, pote au vocal) ;
  - le fumeur dehors est éclairé en orange par le lampadaire.

## Noë (toujours traité)
- Assis OK : même dessin des jambes qu'en v7, avec juste des variantes de position des pieds et une jambe croisée posée sur le genou.
- Coupe du hero : `taper` (courte). Aucune `boucles_mi`.
- Lumière cohérente avec les sources (néons, vitrine, lampadaire, téléphones, hublots), plus d'anneau au coude.
- Pas de paroles à l'écran, pas de logo, pas de capuche portée.

## Ce qui reste / à surveiller
- La pastille « Artiste – Titre » est grosse (Jade) : elle vient de `parking.caption`, un fichier partagé auquel je n'ai pas touché.
- Les mains restent des « boules » (draw_hand de persos.py, partagé).
- En W, le pote au vocal est un peu coupé au bord droit. En R, il reste un petit bout de panier orange au bord gauche.
- Les affichettes du mur sont toujours de simples lignes.
- L'ouverture (coupure puis rallumage) est calée sur le temps, pas encore sur le son.
- À relire par Nora et Jade : surtout la jambe croisée (nouvelle variante), le fumeur dehors et le cabas.
