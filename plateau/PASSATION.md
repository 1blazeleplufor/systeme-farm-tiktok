# Passation : Le Plateau (4 déc. 2026, 11h45)

> **9 déc. 2026, 02h50 : le Plateau devient le RDC d'un immeuble à 2 étages et est EN PAUSE.** Le 2e étage (La Rédaction saif.book, dossier etage2/) tourne à sa place. Règles : immeuble/IMMEUBLE.md (le 2e étage ne tourne que si le RDC est en pause ; l'équipe qui commence la journée, 06h→06h, la finit). Relance : « Remets le RDC ».

À lire en premier dans une nouvelle conversation. Noë parle français, tutoiement. Il ne veut PAS les détails des problèmes d'agents dans le chat : seulement les résultats. Les détails vont dans les dossiers du dépôt.

## Projet
Chaîne TikTok de clips musicaux, style papier découpé de nuit, « 2h14 » sur chaque post. Le Plateau = système d'équipes d'agents qui produit uniquement des planches de décors validées (toit, métro, laverie, snack, balcon), plus des équipes musique, accord son/image, idées et publication. Site : GitHub Pages depuis /docs du dépôt 1blazeleplufor/systeme-farm-tiktok (build : `python plateau/build.py`).

## Règles permanentes de Noë
- Garder « 2h14 ». Ne jamais toucher aux brouillons/vidéos déjà faits.
- Jamais de publication ni de programmation TikTok sans son go explicite (brouillons seulement sur demande).
- Planches validées par lui avant toute vidéo complète. Qualité d'abord. Pas de logos.
- Persos tout en noir, tenues variées (chaussures/couvre-chef colorés possibles), pas de capuche, coudes vers l'extérieur, mains sur les objets tenus.
- Pas de paroles à l'écran (sous-titres : agent Hakim ou Noë). Tour Eiffel brillante/dorée même à 2h14.
- Coupe de cheveux du héros de la laverie interdite. Pas d'« Inès » ni de « Morgane » dans l'équipe.
- Seul Noë valide définitivement. Une planche n'est « prête à montrer » qu'avec `valide_independant.md`.

## État
- Aucune planche validée par Noë. Versions actuelles : toit v11, laverie v8, metro v7, snack v5, balcon v5 (dans projets/_planches/<decor>/, avec avis et contrôles).
- Retours de Noë : plateau/RETOURS_NOE.md (priment sur Nora et Jade). Priorités : jambes des persos assis, lumière/ombres, perspective du balcon, ambiance chill.
- Musique : Noë doit déposer les mp3 (menace, tchikitchiki, 10 candidats) et des captures de l'éditeur TikTok.
- Hakim (publication) : seulement quand Noë allume son PC et dit « Hakim, au boulot ».

## Pourquoi les tokens ont explosé (4 déc.)
Opus partout, 5 décors en parallèle, plusieurs tours, relectures avec beaucoup d'images pleine taille, longue conversation. Les passages de 8h41 et 10h11 ont échoué : limite d'usage.

## Mode économe (en vigueur dès maintenant)
1. Orchestration en Sonnet ; Opus seulement pour Sami (dessin).
2. UN seul décor par passage, 2 tours maximum.
3. Images réduites : Jade = une seule grille 480p ; Nora = zones découpées, pas les plans entiers.
4. Si le dernier passage a échoué pour limite d'usage : ne rien lancer, noter et s'arrêter.
5. Équipe Idées en texte seul, pas d'image.
6. Rien dans le chat sur les détails ; tout dans les dossiers.

## Planification
Deux tâches planifiées (cloud) en alternance toutes les 1h30 : A (id trig_01D4QEjvBQ4qHyQW235BSord), B (id trig_01Rzc7LMuJbZkpJC4hDxuH2g). Verrou plateau/EN_COURS.lock, mission plateau/MISSION.md. Mettre `enabled:false` pour tout arrêter.

## Autres fichiers utiles
plateau/LE_PLATEAU.md (protocole), plateau/equipe.json (équipes), plateau/todo.json (Tableau du Patron), plateau/openspace.html (scène 3D).
