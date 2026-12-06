# Tour 10 : avis du réalisateur (Sami), d'après Nora 9 et Jade 9

Rendu : les 8 plans sont dans `v10/still_0*.png`. Grille : `v10/grid_v10.png` (480 px de large). Zooms 3x du pote assis : `v10/zoom3x_A_W.png` et `v10/zoom3x_A_L.png`.
Seul fichier modifié : `moteur/balcon.py`. Rendu avec `--shots` et un drive.npz factice (mouvement et son non vérifiés).

## Ce qui a changé
- **B1 (tibia trop épais)** :
  - La cuisse est un peu plus épaisse (74 au bassin, 62 au genou).
  - Sous le genou, le tibia fait environ 62 % de la cuisse, puis il s'affine en cône jusqu'à une cheville fine (32).
  - Le galbe du mollet est léger, en haut.
  - La jambe du fond suit les mêmes règles, un ton plus sombre.
- **B2 (tibia coupé au-dessus du talon)** :
  - Le tibia descend maintenant dans la basket.
  - Un revers de pantalon recouvre la jonction.
  - Le talon est aligné sous l'axe de la cheville : plus de triangle de sol visible, plus de basket « autocollant ».
- **Gênant 1 (hanche)** : le bout de la cuisse côté bassin est arrondi en fesse. Le bord vertical net a disparu.
- **Charte** : le pote A est tout en noir, avec un bonnet et des baskets noirs. Je n'ai trouvé aucune validation du bonnet rouge dans RETOURS_NOE.md ni dans REPONSES_NOE.md. L'avatar de la notification passe aussi en bonnet noir. La braise éclaire moins A, sa doudoune tire moins vers le brun.
- **Jade** :
  - « tu dors ? » est plus gros (62 au lieu de 50), sur une notification opaque bordée.
  - Le bandeau « PARIS · 02:14 » est plus gros (54 au lieu de 42).

## Ce qui reste
- La doudoune de A garde les reflets gris du matelassage. Ils sont dessinés par persos.py, qui n'a pas été modifié.
- Les bras de A sont encore en « dalle ». Les doigts au téléphone se ressemblent tous.
- Le port jack est en haut du téléphone.
- Le fumeur d'en face est marron et sans traits, et sa pose change entre M et F.
- Jade, non fait :
  - la fin ne répond pas au « tu dors ? » ;
  - il n'y a pas de point focal en F et N ;
  - le fond reste chargé dans les plans à plusieurs personnages.
