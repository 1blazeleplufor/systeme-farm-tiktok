# Laverie : mains, tél et clopes (9 déc.) (Sami)

Retour de Noë : mains tordues ou à l'envers, tél pas tenu comme par un humain, clopes tenues bizarrement.
Toutes les mains du décor passent maintenant par `moteur/mains.py`. La main suit l'axe de l'avant-bras : `person()` et `knee_hands()` notent le coude de chaque main dans `_FORE`.
Seul `laverie.py` a été modifié. `mains.py`, `persos.py` et les autres décors n'ont pas été touchés.

Rendus : `/tmp/ag_laverie/avant*.png` (avant) et `/tmp/ag_laverie/final*.png` (après, avec la grille, les 6 plans et les 4 images d'ouverture).

## Mains corrigées

| Plan(s) | Perso | Objet tenu | Pose |
|---|---|---|---|
| C, W, O, M | Héros (casque) | tél, vu de dos | `_phone_grip` avec la prise de `main_poing` : la paume sur la tranche gauche, les 4 doigts sur la coque, le pouce caché côté écran, la main dans l'axe de l'avant-bras. Le tél est dessiné entre la paume et les doigts. La manchette recouvre la racine du poignet. |
| W, O, (C) | Héros, main droite | – | `main_relax` posée sur le genou : doigts qui retombent, pouce côté intérieur, raccourcie à 78 % en hauteur (main couchée). |
| W, M, O | Pote qui scrolle (bonnet orange) | tél, à deux mains | Paumes sur les deux tranches, doigts couchés sur la coque, pouces cachés. Les deux mains sont décalées en hauteur pour que les doigts ne s'empilent pas. Les poignets sont plus écartés (cible des bras ±34 → ±50) : la silhouette des bras s'élargit un peu dans M, c'est voulu. |
| W, R, O | Pote qui rit (casquette beige) | – | Les deux mains en `main_relax` posées sur les genoux, y compris la tape sur la cuisse. |
| W, R | Pote au vocal (casquette verte) | tél sous le menton | Même prise que le héros, paume sur la tranche droite. La main libre est en `main_relax` dans l'axe de l'avant-bras. |
| L | Bavard (de profil) | – | `main_relax` ouverte, pouce en haut, qui ponctue la discussion. |
| L | Pote à la canette (de profil) | canette | `main_poing` : paume derrière, doigts enroulés devant, index en haut. Poignet cassé de 0,8 rad, donc canette un peu penchée. |
| L | Plieur | serviette | Poings fermés sur l'ourlet du haut, pouce caché derrière la serviette. La serviette remonte et s'élargit légèrement pour passer dans les poings. |
| F, R | Fumeur (dehors) | clope | `main_clope`, clope entre index et majeur près du filtre. **Au repos**, doigts vers le bas et clope couchée vers l'intérieur : avant, elle partait sous le montant de la vitrine et on ne la voyait pas. **À la bouche**, main levée et filtre aux lèvres (la cible du bras a été recalculée pour ça). Le geste tourne en continu, sans saut de pose. La braise et la fumée partent du vrai bout de la clope. |
| F, R | Fumeur, main gauche | – | `main_relax`, bras qui pend. |

## Vérifié
- Le script se lance sans erreur (`--planche`), ainsi que les plans W/M/L/C/R aux instants 1, 4, 7, 10, 15, 17 et 19,5 s et F à 0,5 / 2,4 / 5,85 / 9,1 / 18 / 21,85–22,05 / 24,3–24,45 s.
- La comparaison pixel par pixel entre avant et final ne montre de changements qu'autour des mains, des téléphones, de la serviette et des bras du pote qui scrolle. Le reste n'a pas bougé : liserés rose et bleu, fumeur derrière la vitrine, coupe du héros, persos tout en noir.

## Ce qui reste imparfait
- **Mains posées sur les genoux** (pote qui rit, héros) : la vue de dos est seulement raccourcie, sans vraie perspective. Les doigts écartés peuvent encore passer pour une paume ouverte vers nous.
- **Tél à deux mains (plan M)** : les doigts sont un peu « en blocs » (capsules de `main_poing`), on ne voit pas les pouces. C'est correct physiquement, mais ça reste raide.
- **Plieur** : vus de face, les poings sur l'ourlet font un peu « poings serrés ». Une prise en pince pouce-index serait plus juste, mais `mains.py` ne la propose pas.
- **Canette** : elle penche d'environ 25°. C'est voulu (poignet moins cassé), mais certains la verront de travers.
- **Fumeur au repos** : la main pend doigts vers le bas, la clope dépasse vers l'intérieur. C'est lisible mais un peu raide. Le perso est petit dans R, donc il faut juger sur F.
- **Pote au vocal** : sa main libre est souvent cachée derrière la sacoche ou le buste, je ne l'ai vue qu'en partie.
