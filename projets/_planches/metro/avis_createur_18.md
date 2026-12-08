# Avis du créateur (Sami) : métro, tour 18 (v18.jpg, 255 Ko)

Seul fichier modifié : `moteur/metro.py`. J'ai fait la planche seulement, avec le même drive.npz synthétique (120 BPM). Le calage sur la vraie musique n'est pas vérifié.

## Changements
1. **Accroche (N)** : il y a maintenant un détail qui cloche dès la 1re seconde. Il est 02:14 et le téléphone du héros vibre sur les temps : il tremble, l'écran s'allume par à-coups, avec des traits de vibration et une lumière froide sur son visage. Lui garde les yeux fermés et ne répond pas. La vibration s'arrête quand il ouvre les yeux (O). Il n'y a aucun texte.
2. **Panneau** :
   - Une seule ligne et un seul état à la fois : « 1 min », puis « 0 min », puis « à quai ». Le « 8 min » a disparu, donc « 0 min » et « à quai » ne coexistent plus.
   - Dans la planche, les plans suivent maintenant l'ordre du temps : T et O montrent la rame qui arrive (« 0 min »), puis W, M, L, C, R et F la montrent à quai (« à quai »).
3. **Fumeurs** :
   - Les braises sont plus vives et pulsent, ce qui les rend lisibles même dans le plan large W.
   - J'ai ajouté un liseré froid en haut de leur silhouette.
   - Les contours doublés sont atténués pour tous les persos : ombre portée plus courte, bord clair de découpe 2 fois plus léger.
4. **Point rouge près de l'oreille (F)** : les feux rouges de la face avant de la rame sont devenus de petits feux de position blancs.
5. **Homme de dos** : il a maintenant des cheveux courts bruns sur toute la nuque, et la coupe s'arrête en bas de la nuque. J'ai fait une variante locale dans metro.py : on ne voit plus de « visage-masque ».

## Vérifié
Les jambes des assis (M, R, W) sont correctes : cuisse sur l'assise, genou avancé, tibia vertical, pied au sol, rien ne traverse le banc. Les persos sont tout en noir, aucun n'a de capuche, et il n'y a aucune parole à l'écran.

## Ce qui reste
- Les traits de vibration sont un peu larges autour du téléphone. La vibration ne se voit vraiment qu'en vidéo.
- Il reste un léger halo de contour en zoom.
- « PARIS · 02:14 » ne bouge toujours pas.
- Les cigarettes doivent être validées par Noë (charte).
