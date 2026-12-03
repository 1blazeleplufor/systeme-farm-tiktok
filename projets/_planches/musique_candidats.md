# Équipe B (musique) : candidats sons « qui claquent » dès la seconde 1
Rédigé le 3 déc. 2026. Aucun projet existant modifié, rien publié, TikTok non touché.

## Lecture honnête : mesuré / supposé

| Étiquette | Sens |
|---|---|
| **MESURÉ** | calculé avec librosa sur un mp3 présent dans l'environnement |
| **WEB** | lu dans une source web (citée), chiffres du jour de la recherche |
| **SUPPOSÉ** | ma connaissance du morceau, sans écoute ni mesure : à vérifier |

**Limite majeure : les mp3 de Menace et de Tchiki Tchiki ne sont pas dans le repo** (`projets/menace` et `projets/tchikitchiki` ne contiennent que des json/txt, et `calages/` n'a aucun fichier pour eux). L'étalon ne peut donc pas être mesuré sur eux. Tout ce qui suit sur « le claquant » est calibré sur 5 autres sons mesurables, plus les métadonnées de Menace/Tchiki. Les scores des candidats sont **plafonnés à 8/10** tant qu'on n'a pas leur mp3.

## 1) Étalon : ce qu'est un « début qui claque » en chiffres

### Ce qu'on sait de Menace et Tchiki (métadonnées des projets, pas de l'audio)
- Menace (PNL) : départ TikTok 110.63 s, 143.6 bpm, extrait de 58.7 s.
- Tchiki Tchiki (PNL) : début d'extrait 92.69 s, 103.4 bpm, refrain entier (1:36.11 à 2:08.68). Pas de `tiktok_debut` enregistré, donc à vérifier.

### Mesures locales (outil : `projets/_planches/analyse_debut.py`)
Niveaux en dB relatifs au niveau fort (p95) de l'extrait. « Attaque » = force d'onset max sur 0-2 s, en multiples du p90 de l'extrait. « Creux avant » = niveau des 0.3 s qui précèdent le départ.

| Son (départ TikTok) | E 0-0.5 s | E 0.5-1 s | E 1-2 s | 1er onset | Attaque | Avant | Montée |
|---|---|---|---|---|---|---|---|
| Luz de Luna, PNL (67.95) | -12.2 | -2.8 | -3.5 | 0.08 s | 3.35x | -14.5 | +16.2 dB |
| Buena Onda, INO CASABLANCA (71.15) | -8.4 | -6.7 | -6.2 | 0.10 s | 2.61x | -7.3 | +18.9 dB |
| Le monde ou rien, PNL (66.73) | -9.8 | -12.7 | -6.1 | 0.01 s | 2.72x | -4.3 | +6.7 dB |
| Savapassé, INO CASABLANCA (43.02) | -12.5 | -6.9 | -7.2 | 0.28 s | 2.68x | -17.5 | +16.9 dB |
| Roulette russe, Lagui (65.15) | -8.8 | -8.1 | -10.9 | 0.01 s | 1.88x | -11.8 | +2.7 dB |

Vérification de l'outil : `scan_entrees.py` sur Luz de Luna retrouve 68.23 s en 1er choix, alors que le départ retenu était 67.95 s. Sur Roulette russe, 65.15 s n'est pas dans son top (montage TikTok, départ moins net).

### Définition de travail (à recaler dès qu'on a Menace et Tchiki)
Un début qui claque =
1. **premier onset ≤ 0.15 s** après le départ (pas de blanc, pas de fade-in) ;
2. **attaque ≥ 2.5x** le p90 de l'extrait dans les 0-2 s ;
3. **niveau ≥ -9 dB (E 0.5-1 s) et ≥ -7 dB (E 1-2 s)** par rapport au refrain : le son ne retombe pas après le cri ;
4. soit un **creux avant** (≥ 6 dB sous le départ) qui fait « drop », soit un départ à plein volume ;
5. la **phrase/le cri tombe dans les 2 premières secondes** et se chante sans contexte (critère SUPPOSÉ, non mesurable).

Les trois « bons » mesurés (Luz de Luna, Buena Onda, Savapassé) vérifient 1-4. Roulette russe (attaque 1.88x, montée 2.7 dB) est le contre-exemple : départ correct mais plat. Point d'attention : Le monde ou rien tombe à -12.7 dB à 0.5-1 s (trou après le premier temps), donc départ à décaler.

## 2) et 3) Candidats, classement après avocat du diable

Déjà faits (exclus d'office, dossiers dans `projets/`) : Menace, Tchiki Tchiki, Celsius, Hasta la vista, Je t'haine, Uranus, Luz de Luna, Le monde ou rien, Jet Lag, Possédé, Elle, Déstabilisé, Distances, Hypnotisé, La Course, Merci, Life, Lettre à une femme, La vie qu'on mène, Love Story, 4h44, Roulette russe, Savapassé, Buena Onda, etc.

**Seconde d'entrée** : je n'ai ni les mp3 ni l'écoute, donc je donne la **zone** (SUPPOSÉ) et non une seconde au dixième. La seconde exacte sort de `scan_entrees.py` sur le mp3, puis de `calage_tiktok.py` pour le son TikTok réel.

### Classement (conservés)

| # | Son | Phrase / cri d'accroche (SUPPOSÉ) | Zone d'entrée idéale | Score /10 vs étalon | Preuve tendance (WEB) | Risque calage |
|---|---|---|---|---|---|---|
| 1 | **Mauvais Djo, « 12 »** | refrain-signature du titre (le « 12 » scandé) | tout début de refrain ou du 1er couplet si le son TikTok commence là | **8.0** (plafond) | n°3 des chansons TikTok de la semaine du 30 nov. (Metricool) ; sorti le 4 sept. 2026 | faible : titre court, boucle répétitive |
| 2 | **PNL, « Au DD »** | « Au DD » lancé en refrain ; #AuDDChallenge existe | 1er mot du refrain, pas l'intro | **8.0** | titre n°1 de PNL sur YouTube : 238.7 M vues, ≈15 k/jour (kworb) ; challenge cité par Purebreak | moyen : intro instrumentale, le son TikTok officiel peut démarrer avant |
| 3 | **PNL, « J'suis QLF »** | le nom/cri « QLF » en refrain | début du refrain | **7.5** | 97.5 M vues, ≈12 k/jour (kworb) | moyen |
| 4 | **PNL, « À l'Ammoniaque »** | refrain chanté, très repris | 1re ligne du refrain | **7.5** | 200 M vues, ≈28 k/jour (kworb) : 2e plus fort quotidien du top 5 | moyen : refrain mélodique, mouvements de bouche à vérifier |
| 5 | **PNL, « Blanka »** | refrain / mot « Blanka » | début du refrain | **7.5** | **plus fort volume quotidien de PNL : ≈33.5 k/jour**, 147.9 M (kworb) | moyen |
| 6 | **PNL, « J'comprends pas »** | refrain scandé | début du refrain | **7.5** | 51 M vues mais ≈26.8 k/jour : ratio élevé = titre en train de remonter (kworb) | moyen |
| 7 | **L2B, « Dedans »** (album FAST LIFE, 6 nov. 2026) | accroche du refrain (hook sur 1 ligne, non récupéré ici) | début du refrain après l'intro (« yeah » + accroche) | **7.0** | n°1 chansons TikTok semaine du 30 nov. (Metricool) | moyen : l'intro a une phase d'accroche, donc entrée à choisir |
| 8 | **PNL, « DA »** | refrain | début du refrain | **7.0** | 216 M vues, ≈27.6 k/jour (kworb) | moyen |
| 9 | **PNL, « Oh Lala »** | « oh lala » en refrain | début du refrain | **6.5** | 110.9 M, ≈12.8 k/jour (kworb) | moyen |
| 10 | **PNL, « Naha »** | « Naha » (nom du titre) | entrée sur le mot, à tester | **6.5 conditionnel** | 162 M, ≈16 k/jour (kworb) | élevé : morceau planant, départ mou probable |

### Éliminés par l'avocat du diable

| Son | Pourquoi | Statut de la raison |
|---|---|---|
| Jul & J Balvin, « Ma préférée » | n°1 du top France TikTok le 3 déc. (Tokchart) MAIS 2 138 vidéos seulement, évolution -74 vidéos/jour : tendance déjà en train de retomber ; ambiance estivale/latine, pas la nuit « 2h14 » | WEB + SUPPOSÉ |
| Djaksparo & Gambi, « Scuba » | tendance de danse (Scuba Dance, version rap FR) : ce qui marche, c'est la chorégraphie, pas un cri chantable en papier découpé | WEB + SUPPOSÉ |
| PNL, « Deux Frères » | morceau mélodique et calme, aucun cri : démarre mollement | SUPPOSÉ |
| PNL, « Onizuka » | volume quotidien faible (≈6.4 k/jour) et intro longue | WEB + SUPPOSÉ |
| PNL, « Tempête » | idem (≈5.6 k/jour), pas de phrase culte connue | WEB + SUPPOSÉ |

Notes :
- **Aya Nakamura, « Tchiki »** est n°9 de la semaine du 30 nov. : ce n'est **pas** le « Tchiki Tchiki » de PNL déjà fait, et ce n'est pas du rap. Risque de confusion de nom de dossier : ne pas créer `projets/tchiki`.
- **« Jet Lag »** (Tiakola) est dans le top TikTok de la semaine mais est déjà fait.
- **Aucun titre de PNL ne figure dans le top 10 France TikTok du 3 déc. (Tokchart) ni dans le top 10 hebdo Metricool du 30 nov.** Les PNL ci-dessus sont proposés sur leur poids YouTube et sur le principe « refrain culte », pas parce qu'ils sont en tendance cette semaine. Le dire à Noë : le pari PNL repose sur sa réussite avec Menace/Tchiki, pas sur une tendance du jour.
- L'accès direct à TikTok (recherche de sons, nombre de vidéos par son) était bloqué par robots.txt : pas de comptage de vidéos par son, sauf ceux de Tokchart cités.

## Fichiers que Noë doit déposer

Dossier de dépôt suggéré, pour ne toucher à aucun projet existant : `projets/_planches/depot_musique/` (nom de fichier = ci-dessous).

**Pour l'étalon (priorité 1)**
- `menace.mp3` (PNL, Menace)
- `tchikitchiki.mp3` (PNL, Tchiki Tchiki)
- idéalement leurs captures de forme d'onde TikTok pour `calage_tiktok.py`, ou leur seconde de départ réelle.

**Pour les 10 candidats conservés**
- `mauvaisdjo_12.mp3`
- `pnl_audd.mp3`
- `pnl_jsuisqlf.mp3`
- `pnl_ammoniaque.mp3`
- `pnl_blanka.mp3`
- `pnl_jcomprendspas.mp3`
- `l2b_dedans.mp3`
- `pnl_da.mp3`
- `pnl_ohlala.mp3`
- `pnl_naha.mp3`

Pour chacun, la capture de l'éditeur TikTok (forme d'onde du son TikTok officiel ajouté) permet de retrouver le vrai point de départ avec `calage_tiktok.py`. Sans elle, on ne sait pas où le son TikTok commence, donc le score reste supposé.

## Outils ajoutés (nouveaux fichiers, rien d'existant modifié)
- `projets/_planches/analyse_debut.py <mp3> <debut_s>` : mesure les 0-2 s (tableau étalon ci-dessus).
- `projets/_planches/scan_entrees.py <mp3> [n]` : classe les points d'entrée possibles d'un mp3 entier.

## Prochaine étape
Dès que les mp3 sont déposés : mesurer Menace/Tchiki, recaler les seuils, passer les 10 candidats au scan, puis remplacer les scores plafonnés par des scores mesurés. Ensuite seulement : équipe C (ouverture 0-2 s).
