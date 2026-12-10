# Tâches planifiées de l'immeuble (recréées le 10 déc. 2026, nouveau compte)

Statut : PRÊTES, PAS ENCORE CRÉÉES. Elles ne seront activées qu'après le go de Noë.
Chaque passage démarre une session neuve (cloud) sur le dépôt 1blazeleplufor/systeme-farm-tiktok.
Modèle de la session : Sonnet (mode éco). Seul Sami (dessin) et Clémence (la Plume, 2e étage) passent en Opus.
Aucune tâche ne publie ni ne programme quoi que ce soit sur TikTok.

| Tâche | Étage | Rôle | Horaires (Paris) |
|---|---|---|---|
| RDC-A | RDC | passage décor | 1h11, 4h11, 7h11, 10h11, 13h11, 16h11, 19h11, 22h11 |
| RDC-B | RDC | passage musique | 2h41, 5h41, 8h41, 11h41, 14h41, 17h41, 20h41, 23h41 |
| E2-A | 2e étage | passage rédaction | mêmes heures que RDC-A |
| E2-B | 2e étage | passage rédaction | mêmes heures que RDC-B |

À chaque heure, une seule équipe travaille : `immeuble/etat.json` décide (règles de immeuble/IMMEUBLE.md).
Pour tout arrêter : désactiver les 4 tâches (ou dire « pause » à Claude).

## Texte commun (début de chaque tâche)
Tu es un passage automatique de l'immeuble de Noë (dépôt 1blazeleplufor/systeme-farm-tiktok). Mode éco strict.
1. `git pull`. Lis plateau/CHARTE_NOE.md (règles permanentes, à respecter partout) et immeuble/IMMEUBLE.md.
2. Règles de l'immeuble (immeuble/etat.json) : journée 06h00→05h59 heure de Paris ; si la journée appartient à l'autre équipe, ou si ton étage est en "pause", arrête-toi tout de suite sans rien écrire. Si c'est le 1er passage de la journée, écris `journee = {date, equipe}` et pousse. Le 2e étage ne tourne que si `rdc` = "pause".
3. Verrou de ton étage (plateau/EN_COURS.lock ou etage2/EN_COURS.lock) : s'il existe et a moins de 2 h, arrête-toi. Sinon crée-le, pousse, et supprime-le à la fin.
4. Si le passage précédent de ton étage a échoué pour limite d'usage (dernière ligne du journal), n'invoque aucun agent : écris une ligne au journal et arrête-toi.
5. Agents : modèle "sonnet" pour tous, sauf Sami / Clémence en "opus". Images réduites (Jade : une grille 480p ; Nora : zones découpées).
6. Jamais : publier ou programmer sur TikTok ; paroles ou sous-titres à l'écran ; toucher à persos.py, parking.py, solo.py, pipeline.py, aux brouillons, aux vidéos ou aux projets déjà faits ; rendu vidéo complet.
7. Fin : une ligne au journal de ton étage, mets à jour plateau/todo.json (ta section), `python plateau/build.py`, commit et push sur main (le site se construit depuis main/docs). Aucun détail ailleurs : tout va dans les dossiers.

## RDC-A — passage décor
(Texte commun) puis : lis plateau/PASSATION.md, plateau/MISSION.md, plateau/RETOURS_NOE.md, plateau/REPONSES_NOE.md et plateau/reponses/*.md (les plus récents priment).
- Priorité actuelle (10 déc.) : les corrections du commit d1abf8c (toit, métro, laverie : mains, bassin, manche, cuisses) ne sont pas re-rendues. Prends UN décor parmi eux, le premier pas encore re-rendu, rends sa planche, vérifie chaque main zoomée à 3x, puis Nora et Jade.
- Ensuite : UN seul décor par passage (le moins avancé), 2 tours maximum. Sami (opus) dessine avec moteur/mains.py ; Nora juge des zones ; Jade juge la grille 480p.
- Jade ≥ 8 partout et Nora sans bloquant → projets/_planches/<décor>/valide_independant.md et ligne « à montrer à Noë » dans todo.json. Seul Noë valide.
- Rendu : dossier vide avec un drive.npz factice, commande dans l'en-tête du fichier du décor (balcon : --shots).

## RDC-B — passage musique
(Texte commun) puis : lis plateau/musique/DECISION.md, MESURES.md, DEJA_UTILISES.md, SONS_NEUFS.md.
- Si un nouveau mp3 est dans le dépôt : mesure l'accroche (plateau/musique/mesure.py), mets à jour MESURES.md/mesures.json, propose l'ouverture 0-2 s (Maya + Tom) calée sur nos mesures.
- Sinon : au plus une idée de son neuf vérifiable (Éclaireur), jamais un son de DEJA_UTILISES.md. Rien de neuf → une ligne « rien de nouveau » et arrêt immédiat.

## E2-A et E2-B — La Rédaction saif.book
(Texte commun) puis : lis etage2/PASSATION.md, BIBLE.md, MISSION.md, PHRASES.md, equipe.json.
- Suis l'ordre de travail de etage2/MISSION.md : un épisode par passage (2 tours max), sinon un chantier, sinon « rien de nouveau » et arrêt.
- Clémence (la Plume) en opus, tout le reste en sonnet. Phrases du livre : seulement depuis PHRASES.md.
