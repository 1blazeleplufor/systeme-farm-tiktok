# Toit — mains et assis (retour de Noë du 10 déc.)

Sami. Fichier modifié : `moteur/toit.py` uniquement (mains.py, persos.py et les autres décors sont intacts).
Rendus : /tmp/t10/avant*.png (état de départ), /tmp/t10/final.png + final_<W M L C R F>.png.
Chaque main et chaque zone assise ont été zoomées à 3x et comparées aux captures refusées (charte_interdit/toit_10dec_1 à 5).

## Corrigé
1. **Bassin en « bloc rectangulaire » (capture 3)**. La vraie cause était un bug de tracé : dans `sit_profile`, le bassin
   était tracé dans le sens inverse de la jambe. Comme ils sont remplis ensemble, leur zone commune s'annulait, ce qui laissait
   un trou rectangulaire où l'on voyait la jambe arrière, plus sombre. Le bassin est maintenant tracé dans le même sens :
   bassin, fesse et cuisse forment une seule masse ronde posée sur l'assise. Ça corrige le héros (muret) et le gars de la chaise.
2. **Bas de veste en boîte**. Quand le perso est assis de profil (`person_profile_t`, cas `prof_far`), la veste ne descend plus
   jusqu'au siège. Elle s'évase sur le haut de la fesse, puis son ourlet arrondi remonte en biais et se pose sur le haut de la cuisse.
3. **Volume** : rondeur claire sur le dessus de la cuisse, reflet sur la fesse, ombre de l'ourlet de la veste sur le bassin.
4. **Main posée sur le genou** : `main_relax` ouverte (pas un poing), doigts qui retombent devant le genou, pouce à part.
   J'ai comparé 6 orientations au banc d'essai : celle d'origine reste la plus naturelle, donc je l'ai gardée.
5. **Tél vu de dos (capture 4)** : nouvelle fonction locale `tel_dos_t`, qui remplace `MN.main_tel_dos` pour les deux persos assis au tél.
   Le poing reste une seule forme lue par 3 plis courts. Le pouce n'est plus un boudin posé en travers devant les doigts :
   il est côté écran, donc derrière le tél, et on ne voit que sa base. Le tél passe devant le pouce et derrière les doigts.
6. **Tél à l'oreille (capture 5)** : `phone_ear` est réécrite. La main est dessinée avant le tél, donc derrière lui.
   On voit les bouts des doigts dépasser de la coque côté nuque (2 plis doux) et la tranche de la main sous le tél.
   Plus rien sur la joue ni sur la bouche. La variante de face `tel_oreille` (absente du casting actuel) met aussi la main derrière.
7. **Main tendue vers la vape** (celui qui rit, plans R et F) : ce n'était plus une paume levée en moufle collée sur le poing
   du vapoteur. `TEND_DANG` passe de -0.4 à 1.9 : main ouverte, doigts vers le pote, glissée sous son poing.
8. La vape (`vape_main`) et la clope (`clope_main`) passaient déjà par la bibliothèque refaite (poing plein, plis doux) : je n'y ai pas touché.

## Ce qui reste imparfait (honnêtement)
- La main tendue chevauche encore un peu le poing du vapoteur : son pouce passe sur les doigts du vapoteur. Ça se lit
  (il prend la vape), mais deux mains de couleurs différentes qui se touchent restent un endroit fragile.
- Le dos de main du tél à l'oreille est éclairci pour se détacher de la tête. À 3x, la partie sous le tél fait un peu
  « masse » ; à taille réelle, elle se lit comme une main derrière le tél.
- Les pouces de `main_relax`, `main_poing` et `main_clope` gardent leur propre contour : c'est la règle de la bibliothèque
  (« pouce à part »). Sur la main de la clope, l'index et le pouce restent deux formes allongées côte à côte.
- La main sur le genou reste petite et simple (bloc de doigts + 3 plis) : c'est le style de `main_relax`.
- Je n'ai changé ni les jambes, ni les persos, ni le décor, ni la lumière, ni les cadrages.
