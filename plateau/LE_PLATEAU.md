# Le Plateau (mode aide et développement)

Objectif : Noë ne voit que des planches (persos + décors) déjà validées par l'équipe.
Aucune vidéo complète n'est rendue pendant cette phase. Rien n'est publié ni programmé sur TikTok.

## Les rôles (un agent séparé par rôle, chacun avec son propre regard)

1. **Directeur créatif** : propose l'idée de chaque décor (lieu, heure, ambiance, 6 à 10 détails précis
   et reconnaissables du lieu, cadrages W/M/L/C/R/F, placement du hero et des autres persos).
   Il connaît la règle : style papier découpé, nuit, « 2h14 » inchangé, tout en noir varié pour les persos,
   pas de logos, pas de capuche sur le cast, coudes vers l'extérieur, mains au-dessus des objets tenus.
2. **Spectateur TikTok** : ne sait rien de la technique. Regarde la planche en 2 secondes et répond :
   « est-ce que je m'arrête de scroller ? », ce qui est joli, ce qui est vide, ce qui fait cheap,
   si on reconnaît le lieu. Note /10 sur : accroche, lisibilité, ambiance, envie de regarder jusqu'au bout.
3. **Réalisateur (dessinateur)** : transforme l'idée en code (moteur/*.py), rend la planche, corrige selon les avis.
4. **Contrôleur qualité** : inspecte l'image à la loupe (zoom par zones) avec la liste des défauts connus :
   objets qui transpercent les mains, jambes trop longues, têtes de profil trop grosses, personnages collés,
   coudes vers l'intérieur, écran de téléphone dans le mauvais sens, perspective fausse, éléments flottants,
   textes illisibles, logos, doublons de lumière, zones vides.
5. **Directeur de la réalité** (optionnel, une fois par décor) : vérifie les références au lieu
   (mobilier, enseignes génériques, couleurs, matériaux, éclairage typiques) pour que ça sonne juste.

## La boucle (par décor)

1. Directeur créatif → brief + liste de détails.
2. Réalisateur → planche v1.
3. Spectateur + Contrôleur (en parallèle, sans se voir) → notes et défauts.
4. Si une note < 8/10 ou un défaut bloquant : le Réalisateur corrige, retour à 3.
5. Maximum 5 tours par décor. Si pas validé au tour 5 : on garde la meilleure version et on liste ce qui coince.
6. Validation : Spectateur ≥ 8/10 sur toutes les lignes ET Contrôleur à zéro défaut bloquant
   ET le Directeur créatif confirme que l'idée d'origine est respectée.
7. Seules les planches validées sont envoyées à Noë, avec le journal des tours (notes, corrections).

## Traces

Chaque décor garde un dossier `projets/_planches/<decor>/` : `brief.md`, `v1.png … vN.png`,
`avis_spectateur_N.md`, `controle_N.md`, `final.png`.

## Règles

- Ne jamais toucher aux brouillons ou vidéos déjà faits.
- Ne jamais programmer ni publier sans « go » explicite de Noë.
- Pas de rendu vidéo complet tant que la planche n'est pas validée par Noë.

---

# Équipes B et C (ajout du 3 déc.)

Constat de Noë : sur Menace et Tchikitchiki, ça a marché parce que le son claque dès la seconde 1
(le cri / la phrase que tout le monde veut chanter). Le choix du son et de son point de départ est
aussi important que le décor.

## Équipe B — Musique (indépendante des décors)

1. **Éclaireur tendances** : cherche des sons connus, hypés, utilisés sur TikTok en ce moment
   (PNL en priorité, puis autres rap/FR), avec un refrain ou une phrase que tout le monde reconnaît.
2. **Ingé son** : pour chaque son candidat, trouve le meilleur point d'entrée (la phrase/le cri/le drop
   qui tombe dans les 0 à 2 premières secondes) et mesure le « claquant » du début avec le même outil
   que les calages (énergie, premier attaque, silence avant). Compare avec Menace et Tchikitchiki comme étalons.
3. **Avocat du diable** : écarte les sons trop longs à démarrer, trop calmes, mal calables sur le son TikTok officiel.
Sortie : une liste classée avec, pour chaque son, la seconde de départ, la phrase d'accroche et un score /10.

## Équipe C — Accord son/image

1. **Scénariste d'ouverture** : écrit les 2 premières secondes (ce qu'on voit à la seconde 0, 1, 2) pour que
   l'image tombe pile sur l'accroche (cri, phrase, drop) : plan serré, coupe, flash, mouvement du hero.
2. **Chef monteur** : cale les coupes sur les temps forts du son retenu et choisit le décor le plus cohérent
   avec les paroles/l'ambiance parmi les décors validés par l'équipe A.
3. **Spectateur TikTok** (même rôle qu'en A) juge uniquement l'ouverture : « est-ce que je reste après 1 seconde ? ».
Sortie : une fiche « son + décor + ouverture 0-2 s » par vidéo, puis une planche d'ouverture (3 images : 0 s, 1 s, 2 s).

## Ordre de travail

B propose des sons → A valide les décors → C associe les deux et propose l'ouverture → Noë valide les planches.
Mêmes garde-fous : pas de vidéo complète, rien de programmé ni publié sans « go ».

---

# Équipe D — Idées (ajout du 4 déc.)

Rôle : faire avancer l'univers 2h14 en proposant de NOUVEAUX décors / scénarios, pour que Noë trouve des idées fraîches chaque matin.
Deux membres, tous les deux en Sonnet :
- **Bilal**, l'explorateur : propose 3 à 5 idées de décors ou de scénarios (lieu, heure, ambiance, ce que fait le hero, 6 détails reconnaissables, plan d'ouverture 0-2 s, quel type de son irait avec), en s'inspirant de tout ce qui existe déjà dans le projet (projets/, projets/_planches/, plateau/RETOURS_NOE.md) et de l'ambiance chill 2h14 (écouteurs, potes, clope, la nuit, Paris et ses villes).
- **Nassim**, le filtre : relit chaque idée en se demandant « est-ce que ça colle à 2h14, est-ce que c'est faisable en papier découpé, est-ce que ça donne envie ? » et garde seulement celles qu'il valide. Bilal et Nassim doivent être d'accord tous les deux.

Ensuite :
1. Les idées gardées passent par l'**équipe Accord son / image** (Maya + Tom) qui vérifie qu'on peut leur trouver une ouverture qui claque et un son qui colle.
2. Les idées qui passent sont écrites dans `plateau/idees/AAAA-MM-JJ.md` et ajoutées dans le Tableau du Patron, section « 💡 Idées de l'équipe ».
3. Rien n'est dessiné tant que Noë n'a pas choisi une idée : c'est lui qui la transforme en mission.

Fréquence : une fois par jour (le premier passage automatique de la journée qui voit qu'il n'y a pas encore de fichier du jour dans plateau/idees/). Budget : court, pas d'image, que du texte.

---

# Équipe E — Publication (ajout du 4 déc.)

**Hakim**, chargé de publication (Sonnet). Il ne travaille QUE quand Noë allume son PC et le lance (il pilote Chrome sur TikTok Studio).
- Met les vidéos validées en brouillon TikTok, cale le son officiel, écrit la description et les hashtags (« 2h14 » toujours présent).
- Active les sous-titres automatiques de TikTok et vérifie qu'ils sont bien calés. Si TikTok ne permet pas de les gérer proprement, il le dit et Noë s'en occupe lui-même.
- Ne publie et ne programme JAMAIS rien sans le « go » explicite de Noë.
- Nos vidéos ne contiennent jamais de paroles incrustées : les sous-titres, c'est le travail de Hakim dans TikTok.
