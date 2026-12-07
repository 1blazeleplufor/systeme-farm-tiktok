# Laverie v17 — notes de Sami

Rendus : `rend_v17/` (planche `v17.jpg`, plans W/M/L/C/R/F et ouverture 0s3/0s8/1s1/1s8, en réduit). Seul `moteur/laverie.py` est modifié. La commande est la même, avec `--planche v17.png` et un `drive.npz` factice. Rien n'est commité, et il n'y a pas de rendu vidéo complet.

## Ce qui change
1. **Accroche : une machine s'emballe.** Le lave-linge placé derrière le pote qui scrolle (x 820) a maintenant la porte fermée. Il déborde de mousse, et cela se voit dès 0 s :
   - la machine tremble : des traits jaunes de vibration sautent de chaque côté ;
   - son afficheur clignote en rouge ;
   - son tambour tourne trois fois plus vite et se remplit de mousse ;
   - la mousse sort du bac à lessive, coule sur la façade et suinte du hublot ;
   - elle s'entasse au pied de la machine et avance sur le comptoir, à droite.

   Dans le gros plan d'ouverture, qui reste le héros dans le noir, on voit la mousse sur le comptoir à côté de sa tête. Des bulles de savon passent devant son visage. Elles restent visibles pendant la coupure des néons, parce qu'elles accrochent la lumière de son écran. Au recul vers W, on découvre d'où elles viennent. La quantité de mousse augmente pendant tout le clip. Il n'y a aucun texte à l'écran.
2. **Casque du héros** : l'arceau et les oreillettes sont maintenant noir et gris foncé, avec un petit reflet discret. L'accent blanc a disparu.
3. **Haut du plan F** : le cadre n'a pas bougé. Au-dessus de la vitrine, on a ajouté le coffre d'un rideau métallique (avec ses lames, ses vis, sa glissière et le boîtier du moteur). Le haut du plan est maintenant rempli par du décor, et non plus par un mur vide.
4. **Panneau « sol glissant » et lien entre les plans** : une traînée d'eau savonneuse, avec des îlots de mousse, part du pied de la machine folle et va jusqu'au panneau. Le panneau est posé dans une flaque où se reflète le néon, avec de la mousse à ses pieds. En L, on voit la traînée entrer par la droite. Le fil rouge suit les plans : la mousse en W et M, la traînée et la flaque en L, les bulles en C, R et F.
5. **Plan C** : des bulles nettes passent devant le héros, qui a les yeux fermés et reste dans sa musique. Derrière lui, dans le flou, on voit la mousse sur le comptoir. Le plan a maintenant une raison d'être : lui plane, pendant que la laverie déborde.

## Ce qui reste
- Personne ne réagit encore à la mousse : le plieur en L sourit toujours avec son drap. On n'a pas d'échange de regards, parce que les poses sont dans `persos.py`, qu'on n'a pas touché.
- En F, le bord gauche coupe toujours le tableau TARIFS, et le pote au vocal reste coupé en haut des cuisses.
- Le tas de mousse au pied de la machine est presque entièrement caché par le pote qui scrolle.
- Dans le noir (0,5 à 1,05 s), la mousse du comptoir devient sombre. Seules les bulles restent claires.
- Le mouvement n'a été vérifié que sur des images fixes : rythme des bulles, vibrations et clignotement. Le calage sur le son n'est pas vérifié (`drive.npz` factice).
- Le fumeur avec sa cigarette, à côté du panneau d'interdiction de fumer, n'a pas changé (gardé à la demande de Noë).
