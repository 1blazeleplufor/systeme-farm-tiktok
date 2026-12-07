# Laverie v18 — notes de Sami

Rendus : `rend_v18/`. On y trouve la planche `v18.jpg`, les plans W/M/L/C/R/F et l'ouverture (0s3/0s8/1s1/1s8), en réduit. Seul `moteur/laverie.py` est modifié. La commande reste la même, avec `--planche v18.png` et un `drive.npz` factice. Rien n'est commité, et il n'y a pas de rendu vidéo complet.

## Ce qui change
1. **Bloquant Nora : le barbu de profil en L.** Dans `persos.py`, la vue de profil dessine une « capuche rabattue » pour tout haut qui n'est pas une doudoune. Le barbu porte donc maintenant une doudoune noire à col montant : plus de bourrelet, de pointe ni de pli dans le dos. Dans la v17, un commentaire était aussi mal placé et effaçait sa couleur de veste, son pantalon et ses baskets. C'est réparé.
2. **Plieur en L.** Il a une coupe très courte (`buzz`), au-dessus des oreilles, sans boucles. Il ne sourit plus face caméra : il regarde vers la mousse qui arrive, le visage neutre.
3. **La mousse part de la machine.**
   - Le bac à lessive déborde.
   - Le tas de mousse est posé sur le capot (il ne flotte plus en l'air) et glisse vers le comptoir.
   - Une coulée descend du bac jusqu'au hublot.
   - Le joint de la porte déborde tout autour.
   - Une langue de mousse descend de la porte jusqu'au tas, au sol.
4. **W, M et R ne se ressemblent plus.** Une réaction est visible dès le premier plan.
   - **W** est le seul plan large sur le banc. Après le rallumage (à partir de 2,2 s, dans l'ouverture qui recule vers W), le pote qui scrolle baisse son téléphone. Il lève les yeux vers la machine, la bouche en « o » : c'est le « tiens ? ». Ensuite, il jette un regard au héros (regard échangé), puis revient à la machine, sur un cycle de 9 s.
   - **M** est un nouveau cadre serré sur cette réaction : le pote qui scrolle, et derrière lui la machine qui déborde (afficheur rouge, vibrations, hublot plein de mousse). Le héros n'est pas dans ce plan.
   - **R** est un nouveau cadre côté vitrine, sans le héros. Le pote à la casquette beige se tourne vers la vitrine, le pote au vocal est debout, et le fumeur est dehors. Le fumeur a une consigne de regard vers l'intérieur, sur le même créneau (regard échangé à travers la vitre), mais on ne le voit pas sur l'image fixe. Tous les persos et le seau sont entiers.
5. **TARIFS n'est plus coupé en F.** Le tableau est un peu plus étroit (186 px au lieu de 224, texte de 12,5) : il reste lisible en W. Le cadre F est décalé de 40 px vers la droite, et le pote au vocal de 14 px vers la droite. En F, il est entier en largeur.

Le reste est inchangé depuis la v17 : casque noir et gris foncé, coffre du rideau métallique au-dessus de la vitrine, traînée d'eau savonneuse jusqu'au panneau, bulles. Une seconde traînée d'eau savonneuse a été ajoutée vers les baskets du banc, avec des ronds dans l'eau autour des baskets du héros.

## Ce qui reste
- En W, la réaction du pote qui scrolle reste petite, parce que le plan est large. Elle se lit vraiment en M.
- En R, sur l'image fixe, le fumeur a les yeux baissés sur sa cigarette : le regard échangé à travers la vitre ne se voit pas encore. De plus, le regard du pote à la casquette beige vers la vitrine est discret, parce que `persos.py` ne permet qu'un mouvement d'yeux et une petite rotation de la tête.
- Jade trouve les bulles du plan C trop nombreuses (« on dirait un filtre ») : ce point n'est pas traité.
- En F, le pote au vocal reste coupé en haut des cuisses. Il n'est plus coupé à gauche.
- Le mouvement n'a été vérifié que sur des images fixes. Le calage sur le son n'est pas vérifié (`drive.npz` factice).
