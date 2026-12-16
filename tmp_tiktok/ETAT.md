# Vidéos scooter TikTok : où on en est (15 déc. 2026, 23h20 Paris)

Go de Noë donné le 15 déc. : poster les 3 vidéos, Claude gère description, # et espacement. Noë veut finir le 16 déc. depuis un autre PC.

| # | Fichier (dans ce dossier) | Durée | Son officiel TikTok | Extrait calé (début dans le mp3) | Importée | Programmée |
|---|---|---|---|---|---|---|
| 1 | tiktok_1_rotterdam_bene.mp4 (+ _10Mo.mp4 pour file_upload) | 60 s | PNL – Bené (01:00) | 68.6 s | NON | NON |
| 2 | tiktok_2_la_pas_satisfait.mp4 (+ _10Mo.mp4) | 41 s | Graya – Pas satisfait (00:41) | 121.95 s | NON | NON |
| 3 | tiktok_3_miami_qui_voila.mp4 (+ _10Mo.mp4) | 21 s | Graya – Qui voilà (00:21) | 74.9 s | NON | NON |

Rien n'est importé ni programmé (une 1re version de Bené, non calée, a été importée puis supprimée sans publication).

## PROGRAMMÉES le 16 déc. au soir dans TikTok Studio (go de Noë), publiques, 19h Paris
- 17 déc. : PNL – Bené, Rotterdam
- 18 déc. : Graya – Pas satisfait, Los Angeles
- 19 déc. : Graya – Qui voilà, Miami
- 20 déc. : Djadja & Dinaz – J'y pense, Paris (#pourtoi #djadjadinaz #rapfr #tmax #paris)
Prochaine date libre : 21 déc., 19h. NE PAS réimporter ces 4 vidéos.

Calage vérifié par corrélation (waveform TikTok / mp3) :
- J'y pense : l'extrait officiel commence à 118,31 s du mp3 (corr. 0,86). Paris commençait à 115,05 s : 3,27 s coupées au début avant import (41,7 s).
- Qui voilà : l'extrait officiel commence à 125,9 s (corr. 0,85 ; second choix 0,82), pas à 74,9 s. Les coupes restent sur le temps mais la vidéo est montée sur un autre passage.
- POUR LES PROCHAINES : monter directement à partir du début de l'extrait officiel TikTok.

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

## 16 déc. 20h40 : série 2, 6 vidéos scooter de 29 s (rien importé ni programmé)
Sons neufs (absents de DEJA_UTILISES.md). Audio = aperçu Deezer de 30 s (tmp_tiktok/sons_serie2/*.mp3, l'extrait 0-29 s a servi au rendu).
NON calé sur l'extrait officiel TikTok : à mesurer (début de l'extrait officiel par rapport à l'aperçu Deezer), puis je re-rends si décalé.
Copies _10Mo < 9,6 Mo (720p). Planning proposé, 19h Paris :
| Date | Fichier | Son | Description |
|---|---|---|---|
| 21 déc. | tiktok_5_tokyo_commun_des_mortels_10Mo.mp4 | Laylow – Le commun des mortels | « Tokyo, 3h du mat 🌙 » #pourtoi #laylow #rapfr #tmax #tokyo |
| 22 déc. | tiktok_6_amsterdam_tu_dors_10Mo.mp4 | PLK – Tu dors ? | « Tu dors ? Moi je roule 🌙 Amsterdam » #pourtoi #plk #rapfr #tmax #amsterdam |
| 23 déc. | tiktok_7_rio_noumea_10Mo.mp4 | Jok'air – Nouméa | « Rio by night 🌴 » #pourtoi #jokair #rapfr #tmax #rio |
| 24 déc. | tiktok_8_dubai_elle_voulait_10Mo.mp4 | RnBoi – Elle voulait | « Elle voulait Dubaï 🌙 » #pourtoi #rnboi #rapfr #tmax #dubai |
| 25 déc. | tiktok_9_lasvegas_dedans_10Mo.mp4 | L2B – Dedans | « Las Vegas, 2h 🎰 » #pourtoi #l2b #rapfr #tmax #lasvegas |
| 26 déc. | tiktok_10_palerme_melodrama_10Mo.mp4 | Disiz – Melodrama | « Palerme, la nuit 🌙 » #pourtoi #disiz #rapfr #tmax #palerme |
Hashtags à confirmer dans les suggestions TikTok (pas de tag à quelques dizaines de posts).
tiktok_4_tokyo_jy_pense : NE PAS poster (même son que Paris).

## 16 déc. soir : calage série 2 mesuré dans TikTok Studio (waveform / aperçu Deezer)
Décalage = début de l'extrait officiel par rapport au début de l'aperçu Deezer (donc de la vidéo).
- Nouméa : +0,04 s (corr. 0,91) → calé, rien à faire.
- Tu dors ? : +1,04 s (0,87) → couper 1,04 s au début de la vidéo.
- Elle voulait : -17,95 s (0,86) dans la version « 01:00 » → rogner 17,95 s du son dans l'éditeur TikTok.
- Le commun des mortels, Dedans, Melodrama (disiz & Theodora) : l'aperçu Deezer n'est PAS dans l'extrait officiel de 60 s (corr. 0,24 / 0,60 / 0,55) : autre passage → re-rendre.
Pour le re-rendu : sons_serie2/*_officiel_rythme.json (frappes en s + enveloppe 44,8 Hz) et .mp3 (piste de rythme synthétique, 0-29 s de l'extrait officiel, PAS la musique).

### Reprise (16 déc., 21h30)
- PLK – Tu dors ? (22 déc.) et Jok'air – Nouméa (23 déc.) : envoyées en programmation, 19h. NE PAS réimporter ; vérifier le badge de date dans Publications.
- RESTE : RnBoi – Elle voulait (24 déc.) : importer tiktok_8_dubai_elle_voulait_10Mo.mp4, prendre le son « 01:00 » (2e résultat), rogner 17,95 s au début (écarter d'abord la tête de lecture, tirer la poignée gauche), ramener le son à 0, allonger à 29 s, couper le son d'origine. #pourtoi #rnboi #rapfr #tmax #dubai
- RESTE : Laylow (21), L2B (25), Disiz & Theodora (26) : attendre les vidéos re-rendues (début à 0 s de l'extrait officiel), puis importer.
- Format description : « Artiste – Titre <emoji> Ville, 2h14 » puis 5 #.

## 16 déc. 23h : re-rendus sur l'extrait officiel (rythme relevé par la session PC), piste son muette
tiktok_5_tokyo_commun_des_mortels, tiktok_9_lasvegas_dedans, tiktok_10_palerme_melodrama (+ _10Mo < 9 Mo) : prêts pour le 21, 25, 26 déc.

## Série PNL (à partir du 27 déc., 19h) : EN ATTENTE du rythme officiel
Sons PNL jamais postés choisis : Deux frères, La misère est si belle, J'suis QLF, Jusqu'au dernier gramme
(Hasta la vista, Menace, Tchiki Tchiki, Au DD, Onizuka, Ammoniaque, Uranus, Je t'haine, Luz de Luna, Le monde ou rien : déjà postés ; Bené programmé).
Aperçus Deezer dans tmp_tiktok/sons_pnl/. Session PC : relever <nom>_officiel_rythme.json comme pour la série 2, puis je rends.
Villes prévues : Paris, Rotterdam, Amsterdam, Tokyo.
