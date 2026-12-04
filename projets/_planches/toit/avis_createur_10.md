# Avis créateur — tour 10 (v10.png, plans_v10/)

Réalisateur : Sami. Fichier modifié : **moteur/toit.py uniquement**. Je n'ai touché à aucun fichier partagé ni aux projets déjà faits, et final.png n'a pas bougé.
Commande de rendu (dans un dossier qui contient drive.npz) : `python3 /home/claude/systeme-farm-tiktok/moteur/toit.py x.mp4 60 --planche v10`

## Retours de Noë sur le toit (priorité)
1. **Hero mal posé sur le rebord (jambes)** : j'ai refait les jambes dans `seated_ledge` (copie locale).
   - Les cuisses sont vues en raccourci et posées SUR la couvertine : une forme large et courte qui avance vers nous.
   - Le genou est au bord de la couvertine, avec un léger pli de rotule.
   - Les tibias descendent à la verticale.
   - Les pieds sont à plat sur deux caisses de lait empilées devant le muret.
   - Pourquoi les caisses : le muret fait environ 1 m, donc sans appui les pieds pendaient dans le vide. Avec les caisses, la hauteur du genou est la même que debout.
   - Il y a une ombre douce des jambes sur la face du muret. J'ai tout vérifié zoomé : rien ne traverse la couvertine.
   - La main droite reste posée sur la cuisse et tape le beat.
   - **Gars sur la chaise de camping** : il a les mêmes jambes refaites (copie locale `seated_chair_t`). Ses cuisses sont posées sur la toile, ses genoux au bord de l'assise, ses tibias verticaux et ses pieds à plat au sol, au niveau du pied de la chaise. Avant, ses tibias partaient en biais. Je l'ai vérifié zoomé en W et en R.
2. **Lumière « catastrophique »** : je l'ai reprise avec une règle par source.
   - **Guirlande (au-dessus, chaude)** : un seul dégradé vertical (`body_light`) pour tout le vêtement. Le haut du corps est un peu réchauffé et le bas s'assombrit. J'ai supprimé l'ancien dégradé sombre gauche/droite, qui ne correspondait à aucune source.
   - **Liserés** : froid à gauche (la lune) et chaud à droite (guirlande et porte), moins forts qu'avant (0,5 au lieu de 0,62) pour ne plus « laver » les visages.
   - **Sol** : les flaques de lumière chaude qui suivaient chaque personnage ont disparu. Il y a maintenant une flaque sous chaque ampoule de la guirlande.
   - **Ombres portées** : à droite, près de la porte de l'escalier, l'ombre part à l'opposé de la porte (longue, vers nous). À gauche, elle est courte et part vers la droite (lune derrière à gauche). Chacun garde aussi son ombre de contact au sol.
   - **Téléphones** : la lumière de l'écran éclaire seulement le bas du visage de celui qui regarde son écran. La grosse tache bleue sur le buste a disparu.
   - **Halos supprimés ou réduits** : j'ai supprimé le gros halo violet autour du hero et adouci la pulsation violette globale. La barbe « mal rasé » du hero est retirée, parce qu'elle donnait l'impression d'un visage coupé en deux par la lumière.
3. **Tour Eiffel BRILLANTE, dorée, scintillante** (même principe que la tour dorée de paris.py / vidéo INO) :
   - corps doré en dégradé, treillis brun doré et arêtes très claires ;
   - étages en bandes lumineuses avec un halo doré autour ;
   - environ 150 éclats blancs qui scintillent en permanence (des points doux, sans croix « + »), et le phare qui tourne ;
   - la tour est sur sa propre couche, peu floutée : elle reste nette et dorée même quand le fond est flou (M, L, R, F).
4. **Pote de dos au bonnet rouge géant** : son échelle passe de 0,95 à 0,7 et ses bras sont plus serrés (mains posées sur la couvertine près des hanches). Il est maintenant plus petit que les deux fumeurs, qui sont plus près de nous, ce qui respecte la perspective. Le hero passe aussi de 1,0 à 0,88, pour rester un peu plus grand que la vraie perspective puisque c'est la star. J'ai gardé sa tenue (doudoune, bonnet rouge).
5. **Les potes** : j'ai gardé leurs tenues, leurs positions et leurs rôles, comme demandé.

## Retours communs
- **Anneau au coude** : le haut du bras et l'avant-bras ont maintenant le même dégradé de lumière et le même liseré, calculé sur toute la largeur du corps. Ça vaut pour les vues de face, de profil, et pour l'avant-bras du hero posé sur sa cuisse. Le bras de profil n'est plus éclairci à part.
- **Ambiance chill** : écouteurs, deux fumeurs, vapoteur et potes, tout est conservé.
- **Ce qui marchait au tour 9** : rien n'est cassé. Mains à doigts, téléphone vu de dos, vape douce, bandeau titre, événement de lancement et chat sont inchangés.

## Ce qui reste / réserves
- Le vapoteur (barbe « rase ») et le pote qui rit (barbe courte) ont toujours le bas du visage plus foncé à cause de leur barbe. Comme ce sont des potes, je ne les ai pas modifiés. À retirer si Noë y voit encore un défaut de lumière.
- Les deux caisses sous les pieds du hero sont un choix à moi. Si Noë veut les jambes dans le vide, il faudra accepter des pieds qui ne touchent pas le sol.
- En M, il y a un peu plus de ciel au-dessus du hero depuis qu'il est plus petit.
- La main gauche du vapoteur est un peu cachée par le bras du pote qui rit en R (déjà le cas avant).
- Aucune vidéo complète n'a été rendue et rien n'a été mis sur TikTok.
