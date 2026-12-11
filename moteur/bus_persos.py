"""Bus de nuit : les persos, posés dans le décor validé (bus_decor.py, inchangé visuellement).
Les gens assis de face réutilisent le dessin assis de la laverie (laverie.seated_at, v22 corrigée le 10 déc. : cuisses,
mains), importé sans modification.

  python bus_persos.py x.mp4 20 --planche sortie.png [t]      (dossier de travail avec drive.npz, comme metro.py)
"""
import os, sys, math
os.environ.setdefault("LOOK_SEED", "bus")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cairo
import bus_decor as B
import laverie as L
import persos as PS

UNITS_PER_M = 395.0          # échelle du dessin des persos (laverie : assise 0,45 m = 168 unités)


def seated_hero_draw(p, side, row, xseat, shade=1.0):
    """Retourne une fonction (c, t) qui dessine p assis sur la place (side, row), centre x = xseat."""
    def f(c, t):
        o = (xseat, 0.47, row + 0.16)                    # dessus de l'assise, un peu en arrière du nez du siège
        if B.CAM.depth(o) < 0.25:
            return
        x, y = B.CAM.P(o)
        k = B.CAM.F / B.CAM.depth(o) / UNITS_PER_M
        c.save()
        c.push_group()
        L.seated_at(c, dict(p, s=k), t, x, y, shade)
        pat = c.pop_group()
        c.set_source(pat); c.paint()
        # lumière du bus : froid des LED par-dessus, un peu de brume de profondeur
        c.save(); c.set_operator(cairo.OPERATOR_ATOP)
        c.set_source_rgba(0.35, 0.42, 0.7, 0.10); c.mask(pat); c.restore()
        c.restore()
    return f


XL_WIN = (-B.XW + 0.12 + (-B.XW + 0.12 + -B.AISLE - 0.03) / 2) / 2      # centre de la place côté vitre (gauche)
HERO = dict(L.HERO, head_lean=-0.14, legs="adosse")
B.SEATED[(-1, B.HERO_ROW)] = [seated_hero_draw(HERO, -1, B.HERO_ROW, XL_WIN - 0.01)]

# plan M : lui de face, caméra placée dans la rangée de devant (masquée), la vitre à sa droite (à gauche de l'image)
B.SHOTDEF["M"] = ((-0.78, 1.22, 1.75, 0.0, -0.10, 980), (-0.80, 1.22, 1.95, 0.0, -0.10, 1000))
B.SHOT_HIDE["M"] = {(-1, 2.38), (-1, 1.55)}
# plan C : gros plan visage, tête contre la vitre
B.SHOTDEF["C"] = ((-0.86, 1.20, 2.45, 0.0, -0.02, 1100), (-0.87, 1.20, 2.55, 0.0, -0.02, 1150))
B.SHOT_HIDE["C"] = {(-1, 2.38), (-1, 1.55)}
B.SHOTS.update({n: B.make_shot(n) for n in ("M", "C")})

if __name__ == "__main__":
    if "--planche" in sys.argv:
        i = sys.argv.index("--planche")
        B.planche(sys.argv[i + 1], float(sys.argv[i + 2]) if len(sys.argv) > i + 2 else 3.0)
