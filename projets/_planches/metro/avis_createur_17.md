# Avis du créateur (Sami) : métro, tour 17 (v17.jpg, 280 Ko)

Seul fichier modifié : `moteur/metro.py`. Planche seulement : grille 3x3 N T O / W M L / C R F. Rendu fait avec un drive.npz synthétique (120 BPM) : le calage sur la vraie musique n'est pas vérifié.

## Changements
1. **Accroche** :
   - En N, le visage du héros est net et éclairé dès la 1re image. Le noir est repoussé autour de lui, avec une lumière chaude douce sur le visage.
   - Les phares de la rame montent dans son dos et frappent sur chaque temps.
   - N passe de 14 à 8 temps (`solo.cuts_for` est surchargé localement dans metro.py), puis T arrive sur le temps, avec des phares qui pulsent sur les basses. O suit, avec les yeux qui s'ouvrent.
2. **Homme de dos (L, F, W)** : je lui ai retiré le bonnet noir et donné des cheveux courts bruns. On voit maintenant sa nuque et ses oreilles : plus rien ne ressemble à un masque.
3. **Chaussures des assis** :
   - Les ombres de contact (sol, coque, genoux) sont maintenant dessinées hors de la découpe papier, et il n'y a plus qu'une seule ombre douce sous chaque semelle. Les anneaux concentriques ont disparu (vérifié en zoom sur M, R et W).
   - Le pantalon du héros assis repasse en noir franc : il était brun en M à cause des phares.
4. **Panneau cohérent avec la rame** : il affiche « 1 min » quand le tunnel est vide, « 0 min » quand la rame arrive (T, F) et « à quai » quand elle est arrêtée portes ouvertes (W, L). « AUCUN TRAIN » est supprimé.
5. **Manchette** : elle est plus fine et plus courte, avec 3 côtes au lieu de 4. Elle ne fait plus une 2e moufle en C et en O.
6. **« PARIS · 02:14 »** : le texte est posé sur une pastille sombre. Le reflet du plafonnier ne mange plus le « 4 » en T.

## Ce qui reste
- L'arrière de la tête de l'homme de dos se lit encore un peu comme une calotte : c'est le dessin des cheveux de dos dans persos.py, que je ne touche pas. Ses mains restent un peu « poupée de papier ».
- Les phares qui frappent sur le temps en N ne se voient vraiment qu'en vidéo. Il faut vérifier les raccords N, T, O sur la vraie musique.
- Les baskets des assis restent un peu grises (brume). La poubelle est coupée en W, et le fond de R est plat.
