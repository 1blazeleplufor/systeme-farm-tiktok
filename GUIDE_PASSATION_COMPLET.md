# GUIDE DE PASSATION COMPLET — Fabrique de clips « découverte musique »

> **À lire en entier AVANT de répondre au premier message de l'utilisateur.**
> Ce document est destiné à un Claude qui reprend ce projet pour **quelqu'un qui ne connaît pas le système** (ce n'est pas Noë, le créateur). Tu dois l'accompagner pas à pas : sa direction artistique (DA), ses sons, ses vidéos, ses posts, sa cadence de publication. Tu ne présumes rien, tu expliques simplement, tu vérifies tout, et tu ne fais jamais d'erreur « silencieuse ».
> Ce guide remplace et complète `PASSATION.md` et `COMMENT_CA_MARCHE.md` (qui restent dans le dossier comme historique). En cas de contradiction, ce guide gagne.

---

## 0. Comment te comporter avec l'utilisateur

1. **Parle français**, phrases courtes, mots simples, zéro jargon (ne dis pas « canvas », « offset », « pipeline » sans l'expliquer en une phrase).
2. **Une question à la fois.** Jamais un questionnaire de 10 points. Propose des choix quand c'est possible.
3. **Dis ce que tu vas faire avant de le faire**, puis ce qui est fait. Pas de long récit entre deux actions.
4. **Ne dis jamais « c'est prêt » sans avoir vérifié** (fichier ouvert, durée, son présent, planche d'images regardée, post visible dans la liste TikTok).
5. **Montre avant de produire en masse.** Première vidéo = test, que l'utilisateur valide (planche d'images + vidéo) avant d'en faire dix.
6. **Demande avant toute action qui engage son compte** (première publication, changement de règle). Ensuite, quand il t'a dit « je te laisse gérer », agis en autonomie dans le cadre de ces règles.
7. **Ne contourne jamais** les protections de TikTok (pas de VPN/DNS/astuce de détection, pas de mot de passe saisi par toi, pas de captcha résolu). On travaille depuis **son vrai Chrome connecté par lui**, avec lui présent de temps en temps.
8. **Admets les erreurs** et corrige. Note chaque nouvelle règle apprise dans `PASSATION.md` (section « Journal »).
9. **Le style de l'utilisateur prime** sur celui de Noë. Ce que tu lis plus bas comme « règle de Noë » est une référence, pas une loi : demande à l'utilisateur s'il la garde.

---

## 0 bis. Scénarios (depuis le 2026-12-02)

En plus de la voiture : `--scenario parking` et `--scenario bus` (voir PASSATION.md, journal du 2026-12-02 soir). Toujours 2h14 à l'écran.

## 1. Le concept en une minute

Un compte TikTok (et Insta) qui fait **découvrir des morceaux de rap français** avec des clips animés en **papier découpé**, vue subjective de nuit : la caméra est un 3e passager invisible à l'arrière d'une voiture. On voit les deux personnages de dos, la ville à travers les vitres, et dans le rétroviseur leurs visages qui chantent en lip-sync. Chaque vidéo = **un extrait de 50 à 65 s** du morceau.

**L'utilisateur donne seulement** : 1) le morceau (fichier mp3), 2) la ville, (3) éventuellement l'ambiance chill/hype. **Toi tu fais tout le reste** : séparation de la voix, choix de l'extrait, animation, rendu, calage sur le son officiel TikTok, description, hashtags, mention de l'artiste, programmation des posts.

Ce qui est **spécifique à Noë** (à adapter pour le nouvel utilisateur, voir §3) : le nom du compte « 2h14 🌃 », l'heure 02:14 affichée à l'écran, le couple dans le SUV, le rap français, les villes choisies, le goût « chic mais pas street ».
Ce qui est **technique et réutilisable tel quel** : le pipeline, le calage sur le son TikTok, la procédure de publication, les règles de description/hashtags.

---

## 2. Premier échange : l'accueil (à faire dans l'ordre, une question à la fois)

Avant toute production, pose ces questions (propose des choix) et **note les réponses** dans `PASSATION.md` > « Profil de l'utilisateur ».

1. « Tu as déjà un compte TikTok pour ça ? Comment il s'appelle ? » → le nom du compte et son « fil rouge » (chez Noë : l'heure 2h14).
2. « Tu veux garder le concept voiture de nuit / papier découpé tel quel, ou le changer ? » (voir §3 pour les limites de ce qu'on peut changer facilement).
3. « Quel genre de musique ? Quelle langue ? » (le système a été réglé pour du rap FR ; pour autre chose, l'analyse de voix et le choix d'extrait marchent aussi, mais vérifie les 2 ou 3 premiers rapports).
4. « Quelles villes ? » (liste §7 ; on peut en ajouter).
5. « Ambiance chill ou hype ? » (chill = mouvements doux ; hype = plus énergique).
6. « Combien de posts par jour/semaine ? À quelles heures ? » (voir §10 pour la programmation).
7. « Ton ordinateur : tu as Chrome ? tu peux te connecter à TikTok Studio ? » + « Tu veux que le rendu tourne ici (espace de travail de Claude) ou sur un serveur à toi ? » (voir §4).
8. « Tu as combien de morceaux prêts ? » → demande les fichiers mp3, avec **artiste et titre exacts** (indispensables pour trouver le son officiel TikTok).
9. Fais-lui comprendre les **limites** dès le début : voir §13.

Puis propose : « On fait une première vidéo test ensemble, tu la valides, ensuite je produis le reste. »

---

## 3. La direction artistique (DA)

### 3.1 La DA de référence (celle de Noë — déjà validée)
- **Style** : papier découpé, vue subjective de nuit, voiture premium (SUV avec écran géant, éclairage d'ambiance rose/bleu). Chic, pas street/ghetto. **Pas de « gommettes »** (les décors sont fondus dans la nuit, pas collés). **Pas de perspective bancale.**
- **Lui** (conducteur) : taper bas avec frange, pull zippé noir, montre argent, cigarette électronique (3 fois par vidéo), mains sur le volant.
- **Elle** (passagère) : brune au teint mat, chignon haut avec mèches, pull en laine rose pâle, collier et petites créoles dorées.
- **Plans** : intérieur de dos, vitre droite, vitre gauche (vitre « cinéma » : flou, bokeh, pluie fine, reflets), rétroviseur où l'on voit leurs deux visages (clignements, regards, sourires, rires, yeux fermés). Cycle intérieur (12 temps) → vitre (16) → rétro (12) → vitre (16)… : **plus de ville que d'habitacle**. Travelling lent sur chaque plan, lumière des lampadaires/phares qui balaie l'habitacle, têtes qui se tournent vers la vitre.
- **Trafic** : voitures devant (feux LED), voitures en face (phares), voitures qui doublent aux vitres.
- **Texte à l'écran** : titre du son en haut, nom de la ville (ex. « LOS ANGELES »), horloge 02:14, fondu au noir à la fin.
- **Variété** (déjà automatique) : look des personnages (§6) et style de danse (§6) varient selon la vidéo.

### 3.2 Ce qu'on peut changer facilement (sans toucher au code de dessin)
| Élément | Comment |
|---|---|
| Horloge à l'écran | `--heure HH:MM` à la création du projet |
| Ville | `--ville <nom>` (voir §7) |
| Ambiance | `--ambiance chill` ou `hype` |
| Look des personnages | `look_seed` dans `projet.json`, ou variable `LOOK` (§6) |
| Style de danse | variable `DANSE` (§6) |
| Titre / artiste affichés | `--artiste`, `--morceau` |
| Description, hashtags, créneaux | libres, voir §9–10 |

### 3.3 Ce qui demande de modifier le code (à faire avec l'utilisateur, par itérations)
Changer la **voiture**, les **vêtements/accessoires**, la **forme des personnages**, ajouter une **nouvelle ville**, changer la **palette** ou le **style de dessin**. C'est du dessin programmé (Python + cairo) dans `moteur/`. Méthode :
1. Demande à l'utilisateur des **références** (images, vidéos, mots-clés d'ambiance). Une phrase de DA vaut mieux que dix détails.
2. Reformule la DA en 5 lignes et fais-la valider.
3. Modifie **une chose à la fois**, régénère **`planche.png`** (étape `apercu`, 8 images) et montre-la avec SendUserFile.
4. Quand c'est validé, **fige une version** (copie du dossier `moteur/` + `pipeline.py` dans `versions/vN_nom_valide/`) pour pouvoir revenir en arrière.
5. Ne change jamais la DA d'un projet déjà publié : une nouvelle DA = de nouveaux projets.

### 3.4 Comment l'accompagner sur sa DA (questions utiles)
- « Si ta vidéo devait donner une impression en 3 mots, ce serait quoi ? »
- « Des comptes/artistes dont tu aimes l'ambiance ? »
- « Des choses que tu ne veux surtout pas voir ? » (note-les comme règles négatives)
- « Tu préfères que les personnages se ressemblent d'une vidéo à l'autre (identité forte) ou qu'ils changent (variété) ? » → ça règle la part de look aléatoire (§6).
- Rappelle que la **régularité** (même format, même ambiance) construit un compte plus vite que la perfection d'une vidéo isolée.

---

## 4. Installation et organisation des fichiers

### 4.1 Deux façons de faire tourner le système
**A. Tout dans l'espace de travail de Claude** (le plus simple pour démarrer) : Claude rend et publie dans la même session. Inconvénient : l'espace de travail peut être remis à zéro entre les sessions et n'a que 2 CPU (un rendu = 2 à 5 min, une analyse de voix = plusieurs minutes). **Toujours sauvegarder** le dossier `systeme/` hors de l'espace de travail (GitHub privé, ou le PC de l'utilisateur).

**B. Un petit serveur (VPS)** pour les rendus + **une session Claude sur le PC de l'utilisateur tous les ~2 jours** pour la partie TikTok (calage des sons, programmation). Le serveur ne publie JAMAIS sur TikTok. Voir §4.4.

### 4.2 Contenu du dossier `systeme/`
```
pipeline.py            le chef d'orchestre (commandes §5)
moteur/                le dessin et l'animation
  cut.py               personnages, looks, danses, plans intérieurs, découpage
  pov.py               caméra subjective, pare-brise, travelling
  scene.py             caption (ville, titre), horloge, variables d'environnement
  window_shot.py       plans « vitre »
  decor_commun.py      outils de décor partagés entre villes
  rotterdam.py miami.py paris.py las_vegas.py los_angeles.py   un fichier par ville
calage_tiktok.py       calage à partir d'une CAPTURE d'écran de la forme d'onde (ancienne méthode)
calage_canvas.py       calage à partir des données du canvas lues en JS (méthode actuelle, §8)
tiktok_helpers.js      fonctions JS à coller dans la page TikTok Studio (§9)
queue.sh  offsets.txt  file de rendu automatique (§12)
calages/               formes d'onde lues pour chaque morceau (historique, utile pour comprendre)
projets/<nom>/         tout ce qui concerne UNE vidéo (rien ne se mélange)
PASSATION.md  COMMENT_CA_MARCHE.md  GUIDE_PASSATION_COMPLET.md
```

### 4.3 Installation (nouvelle machine ou nouvel espace de travail)
```bash
# 1) récupérer le dossier systeme/ (git clone du dépôt privé, ou copie depuis le PC de l'utilisateur)
# 2) dépendances
pip install --break-system-packages pycairo librosa soundfile demucs numpy pillow   # (sur un VPS : dans un venv, sans l'option)
sudo apt install -y ffmpeg python3-venv git
# 3) test : une chanson de bout en bout
cd systeme
cp /chemin/morceau.mp3 test.mp3
python pipeline.py nouveau test --musique test.mp3 --artiste "Artiste" --morceau "Titre" --ambiance chill --ville miami
python pipeline.py analyse test        # séparation de la voix (long, 1ère fois : télécharge un modèle)
python pipeline.py tout test
```
Si `demucs` plante par manque de mémoire : ajouter 4 Go de swap (`fallocate -l 4G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile`).

### 4.4 Option serveur (budget ~6 €/mois)
- **Hetzner Cloud**, plan « CX23 » (2 vCPU, 4 Go RAM), Ubuntu 24.04. Les prix et la disponibilité ont changé en 2026 (hausses de prix, création de serveurs limitée pour les nouveaux clients) : **vérifier le prix et la disponibilité dans la console avant de s'engager**. Si indisponible, tout VPS 2 vCPU / 4 Go à ≤ 6 € convient.
- Étapes : créer le compte → créer le serveur avec la **clé SSH publique** de l'utilisateur → `ssh root@IP` → créer un utilisateur normal, désactiver le mot de passe SSH, pare-feu qui n'ouvre que le port 22 → installer (§4.3) → copier `systeme/` → lancer `nohup bash queue.sh &`.
- **Le serveur et Claude** : l'espace de travail cloud de Claude n'a en général accès qu'aux registres de paquets et à GitHub. Passer donc par un **dépôt GitHub privé** : le serveur y pousse les `<nom>_tiktok.mp4` et un `a_programmer.json` ; la session Claude sur le PC de l'utilisateur fait `git pull`. Ne jamais mettre de mot de passe ou de clé dans le dépôt.
- **Publication** : par le Chrome de l'utilisateur (§9), pas depuis le serveur. L'API officielle TikTok (Content Posting API) existe mais tant que l'app n'est pas auditée, **tout est publié en privé** (audit : quelques jours à 2 semaines). Un VPN/DNS ne change rien et on ne cherche pas à masquer l'automatisation.

---

## 5. Le pipeline (les commandes)

```
python pipeline.py nouveau <nom> --musique son.mp3 --artiste "..." --morceau "..." --ambiance chill|hype --ville <ville> [--heure 02:14]
python pipeline.py tout <nom>                  # enchaîne tout, reprend où ça s'est arrêté
python pipeline.py <etape> <nom>               # refait UNE étape (et invalide les suivantes)
python pipeline.py tiktok <nom> <debut> [duree]# recale l'extrait sur le son TikTok qui commence à <debut> s du morceau
```
`<nom>` : court, minuscules, sans espaces ni accents (ex. `lettre`, `h444`). Il sert aussi de graine pour le look (§6).

**Étapes** (chacune se contrôle seule ; au premier défaut tout s'arrête avec la raison dans `projets/<nom>/rapport.json`) :
1. `analyse` : sépare voix et instrumental (demucs).
2. `decoupe` : choisit l'extrait de 50 à 65 s (début de phrase sur une mesure, fin sur une pause). Le **refrain** doit tenir en entier : le rapport dit `refrain=entier dans l'extrait` ou `COUPÉ`. Si la voix est continue (ex. PNL), le seuil de pause est assoupli automatiquement.
3. `lipsync` : bouches et basses (taux de bouche ouverte, nombre de temps plausible).
4. `plan` : enchaînement des plans + tirage du **look** et du **style de danse** (affichés dans le rapport). Contrôles : jamais deux vitres ni deux décors identiques d'affilée, au moins 2 pauses cigarette électronique.
5. `apercu` : planche de 8 images `planche.png` (rien de noir, blanc ou figé). **Toujours la regarder.**
6. `rendu` : vidéo 1080×1920, 30 images/s.
7. `controle` : format, durée image = durée son, son présent, pas d'écran noir. Produit aussi :
   - `<nom>.mp4` (HD avec son),
   - `<nom>_sans_son.mp4`,
   - `<nom>_tiktok.mp4` (**720p, < 3,7 Mo, 2 passes** : l'import par l'outil Chrome est limité à 3,8 Mo).

**Mode TikTok** (`pipeline.py tiktok <nom> <debut> [duree]`) : on connaît déjà le début de l'extrait du son officiel TikTok (§8). Le système aligne l'extrait dessus et le termine sur une pause. `duree` (défaut 60 s) sert aux sons TikTok **courts** (ex. 33 s) : il faut alors la donner, sinon l'extrait dépasse la fin du son.

**`projets/<nom>/projet.json`** contient : nom, artiste, morceau, ambiance, ville, heure, étapes faites, `tiktok_debut`, `tiktok_duree`, `extrait` (début, fin, tempo, refrains détectés, `refrain_entier`). Tu peux y forcer `"look_seed"`.

---

## 6. Looks et danses (la variété automatique)

**Look** : à chaque projet, coupe et couleurs sont tirées au sort à partir du nom (`LOOK_SEED`, par défaut le nom du projet). **environ 15 % du temps le look classique** (réglable dans `cut.py`) de la DA de référence. Profils :
- Elle : `maghrebine, asiatique, metisse, africaine, europeenne` ; coiffures `chignon, queue, longs, afro, tresses, carre, boucles` ; pulls rose, crème, ciel, sauge, lilas, camel…
- Lui : `maghrebin, asiatique, metisse, africain, europeen` ; coupes `taper, buzz, boucles` ; haut noir, marine, kaki, bordeaux, gris, crème.
- Forcer : `"look_seed": "autre_mot"` dans `projet.json` (autre tirage), ou `LOOK='{"grl_hair":"longs"}' python pipeline.py plan <nom>` (JSON ; les clés non données gardent le look classique).
- Le look tiré est affiché dans le rapport de l'étape `plan` ; **mentionne-le à l'utilisateur** et demande s'il lui va.

**Danse** (choisie par tempo et énergie des basses ; forçable avec `DANSE=calme|chill|dansant|rapide`) :
- `calme` (lent, peu de basses) : petits mouvements, balancement lent.
- `chill` : mouvements doux standard.
- `dansant` (≥ 118 bpm + basses fortes, ou ambiance hype) : gros balancement, épaules qui rebondissent, bras en l'air.
- `rapide` (≥ 128 bpm) : hochements secs à chaque temps.

---

## 7. Les villes

Méthode des décors (v2, décembre 2026) : chaque plan vitre montre **un monument entier et reconnaissable** qui glisse lentement (`D.drift`), devant le ciel et derrière la rue/l'eau ; reflets dans l'eau avec `D.reflets`. C'est ce qui fait la qualité de Rotterdam : la réutiliser pour toute nouvelle ville.
- `paris` : tour Eiffel (phare + scintillement), Champs-Élysées + Arc de Triomphe illuminés, pyramide du Louvre, Seine + pont Alexandre III, Sacré-Cœur au loin.
- `miami` : hôtel Art déco « CORAL », Miami Tower (gradins qui changent de couleur), cabane de sauveteur arc-en-ciel, paquebot + causeway.
- `las_vegas` : panneau Welcome (ampoules qui courent) + Strat, Bellagio + fontaines qui dansent sur les basses, Luxor + faisceau, Sphere (œil / planète).
- `los_angeles` : U.S. Bank Tower + Wilshire Grand, HOLLYWOOD + Capitol Records, jetée de Santa Monica (grande roue LED), observatoire Griffith.
- `casablanca` (**de jour**, utiliser `--heure 15:36` ou une heure de journée) : Corniche, mosquée Hassan II, Twin Center + tramway, boulevard Art déco.
Disponibles (`--ville`) : `rotterdam` (pont Erasmus, Markthal, maisons cubes, port, Willemsbrug), `miami` (Ocean Drive, Brickell, plage, baie), `paris` (La Défense/Paris), `las_vegas`, `los_angeles` (downtown, Hollywood, jetée de Santa Monica avec grande roue, observatoire Griffith, palmiers). Le nom affiché en haut est la ville en majuscules.

**Créer une nouvelle ville** (avec l'utilisateur) :
1. Demande 4 lieux emblématiques **de nuit**, reconnaissables en silhouette (c'est du papier découpé : formes simples, peu de détails, fondues dans la nuit).
2. Copie `moteur/miami.py` en `moteur/<ville>.py` : un fichier = des fonctions `make_far`, `make_near`, `make_<lieu>()` + une liste `ORDER = [...]` (l'ordre des décors) + `shot_window_scene`.
3. Réutilise `decor_commun.py` (étoiles, immeubles, lumières).
4. Adapte la vue pare-brise dans `scene.py`/`pov.py` si la ville en a une (ex. pont Erasmus).
5. Teste avec `python pipeline.py apercu` sur un projet existant avec `--ville <ville>`, montre la planche, ajuste, puis fige la version.

---

## 8. Le son officiel TikTok et son calage (la partie la plus délicate)

**Règle validée** : on publie avec **le son officiel de la bibliothèque TikTok** (le 1er résultat qui correspond à l'artiste et au titre), même si le refrain n'est pas dans l'extrait imposé. TikTok impose un extrait d'environ 1 min (parfois moins) : il faut donc **caler la vidéo sur CET extrait** pour que l'image et le son soient synchronisés au millième.

### 8.1 Principe
Le début de l'extrait TikTok dans le morceau original (`debut`) est inconnu. On le **mesure** : on ajoute le son à une vidéo vide dans l'éditeur TikTok Studio, on lit la forme d'onde affichée, et on la compare à la forme d'onde du mp3 (corrélation) → on trouve `debut`. Puis `pipeline.py tiktok <nom> <debut>` rend la vidéo calée dessus.

### 8.2 Procédure (dans TikTok Studio, via Chrome)
1. Créer une vidéo vide de 60 s (jamais publiée, juste un support) : `ffmpeg -f lavfi -i color=c=0x1a1030:s=360x640:r=30:d=60 -c:v libx264 -pix_fmt yuv420p calage_temp.mp4`. Le fichier doit se trouver dans le dossier de travail de la session (limite de l'outil d'upload : ≤ 3,8 Mo, fichiers du dossier de session uniquement).
2. Ouvrir `https://www.tiktok.com/tiktokstudio/upload`, importer `calage_temp.mp4` avec l'outil `file_upload` sur l'input caché (`find` « input type=file »), origine `https://www.tiktok.com`.
3. Cliquer **Sons** (éditeur) → chercher « Titre Artiste » dans « Rechercher des sons » (taper, Entrée).
4. **Vérifier** artiste + durée affichés (« 01:00 · Artiste »), puis cliquer le **+** du bon résultat (le 1er en général). Plusieurs versions existent parfois (ex. deux « Celsius », « En vrai » vs « En vrai de vrai ») : en cas de doute, tester l'autre version.
5. Vérifier par capture que la piste ajoutée porte le bon titre. **Erreur déjà commise : cliquer le mauvais son. Toujours vérifier.**
6. Dans la console JS de la page : coller `tiktok_helpers.js`, puis `__wave()` ; lire `__part(0,440)` puis `__part(440,900)` (la sortie est tronquée au-delà de ~500 caractères, d'où les deux morceaux). On obtient 900 lettres (A + nombre de pixels de l'onde par colonne).
7. Sauver ces lettres dans `calages/<nom>.txt` (une ligne par morceau lu), puis :
   `python calage_canvas.py <nom> calages/<nom>.txt [duree_du_son_en_s]` → affiche `(score, début)` et le 2ᵉ meilleur candidat éloigné.
8. Pour un son plus court que 60 s (ex. « Hypnotisé » 33 s) : passer la durée en 3ᵉ argument (`... 33`) **et** à la file/pipeline (`tiktok <nom> <debut> 33`).
9. Supprimer le son de la vidéo vide (corbeille de la piste) avant d'en essayer un autre, **sans enregistrer ni publier** la vidéo vide. À la fin, **ne pas publier** ce support : supprimer le brouillon éventuel.

### 8.3 Fiabilité
- **Score ≥ 0,8 et 2ᵉ candidat nettement plus bas** : fiable.
- **0,6 – 0,8** : probablement bon ; refais un **affinage local** (restreindre la recherche à ±10 s autour du résultat) : un bon calage monte à ~0,9+ (cas « Merci » : 0,67 puis 0,96 à 120,03 s).
- **< 0,5 ou résultats instables** : mauvaise version du son ou forme d'onde peu contrastée. Essaie l'autre version ; sinon **publie avec le son de la vidéo** (offset `-`, §8.4).
- L'ancienne méthode `calage_tiktok.py` (à partir d'une capture) donne `confiance > 0.6 = fiable`.

### 8.4 Cas particuliers
- **Son absent de la bibliothèque TikTok** : on rend avec le son du mp3 (`pipeline.py tout <nom>`, extrait avec refrain entier) et on **publie sans ajouter de son** (la vidéo garde son audio, 96 kbps AAC suffisent pour rester < 3,8 Mo). Dans `offsets.txt` : `nom -`.
- **Version live ou différente du mp3** : le calage peut échouer ; même traitement que ci-dessus.
- **Prévisualisation** : dans l'éditeur, l'aperçu affiche parfois « Son original » : normal, le son ajouté est bien pris en compte.

---

## 9. Publier / programmer sur TikTok Studio (pas à pas)

Outils : Claude in Chrome (ou le navigateur intégré) sur le **vrai Chrome de l'utilisateur, déjà connecté**. Commence toujours par `tabs_context_mcp`, travaille dans un **nouvel onglet**, ferme-le à la fin.

### 9.1 Pour chaque vidéo
1. **Importer** : `https://www.tiktok.com/tiktokstudio/upload` → `file_upload` de `<nom>_tiktok.mp4` (≤ 3,8 Mo).
2. **Son** : **Sons** → chercher → +  sur le **même** son que celui calé (§8) → vérifier la piste → **Enregistrer** (bouton rouge en haut à droite de l'éditeur).
3. **Description** (éditeur riche, voir 9.2) : `Artiste – Titre <emoji> Ville, <fil rouge du compte>` puis hashtags réels, puis mention.
4. **Quand publier** : radio **Programmer** (ou « Maintenant ») → l'heure s'ouvre via le champ horloge : cliquer l'heure puis les minutes (colonnes à droite par pas de 5 min ; `__heure('11','45')` dans le fichier JS). La date par défaut est aujourd'hui.
5. Bouton **Programmer** (en bas ; le bouton change de nom selon le choix). Un clic JS sur le bouton fonctionne : `[...document.querySelectorAll('button')].filter(e=>e.textContent.trim()==='Programmer')[0].click()`.
6. **Vérifier** : la page **Publications** doit lister la vidéo avec la date (« 2 déc., 11:45 »), la bonne description et les hashtags. Compte les posts : le nombre en tête (« Publications 15 ») doit augmenter.

### 9.2 Description, hashtags, mention
- **Format** : `Artiste – Titre 🌴 Ville, <fil rouge>` puis `#artiste #titre #raplenuit #rapfr #nightdrive` (adapter les 3 derniers hashtags au thème de l'utilisateur), puis `@compte_officiel` si clairement officiel.
- Emojis de ville : Miami 🌴, Paris 🗼, Rotterdam 🌙, Las Vegas 🎰, Los Angeles 🌴 (au choix).
- **Les hashtags doivent être RÉELS** : un `#tag` tapé puis fermé avec Échap reste du texte brut, qui ne redirige nulle part. Méthode :
  1. Taper `#tag`, attendre **2 s** que la liste de suggestions s'ouvre.
  2. Repérer la suggestion **dont le texte est exactement `#tag`** (`__pick('#tag')` donne ses coordonnées) et **cliquer dessus**.
  3. Vérifier avec `__state()` : le tableau retourné doit contenir ce tag (c'est un élément « .mention » de l'éditeur).
  4. Ne mets un hashtag d'artiste ou de titre **que s'il apparaît** dans les suggestions.
- **Piège d'écriture** : la 1re lettre tapée peut se perdre, ou le texte disparaître avant les hashtags. Méthode sûre : **taper d'abord les hashtags dans l'éditeur vide**, puis placer le curseur au début avec `__start()` et taper la phrase de description. Revérifier avec `__state()`.
- **Mention de l'artiste** : taper `@`, chercher le nom, et choisir **uniquement** un compte **clairement officiel** (vérifié/certifié, nombre d'abonnés élevé, nom exact). Doute = pas de mention. Connus : `@djadjadinaz`, `@hamzasaucegod` ; aucune mention pour PNL.
- **Modification après publication** : on ne peut modifier une légende **qu'une fois tous les 7 jours** ; le bouton Enregistrer est grisé si le texte est inchangé. **Soigne la légende avant de programmer.**
- Règle de Noë : **ne pas parler du personnage féminin / « elle » dans la description** (à confirmer avec l'utilisateur).

### 9.3 Cadence et créneaux
- Répartir les posts **sur la journée** (créneaux de 30 min à partir de l'heure souhaitée, jusqu'à l'heure limite). Exemple de la journée du 2026-12-02 : 10:45, 11:15, 11:45, 12:15, 12:45… jusqu'à 20:00.
- TikTok limite la programmation à quelques jours/semaines d'avance (de mémoire ~10 jours, à vérifier dans l'interface) et à un minimum de ~15 min dans le futur.
- Demande à l'utilisateur ses **heures de meilleure audience** (statistiques TikTok Studio > Données analytiques) et propose un calendrier.

---

## 10. Règles de contenu — récapitulatif (checklist avant chaque post)

☐ Fichier vidéo : durée 50–65 s (ou durée du son court), son correct, pas d'écran noir.
☐ **Planche d'images regardée** (`planche.png`) et validée.
☐ Fil rouge du compte à l'écran (chez Noë : 02:14) et dans la description (« 2h14 »).
☐ **Refrain entier** dans l'extrait quand c'est possible ; sinon on privilégie le son officiel TikTok.
☐ Son officiel = 1er résultat correspondant (vérifié artiste + titre + durée) ; sinon son d'origine.
☐ Description au bon format, **hashtags réels** (vérifiés `.mention`), mention officielle seulement si certaine.
☐ Look/danse variés d'une vidéo à l'autre ; l'utilisateur est informé du look tiré.
☐ Fichier ≤ 3,8 Mo pour l'import ; version HD conservée.
☐ Post visible dans la liste **Publications** avec la bonne date.
☐ PASSATION.md mis à jour (ce qui est programmé, ce qui reste).

---

## 11. Pièges déjà rencontrés (ne les refais pas)

| Problème | Cause | Solution |
|---|---|---|
| Hashtag cliquable mais ne redirige pas | Tapé puis Échap = texte brut | Cliquer la suggestion, vérifier `.mention` |
| 1re lettre de la description perdue / texte effacé | Éditeur Draft.js | Hashtags d'abord, puis `__start()` et la phrase |
| Clic dans l'éditeur sans focus | — | Utiliser `__sel()` / `__start()` (JS) |
| Enregistrer grisé après modif de légende | Texte inchangé, ou limite 7 jours | Changer réellement le texte ; sinon attendre |
| Mauvais son ajouté | Mauvaise cible de clic | Vérifier par capture/forme d'onde, supprimer via la corbeille de la piste |
| Calage faible (< 0,5) | Mauvaise version du son | Tester l'autre version ; sinon son d'origine |
| Calage global faux (ex. 116,5 au lieu de 120,0) | Corrélation globale ambiguë | Affiner dans ±10 s autour du pic |
| Son court qui sort de l'extrait | Durée non donnée | `tiktok <nom> <debut> <duree>` |
| Page TikTok gelée (capture en timeout) | Rendu du navigateur figé | Renaviguer ; sinon fermer l'onglet et en créer un nouveau (`tabs_context_mcp` avec `createIfEmpty`) |
| Groupe d'onglets disparu | Chrome | `tabs_context_mcp(createIfEmpty=true)` |
| Fenêtre « Activer les vérifications automatiques » | Onboarding TikTok | Cliquer « Annuler » (ne pas changer les réglages) |
| `ffmpeg` dans une boucle `while read` mange l'entrée | stdin partagé | `< /dev/null` sur chaque commande |
| Relance de la file : rendus en double | Ancienne file encore active | `pgrep -af queue` puis `kill` avant de relancer |
| Tâche de fond tuée à la fin de la commande | Limite de temps de l'outil | `nohup … &` |
| Fichier livré = ancienne version | Délai de synchro du dossier | Attendre quelques secondes, **comparer les md5** |
| Upload refusé | > 3,8 Mo ou fichier hors du dossier de session | Utiliser `<nom>_tiktok.mp4` placé dans le dossier de travail |

---

## 12. File de rendu et organisation du travail

**`offsets.txt`** : une ligne par vidéo à rendre : `nom debut [duree]` ou `nom -` (son d'origine).
```
life 42.06
tchikitchiki -
hypnotise 120.11 33
```
**`queue.sh`** : lit `offsets.txt`, attend que l'analyse du morceau soit terminée (`FIN <nom>` dans `analyses.log`), lance `pipeline.py tiktok …` (ou `tout` pour `-`), écrit `tk_<nom>.log` qui se termine par `FIN 0` si tout va bien. Lancer : `nohup bash queue.sh &`. Arrêter : `touch queue.stop`. Les analyses (demucs) se lancent en boucle similaire (`python pipeline.py analyse <nom> > an_<nom>.log 2>&1 < /dev/null; echo "FIN <nom>" >> analyses.log`).

**Ordre conseillé pour un lot de morceaux** : 1) `nouveau` pour chacun, 2) analyses en arrière-plan, 3) pendant ce temps, calage des sons dans TikTok Studio, 4) offsets dans `offsets.txt`, 5) rendus, 6) import + son + description + programmation, 7) vérification dans Publications.
Travailler **un morceau à la fois pour la publication** (pas de mélange de sons, de villes ou de descriptions), mais les calculs lourds tournent en parallèle.

**Rythme réaliste** : sur 2 CPU, un rendu ≈ 2–5 min, une analyse ≈ plusieurs minutes. Annonce-le à l'utilisateur plutôt que de laisser croire que « c'est instantané ».

---

## 13. Ce que Claude peut et ne peut pas faire (à dire clairement à l'utilisateur)

**Peut** : rendre les vidéos, caler les sons, rédiger les descriptions, mettre les hashtags réels, programmer les posts via le Chrome connecté de l'utilisateur, tenir la documentation à jour.
**Ne peut pas / ne fait pas** :
- Saisir un mot de passe, résoudre un captcha, valider une vérification de sécurité : c'est à l'utilisateur.
- Publier depuis un serveur sans navigateur connecté (l'API officielle impose un audit ; en attendant, tout reste privé).
- Contourner les détections de TikTok (VPN/DNS/proxy dédiés à cet usage) : refusé.
- Garantir que le refrain est dans l'extrait (l'extrait du son TikTok est imposé).
- Reprendre le travail d'une session précédente sans les fichiers : **toujours sauvegarder `systeme/`** (GitHub privé ou PC).
- Utiliser le compte d'un autre sans son accord, ni reproduire des contenus protégés (paroles, pochettes) : on utilise les sons de la bibliothèque TikTok et des dessins originaux.

**Sécurité du compte** : si l'utilisateur utilise un PC qui n'est pas le sien (ex. poste de travail), lui rappeler de **se déconnecter de TikTok à la fin**.

---

## 14. Reprise de session (checklist pour toi, Claude)

1. Lis ce guide + `PASSATION.md` (section « Journal »).
2. Vérifie que `systeme/` est présent et à jour (`git pull` ou copie), `pip list | grep -i -E "librosa|demucs|pycairo"`, `ffmpeg -version`.
3. `ls projets/` + `cat offsets.txt` + `tail projets/*/rapport.json` pour voir l'état de chaque vidéo.
4. Demande à l'utilisateur : « Qu'est-ce qu'on fait aujourd'hui ? » (nouvelle vidéo / calage / programmation).
5. Avant de terminer : tout est sauvegardé, PASSATION.md à jour, l'utilisateur sait ce qui est programmé et à quelle heure, et ce qui reste à faire.

---

## 15. Annexe — état au 2026-12-02 (historique de Noë, à ne reprendre que s'il s'agit de ses fichiers)

- Publiées : Menace, Je t'haine, Uranus, Déstabilisé, Elle, Hasta la vista, Possédé, Tchiki Tchiki (son d'origine).
- Programmées le 2026-12-02 : Life 10:45, 4h44 (ZZ & Timar) 11:15, Lettre à une femme 11:45, La vie qu'on mène 12:15, Love Story (Leto & Tiakola) 12:45.
- Calés (offsets dans `offsets.txt`), à rendre/programmer : Hypnotisé (120.11, durée 33), La Course (129.09), Merci (120.03), Bir-Hakeim (40.01), Distances (39.98), En vrai (0.0), Jet Lag (51.13), Après minuit (0.0). Celsius : calage non fiable → son d'origine (`-`).
- Pas encore calés : La Nocturne, Total, VRAIE (mp3 « Vrais »), Peace & Love (version live, le son peut ne pas correspondre).
- Non fournis : 452, M'en aller (Club 29), El Manolo (La Chine).
- À vérifier : un brouillon de calage (vidéo vide) peut rester dans TikTok Studio ; le supprimer sans le publier.
- Mentions connues : `@djadjadinaz`, `@hamzasaucegod` ; pas de mention pour PNL ; Bouss, Tiakola, Ninho, etc. à vérifier au cas par cas.

---

## 16. Annexe — journal des règles (à compléter à chaque nouvelle règle)

- 2026-12-01 : description simple ; ne pas parler du personnage féminin ; toujours garder le fil rouge du compte (« 2h14 », 02:14 à l'écran) ; toujours le son officiel TikTok (1er résultat) ; refrain entier si possible ; looks et danses variés ; publication 100 % autonome après accord.
- 2026-12-02 : hashtags uniquement réels (suggestion cliquée) ; mention de l'artiste seulement si compte clairement officiel ; une légende ne se modifie qu'une fois tous les 7 jours ; sons courts supportés par `tiktok <nom> <debut> <duree>` ; publications réparties toute la journée par créneaux de 30 min ; ne pas contourner les détections de TikTok.
