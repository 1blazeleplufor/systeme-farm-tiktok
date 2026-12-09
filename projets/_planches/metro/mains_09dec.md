# Métro — mains, tél et clopes (Sami, 9 déc.)

Rendus : `/tmp/ag_metro/avant.png` (avant) → `/tmp/ag_metro/final.png` + `final_plans/` (5 rendus au total).
Fichier modifié : `moteur/metro.py` seulement (on importe `mains.py`, sans toucher à persos.py ni à mains.py).

## Mains corrigées
| Plans | Perso | Objet tenu | Avant | Maintenant |
|---|---|---|---|---|
| N, O, C, W, M | héros assis (profil) | tél (écran vers lui) | moufle : 4 capsules empilées + pouce-bâton, manchette | `main_tel_dos` : paume derrière le tél, 4 doigts enroulés sur la coque, pouce derrière, tél penché vers son visage. Câble branché en bas (sous les doigts). Traits de vibration et lueur recentrés sur le tél. Taille réduite (76) pour que la main ne touche plus le bord en O. |
| R, M, W, N (fond) | pote au bonnet assis | tél à l'oreille | doigts en bâtons plantés en travers | `main_relax` (curl 0,55) posée sur le dos du tél, doigts repliés sur la coque, pouce côté bouche ; haut et bas du tél visibles |
| R, M, W | pote au bonnet | rien (main sur la cuisse) | galette sans doigts (`hand_flat_m`) | `main_relax` vue d'en haut, écrasée en perspective (×0,62), doigts vers le genou |
| L, F, W | gars de dos | rien (bras qui pendent) | petites moufles à bosses | `main_relax` dans l'axe de l'avant-bras, pouce côté corps |
| F, W | 2 fumeurs debout (profil), au repos | clope | clope plantée au milieu du poing | `main_clope` : clope entre index et majeur près du filtre, braise vers l'avant, fumée accrochée à la braise |
| F, W | fumeur, main à la bouche | clope | doigts en pince verticale + clope dessinée à part depuis les lèvres | `main_clope` placée pour que le FILTRE soit sur les lèvres (poignet calculé à partir des lèvres, le bras suit) ; la clope sort du dos de la main vers l'avant |

En plus, `persos.draw_hand` (moufle) est remplacé dans metro.py par `draw_hand_m` (main_relax), comme dans toit.py, pour qu'aucune moufle ne revienne par un autre appel.
Réglages en tête du bloc « 9 déc. » : `HAND_SZ`, `TEL_SZ/TEL_TILT`, `APPEL_*`, `CLOPE_*`.

## Vérification
Différence pixel avant/après : ne bouge qu'autour des mains/tél/clopes (plus la lueur de l'écran du héros, qui suit maintenant le tél, et le bout du câble). Plan T identique. Le reste (décor, jambes assises, panneau « à quai ») n'a pas bougé.

## Ce qui reste imparfait (honnêtement)
- Gars de dos (L, F) : la main détendue de mains.py montre ses jointures ; vues de dos à cette taille, les mains peuvent se lire comme des paumes ouvertes (doigts un peu écartés). Mieux qu'avant, mais pas parfait.
- Fumeur main à la bouche : la main cache le bas du visage, et le filtre aux lèvres est petit ; à la taille du plan F, on lit surtout « main devant la bouche + clope qui part devant ».
- Tél du héros : en vue de profil, la prise reste « poing autour d'un objet » (convention de mains.py) ; le pouce est caché et on ne voit pas l'écran (voulu : il est tourné vers lui).
- Pote au tél : on voit des doigts repliés sur la coque, mais à cette petite taille ça reste une main un peu générique.
- La main du fond du héros (ellipse simple) n'a pas été touchée : elle est cachée derrière la main au tél dans tous les plans vérifiés.
- Les anciennes fonctions `hand_cig_m`, `hand_flat_m`, `hand_relax_m` et `cig_m` sont toujours dans le fichier mais ne servent plus.
