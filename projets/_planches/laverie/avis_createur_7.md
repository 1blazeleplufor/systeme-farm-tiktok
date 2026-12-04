# Avis du créateur (Sami) — laverie v7

Planche : `v7.png` ; images par plan : `plans_v7/` (W, M, L, C, R, F + `ouverture_0s7.png` et `ouverture_1s1.png` pour l'événement d'ouverture).
Seul fichier modifié : `moteur/laverie.py`.
Commande de rendu (dans un dossier avec `drive.npz`) : `python3 /home/claude/systeme-farm-tiktok/moteur/laverie.py x 20 --planche v7.png`

## COUPE INTERDITE (à retenir par toute l'équipe)
**La coupe `boucles_mi` est INTERDITE par Noë. Ne plus jamais l'utiliser, pour aucun perso.**
(C'est la masse de boucles mi-longues brun-roux qu'avait le hero de la laverie.)
Attention : elle est encore utilisée ailleurs : `parking.py` (ligne ~160, hero du parking) et `snack.py` (perso LAU4, rieur à la casquette à l'envers). Je n'y ai pas touché (pas mon fichier), mais il faut la remplacer là aussi.

## Retours de Noë
1. **Jambes des assis (banc)** : refaites avec une copie locale (`seated_legs` dans laverie.py, sans toucher persos.py).
   Cuisse vue en raccourci posée SUR l'assise, genou au bord avant de l'assise, tibia vertical jusqu'au sol, basket à plat avec une petite ombre.
   Le banc a été abaissé à la bonne hauteur pour ces jambes (avant : jambes trop longues). Vérifié zoomé ~3x sur les 3 assis (W, M, R) : rien ne traverse le siège.
2. **Lumière (néon, hublots, téléphone)** :
   - liseré des persos passé en blanc froid des deux côtés (avant : violet à gauche, orange à droite, ça ne venait d'aucune source) ;
   - halo violet sur le hero supprimé ; le halo du téléphone du hero est adouci (le blouson redevient noir) ;
   - les hublots allumés éclairent un peu le sol devant eux (ambre séchoirs, bleu lave-linge) ;
   - reflets des néons au sol : une seule traînée douce sous chaque tube (plus de pile d'ovales).
3. **Anneau au coude** : liseré beaucoup plus discret, même couleur partout → haut du bras et avant-bras au même ton. Les mains posées sur les genoux sont redessinées au premier plan (la bande du bas du blouson ne coupe plus l'avant-bras).
4. **Coupe du hero** : `boucles_mi` supprimée. Nouvelle coupe : **`taper`** (dégradé court, cheveux noirs), déjà utilisée et validée sur les autres décors (snack, toit…). Elle va bien avec son bouc et ses écouteurs, visage bien lisible en C.
   (J'ai essayé `bouclettes` d'abord : les boucles débordaient sur le front, pas joli, abandonné.)
5. **Ambiance chill** : le pote au bonnet rouge fume une clope en écoutant son pote (L). Le hero garde ses écouteurs filaires. Note : le pictogramme « interdit de fumer » est toujours au mur — clin d'œil 2h du mat', à retirer si Noë préfère.
6. **Croix verte de pharmacie** : gardée, dans la rue à travers la vitrine, simple croix verte lumineuse sans aucun texte ni marque (c'est un repère « Paris la nuit » apprécié par Jade).

## Bloquants de Nora (contrôle externe v6)
1. **Banc 4 jambes pour 3 pieds** : corrigé. Un seul pied chromé à chaque bout du banc, loin des jambes des persos, + un longeron sous l'assise. Plus aucun tube entre les persos.
2. **Pote au téléphone, manche sans main** : corrigé. L'autre bras pend le long du corps avec la main visible ; avant-bras du téléphone raccourci (main à l'oreille, plus de bras trop long). Tenue changée en coupe-vent.
3. **Bras droit du pote à la casquette** : corrigé. Ses deux mains sont posées sur SES genoux, coudes vers l'extérieur, rien ne touche le hero. Le hero a aussi sa main droite sur son propre genou (avant : sur le genou du voisin).

## Gênants
- **Titre qui cache les TARIFS / MONNAIE** : tableau des prix déplacé au-dessus du changeur (plus compact, toujours lisible en W) ; cadrages M et R recalés : plus rien d'important sous le titre. Horloge déplacée à gauche de l'enseigne.
- **Blouson du hero bleu-violet** : corrigé (voir lumière).
- **Tenues répétées** : maintenant 2 doudounes, 2 sweats, 2 survêts, 1 coupe-vent ; coupes variées (taper, buzz, boucles, bouclettes sous casquette).
- **Trio collé** : persos écartés (980 / 1310 / 1640) sur un banc plus long, coudes qui ne se touchent plus.
- **Pied du banc sous la basket rouge** : réglé (pied au bout du banc).
- **Capuche rabattue du pote au bonnet rouge** : il est passé en doudoune (pas de capuche).
- **Manche sans main du pote au bonnet rouge** : il tient sa clope, main visible.

## Jade : événement dans les 2 premières secondes
Ajouté : **coupure de courant**. À 0,2 s les néons sautent, le local tombe dans le noir (il ne reste que les hublots qui tournent et l'écran du téléphone qui éclaire le hero), puis à ~1,05 s tout se rallume d'un coup avec un flash. Voir `plans_v7/ouverture_0s7.png` (noir) et `ouverture_1s1.png` (flash). La voiture qui passe dans la vitrine est aussi visible au tout début.

## Ce qui reste / à surveiller
- La capuche « posée sur les épaules » des sweats/coupe-vent vient de persos.py (fichier partagé), je n'y ai pas touché.
- En F, on voit un petit bout du banc au bord gauche ; en W le pote qui scrolle est un peu coupé au bord gauche (comme avant).
- Événement d'ouverture : calé sur le temps (0-1,2 s), pas encore sur l'attaque du son retenu (à caler par l'équipe Accord son/image).
- Remplacer `boucles_mi` dans parking.py et snack.py (autres Sami).
- À relire par Nora + Jade.
