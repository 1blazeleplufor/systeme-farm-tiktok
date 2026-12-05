# Avis du créateur (Sami) : métro, tour 10 (v10.png, plans dans plans_v10/)

Seul fichier modifié : `moteur/metro.py` (surcharges locales ; persos.py, parking.py et solo.py ne sont pas touchés). J'ai vérifié chaque assis sur des découpes zoomées à 3x (W, M, C, R).

## Changements
- **Les deux assis passent de profil** (héros et bonnet rouge), tournés vers la voie, comme le siège. Buste, bassin, jambes et banc sont orientés dans le même sens. Les jambes sont décrites en mètres sur le vrai siège, puis projetées : dos contre le dossier, fesse posée sur la coque avec une ombre de contact, cuisse sur l'assise, genou juste au-delà du bord, pli au creux du genou, tibia presque vertical, mollet, cheville fine et pied à plat. Chaque jambe a un seul contour continu. La jambe du fond est décalée et plus sombre. Le bas de veste repose sur le bassin.
- **Héros** : tête de profil, yeux fermés, boucles, écouteur blanc. Le fil descend jusqu'au téléphone tenu à deux mains au-dessus des genoux, avec la lueur de l'écran sur le visage. Le gros plan C (ouverture) le montre de profil.
- **Bonnet rouge** : il tient le téléphone contre la joue, de l'oreille à la bouche, la main posée dessus et le coude devant. L'autre main est sur sa cuisse. La bande blanche en V sur le bras est supprimée.
- **Fumeurs de profil** : jambes redessinées avec un contour continu (fesse, cuisse, genou légèrement plié, mollet, cheville) et un ourlet. Les baskets sont 20 % plus petites. Le talon est sous la cheville.
- **Baskets** : aucune virgule ni barre oblique, de face comme de profil, sur toutes les paires. Il ne reste que la semelle et une couture droite.
- **Bras** : le liseré est limité au bras et la lumière est la même que sur le buste. Les bras de profil ne sont plus éclaircis.
- **Ombres des phares** : leurs bords sont adoucis (5 passes) et elles partent du point de contact au sol.
- **« PARIS · 02:14 »** : texte plus grand (46 au lieu de 30), sur une pastille sombre.

## Ce qui reste
- Le texte « Artiste – Titre » vient des variables ARTISTE et MORCEAU du pipeline, pas de metro.py : il faut le vrai titre au rendu.
- Les mains restent en boule (style maison). La tête de profil vient de persos.py : la vérifier en gros plan C.
- Points du contrôle 9 non traités : le bras tube sur la doudoune des fumeurs, les deux cigarettes à la même hauteur, l'affiche « LIVE » et « PORTE VERTE » en L, le banc flou du fond en C, la sacoche.
