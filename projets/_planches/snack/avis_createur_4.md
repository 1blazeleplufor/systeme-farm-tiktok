# Avis du créateur (Sami) : tour 4, planche v4 (snack / kebab)

Consigne de Noë : « pas mal », garder la base et seulement polir. Je n'ai rien refait : même décor, mêmes cadrages, même cast, mêmes jambes.
Seul fichier modifié : `moteur/snack.py`. persos.py et les autres décors ne sont pas touchés. La copie locale de `person` est branchée pour le snack seulement.

Rendu : `projets/_planches/snack/v4.png` + `plans_v4/` (W, M, L, C, R, F en 1080x1920).

## Retours de Noë

| Retour | Ce que j'ai fait |
|---|---|
| Jambes des assis (« le snack passe, la table cache les genoux, ne casse pas ça ») | **Pas touché.** Dessin des jambes assises et positions des chaises/tables identiques. J'ai revérifié zoomé à 3x le hero (M) et les 2 potes (R) : les genoux restent sous le plateau, les pieds à plat au sol, rien ne traverse les chaises. |
| Anneau au coude (écart de lumière haut du bras / avant-bras) | Copie locale de `person` dans snack.py (`person_s`). (1) La manche n'est plus coupée net à hauteur d'épaule : elle se fond doucement dans le buste, donc plus de marche claire/sombre en travers du bras. (2) La manche a le même modelé que le buste (côtés un peu plus sombres) sur le haut du bras ET l'avant-bras. (3) Un seul liseré de lumière par bras, posé sur le côté extérieur et sur toute la longueur (avant, seul le haut du bras était éclairé). (4) Les arcs d'encre au coude, là où l'avant-bras chevauche le haut du bras, sont effacés. Vérifié sur le hero (M, C), les deux potes (R) et le cuistot (F). Les persos de profil (L) avaient déjà un bras d'un seul tenant. |
| Lumière / ombres cohérentes (néon, vitrine, broche, téléphone) | **Téléphone** : le pote aux tresses (R) avait un téléphone sans aucune lumière. J'ai ajouté un halo bleu doux sur ses mains et son visage, comme pour le hero. **Broche** : le couteau du cuistot atteint maintenant la viande, et le liseré chaud est bien du côté de la broche. **Vitrine et néon** : les reflets sur la chaussée mouillée ne sont plus des taches floues mais de vraies traînées verticales de reflet (chaud sous la vitrine, cyan sous « OUVERT », doré sous le lampadaire). **Ombres au sol** : les flaques étaient des ellipses sombres qui ressemblaient à des ombres sans objet (aplats bizarres, sous l'ardoise par exemple). Ce sont maintenant des flaques douces avec un liseré de lumière renvoyée. |
| Ambiance chill (écouteurs, potes, clope) | Déjà là, gardé : hero aux écouteurs, 2 potes à table, 2 potes debout dont un qui fume (clope à la bouche au plan L). |
| Variété des persos | Inchangée (bonnet vert, casquette à l'envers, tresses, doudoune, survêt). Cuistot : bouc net au lieu du « mal rasé ». |

## Défauts mineurs de controle_3 et avis_spectateur_3

- Couteau du cuistot qui n'atteint pas la broche : **corrigé** (lame plus longue, main un peu plus près de la broche).
- Barbe « rasée » du hero = aplat sombre sous le nez : **corrigé** (hero sans barbe, visage propre). Même défaut chez le cuistot : remplacé par un bouc net.
- Bande de reflets « bavure » en bas du plan W : **corrigé** (traînées de reflets à bords fondus).
- Potes de droite coupés au bord du plan W, et un peu de vide en bas de W et de M : **pas touché**, c'est du cadrage et Noë a demandé de ne pas refondre.

## Liste des défauts connus de LE_PLATEAU.md (vérifiée moi-même, la planche n'a jamais été relue par Nora et Jade)

- Objets qui transpercent les mains : aucun. Canettes : les doigts passent devant. Téléphones : on voit le dos, mains par-dessus.
- **Trouvé et corrigé** : le pote au téléphone (R) avait 4 mains (2 du corps + 2 posées sur le téléphone). Il n'en a plus que 2, sur le téléphone.
- Jambes trop longues : non (inchangées).
- Têtes de profil trop grosses : non (L, échelle normale).
- Personnages collés : **trouvé et corrigé** au plan L, les baskets des deux potes debout se chevauchaient. Le fumeur est décalé de 46 px à droite, sans changer leur animation (clope à la bouche). La pastille « 8€ » reste lisible.
- Coudes vers l'intérieur : aucun.
- Écran de téléphone dans le mauvais sens : non, on voit le dos des deux téléphones.
- Perspective : inchangée, cohérente.
- Éléments flottants : les flaques « ombres orphelines » sont corrigées (voir plus haut).
- Textes illisibles : **trouvé et corrigé**, « TACOS 8€ » était coupé par le montant de la vitrine (on lisait « TACOS 8( » aux plans W et M). Les deux cases du bandeau sont un peu plus étroites et le texte est entier.
- Logos : aucun.
- Doublons de lumière : non.
- Zones vides : bas de W et de M un peu calmes, mais la chaussée a maintenant des reflets.
- Capuche portée : aucune (capuche posée sur les épaules seulement). Tout en noir varié : oui.
- Pas de paroles ni de sous-titres à l'écran : seul le bandeau « Artiste – Titre / PARIS · 02:14 » du moteur commun est affiché.

## Ce qui reste à faire / à surveiller

- Relecture indépendante par Nora et Jade (jamais faite sur cette planche).
- Au plan R, sous la table, une basket rouge du pote aux tresses passe derrière une basket blanche de son voisin. Ça se lit comme des pieds croisés sous la table, et je n'y ai pas touché pour ne pas casser les jambes validées par Noë.
- Les tibias des assis sont un peu en biais (pas parfaitement verticaux). Noë les a acceptés tels quels, je les ai laissés.

Commande de rendu (depuis un dossier qui contient drive.npz) :
`PYTHONPATH=/home/claude/systeme-farm-tiktok/moteur python3 /home/claude/systeme-farm-tiktok/moteur/snack.py video.mp4 30 --planche v4.png`
