# Avis du créateur (Sami) : tour 5, planche v5 (snack / kebab)

Consigne de Noë : « pas mal », garder la base et polir. La base est gardée : façade, enseigne SNACK, store, broche, comptoir, menu, néon OUVERT, drapeau KEBAB, extracteur, lampadaire, même cast.
Seul fichier modifié : `moteur/snack.py`. Les copies locales sont dans snack.py : jambes assises, perso de profil, bandeau titre. persos.py, parking.py, solo.py et les autres décors ne sont pas touchés.

Rendu : `projets/_planches/snack/v5.png` + `plans_v5/` (W, M, L, C, R, F en 1080x1920).
Vérifié zoomé (2x à 3x) : le hero (M, W, C), les deux potes assis (R), le fumeur barbu (W), le cuistot (F), le scooter (L).

## Bloquants de Nora

| Bloquant | Ce que j'ai fait |
|---|---|
| 1. R : jambes des deux potes en X | Nouvelles jambes assises, dans snack.py seulement : genou au bord de l'assise, tibia **vertical**, pied à plat juste sous le genou. Les deux potes sont écartés : 248 px entre eux avant, 295 px maintenant. Leurs dossiers ne se touchent plus. Chacun garde ses pieds sous lui, et entre la basket rouge et la basket blanche du milieu on voit environ 90 px de sol. |
| 2. M/W : hero jambes en « A » | Mêmes jambes : les deux tibias sont verticaux, les pieds sont à plat sous les genoux, à la largeur des hanches. Aucun pied ne touche la table. |
| 3. Pieds de table dans les baskets | Tables refaites. Les pieds avant tombent aux coins, **en dehors** des baskets, et descendent jusqu'au sol, plus bas que les semelles. Les pieds arrière sont dessinés **derrière** les tibias. Les tables sont plus larges (hero 340 → 350, potes 470 → 560), ce qui répond aussi à Jade (« tables toutes petites »). Aucun pied de table ne recouvre une chaussure. |
| 4. W : bras impossible du fumeur barbu | Copie locale du perso de profil. Quand la clope monte à la bouche, le coude remonte à hauteur de poitrine, devant le torse et un peu vers l'extérieur. Le haut du bras et l'avant-bras ont la même longueur (100). La main reste par-dessus la clope. |

## Gênants de Nora

- **Potes collés en R** : corrigé (voir bloquant 1). Le coude du pote à la casquette reste devant son propre corps.
- **Chauffage parasol trop petit** : il fait maintenant environ 2,2 m. Sa tête est bien au-dessus de celle du hero, son réflecteur est plus large et son socle plus petit, pour qu'il ne touche aucun pied de table.
- **Lumière du chauffage et du lampadaire** : le liseré de lumière est maintenant réglé perso par perso, selon les vraies sources. Hero : chaud côté vitrine, orange côté chauffage, plus un cône orange qui tombe du chauffage sur son épaule. Potes R : chaud côté vitrine (plus de violet), doré côté lampadaire, plus une lueur du lampadaire sur leur table.
- **Mains du hero** : conformes au brief. La canette est dans la main droite (à gauche de l'image), le téléphone dans la main gauche. Le fil des écouteurs, le halo de l'écran et le pouce ont été retournés en miroir. Les objets sur la table sont rangés pour ne passer sur aucune main.
- **F : plancha qui fume + frigo** : la plancha fume vraiment, avec une fumée grise qui se lit sur le carrelage clair et un voile blanc par-dessus. J'ai ajouté un petit frigo vitré à canettes à gauche, derrière le cuistot, dont on voit un bout en F. L'horloge (2h14) a été déplacée à droite de la broche, sous « KEBAB 7€ », et on la voit bien en F.
- **Lisibilité de « PARIS · 02:14 »** : même texte, posé sur une petite pastille sombre avec une ombre. Il se lit sur le store, la fenêtre allumée et le ciel.
- **F : persos coupés aux bords** : en F, la caméra est collée à la vitrine, donc la terrasse est derrière elle. Il n'y a plus de demi-fumeur à gauche ni de coude à droite.

## Mineurs de Nora

- Frites collées sur la paroi des barquettes : corrigé, les frites sont découpées à la forme de la barquette.
- « UVERT » coupé en W : corrigé, « OUVERT » est entier.
- Main du couteau du cuistot : la main est sortie devant, on voit l'avant-bras. Le couteau a maintenant un manche noir dans le poing, et la lame part du manche jusqu'à la viande.
- Ligne blanche entre le bras et le torse du pote à la casquette : c'était la bande blanche de son survêtement. Je l'ai passée en noir.
- Lueur du téléphone du pote aux tresses : moins forte, son torse et ses tresses ne paraissent plus délavés.
- Phare du scooter : éteint. Le scooter est aussi un peu plus petit pour être entier en L et hors du plan W.
- Pastille « 8€ » : rentrée sous le menu.

## Avis de Jade

- **Un vrai moment** : toutes les 8 secondes, un **message arrive** sur le téléphone du hero. Le téléphone vibre (petits traits et léger tremblement), l'écran s'allume plus fort et éclaire son visage. Le hero ouvre les yeux, regarde l'écran et a un petit sourire en coin pendant 3 secondes, puis replonge dans sa musique. On le voit en W, M et C sur la planche.
- **Regard entre potes + frite** (R) : le pote à la casquette rit, une frite à la main, et regarde son pote. Le pote aux tresses lève les yeux de son téléphone vers lui en souriant, puis y retourne, en boucle.
- **Lumière de la vitrine sur les persos** : liseré chaud plus fort sur le hero, et plus de lumière chaude de la vitrine sur la terrasse.
- **Moins de trottoir vide** : W est recadré (plus de toits et de ciel en haut, la chaussée s'arrête juste après la bordure). M, R et F sont remontés. Il n'y a plus de silhouette coupée en W.
- **Bandeau mieux placé** : « Artiste – Titre » est remonté d'environ 100 px et un peu plus petit. Il ne couvre plus les visages et ne passe plus sur le haut de la scène.
- **Tables petites** : élargies (voir bloquant 3).

## Ce qui reste / à surveiller

- La planche n'a pas encore été relue par Nora et Jade (tour 2 sur 5).
- Le moment « message » dépend du temps : sur la planche, il tombe pile dans les plans W, M et C. Dans la vidéo, il revient toutes les 8 s.
- En L, les jambes des deux potes debout sont inchangées (Jade les trouve longues) : je n'y ai pas touché pour ne pas casser la base.
- Le torse du hero reste sombre (coupe-vent noir) : ses bras se lisent par le liseré chaud, pas par un éclairage de face.
- Le réflecteur du chauffage est un peu coupé au bord droit du plan W.
- Le rendu vidéo n'a pas été lancé (consigne). Une image fixe du chemin vidéo a été vérifiée : le bandeau local s'affiche bien.

Commande de rendu (depuis un dossier qui contient drive.npz) :
`PYTHONPATH=/home/claude/systeme-farm-tiktok/moteur python3 /home/claude/systeme-farm-tiktok/moteur/snack.py video.mp4 30 --planche v5.png`
