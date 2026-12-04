# Avis du créateur (Sami) : métro, tour 7 (v7.png, plans dans plans_v7/)

Commande de rendu (depuis un dossier qui contient drive.npz) :
`python3 /home/claude/systeme-farm-tiktok/moteur/metro.py x.mp4 20 --planche v7.png`
(les plans sortent dans `v7_plans/`, copiés dans `plans_v7/`). Seul fichier modifié : `moteur/metro.py`.

## Retours de Noë (toujours traités)
- **Jambes des assis** : la fonction `seated_bench` n'a pas changé de principe : cuisse posée sur l'assise, genou au bord, tibia vertical, pied à plat. J'ai vérifié en zoom 3x : rien ne traverse le banc (hero dans W, M et C, bonnet rouge dans W, M et R).
- **Lumière et ombres** : voir les points de Jade plus bas (ombres au sol, lumière de la rame sur les persos). Il n'y a pas d'anneau au coude.
- **Pas de paroles, pas de logo, pas de capuche portée** : c'est toujours le cas.

## Nora : les 2 bloquants
1. **La boule noire au bout du bras du bonnet rouge** : corrigé.
   - Sa main gauche est maintenant une vraie main couleur peau, posée à plat sur l'assise voisine, avec le coude vers l'extérieur (W, M, R).
   - Pour tous les persos debout qui ont « la main dans la poche », le rond noir a disparu. À la place, on voit une poche passepoilée où la manche rentre.
2. **Le plan R ne suivait pas le brief** : refait.
   - Le plan est maintenant tourné vers le mur. On y voit les bancs coque verts, le pote au bonnet rouge assis qui téléphone, et un nouveau pote (bonnet bleu, sweat) debout devant le banc qui regarde son téléphone.
   - On voit le dos de son téléphone avec le bloc photo, l'écran est tourné vers lui, ses deux mains sont sous le téléphone et son pouce est posé dessus. La lueur de l'écran éclaire son visage.
   - Les affiches rétro-éclairées sont derrière eux, floues.
   - Dans le bas de l'image, on voit le banc au premier plan à gauche et un peu de sol à droite. Il n'y a plus de moitié vide.

## Nora : les gênants
1. **Assise du bonnet rouge** : je l'ai mis sur le siège du milieu du 2e banc. Le bloc gris-bleu qui gênait était la vieille poubelle du décor : je l'ai retirée. Il est maintenant assis sur un siège coque vert comme les autres, le bassin sur l'assise.
2. **Bandes sombres à bord droit sur les épaules** : l'ombrage des flancs est maintenant un seul dégradé doux, appliqué en même temps sur le buste et les manches. Il n'y a plus de ligne horizontale. Le bas de veste n'est plus une barre noire, et le rectangle sombre sur la cuisse est remplacé par un dégradé (dessus éclairé, dessous dans l'ombre).
3. **Fermeture éclair dans le dos** : le pote de dos n'a plus de fermeture ni de poitrine. On voit seulement une couture d'empiècement et deux plis.
4. **Sol vide en bas de F, L et W** : tous les cadrages sont refaits. Le sol vide fait environ un quart de l'image au maximum, et les longues ombres des persos remplissent le quai.
5. **Cartouche qui cache « PORTE VERTE »** : aucun texte du décor ne passe plus sous le cartouche. Le panneau voyageurs a été déplacé au-dessus du bord du quai : il est entier dans W, L et F et absent de M. Il n'est plus coupé.
6. **Éléments du brief qui manquaient** : il y a maintenant 5 potes (bonnet rouge, bonnet bleu au téléphone, barbu, casquette beige, bonnet noir de dos). Une vraie poubelle à sac transparent, où l'on voit les déchets, est posée sur le quai (W).
- Mineurs : la destination est maintenant fictive (« VAL-FLEURI » sur le panneau et sur la rame), et la station s'appelle toujours PORTE VERTE. « PARIS · 02:14 » ne passe plus sur la rame dans R.

## Jade
- **Une seule star** : le hero est le plus grand perso dans W et M, il est seul sur son banc et il reçoit une lueur rose de l'affiche LIVE juste derrière lui, en plus du bleu de son téléphone.
- **Potes rapprochés et éclairés** : les deux qui discutent (barbu et casquette) sont maintenant juste au bout de son banc, au lieu d'être tout petits au fond. Le banc d'à côté a le bonnet rouge et le bonnet bleu.
- **Le pote de dos** : il est plus petit dans W et F, ne vole plus la vedette et reste en retrait de la bande d'éveil. Il est la star du plan L seulement, où il regarde la rame.
- **Plus personne au bord du quai** : tout le monde se tient au moins 45 cm derrière la bande jaune.
- **Ombres au sol** : chaque perso a une ombre de contact sous les pieds (à cause des néons) et une longue ombre douce que les phares de la rame poussent vers nous.
- **Lumière du train sur les persos** : le côté tourné vers la rame est éclairé en chaud, et le haut (tête et épaules) prend la lumière froide des néons. Les tenues noires se lisent mieux, on n'a plus des blocs plats.
- **Gestes vivants** : le barbu parle avec les mains, la casquette fume, le bonnet rouge téléphone, le pouce du bonnet bleu fait défiler l'écran et le hero hoche la tête sur les basses.

## Ce qui reste / à surveiller
- Le bonnet bleu (sweat, bonnet bleu, peau claire, coupe « taper ») est une nouvelle combinaison de variantes déjà existantes : Nora et Jade doivent la valider.
- Dans W et M, le bonnet bleu est en partie caché par le barbu (effet de profondeur). Dans F, une chaussure orange du bonnet rouge dépasse un peu au bord gauche.
- Pour garder chaque plan lisible, certains plans masquent les persos hors champ : R ne montre ni le hero ni le groupe du quai (on regarde le mur), L ne montre pas les deux qui discutent, et C ne montre pas le banc d'à côté.
- Dans R, les affiches derrière sont floues : c'est voulu (profondeur de champ), mais on les lit moins bien.
- Le sac du hero est toujours un sac de sport noir posé au pied du banc.
