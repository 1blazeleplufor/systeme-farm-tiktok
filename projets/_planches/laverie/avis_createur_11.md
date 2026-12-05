# Avis du créateur (Sami) — laverie v11

Planche : `v11.png`. Images par plan dans `plans_v11/` : W, M, L, C, R, F, l'ouverture (0s3, 0s8, 1s1, 1s8), `v11_verif_assis_3x.png` (les trois assis, mains comprises) et `v11_verif_fumeur_3x.png`.
Je n'ai modifié que `moteur/laverie.py`.
Commande : `cd /tmp/claude-0/rend/laverie && python3 /home/claude/systeme-farm-tiktok/moteur/laverie.py x 20 --planche v11.png` (avec un `drive.npz` factice).

## Ce qui a changé
- **Fumeur dehors (bloquant)** : la doudoune, les bras et le pantalon sont maintenant dans le même noir. J'ai supprimé le voile orange qui les teintait en brun. Il reste un liseré chaud fin, seulement sur le bord tourné vers la braise, et il s'efface vers les jambes. La braise éclaire un peu la main et le bas du visage, et un filet de fumée monte. Il est aussi moins flou que le reste du fond en F. Vérifié en W, en F et à 3x. On ne le voit pas en R.
- **Main et téléphone du héros** : remontés d'environ 45 px. Le genou ne les cache plus.
- **Hanche du héros** : la bande du bas de veste ne dépasse plus des cuisses. Le filet blanc du survêt s'arrête sous le bras.
- **Assis de gauche** : il tient vraiment son téléphone à deux mains. Les paumes sont sur les tranches, les doigts sur le dos, et la base des pouces remonte vers l'écran. Sa veste est passée du bleu marine à un noir à peine bleuté.
- **Cuisses** : ce ne sont plus des « capsules ». Les côtés sont presque droits et le genou est une courbe large et plate, avec une rotule à peine marquée. J'ai ajouté une ombre de contact douce sur le bord de l'assise.
- **Ouverture 0s8** : il n'y a plus d'aplat bleu. Le noir est moins dense autour du visage, qui reste lisible. La lumière du téléphone n'éclaire plus que le menton et la bouche.
- **Jade** : le héros est éclairé par le néon du plafond au-dessus de lui, à gauche. Le haut de son corps est un peu plus clair de ce côté, avec un liseré froid en haut et à gauche. Les objets au sol (panier, seau, chevalet, cabas, sac, chariots) ont une ombre de contact serrée.

## Ce qui reste
- Les bas de pantalon ont un bourrelet sombre au-dessus des baskets (il existait déjà avant la v11).
- Le genou reste un peu « coussin » en M. On peut encore l'affiner.
- Jade : les persos se ressemblent toujours (mêmes poses assises), et le plan large garde beaucoup de vide. Je n'ai pas touché ces points.
