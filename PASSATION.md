# PASSATION — Fabrique de clips « découverte musique » (Noë)

> **Nouveau Claude / nouvel utilisateur : lire `GUIDE_PASSATION_COMPLET.md` en premier** (il remplace et complète ce fichier).

## Le concept
Compte TikTok/Insta pour faire découvrir des sons (rap FR, ambiance de nuit). Animation **papier découpé** en vue subjective : la caméra est un 3e passager invisible à l'arrière d'un SUV premium (écran géant, éclairage d'ambiance rose/bleu), la nuit dans une ville (Rotterdam pour l'instant ; ensuite Miami, Las Vegas, LA, Paris La Défense).
- **Lui** (conducteur) : taper bas avec frange, pull zippé noir, montre argent, cigarette électronique (3 fois par vidéo), mains sur le volant.
- **Elle** (passagère) : brune au teint mat (style marocain), chignon haut travaillé avec mèches, pull en laine rose pâle, collier et petites créoles dorées.
- **Plans** (changement toutes les 16 mesures, panoramique rapide flouté) : intérieur de dos, vitre droite et vitre gauche (décors différents à chaque fois, vitre « cinéma » avec flou, bokeh, pluie fine, reflets), rétroviseur où on voit leurs deux visages qui chantent en lip-sync (clignements, regards, sourires, rires, chant les yeux fermés).
- 4 animations chacun, de dos, qui changent toutes les 8 mesures. Ambiance **chill** (mouvements doux) ou **hype**.
- Trafic : voitures devant (feux LED), voitures en face (phares éblouissants), voitures qui doublent aux vitres.
- Titre du son en haut, fondu au noir à la fin. Extrait de **50 à 65 s** qui commence sur un début de phrase (sur une mesure) et finit sur une pause.

## Ce que Noë donne pour une nouvelle vidéo
Uniquement : **la musique** (fichier), **l'ambiance** (chill/hype) et **la ville**. Claude choisit seul les lieux de la ville à montrer par les vitres.

## Où sont les fichiers (PC Windows de Noë)
- `C:\\Users\\1blaze\\Videos\\slimes\\systeme\\` : le système à jour (`pipeline.py`, `calage_tiktok.py`, `moteur\\*.py`, docs).
- `C:\\Users\\1blaze\\Videos\\slimes\\versions\\v1_rotterdam_valide\\` : la version figée et validée.
- `C:\\Users\\1blaze\\Videos\\slimes\\sortie\\` : les vidéos finies.
- Les sessions Claude ne partagent pas leurs fichiers : **dans un nouveau chat, commencer par rapatrier `Videos\\slimes\\systeme` depuis le PC** (accès au dossier Videos via l'appli Claude desktop).

## Démarrer dans un nouveau chat
1. Demander l'accès à `~/Videos`, copier `slimes\\systeme` dans l'espace de travail (pipeline.py, calage_tiktok.py, moteur/*.py).
2. Installer : `pip install --break-system-packages pycairo librosa soundfile demucs` (ffmpeg est déjà là).
3. `python pipeline.py nouveau <nom> --musique <fichier> --artiste "..." --morceau "..." --ambiance chill --ville rotterdam`
4. `python pipeline.py tout <nom>` : chaque étape se contrôle, s'arrête au premier défaut, et écrit `projets/<nom>/rapport.json`.
5. Regarder `planche.png`, livrer la vidéo dans `Videos\\slimes\\sortie`, puis **relire les fichiers sur le PC et comparer les md5** avant de dire que c'est prêt (le dépôt peut envoyer une ancienne version si on n'attend pas quelques secondes).
6. Publication : voir « Publier sur TikTok » dans `COMMENT_CA_MARCHE.md` (le son de TikTok est un extrait imposé d'1 min : on recale la vidéo dessus avec `calage_tiktok.py` + `pipeline.py tiktok`).

## Règles et préférences de Noë
- Parler en français, réponses courtes et directes.
- Ne jamais dire « c'est prêt » sans avoir vérifié le fichier sur son PC.
- Le rendu se fait sur le serveur de Claude (rapide, quasi gratuit) ; son PC sert au stockage et à la livraison. Il ne peut pas lancer de commandes lui-même sur demande de Claude : Claude n'a pas de terminal sur le PC, seulement lecture/écriture de fichiers et vue de l'écran.
- TikTok : Noë choisit le fichier dans la fenêtre d'import (outil Chrome limité à 3,8 Mo). Claude met le son, la description et publie quand Noë l'a demandé.
- Style validé : chic mais pas street/ghetto, pas « gommette » (décors fondus dans la nuit), pas de perspective bancale.

## Mises à jour du 2026-12-01
- Ville **los_angeles** créée (`moteur/los_angeles.py`, caption « LOS ANGELES »).
- Intérieur : lumière des lampadaires/phares qui balaie l'habitacle, têtes qui se tournent vers la vitre, travelling lent sur chaque plan ; plans intérieur plus courts, vitres plus longues (cycle I S M L).
- Découpe : le refrain doit tenir en entier dans l'extrait (`trouver_refrains` dans `pipeline.py`). Si la voix est continue (PNL), seuil de pause assoupli automatiquement.
- Ces modifs ne sont QUE dans l'espace de travail de Claude tant qu'elles ne sont pas recopiées sur le PC (`Videos\\slimes\\systeme`).
- Vidéo « PNL – Menace » (Rotterdam, chill) : extrait calé sur le son TikTok à 1:50.63 ; description « PNL – Menace 🌙 Rotterdam, 2h du mat' ».
- Description TikTok : simple, ne pas parler d'« elle ».
- Looks variables : à chaque projet, coupes et couleurs tirées au sort à partir du nom (1 fois sur 4 le look classique ci-dessus). Lui : taper / buzz / boucles, haut noir, marine, kaki, bordeaux, gris ou crème. Elle : chignon / queue de cheval / cheveux longs, brun, noir ou châtain, pull rose, crème, ciel, sauge, lilas ou camel. Forcer un look : `"look_seed"` dans projet.json, ou variable LOOK='{"grl_hair":"longs"}'. Le look tiré s'affiche dans le rapport de l'étape plan.

## Publication 100 % autonome (validé le 2026-12-01 avec « PNL – Uranus »)
Noë donne seulement la ville et le son (mp3 dans `Music\\titkok son`). Claude fait tout :
1. `nouveau` + `analyse`.
2. Calage AVANT rendu : dans TikTok Studio (outil Claude in Chrome), importer une vidéo vide (`ffmpeg -f lavfi -i color=...`, fichier dans /home/claude), ouvrir **Sons**, chercher « <titre> PNL », ajouter ; lire le canvas de la piste (alpha par colonne, 1875 colonnes = 60 s) en JS, corréler avec l'enveloppe crête du mp3 → début de l'extrait TikTok.
3. `python pipeline.py tiktok <nom> <début>` : rendu + `<nom>_tiktok.mp4` (720p, < 3,7 Mo, 2 passes) — l'import Chrome est limité à 3,8 Mo.
4. Copier `/home/claude/<nom>_tiktok.mp4`, l'importer (file_upload sur l'input caché), **Sons** → ajouter le son officiel → Enregistrer, description, **Publier**. (L'aperçu affiche « Son original » : normal.)
5. Livrer la version HD dans `Videos\\slimes\\sortie`, vérifier md5.
- Nom du compte TikTok : « 2h14 🌃 » → on garde toujours 02:14 / « 2h14 » dans la description.
- Le refrain n'est pas garanti : l'extrait TikTok est imposé (choix validé par Noë : toujours le son officiel).
- Profils variés (maghrébine, asiatique, métisse, africaine, européenne ; idem pour lui) tirés au sort par vidéo.

## Danse selon la musique (2026-12-01)
`cut.py` choisit un style de danse à partir du tempo et de l'énergie des basses (forçable avec DANSE=...) :
- calme (lent, peu de basses) : petits mouvements, balancement lent ;
- chill : comme avant ;
- dansant (≥ 118 bpm + basses fortes, ou ambiance hype) : gros balancement, épaules qui rebondissent, bras en l'air ;
- rapide (≥ 128 bpm) : hochements secs à chaque temps.
Le style s'affiche dans le rapport de l'étape plan.

## Descriptions TikTok
« Artiste – Titre <emoji> Ville, 2h14 #artiste #titre #raplenuit #rapfr #nightdrive » + mention @ du compte officiel de l'artiste (choisi dans la liste de suggestions TikTok, compte certifié) quand il existe. Ne jamais parler d'« elle ».
Si le son n'existe pas dans la bibliothèque TikTok (ex. Tchiki Tchiki) : publier avec le son de la vidéo (extrait avec refrain entier).

## Session du 2026-12-01 au soir — état à la pause
Publiées : Menace, Je t'haine (LA), Uranus (Rotterdam), Déstabilisé (LA), Elle (LA), Hasta la vista (Miami).
À finir (projets créés, calages TikTok déjà trouvés) :
- possede (Rotterdam) : `python pipeline.py tiktok possede 116.43` — son « Possédé » 1er résultat
- life (Miami) : `tiktok life 42.06` — son « Life » 01:00 (2e résultat)
- lettre (Paris) : `tiktok lettre 43.03` — son « Lettre à une femme » 1er résultat
- laviequonmene (Las Vegas) : `tiktok laviequonmene 43.04` — 1er résultat
- tchikitchiki (Miami, hype) : pas dans la bibliothèque TikTok → `pipeline.py tout tchikitchiki`, publier avec le son de la vidéo
- (Hasta la vista : c'était la 2e version du son, début 0.36 s)
- VRAIE (Ninho, Las Vegas) : mp3 manquant
Les analyses (séparation de voix) de life / lettre / laviequonmene sont peut-être à relancer (`pipeline.py analyse <nom>`).
Villes disponibles : rotterdam, los_angeles, miami, paris, las_vegas (outils communs dans `moteur/decor_commun.py`).

## À faire (liste de Noë pour le 2026-12-02)
4h44 (Timar) · M'en aller (Club 29) · Love Story (Tiakola) · Hypnotisé (Bouss) · Jet Lag (Tiakola) · Merci (Bouss) · La Course (Bouss) · Distance (Djadja & Dinaz) · En vrai (Djadja) · Bir-Hakeim (Cherry Pie) · Peace and Love (Tif) · Celsius (PNL) · Total (Hvmanyy) · Après minuit (Bouss) · La Nocturne (Tiakola) · 452 · El Manolo (La Chine) — + VRAIE (Ninho) si le mp3 est ajouté.

## Prochaines étapes possibles
- Créer une nouvelle ville = écrire `moteur/<ville>.py` sur le modèle de `rotterdam.py` (décors de vitre + `ORDER`), et adapter la vue pare-brise (pont Erasmus dans `scene.py`/`pov.py`).
- Première vidéo publiée : « Bouss – Pas de rôle », Rotterdam, chill, extrait 1:54.55–2:52.38 (calé sur le son TikTok), le 2026-12-01.

## Journal — 2026-12-02
- Circulation (pov.py) : plus aucune voiture qui surgit ou disparaît devant nous (sortie par le bord de l'écran ou fondu au loin). Les vidéos déjà publiées ne sont pas refaites (choix de Noë).
- Nouvelle ville `casablanca` (DE JOUR, --heure 15:36) : Corniche, mosquée Hassan II, Twin Center + tramway, boulevard Art déco. Les villes de jour posent `JOUR = True` (pas de pluie/bokeh, lumière de soleil dans l'habitacle).
- Paris v2 : monuments entiers dans les vitres (tour Eiffel avec phare et scintillement, Arc de Triomphe + illuminations rouges, pyramide du Louvre, Seine + pont Alexandre III), Sacré-Cœur au loin.
- Titre trop long : la police se réduit pour tenir dans le cadre.
- `look` dans projet.json : impose un look (ex. {"grl_hair":"chignon"}).
- PNL – Le monde ou rien : pas de son officiel dans la bibliothèque TikTok → son du mp3 (offset `-`).
- Décors v2 (Miami, Las Vegas, Los Angeles, Casablanca) : un monument entier par vitre, comme Paris v2 et Rotterdam (inchangé). Las Vegas : ORDER = welcome, fontaines, luxor, sphere.

## Journal 2026-12-02 (soir) — scénarios hors voiture
- **Règle** : on garde **2h14** affiché sur tous les posts ; seul le **scénario** change. Ne jamais toucher aux posts déjà en brouillon.
- **Nouveau paramètre** `--scenario` dans `pipeline.py nouveau` : `voiture` (défaut, moteur cut.py), `parking`, `bus`. La ville (`--ville`) sert alors juste d'étiquette « PARIS · 02:14 ».
  - `parking` (moteur/parking.py) : potes dehors la nuit sur un parking de cité, un gars au milieu (sweat crème) écoute la musique dans ses écouteurs filaires, yeux mi-clos, lueur violette qui pulse sur les basses ; potes qui parlent/rient/vapotent/sont sur leur téléphone ; 6 plans (large, moyen, gros plan, groupe gauche/droite, buste), parallaxe + flou d'arrière-plan.
  - `bus` (moteur/bus.py) : Noctilien N14, il rentre du taff (gilet orange, sac sur les genoux), tête contre la vitre ; tout le reste est en **accéléré** (passagers qui montent/descendent, lumières de la ville) ; plans : allée, moyen, gros plan, reflet dans la vitre, bus vu de la rue.
- **Immeubles de la route (vue pare-brise)** refaits en volume (pov.py `draw_block_3d`) : façade + pignon, étages, fenêtres en perspective, vitrines + stores, corniches, cheminées, enseignes, brume de profondeur. Toutes les villes de nuit en profitent (Casablanca garde son propre dessin de jour).
- **Son TikTok en montage** (cas Lagui – Roulette russe) : si `calage_canvas.py` donne < 0,8 avec deux positions concurrentes, tester le calage par morceaux (fenêtres de 150 colonnes) : on a trouvé morceau 65,15–88,15 s puis 96,83–133,83 s. On recoupe le mp3 pareil (ffmpeg atrim+concat) et on cale au début du montage.
- Idées de scénarios proposées : toit d'une tour, quai de métro désert, laverie automatique, snack ouvert la nuit, balcon de cité.

## Journal 2026-12-11 — bus de nuit, décor v1 (VALIDÉ par Noë le 11 déc., 21h22)
- État avant : `moteur/bus.py` = version du 2 déc. (391 lignes, persos de parking.py, décor simple), jamais retravaillée ni utilisée dans un projet. Pas touchée.
- Nouveau `moteur/bus_decor.py` : décor seul, en vraie 3D (caméra lacet/tangage, découpe au plan proche) : coque, rampes LED + halo, gorge avec cadres d'affichage, sièges tissu à confettis + poignées, barres jaunes + boutons arrêt, porte du milieu (voyants, seuil jaune, zone UFR), plate-forme moteur, banquette du fond, écran suspendu (N14 · VAL-FLEURI · 02:14, noms fictifs, texte projeté en perspective), rue qui défile derrière les vitres (façades, commerces, lampadaires, voitures, flou de bougé), lunette arrière, balayage des lampadaires, grain papier.
- Planche : `python moteur/bus_decor.py --planche sortie.png [t]` (plans W M C D R S). Pas encore de persos : à brancher après validation du décor.
- Persos v1 (VALIDÉ par Noë le 12 déc., 0h57) : `moteur/bus_persos.py` (importe bus_decor + laverie.seated_at sans les modifier). Héros assis côté vitre, rangée 3.2 ;
  plans M et C de face, caméra « dans » la rangée de devant (rangées masquées par B.SHOT_HIDE). Pas encore d'autres passagers.
  Planche : `python moteur/bus_persos.py x.mp4 20 --planche out.png [t]` (dossier avec drive.npz).
