# Avis du créateur (Sami) — laverie v10 (tour 5 sur 5)

Planche : `v10.png`.
Images par plan dans `plans_v10/` :
- les plans W, M, L, C, R, F ;
- l'ouverture : `v10_ouverture_0s3`, `0s8`, `1s1` et `1s8` ;
- la vérification des assis zoomée à 3x : `v10_verif_assis_3x.png`.

Je n'ai modifié que `moteur/laverie.py`. Les fichiers partagés (persos, parking, solo) n'ont pas été touchés : les corrections passent par des copies locales.
Commande : `cd /tmp/claude-0/rend/laverie && python3 /home/claude/systeme-farm-tiktok/moteur/laverie.py x 20 --planche v10.png` (avec un `drive.npz` factice).

## Bloquants de Nora (contrôle 9)
1. **Assis du hero et du bonnet noir** : les jambes sont redessinées en deux temps.
   - Les tibias et les baskets passent derrière, avant le buste.
   - Les cuisses sont dessinées après le buste. Elles sortent de sous le bas du blouson et sont posées sur l'assise bleue.
   - Le dessus des cuisses est éclairé par le néon : il est plus clair que les tibias, donc on les lit.
   - Le genou est le bout arrondi de la cuisse, sans contour. Il déborde du bord avant de l'assise. Il n'y a plus de disque sous le banc.
   - Les tibias sont verticaux, les pieds à plat, un peu devant le banc. Rien ne traverse le banc. Vérifié à 3x sur les trois assis.
2. **Bonnet noir** : même construction que le hero.
3. **Casquette beige** : la jambe croisée est abandonnée. Il a les deux pieds à plat et les mains posées sur les genoux.
4. **Pastille** : le libellé « Artiste – Titre » est gardé (c'est un emplacement voulu). « PARIS · 02:14 » est maintenant DANS la pastille blanche, en encre foncée : il est lisible sur tous les plans, même sur les néons (copie locale de `caption`).
5. **Clope** : le panneau d'interdiction reste, donc personne ne fume à l'intérieur. Le fumeur au bonnet bleu est DEHORS, sous le lampadaire.
   - Il est plus grand et moins voilé par la vitre.
   - Sa braise est orange et lumineuse, avec un filet de fumée qui monte.
   - On le voit en W (à droite du pote au vocal, qui a été décalé pour ne plus le cacher), en F et en R.

## Gênants
- **Virgule des baskets** : supprimée (copies locales de `sneaker` et `sneaker_side`, avec deux petits lacets à la place).
- **Aplat d'épaule à bord horizontal** : le modelé latéral passe maintenant sur le buste et les bras d'un seul tenant, après les manches. Le bord net a disparu.
- **Liserés le long des tibias du hero** : la bande du survêt n'est plus dessinée sur les tibias.
- **Sol** : allégé (Jade). La chaussette, le ticket et la feuille sont retirés. Il reste le seau et la serpillière (près du « sol glissant »), deux pièces et des peluches.

## Jade : l'ouverture
- 0 à 0,5 s : gros plan sur le visage du hero, bien éclairé. Le néon grésille et il ouvre les yeux vers le plafond.
- 0,5 à 1 s : coupure. Il est dans le noir, éclairé par son téléphone, qui éclaire maintenant plus fort son visage.
- 1,1 s : flash au rallumage.
- Ensuite, la caméra recule et on voit que les autres réagissent :
  - le pote qui scrolle a la tête levée ;
  - le casquette beige regarde le plafond, sourcils levés, puis sourit ;
  - le hero sourit, puis referme les yeux.

## Ce qui reste
- En W, le pote qui scrolle est un peu coupé au bord gauche. En F, on voit un bout du banc et de l'épaule du casquette beige en bas à gauche.
- L'ouverture est calée sur le temps et pas sur le son : à vérifier avec le vrai `drive.npz`.
- Il reste un mince jour clair entre le bras gauche du hero et son torse (M, C). Il est discret.
