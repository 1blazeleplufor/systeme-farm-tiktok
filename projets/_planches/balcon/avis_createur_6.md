# Tour 6 — avis du réalisateur (Sami), après Nora (REFUSÉ, 3 bloquants), Jade (5,5/7/7,5/5) et Noë

Rendu : `v6.png` (8 plans, nouvel ordre X W M L C R F N). Seul fichier modifié : `moteur/balcon.py` (copies locales). La DA reste la même.
Vérification faite sur des découpes (A assis en L et W, col du héros en M, poche de B en R, objets au sol en W). Rien n'a été vu en mouvement.

## Bloquants de Nora
1. **B1, main de B : corrigé.** Il n'y a plus d'ellipse au bout du bras. B a maintenant une vraie poche de veste en biais, avec un passepoil clair et une fente sombre, posée par-dessus le poignet. C'est fait par l'option `poche_veste` dans la copie de `person()`.
2. **B2, cuisses de A : corrigé.** La cuisse est courte et vue en raccourci : elle part du bassin et se pose sur l'assise. Cuisse et tibia forment une seule pièce, avec un seul cerne (`union`). Le genou a la largeur du haut du tibia, et son bas tombe au bord de l'assise (environ 0 à 5 px de débord). J'ai ajouté une ombre de contact sur l'assise et un pli de genou. Les tibias sont verticaux et les pieds à plat. Vérifié en découpe agrandie.
3. **B3, capuche et cordons : corrigé.** J'ai supprimé l'arc arrière et les cordons du héros (il garde le col rond et la poche kangourou) ainsi que l'arc de la veste de B. Ça passe par l'option `sans_capuche`. Les deux fils blancs qui restent sur le héros sont ses écouteurs.

## Gênants (premiers plans, perspective)
- **Tasse** : elle a maintenant une ouverture elliptique avec du thé dedans, un fond arrondi, une anse ajourée et une ombre de contact.
- **Baskets au sol** : chacune a une ouverture visible, des lacets et une ombre de contact.
- **Enceinte** : c'est maintenant un vrai cylindre, avec l'ellipse du dessus et une base arrondie. Elle est assise sur son ombre. L'anneau lumineux ne garde que sa moitié avant, qui suit la courbure.

## Jade
1. **Ouverture** : le clip s'ouvre sur le très serré X. On voit le héros tête baissée et yeux fermés, puis il relève la tête et regarde l'objectif. Le large vient ensuite. Ce premier plan fait maintenant 8 temps au lieu de 14.
2. **Poses** : B se penche vers A quand il rit, et le héros balance le buste sur la musique. Je n'ai pas fait l'accoudement complet du héros, pour ne pas risquer de casser ses bras.
3. **Progression et chute** : les fenêtres d'en face s'éteignent une à une au fil du clip (11 fenêtres, de 18 % à 91 % de la durée). À la fin, il ne reste allumées que celles du fumeur et de la voisine au téléphone : ils sont les derniers éveillés avec nous.

## Limites
- Le cartouche affiche toujours « Artiste – Titre » (texte provisoire). Les autres gênants de Nora ne sont pas traités : vape, bas des jambes des persos debout, kentia.
- L'extinction des fenêtres n'a été vue qu'en plans fixes. Je ne l'ai pas vérifiée en vidéo.
