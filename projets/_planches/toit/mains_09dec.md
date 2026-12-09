# Toit : mains, tél et clopes (9 déc.) : Sami

Fichier modifié : `moteur/toit.py` uniquement (aucun autre fichier touché). Toutes les mains passent maintenant par `moteur/mains.py`.
Rendus : `/tmp/ag_toit/avant*.png` (avant), `/tmp/ag_toit/final.png` + `final_<plan>.png` (après).
Vérification : différence pixel par pixel entre avant et final. Seules les zones des mains, des objets tenus et de la fumée de la clope ont bougé.

## Mains corrigées

| Plans | Perso | Ce qu'il tient | Pose utilisée |
|---|---|---|---|
| C, M, W, L | Héros (muret, profil) | téléphone, écran vers lui | `main_tel_dos` (poing autour du tél, coque + bloc photo visibles, tranche éclairée), dans `sit_phone` |
| C, M, W | Héros | main posée sur le genou | `main_relax` (doigts qui tombent devant le genou), au lieu de la moufle |
| R, F, W, L | Gars à la chaise (casquette verte) | téléphone | `main_tel_dos` (même `sit_phone`) |
| R, F, W | Vapoteur (bonnet orange) | vape tendue à celui qui rit | `main_poing` + vape redessinée dans le repère de la main (`vape_main`). Le poing est au-dessus du poignet, l'embout tendu vers le pote, les doigts enroulés devant |
| R, F | Celui qui rit (casquette bleue) | rien : il tend la main vers la vape | `main_relax` ouverte, pouce vers la vape, placée pour ne plus cacher le poing du vapoteur |
| L, W | Fumeur (casquette beige, profil) | clope au repos | `main_clope` : clope entre index et majeur près du filtre, qui dépasse du dos de la main. La braise et la fumée existantes sont accrochées au bout (`braise_fumee`, séparée de `cig_t`) |
| (vidéo) | Fumeur | clope à la bouche | `main_clope` : la main monte en continu jusqu'à mettre le **filtre sur les lèvres** (bouche recalculée dans le repère de la tête). Plus de clope plantée dans le poing |
| L, W, R | Celui qui raconte (bob gris) | rien (geste) | `main_relax`, dans l'axe de l'avant-bras, pouce en haut |
| L, W | Bonnet rouge (de dos sur le muret) | mains en appui sur la couvertine | `main_relax` doigts vers le bas, pouce vers l'intérieur |
| F | Au téléphone (bouclettes, profil) | tél à l'oreille | `phone_ear` refait : le dos du tél est plaqué sur l'oreille (coque, bloc photo, lueur de l'écran sur la tranche) et la main est derrière, paume contre le dos du tél, doigts sur la coque, poignet sous la mâchoire. Le visage reste dégagé |

`draw_hand_t` (utilisé aussi par persos.py via `PS.draw_hand`) appelle maintenant `main_relax`, orientée par le coude quand on le connaît (doigts vers le bas sinon).

Chemins qui ne servent pas dans ce décor, convertis quand même et testés sur un rendu à part :
- tél de face à deux mains (`phone_back`) ;
- tél à l'oreille de face ;
- clope et vape à la bouche de face ;
- tél du héros de face ;
- main à plat sur la couvertine (ancienne moufle v18 de `person_profile_t`).

## Ce qui reste imparfait

- **Fil d'écouteur du héros** : il passe encore PAR-DESSUS les doigts avant d'arriver à la prise du tél. C'était déjà le cas avant. Je n'ai pas réussi à le faire passer sous le poing sans toucher au tracé du fil.
- **Vape** : la main de celui qui rit recouvre un peu l'embout (il est en train de l'attraper). Ça se lit, mais ce n'est pas une prise « propre » à deux mains.
- **Clope à la bouche** : à l'oreille du plan profil, la main est un peu étroite par rapport au visage. Au moment où la main passe devant le menton (up = 0,6), elle change brusquement d'ordre d'affichage (derrière puis devant la tête).
- **Tél du gars à la chaise et du héros** : on voit le dos du tél (vue de trois quarts) alors qu'en profil strict on devrait voir la tranche. C'est un choix de lisibilité.
- Les vues de face non utilisées ici (deux mains sur le tél, tél à l'oreille de face) sont correctes mais moins abouties que les plans réels.
