# Tour 3 — avis du réalisateur (Sami), après les avis externes de Nora (contrôle) et Jade (spectatrice)

Rendus : `v3.png` (planche de 8 plans, 4x2) + `final_plans_v3/` (01_W … 08_N en 1080x1920, et `00_debut_0.2s_0.5s_1.0s.png` = la première seconde).
`final.png` n'est PAS remplacé (il reste égal à v2) : il attend la validation de Noë.
Seul fichier modifié : `moteur/balcon.py`. Les autres fichiers (persos.py, parking.py, solo.py, pipeline.py) et les projets ne sont pas touchés.
Les retouches de persos, du bandeau et du nuage passent par des surcharges posées depuis balcon.py, et elles ne valent que pour ce scénario : `persos.pose`, `persos.vape_cloud`, `persos.RIM`, `solo.caption`.

## Nora — ce qui a été corrigé
1. Voisin au téléphone : on voit maintenant le **dos** du téléphone (sombre, avec le bloc photo), tenu par une main, avec l'avant-bras.
   La lumière bleue de l'écran ne se voit plus que sur son visage et sur le bord du téléphone.
2. Plan L : le fumeur d'en face est déplacé (x = 780, entre deux fenêtres). Il ne se trouve plus derrière aucune tête, dans aucun plan (W, M, L, C, R, F, X ont été vérifiés).
3. Pote assis : jambes redessinées d'un seul tenant (fini les genoux en disques), resserrées, pieds à plat sous lui. Les pieds de la chaise de bistrot se voient des deux côtés.
   La main gauche est posée sur le genou, en couleur peau. La main droite parle devant la poitrine, ce qui supprime les ovales noirs « mains dans les poches ».
4. Pot et chaussure : les deux petits pots du sol sont maintenant dessinés après le cast, donc le pot passe devant la basket (W, R).
5. « PARIS · 02:14 » est posé sur un cartouche sombre, avec une ombre portée. Le texte est lisible sur toutes les fenêtres.
Mineurs :
- Persos décollés en W : A à 180, héros à 548, B à 914, et la main de A revient devant lui.
- La vape est plus dense.
- La chaussette ne passe plus devant le fumeur : le linge a été réparti pour laisser libres le chat et le fumeur.
- La parabole du pilier est descendue sous la corde, et la parabole coupée en R est retirée.
- La corde à linge d'en face a été déplacée à gauche, loin des têtes.

## Jade — ce qui a été fait
- **Mouvement dès la 1re seconde** : le héros a la tête baissée et les yeux fermés, puis il relève la tête et regarde la caméra (vers 0,8 s).
  En même temps, une fenêtre d'en face s'allume (vers 0,45 s, avec un petit clignement), le chat fouette de la queue et l'enceinte envoie une onde lumineuse à chaque temps.
- **Instant d'action sur les images fixes** : le héros hoche la tête de gauche à droite sur chaque temps (tête nettement penchée dans les plans) et le pote A parle avec la main.
- **Contre-jour** : un liseré chaud (la lumière des fenêtres) éclaire le haut des crânes, des épaules et des bras, et le liseré latéral est plus chaud.
- **Bandeau titre** : plus petit (40 px au lieu de 58) et descendu en bas du cadre (y ≈ 1585). Il ne cache plus le haut.
- **Plans variés** : deux nouveaux plans.
  - X : très serré sur les yeux, les écouteurs et la bouche.
  - N : lune, toits de zinc et cheminées, avec la guirlande en bokeh au premier plan.
- **Bouche du barbu** : bouche fermée et sourire la plupart du temps. Quand il chante, elle s'entrouvre à peine (plus de grand ovale rouge).
- **Persos coupés au bord** : quatre plans ont été recadrés.
  - M : le héros seul, en entier.
  - L : A assis et le héros, tous les deux entiers.
  - R : B seul, héros hors cadre.
  - F : seul le haut de la tête de B dépasse en bas.

## Ce que je n'ai pas pu faire / limites
- **Bras en l'air** : le moteur de bras (persos.py, IK à 2 segments) étire l'avant-bras quand la main monte au-dessus de l'épaule. Je ne pouvais pas modifier persos.py, donc pas de bras levé. L'action passe par la tête, la main qui parle et la vape.
- **Plongée sur la rue** : non faite, parce que le décor n'a pas de rue dessinée sous le balcon. J'ai fait le plan « lune » à la place.
- **Voisin qui ouvre sa fenêtre** : remplacé par une fenêtre qui s'allume. L'ouverture des battants demanderait de refaire le dessin des fenêtres.
- **F** : le haut de la tête de B touche le bas du cartouche « PARIS · 02:14 ». La guirlande floue passe aussi sur la tête du fumeur.
- **Débuts de cadres** : tous les plans sont rendus à 55 % de leur durée (comme avant). La pose visible dépend donc de l'instant : hochement plus ou moins marqué, yeux ouverts ou fermés.
- Pas de rendu vidéo complet et rien sur TikTok, comme demandé. Les nouveaux plans X et N entrent dans PATTERN (ordre W M L C R F X N W C L M R X).
  La durée de chaque plan change donc dans le montage. Il faudra vérifier au premier rendu vidéo.
