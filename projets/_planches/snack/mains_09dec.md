# Snack : mains (9 déc., retour de Noë)

Fichier modifié : `moteur/snack.py` uniquement (mains.py, persos.py et les autres décors n'ont pas été touchés).
Rendus : `/tmp/ag_snack/avant.png` (avant), `/tmp/ag_snack/final.png` et `final_W/M/L/C/R/F.png` (après).
Sondes zoomées par main : `/tmp/ag_snack/p_*.png` (fumeur au repos, en transition, à la bouche ; hero ; cuistot ; potes ; bonnet vert).

## Mains corrigées (toutes passent par mains.py)
- **Hero, canette** : `main_poing` autour de la canette (doigts enroulés devant, pouce derrière), la canette reste droite.
- **Hero, téléphone** : une main, paume contre le dos du tél, doigts enroulés sur la coque côté caméra, pouce côté écran (caché).
  Le tél est tenu par le bas et suit la main ; le fil des écouteurs, la lueur et les traits de vibration suivent le tél. Ancienne « boule + ovale de pouce » supprimée.
- **Pote au téléphone (tresses)** : tenu d'une main (même prise) ; l'autre main fait défiler l'écran, cachée derrière le tél.
  Avant : deux boules collées sous le tél.
- **Pote qui rigole** : canette = `main_poing` ; la frite est **pincée entre pouce et index** (variante locale `main_pince`
  dans snack.py, autres doigts repliés), tenue à côté du visage, plus devant la bouche.
- **Cuistot** : le manche du couteau traverse le poing (`main_poing`), la lame sort côté pouce vers la broche. L'autre main : `main_relax`.
- **Fumeur (barbu, de profil)** : `main_clope`, clope entre index et majeur près du filtre.
  Au repos : bras le long du corps, doigts vers le bas, clope vers l'avant. À la bouche : paume vers le visage, filtre aux lèvres.
  Fumée et braise partent du vrai bout de la clope.
- **Bonnet vert (profil)** : main détendue `main_relax` qui pend, pouce vers l'avant (avant : rond).

## Ce qui a bougé en plus (nécessaire pour les mains)
- Fumeur : l'avant-bras s'arrête maintenant au poignet sous le menton (avant, il allait jusqu'à la bouche et la main s'y
  collait). Du coup le coude se place plus en avant quand il fume.
- Les objets tenus (canettes, téléphones) se sont décalés de quelques px pour se trouver dans la main.
- Couteau du cuistot : il pointe désormais vers la broche en partant du poing, légèrement incliné vers le bas.

## Ce qui reste imparfait (honnêtement)
- Fumeur, à la bouche : le bras (haut du bras + avant-bras) paraît long et le coude part loin devant la poitrine.
  C'est lisible, mais pas élégant.
- Fumeur, en montant la main : la main se retourne d'un coup à mi-chemin (paume vers l'arrière, puis paume vers le visage).
  Ça se joue sur une seule image dans un geste d'environ 0,5 s.
- Les poings vus de face (canettes, tél) restent très « mains.py » : quatre doigts en bandes, un peu raides de près (plan C).
- Main du bonnet vert : main vue de dos sur un perso de profil, un peu large ; les doigts sont légèrement écartés.
- Les variantes `persos.draw_hand` pour les props « tel », « vape », « tel_oreille » de person_s ne sont pas utilisées dans le
  snack et n'ont pas été converties.
