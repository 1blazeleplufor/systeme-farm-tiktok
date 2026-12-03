# Avis créateur — tour 9 (v9.png, final_plans_v9/)

Réalisateur : Sami. Fichier modifié : **moteur/toit.py uniquement**. Je n'ai touché ni à persos.py, ni à parking.py, ni à solo.py, ni à pipeline.py, ni aux projets existants. final.png n'a pas bougé (il reste égal à v8).
Méthode : les défauts qui venaient de persos.py sont contournés dans toit.py. Le corps de face, le profil, les mains, la chaise, le nuage de vape et le bandeau titre sont redessinés en copies locales, branchées sur `PS.*` et `S.caption` seulement quand le scénario toit tourne (même principe que `soft_vape_cloud` dans balcon.py). Les autres décors ne changent pas.

## Bloquants (Nora)
1. **Bras du vapoteur (R)** : quand la main monte à la bouche (ou à l'oreille), le coude reste bas et vers l'extérieur. Le haut du bras part de l'épaule jusqu'au coude, puis l'avant-bras passe devant le buste jusqu'à la main. Il n'y a plus qu'un bras par épaule et plus de bras qui pend. En R, l'image fixe montre justement la main à la bouche.
2. **Téléphone du gars sur la chaise (R, W)** : on voit maintenant le dos du téléphone, avec la coque, le bloc photo à 3 objectifs et un liseré de lumière d'écran sur la tranche. Les mains sont sur les côtés et les doigts passent sur le dos. La lumière de l'écran se voit seulement sur son visage.

## Gênants
3. **Mains** : nouvelle main avec paume, 4 doigts repliés et pouce, utilisée pour tout le monde. Une main dans la poche se voit maintenant, avec le dos de la main qui dépasse et le passepoil de la poche par-dessus. Les ellipses noires ont disparu. La main droite du hero est posée sur sa cuisse et tape le beat, elle se voit en C, M et W. Le pote de dos a les mains posées sur la couvertine.
4. **Pote de dos en W** : il est maintenant visible en entier (x 660, cadrage W élargi et recentré).
5. **Porte-gobelet** : je l'ai passé du côté de la table (chaise redessinée en local) et j'ai écarté le vapoteur.
6. **Flaques** : ce sont maintenant des miroirs violets (dégradé clair avec reflets d'ampoules étirés et un petit reflet de ciel), au lieu des ellipses sombres.
7. **Tenues et silhouettes variées** (tout reste noir, sans logo). La liste, personnage par personnage :
   - hero : coupe-vent, cheveux bouclés, baskets blanches ;
   - pote de dos : doudoune, bonnet rouge ;
   - fumeur : survêtement à bande blanche, casquette beige visière devant, baskets rouges ;
   - celui qui parle : bomber (col et bas côtelés, poche zippée sur la manche), bob gris, baskets orange ;
   - gars sur la chaise : polaire demi-zip, casquette verte à l'envers, sacoche banane, baskets beige ;
   - vapoteur : veste coach à pressions et col chemise, bonnet orange, baskets grises ;
   - nouveau pote qui rit : gilet matelassé sans manches sur un sweat, casquette bleue, tresses, sacoche, baskets blanches ;
   - pote au téléphone : sweat col rond, bouclettes, baskets vertes.
   J'ai aussi renforcé le liseré chaud et froid sur les silhouettes.
8. **Pote qui rit** : ajouté (rôle laugher, il rit presque en continu). On le voit en R et en F. Le nuage de vape est maintenant fait de bouffées douces qui dérivent sur le côté. Le flou est inspiré de balcon.py, avec un cœur un peu plus dense pour qu'on lise bien de la vapeur.

## Mineurs
- Capuches baissées derrière la nuque : retirées (de face, de dos et de profil).
- Jambes du hero : mollets raccourcis (178 → 150).
- Coupés aux bords : les cadrages R et F sont refaits. R montre la chaise, le vapoteur et le pote qui rit. F montre le vapoteur, le pote qui rit, le pote au téléphone devant la porte éclairée et le mât d'antenne. Le pote au téléphone a été rapproché de la porte.
- Visière contre le coude (L) : la casquette du fumeur a maintenant sa visière devant.
- Yeux du hero : mi-clos dans tous les plans (paupières lourdes, il cligne seulement), plus fermés dans un plan et ouverts dans un autre.

## Avis Jade
- **Événement dès la 1re seconde** (vers 0,45 s) : le hero appuie sur lecture (flash de l'écran). L'anneau LED de l'enceinte Bluetooth posée sur le muret s'allume et bat sur les basses. Une onde de lumière part de son téléphone, les potes tournent la tête vers lui pendant environ 3 s et le chat bondit sur un papillon de nuit. Après ça, tout le monde hoche la tête sur le beat.
- **Instant d'action dans les images fixes** : en W, le chat est en plein bond. En R, le chat bondit, le vapoteur a la main à la bouche et le pote rit. En F, on voit la bouffée de vape et le pote rit. En L, la clope est plus grande et sa fumée plus visible.
- **Persos qui se fondent entre eux** : silhouettes, couvre-chefs, sacs et couleurs de baskets sont différenciés, et le liseré chaud est plus marqué.
- **Bandeau titre** : plus petit (38 px), translucide, calé en haut à gauche et plus bas (y 470). Il ne passe plus sur la tour, la lune ou les têtes.
- **Bas de cadre mort en M et C** : en M, l'enceinte et le chat sont sur le muret et le gars sur la chaise est en amorce en bas à droite. En C, on voit le téléphone, la main sur la cuisse et les genoux.
- **Fumée et clope trop petites** : la cigarette est plus grande et sa fumée fait un ruban large avec des volutes. La fumée de cheminée est faite de volutes douces et plus hautes.
- **Mains en patatoïdes** : réglé avec la nouvelle main à doigts.
- **Étincelles de la tour** : ce sont maintenant de petits points doux qui pétillent. Les croix « + » ont disparu.

## Ce que je n'ai pas pu faire / réserves
- **« Quelqu'un se retourne »** : le pote de dos ne tourne pas la tête, il faudrait une tête de 3/4 vue de dos qui n'existe pas encore. Ce sont les potes de face qui tournent la tête vers le hero.
- **W** : le cadre ne peut pas montrer le pote de dos en entier, le vapoteur en entier et rien du pote qui rit. Le vapoteur est donc légèrement coupé au bord droit (son coude).
- **M** : en bas à droite, le gars sur la chaise est volontairement en amorce coupée (premier plan), et en bas à gauche on voit le bord du pote au bob.
- **Événements** : ils sont calés sur les instants des images fixes de cette musique (`drive.npz`). Avec une autre musique, les coupes changent : le bond du chat à 21,35 s ne tombera plus forcément dans le plan R, mais celui de la 1re seconde reste.
- **Nuage de vape en F** : il est doux mais un peu diffus. À revoir en mouvement.
- **Tresses** du pote qui rit (dessin de persos) : un peu raides.
- Pas de rendu vidéo complet et rien sur TikTok, comme demandé. J'ai seulement vérifié deux images fixes à 0,5 s et 1,3 s pour l'événement de lancement.
