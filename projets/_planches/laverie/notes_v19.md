# Laverie v19 — notes de Sami

Rendus réduits dans `rend_v19/` : la planche `v19.jpg`, les plans W/M/L/C/R/F et l'ouverture (0s3/0s8/1s1/1s8). Seul `moteur/laverie.py` est modifié. La commande est la même qu'en v18 : `python3 moteur/laverie.py x 20 --planche v19.png`, lancée dans un dossier avec un `drive.npz` factice (beats, env, bass). Rien n'est commité et il n'y a pas de rendu vidéo complet.

## Ce qui change
1. **La mousse est rattachée à la machine (W, M).**
   - Le tiroir du bac à lessive est entrouvert et dégorge de la mousse.
   - Trois coulures descendent sur la façade.
   - Le tas posé sur le capot est plus ramassé au-dessus du bac, donc moins « nuage ».
   - Une cascade épaisse descend dans le jour entre la machine et le comptoir, du capot jusqu'au sol. Elle s'élargit en un tas au pied de la machine. On la voit en M, à droite du pote qui scrolle, et en W, juste à droite du pote de gauche.
   - La langue qui part du hublot est plus épaisse et part en diagonale vers la cascade.
2. **Bulles.** Il y en a 16 au lieu de 34. Elles éclatent avant d'atteindre les visages du héros et des deux potes du banc. En C, il en reste 2 ou 3, autour de la tête et plus jamais dessus. L'ouverture garde ses 3 bulles posées.
3. **Plan R.**
   - Pendant le créneau du regard échangé, le fumeur baisse sa clope. Il a les yeux grands ouverts, levés vers la vitre, et la tête tournée vers l'intérieur (3/4).
   - Le pote à la casquette beige a la tête nettement tournée de 3/4 vers la vitrine, les sourcils levés. Ça se lit aussi en W.
   - C'est fait sans toucher `persos.py` : la pose de `laverie.py` passe un `turn`, appliqué le temps du dessin.
4. **Plan L, le plieur.** Il a la tête de 3/4, penchée vers la mousse au sol, la bouche entrouverte et le buste légèrement penché. La serviette est un peu plus basse, comme s'il s'arrêtait de plier. Il ne pose plus face caméra.
5. **Plan M.** Le cadre est resserré (zoom 2,62, centre 930/1300). Le plieur coupé au bord gauche (main et serviette) a disparu.

## Ce qui reste
- En M, un petit bout du banc ou du bras du héros reste au bord droit. Il est discret.
- En L, la coupe `buzz` du plieur garde des sourcils un peu durs (c'est le tracé de `persos.py`). Il y a toujours une bande noire de veste sous la serviette.
- En R, la braise est petite quand la clope est baissée. Le fumeur reste petit dans le cadre.
- Le tas du capot, vu en gros en M, garde un peu une silhouette de nuage. Il est maintenant relié au bac, à la façade et au sol.
- Mouvement et calage son non vérifiés (images fixes, `drive.npz` factice).
