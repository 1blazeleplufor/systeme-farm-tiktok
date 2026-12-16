# Vidéos scooter TikTok : où on en est (15 déc. 2026, 23h20 Paris)

Go de Noë donné le 15 déc. : poster les 3 vidéos, Claude gère description, # et espacement. Noë veut finir le 16 déc. depuis un autre PC.

| # | Fichier (dans ce dossier) | Durée | Son officiel TikTok | Extrait calé (début dans le mp3) | Importée | Programmée |
|---|---|---|---|---|---|---|
| 1 | tiktok_1_rotterdam_bene.mp4 (+ _10Mo.mp4 pour file_upload) | 60 s | PNL – Bené (01:00) | 68.6 s | NON | NON |
| 2 | tiktok_2_la_pas_satisfait.mp4 (+ _10Mo.mp4) | 41 s | Graya – Pas satisfait (00:41) | 121.95 s | NON | NON |
| 3 | tiktok_3_miami_qui_voila.mp4 (+ _10Mo.mp4) | 21 s | Graya – Qui voilà (00:21) | 74.9 s | NON | NON |

Rien n'est importé ni programmé (une 1re version de Bené, non calée, a été importée puis supprimée sans publication).

## 16 déc., 20h15 : préparées sur le PC de Noë, PAS ENCORE PROGRAMMÉES
Les 3 copies 720p sont importées dans 3 onglets Chrome (son officiel, son d'origine coupé, couverture scooter, 5 #, date et heure).
Reste à faire : go de Noë sur l'aperçu, puis clic « Programmer ». Si les onglets sont fermés avant, l'import est à refaire.

## Planning prévu (à décaler si la date est passée)
1 vidéo par jour à 19h (Paris) : Bené le 17, Pas satisfait le 18, Qui voilà le 19 (décalé le 16 déc. : la session cloud n’a pas file_upload). Descriptions et # : descriptions.md.

## Marche à suivre dans TikTok Studio
1. Importer le fichier (Noë choisit le fichier : l'outil Chrome ne peut pas cliquer dans la fenêtre Windows « Ouvrir »).
   Aide : outils/auto_import_tiktok.bat (répond seul aux fenêtres Enregistrer/Ouvrir ; pas encore testé sous Windows).
2. Sons -> chercher le titre -> ajouter le son officiel (durée indiquée ci-dessus), couper le son d'origine de la vidéo, Enregistrer.
   Les vidéos sont déjà calées sur l'extrait officiel : coupes et zooms tombent sur la musique.
3. Description puis # choisis DANS la liste de suggestions (charte), vérifier que chaque # est un lien.
4. Programmer -> date/heure -> vérifier (une vidéo programmée ne se modifie plus) -> Programmer.
5. Après les 3 imports : retirer ce dossier tmp_tiktok du dépôt (dépôt public).

Calage : waveform du son TikTok lue dans le canvas de l'éditeur, corrélée au mp3 (/tmp/tt/corr.py, non versionné ; corrélation 0.70 / 0.77 / 0.56 -> Qui voilà le moins sûr).
Rendu : moteur/scooter_gta.py version 9, MODE=montage, VILLE=rotterdam / los_angeles / miami.

## Import sans fenêtre Windows (méthode de Noë, 15 déc.)
Depuis l'appli de bureau (onglet Code) sur le PC de Noë, Claude in Chrome a l'outil file_upload (10 Mo max).
Utiliser les copies *_10Mo.mp4 (720p, < 10 Mo). Ouvrir tiktokstudio/upload, find le champ fichier caché, file_upload.
Ne PAS cliquer « Sélectionner une vidéo ». Montrer à Noë aperçu + description + date AVANT de programmer.
La session cloud du 15 déc. n'avait pas file_upload : c'est pour ça que rien n'est importé.

## 16 déc. : nouvelles vidéos scooter (pas importées, pas programmées)
Un seul son neuf trouvé : Djadja & Dinaz – J'y pense (Musique\, pas dans titkok son). Extrait 115,05 s → 160 s (45 s),
choisi sur l'énergie du morceau : PAS calé sur l'extrait officiel TikTok (non vérifié).
- tiktok_4_paris_jy_pense.mp4 (+ _10Mo) : Paris, tour Eiffel, citadines/berlines.
- tiktok_4_tokyo_jy_pense.mp4 (+ _10Mo) : Tokyo, tour rouge et blanche, néons. → une seule des deux à poster (même son).
Description proposée : « Djadja & Dinaz – J'y pense 🌙 Paris, 2h » #pourtoi #djadjaetdinaz #rapfr #tmax #paris (5 max, à vérifier dans les suggestions TikTok)
