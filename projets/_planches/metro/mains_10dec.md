# Métro : mains et manche du perso au tél (retour de Noë du 10 déc.)

Dessinateur : Sami. Fichier modifié : `moteur/metro.py` (rien d'autre : ni mains.py, ni persos.py, ni les autres décors).
Rendus : `/tmp/m10/avant.png` (avant), `/tmp/m10/final.png` + `final_plans/` (après). 4 rendus utilisés sur 8.

## Corrigé
1. **Manche « attelle » (pote au bonnet, plans R, M, N, W)** : le bras était une seule masse soudée (haut du bras 52 + avant-bras 48
   repliés l'un sur l'autre = un bloc de ~100 px). Maintenant : haut du bras 50 -> 44 (comme l'autre bras), avant-bras 42 -> 31
   dessiné à part avec son propre contour, plis au coude, bord-côte au poignet qui se resserre. Le coude est posé devant et bas,
   l'avant-bras remonte le long du cou jusqu'au poignet sous l'oreille (`appel_geom`, `appel_forearm`).
2. **Main au tél à l'oreille** : l'ancienne main (main_relax posée en travers du tél, doigts sur la joue) est remplacée par
   `hand_ear_m` (principe de mains.py : une silhouette paume + 4 doigts serrés, contour commun, plis doux, pas de pouce visible
   car il est côté écran). Paume sous le tél, doigts sur la coque, coupés au bord haut du tél (repassé en noir) : les doigts
   s'enroulent derrière ; rien sur la joue ni la bouche.
3. **Main sur la cuisse** : plus de main_relax écrasée à 62 % (effet patte) ; main OUVERTE détendue (mains.main_relax, curl 0,6),
   dans l'axe de l'avant-bras (+0,12 rad au poignet), doigts qui retombent vers le genou, pouce à part au-dessus.
4. **Ménage** : supprimé `_caps`, `hand_cig_m`, `hand_flat_m`, `hand_relax_m` (doigts en capsules à contour individuel, plus
   utilisés), les doigts en ellipses sur le dos du tél et le pouce en ellipse de `person_m`, et la main du fond du héros en ovale
   (remplacée par mains.main_relax).

## Reste imparfait (honnêtement)
- La main à l'oreille est petite à l'écran (~35 px) : elle se lit comme « dos de main sur le tél », sans plus. La paume déborde sur la
  mâchoire sous le tél (pas sur la joue).
- Le haut du bras descend assez bas (le coude est vers le bas du buste) : lisible comme bras plié, mais un peu long.
- Main sur la cuisse : le pouce reste une petite capsule détourée (choix de mains.main_relax, commun à tous les décors).
- Fumeurs (plan F) et héros (plans O, C) : mains de la bibliothèque mains.py non retouchées (main_clope garde index et pouce
  détourés à part ; main_tel_dos = poing plein). Une petite tranche de la main du fond du héros dépasse derrière le poing en O.
