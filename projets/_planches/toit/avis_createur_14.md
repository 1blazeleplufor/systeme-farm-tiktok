# Avis créateur — tour 14 (v14.png, plans_v14/)

Sami. Seul fichier modifié : **moteur/toit.py**. Priorité : les jambes, comme l'a demandé Noë. J'ai d'abord dessiné une jambe seule, debout puis assise, pour la vérifier avant de l'intégrer.

## Jambes
- **Nouveau dessin de jambe** (`leg_path` / `draw_leg`) : un seul contour lisse par jambe.
  - Devant : cuisse, rotule, tibia, cheville.
  - Derrière : mollet bombé, creux du genou, dessous de cuisse, fesse.
  - La jambe du fond est plus sombre.
- **Hero sur le muret et gars à la chaise, de trois quarts** (`seated_legs_3q`) :
  - Le buste reste de face, le bassin est tourné.
  - Les deux cuisses partent du même côté : vers la gauche pour le hero, vers la droite pour le gars à la chaise. On voit leur longueur.
  - Le genou est plié net au bord de l'assise, le tibia presque vertical, les baskets à plat de profil.
  - La fesse est écrasée sur l'assise, avec un pli de contact.
  - Les caisses du hero sont décalées sous ses pieds. Elles sont un peu plus hautes (SEAT_FOOT 236 → 206) pour que la longueur du tibia reste juste.
- **Fumeurs de profil (L, W)** :
  - Fesse, cuisse plus large que le tibia, genou qui casse un peu vers l'avant, mollet à l'arrière.
  - La cheville est au-dessus du talon.
  - Les deux jambes sont écartées : une devant, l'autre derrière.
  - Les baskets sont environ 25 % plus petites (`side_shoe`), avec une ombre au sol.
- **Bonnet rouge** : il est maintenant **debout de dos** contre le muret, mains dans les poches, à l'échelle 0,74 (avant 0,7, assis). Ses jambes se voient entièrement. On ne voit plus de buste posé sur le rebord.

## Autres
- La fumée de la clope part vers l'arrière et ne traverse plus le visage du gars au bob.

## Ce qui reste
- Les doigts en double du gars à la chaise ne sont pas corrigés.
- Les mains en « moufles », les avant-bras en X et la main du hero sur l'écran en C ne sont pas corrigés.
- Les jambes des gens debout de face n'ont pas changé (Nora les avait jugées crédibles).
- Le rendu a été fait avec un `drive.npz` factice : les instants des images peuvent différer de ceux de la vraie musique.
- Aucune vidéo n'a été rendue, rien n'a été publié.
