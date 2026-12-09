# L'immeuble (depuis le 9 déc. 2026, demande de Noë)

Le Plateau devient un bâtiment à 2 étages. Une seule équipe travaille à la fois.

| Étage | Équipe | Projet | Dossier |
|---|---|---|---|
| RDC | Le Plateau (équipes A à E) | Clips papier découpé « 2h14 » | `plateau/`, `projets/_planches/` |
| 2e étage | La Rédaction saif.book | Fausses chroniques littéraires @saif.ekip (livre de Lacrim « De ma fenêtre ») | `etage2/` |

## Règles de l'immeuble (Noë)
1. **Le 2e étage ne tourne que si le RDC est en pause** (`immeuble/etat.json` → `"rdc": "pause"`).
2. **L'équipe qui commence la journée la finit.** Une journée va de **06h00 à 05h59** (heure de Paris), parce qu'on bosse la nuit : un passage à 2h du matin appartient à la journée de la veille.
   - Au premier passage d'une journée, l'équipe autorisée écrit `journee = {date, equipe}` dans `immeuble/etat.json` et pousse.
   - Si la journée appartient déjà à l'autre équipe : on s'arrête tout de suite, sans rien écrire.
   - Si le RDC est relancé en cours de journée alors que le 2e étage a commencé la journée : le 2e étage finit sa journée, le RDC reprend le lendemain à 06h.
   - Si le RDC est remis en pause en cours de journée alors qu'il l'a commencée : il s'arrête dès son prochain passage (pause = arrêt), et le 2e étage reprend la journée suivante.
3. Chaque étage a son propre verrou (`plateau/EN_COURS.lock`, `etage2/EN_COURS.lock`) et son propre journal.
4. Personne ne touche aux fichiers de l'autre étage, sauf `immeuble/etat.json` (champ `journee`) et la section de son étage dans `plateau/todo.json`.

## Commandes de Noë (à dire à Claude)
- « Remets le RDC » : `rdc = actif`, réactiver les tâches A et B du RDC. Le 2e étage s'arrête de lui-même (dès le lendemain s'il a commencé la journée).
- « Pause le 2e étage » : désactiver les tâches du 2e étage, `etage2 = pause`.

## Tâches planifiées
- RDC : A `trig_01D4QEjvBQ4qHyQW235BSord`, B `trig_01Rzc7LMuJbZkpJC4hDxuH2g` (désactivées le 09/12 02h50).
- 2e étage : A `trig_013QPq1ZWR8sMKX1LzB8gJic`, B `trig_01PigbmBeVz4iVHurp4Gukus` (Sonnet, mêmes horaires que le RDC). Détails : `etage2/PASSATION.md`.
