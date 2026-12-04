# Avis du créateur (Sami) — laverie v9 (tour 4 sur 5)

Planche : `v9.png`. Images par plan dans `plans_v9/` : W, M, L, C, R, F et l'ouverture (`v9_ouverture_0s7.png`, `v9_ouverture_1s1.png` et `v9_ouverture_1s6.png`).
Je n'ai modifié que `moteur/laverie.py`. Les fichiers partagés n'ont pas été touchés : les corrections passent par des copies locales.
Commande : `cd /tmp/claude-0/rend/laverie && python3 /home/claude/systeme-farm-tiktok/moteur/laverie.py x 20 --planche v9.png` (le `drive.npz` est factice).

## Relecture de la v8 (jamais relue)
Ce qui est confirmé :
- plus d'anneau au coude ;
- plus de bandes de lumière dures au sol ;
- canette, fumeur dehors, cabas et R recadré sont en place ;
- assis conformes : vérifié à 3x sur le hero et le pote qui scrolle.

Ce que j'ai trouvé :
- la jambe croisée du rieur était illisible : le tibia noir se perdait sur le blouson noir ;
- l'ouverture était trop peu sombre (noir à 70 %) et cadrée en large, donc l'accroche était faible ;
- le sol était vide.

## Changé en v9
- **Accroche (0-2,5 s)** : il y a un nouveau premier plan « O ».
  - On ouvre sur un gros plan du visage du hero, dans un vrai noir (93 %). Seul son téléphone l'éclaire, par en dessous.
  - Pendant la coupure, il ouvre les yeux et lève le regard vers les néons. Le pote qui scrolle lève aussi la tête.
  - Au rallumage, il y a un flash, puis la caméra recule d'un coup jusqu'au plan large. Le hero sourit, puis referme les yeux.
- **Vie, poses et expressions** : les réactions à la coupure décrites plus haut. La jambe croisée est maintenant lisible : tibia plus clair, avec une arête éclairée par le néon.
- **Sol vide** :
  - un seau jaune avec sa serpillière (il va avec le chevalet « sol glissant »), et une flaque à côté qui renvoie le néon ;
  - une chaussette rouge perdue, un ticket, une feuille d'assouplissant, des pièces et des peluches ;
  - le premier plan du sol s'assombrit : on s'éloigne des néons.
- **Lumière et ombres** :
  - les persos debout ont une ombre de contact et une ombre portée vers l'avant ;
  - le sol s'assombrit vers le premier plan ;
  - en ouverture, la lueur du téléphone sur le visage du hero est plus forte.
- **Mains** : copie locale de `draw_hand`. On voit 4 bouts de doigts repliés sous la paume, un pouce et un pli des phalanges. Ce ne sont plus des « boules ».
- **Pastille titre** : copie locale de `caption`, environ 35 % plus petite et un peu transparente. Elle remplace aussi celle de `solo.run`, seulement en mémoire.
- **Cadrages** :
  - W est un peu plus large : le pote au vocal n'est plus coupé à droite ;
  - R est décalé de 45 px : plus de bout de panier orange.

## Ce qui reste
- Les affichettes du mur sont toujours de simples lignes.
- L'ouverture est calée sur le temps, pas sur le son. Avec le vrai `drive.npz`, il faudra vérifier que le rallumage tombe bien.
- En W, le pote qui scrolle reste un peu coupé au bord gauche.
- La chaussette de la jambe croisée est cachée par la basket (détail).
- À faire relire par Nora et Jade : le gros plan d'ouverture (est-ce que le regard levé se lit bien ?) et les nouvelles mains.

## Question pour Noë
- Ouvrir sur le gros plan du visage dans le noir avant de montrer la laverie, ça te va comme accroche ?
