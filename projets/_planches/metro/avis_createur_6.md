# Avis du créateur (Sami) — métro, tour 6 (v6.png, plans dans plans_v6/)

Commande de rendu (depuis un dossier qui contient drive.npz) :
`python3 /home/claude/systeme-farm-tiktok/moteur/metro.py x.mp4 20 --planche projets/_planches/metro/v6.png`
(les plans sortent dans `v6_plans/`, renommé en `plans_v6/`). Seul fichier modifié : `moteur/metro.py`.

## Retours de Noë

1. **Les jambes du gars assis traversent le banc (priorité métro)** → refait.
   - Nouvelle fonction locale `seated_bench` dans metro.py (persos.seated n'est plus utilisé ici).
   - Les jambes sont calculées avec la vraie géométrie 3D du siège coque : le siège regarde la voie, donc la cuisse part de la hanche,
     est posée SUR l'assise et va jusqu'au bord avant (genou au bord), le tibia descend à la verticale, le pied est à plat au sol, pointe vers la voie.
     Le buste reste tourné vers nous (on garde le visage et les écouteurs).
   - Les deux assis (hero et pote au bonnet rouge) sont reculés contre le dossier (x = -5,80 au lieu de -5,62) pour que la cuisse ait la bonne longueur.
   - Vérifié zoomé à 3x dans W, M et C : rien ne traverse le siège, genou au bord, tibia vertical, pied à plat.
   - Cadrages W, M et C recentrés (le hero a bougé un peu vers le mur).
   - Note : la cuisse est vue de côté et pas « en raccourci », parce que le siège est le long du mur, vu en enfilade par la caméra. C'est le seul placement physiquement juste.
2. **Lumière et ombres cohérentes (néons du quai, téléphone)** :
   - Liseré des persos inversé pour suivre les vraies sources : à gauche lueur chaude des affiches du mur (derrière le banc), à droite le néon froid de la voûte et les phares de la rame.
   - Ombre douce sous l'assise et sous les pieds des assis (néons au-dessus, donc ombre presque à la verticale).
   - Dessus des cuisses légèrement éclairé par le néon, dessous dans l'ombre.
   - Le téléphone du hero éclaire toujours sa main et son visage (halo bleu).
3. **Anneau au coude** → corrigé sur tous les persos du métro (copie locale `person_m` de persos.person) :
   - plus de cercle de contour dessiné au coude (le contour de la manche s'arrête là où le haut du bras et l'avant-bras se rejoignent) ;
   - l'avant-bras devant le buste reçoit le même liseré que le haut du bras (avant il n'en avait pas, d'où l'écart lumineux) ; liseré un peu moins fort (1,0 au lieu de 1,3).
4. **Ambiance chill** : le pote en survêt et casquette beige (plans R et F) fume maintenant une clope en discutant avec son pote. Le hero a toujours ses écouteurs, le pote au bonnet rouge est au téléphone.
5. **Variété des persos** : pas de nouvelle variante ajoutée (le cast était déjà varié : doudoune, coupe-vent, sweat, survêt, bonnets, casquette).

## Défauts connus de LE_PLATEAU.md (vérifiés par moi, la planche n'a jamais eu de contrôle indépendant)
- Objets qui transpercent les mains : non (téléphone du hero tenu, doigts par-dessus ; clope sous les doigts ; téléphone à l'oreille derrière la main).
- Jambes trop longues : non (cuisse ~0,4 m, tibia ~0,45 m). Jambes à travers le siège : non.
- Têtes de profil trop grosses : non. Persos collés : non.
- Coudes vers l'intérieur : non. Écran de téléphone dans le mauvais sens : non (dos vers nous).
- Perspective fausse : non (jambes assises dans la même projection que le décor). Éléments flottants : non.
- Textes illisibles : le panneau voyageurs est coupé en haut de M (décoratif). Logos : aucun. Capuche portée : aucune (capuches rabattues dans le dos seulement).
- Doublons de lumière : non. Zones vides : le bas de l'image (sol), réservé à l'interface TikTok.
- Aucune parole ni sous-titre à l'écran (seuls restent le bandeau du son « Artiste – Titre » et « PARIS · 02:14 », communs à tous les décors).

## Reste à faire
- Contrôle indépendant Nora + Jade (jamais fait sur le métro).
- Dans M, le pote fumeur est un peu petit au fond et sa clope peu visible ; dans C le pote au bonnet rouge est coupé au bord droit (déjà le cas avant).
- Le bas de l'image reste du sol vide (choix gardé pour l'interface TikTok).
