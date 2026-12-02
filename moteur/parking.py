"""Scénario « parking » : la nuit, des potes traînent dehors sur un parking, un gars au milieu écoute la musique dans ses écouteurs.

Rendu 2D cairo -> ffmpeg, même entrées que cut.py (drive.npz, extract.wav) et même sortie (video.mp4).
Usage : python parking.py video.mp4 <durée> [--still t1,t2,...]   (--still : écrit des images PNG au lieu de la vidéo)
"""
import cairo, hashlib, json, math, os, random, subprocess, sys
import numpy as np

W, H, FPS = 1080, 1920, 30
DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 20.0
OUT = sys.argv[1] if len(sys.argv) > 1 else "parking.mp4"
INK = (0.05, 0.03, 0.1)
ARTISTE = os.environ.get("ARTISTE", "Artiste")
MORCEAU = os.environ.get("MORCEAU", "Titre")
VILLE = os.environ.get("VILLE", "paris")
HEURE = os.environ.get("HEURE", "02:14")
SEED = os.environ.get("LOOK_SEED", "parking")
FONT_TITLE = "Arial" if sys.platform == "win32" else "Archivo Black"

D = np.load("drive.npz")
BEATS, ENV, BASS = D["beats"], D["env"], D["bass"]


def fv(arr, t):
    return float(arr[min(len(arr) - 1, max(0, int(t * FPS)))])


def beat_phase(t):
    i = int(np.searchsorted(BEATS, t)) - 1
    if i < 0:
        return 0.0, 0
    nxt = BEATS[i + 1] if i + 1 < len(BEATS) else BEATS[i] + 0.44
    return (t - BEATS[i]) / max(0.05, nxt - BEATS[i]), i


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


# ------------------------------------------------------------------ outils de dessin « papier découpé »
def circle(c, x, y, r):
    c.new_sub_path(); c.arc(x, y, r, 0, 2 * math.pi)


def ell(c, x, y, rx, ry, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(rx, ry); c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()


def rrect(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); c.close_path()


def piece(c, build, fill, ink=INK, lw=3.5, shadow=True):
    if shadow:
        c.save(); c.translate(6, 7); build(); c.set_source_rgba(0, 0, 0, 0.35); c.fill(); c.restore()
    build()
    if isinstance(fill, cairo.Pattern):
        c.set_source(fill)
    else:
        c.set_source_rgb(*fill)
    c.fill_preserve(); c.set_source_rgb(*ink); c.set_line_width(lw); c.stroke()


def limb(c, a, b, col, w, ink=INK):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for ww, cc in ((w + 7, ink), (w, col)):
        c.move_to(*a); c.line_to(*b); c.set_source_rgb(*cc); c.set_line_width(ww); c.stroke()


def limb2(c, a, m, b, col, w, ink=INK):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for ww, cc in ((w + 7, ink), (w, col)):
        c.move_to(*a); c.line_to(*m); c.line_to(*b); c.set_source_rgb(*cc); c.set_line_width(ww); c.stroke()


def glow(c, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()


def lit(col, f, add=0.0):
    return tuple(min(1.0, v * f + add) for v in col)


def ik(a, b, l1, l2, bend=1):
    """Coude d'un bras à deux segments qui va de a vers b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = max(1e-3, min(math.hypot(dx, dy), l1 + l2 - 1))
    ang = math.atan2(dy, dx)
    cosA = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)
    A = math.acos(max(-1, min(1, cosA)))
    e = ang + bend * A
    ex, ey = a[0] + l1 * math.cos(e), a[1] + l1 * math.sin(e)
    # on recalcule la main pour respecter la longueur si trop loin
    return (ex, ey), (a[0] + dx * (d / max(1e-3, math.hypot(dx, dy))), a[1] + dy * (d / max(1e-3, math.hypot(dx, dy))))


# ------------------------------------------------------------------ palettes
SKINS = {"claire": (0.97, 0.82, 0.71), "doree": (0.95, 0.8, 0.63), "mate": (0.86, 0.66, 0.5), "metisse": (0.73, 0.5, 0.34),
         "foncee": (0.47, 0.3, 0.2), "ebene": (0.36, 0.22, 0.15)}
HAIRCOLS = {"brun": (0.16, 0.1, 0.07), "noir": (0.06, 0.045, 0.05), "chatain": (0.32, 0.19, 0.1), "blond": (0.74, 0.58, 0.33)}
FITS = {"noir": (0.13, 0.13, 0.15), "marine": (0.1, 0.14, 0.27), "kaki": (0.3, 0.31, 0.21), "bordeaux": (0.38, 0.1, 0.15),
        "gris": (0.44, 0.44, 0.47), "creme": (0.86, 0.82, 0.73), "blanc": (0.93, 0.93, 0.94), "vert": (0.12, 0.3, 0.26), "orange": (0.82, 0.4, 0.14)}
PANTS = {"jean": (0.17, 0.22, 0.38), "noir": (0.1, 0.1, 0.12), "gris": (0.33, 0.33, 0.36), "beige": (0.67, 0.6, 0.47), "kaki": (0.27, 0.3, 0.2)}

try:
    LOOK = json.loads(os.environ.get("LOOK", "{}"))
except Exception:
    LOOK = {}
rr = random.Random(int(hashlib.md5(SEED.encode()).hexdigest()[:8], 16))


def pick(d, k):
    return d[k] if k in d else rr.choice(list(d.values()))


# cast v2 : tous en noir (tenues différentes), couleurs sur chaussures et couvre-chefs, éparpillés
import persos as PS
from persos import person, seated, vape_cloud, camping_chair, BLACKS, ACCENTS
for _k, _v in (("RIM", PS.RIM),):
    pass
HATS = ["bonnet", "casquette", None, None, "casquette_dos"]
HATCOLS = ["rouge", "beige", "vert", "bleu", "creme", "orange", "noir", "blanc"]
SHOES = ["blanc", "blanc", "gris", "rouge", "orange", "beige", "noir"]


def mk(role, kind, x, y, s, turn=0.0, **kw):
    sk = rr.choice(["claire", "doree", "mate", "metisse", "foncee", "ebene"])
    p = dict(role=role, kind=kind, x=x, y=y, s=s, turn=turn, seed=rr.uniform(0, 9), outfit=rr.choice(PS.OUTFITS),
             fit=rr.choice(BLACKS), pants=rr.choice(BLACKS), shoes=ACCENTS[rr.choice(SHOES)], skin=SKINS[sk],
             hair=rr.choice(["taper", "buzz", "boucles", "buzz"]), hc=HAIRCOLS[rr.choice(["noir", "noir", "brun", "chatain"])],
             hat=rr.choice(HATS), hatcol=rr.choice(HATCOLS), beard=rr.choice([None, "rase", "courte", None]),
             stripe=rr.choice([None, None, "blanc", "rouge"]))
    p.update(kw)
    if p.get("hat") == "capuche":
        p["hat"] = None
    if p["outfit"] != "survet":
        p["stripe"] = None
    return p


def make_cast():
    """9 potes + le héros. Vues variées : face, 3/4, profil, dos."""
    return [
        mk("appel", "coffre", 150, 1262, 0.74, 0.4, hat="casquette", hatcol="beige"),                         # 1 assis sur le coffre
        mk("clope", "debout", 410, 1446, 0.76, 0.5, view="3/4", hat="bonnet", hatcol="rouge"),               # 2 clope, contre la Golf
        mk("clope", "debout", 525, 1552, 0.96, 0, view="profil", facing=1, outfit="survet", stripe="blanc", hat="casquette_dos", hatcol="noir"),   # 3 clope, face à face
        mk("talker", "debout", 815, 1556, 0.96, 0, view="profil", facing=-1, hat=None, beard="courte"),       # 4 il lui parle
        mk("listen2", "debout", 290, 1700, 1.05, 0, back=True, hat="bonnet", hatcol="noir"),                 # 5 de dos, devant
        mk("clope", "debout", 1320, 1430, 0.72, -0.4, hat=None, outfit="doudoune"),                          # 6 clope derrière
        mk("phone", "chaise", 1565, 1608, 0.95, -0.35, chair=(0.12, 0.17, 0.32), hat="bonnet", hatcol="bleu"),   # 7 sur sa chaise, téléphone
        mk("foot", "debout", 1810, 1478, 0.84, 0.3, hat="bonnet", hatcol="vert", outfit="coupevent"),        # 8 la brésilienne
        mk("foot2", "debout", 2030, 1468, 0.84, 0, view="profil", facing=-1, hat=None),                       # 9 son partenaire
        dict(mk("listener", "chaise", 1100, 1645, 1.08, 0.0, outfit="survet", fit=(0.2, 0.09, 0.28), stripe=None, hat="casquette_dos", hatcol="noir",
                hair="boucles_mi", hc=(0.13, 0.075, 0.045), skin=(0.78, 0.56, 0.4), phone_hand=True, shoes=ACCENTS["blanc"], pants=BLACKS[0],
                beard="bouc", armrest=True, smoke=True, chair=(0.15, 0.32, 0.26)), hero=True),
    ]


K_HERO_HAT = LOOK.get("hatcol", "creme")
CAST = make_cast()
CEN = dict(x=1100, y=1100, s=1.05)
FG = mk("listen2", "dos", 1640, 2330, 1.7, 0.0, back=True, hat="bonnet", hatcol="noir")


# ------------------------------------------------------------------ décor fixe (pré-rendu, 2200 x 2400)
WW, WH = 2200, 2400
BG = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW, WH)          # plan proche (mur, voitures, sol, lampadaires)
FAR = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW, WH)         # plan lointain (ciel, immeubles)
LAMPS = [(560, 1330), (1100, 1330), (1640, 1330)]      # pieds des lampadaires
LAMP_TOP = 520


def draw_building(c, x, y, w, h, col, win_col, seed, density=0.45):
    r = random.Random(seed)
    piece(c, lambda: c.rectangle(x, y, w, h), col, lw=3, shadow=False)
    cols, rows = int(w // 46), int(h // 70)
    for i in range(cols):
        for j in range(rows):
            if r.random() < density:
                wx, wy = x + 16 + i * (w - 32) / max(1, cols), y + 24 + j * 70
                warm = r.choice([(1, 0.78, 0.42), (1, 0.7, 0.3), (0.85, 0.9, 1), (1, 0.85, 0.55)])
                c.rectangle(wx, wy, 24, 34); c.set_source_rgb(*lit(warm, r.uniform(0.7, 1.0))); c.fill()
            else:
                c.rectangle(x + 16 + i * (w - 32) / max(1, cols), y + 24 + j * 70, 24, 34); c.set_source_rgb(*lit(col, 0.7)); c.fill()


def draw_car(c, x, y, w, kind, col, face_right):
    """Voiture de profil, y = sol. Phares d'un côté, feux rouges de l'autre."""
    c.save(); c.translate(x, y)
    if not face_right:
        c.scale(-1, 1)
    h = w * (0.36 if kind == "hatch" else 0.4 if kind == "suv" else 0.32)
    top = -h
    def body():
        c.move_to(-w / 2, -h * 0.22)
        c.curve_to(-w / 2, -h * 0.5, -w * 0.45, -h * 0.55, -w * 0.38, -h * 0.58)
        c.curve_to(-w * 0.3, -h * 0.95, -w * 0.16, top, -w * 0.02, top)
        c.curve_to(w * 0.16, top, w * 0.24, -h * 0.9, w * 0.3, -h * 0.58)
        c.curve_to(w * 0.44, -h * 0.55, w / 2, -h * 0.45, w / 2, -h * 0.22)
        c.line_to(w / 2, -h * 0.1); c.line_to(-w / 2, -h * 0.1); c.close_path()
    piece(c, body, col, lw=3.5)
    def win():
        c.move_to(-w * 0.31, -h * 0.6); c.curve_to(-w * 0.25, -h * 0.88, -w * 0.15, -h * 0.9, -w * 0.02, -h * 0.9)
        c.curve_to(w * 0.12, -h * 0.9, w * 0.17, -h * 0.82, w * 0.23, -h * 0.6); c.close_path()
    g = cairo.LinearGradient(0, -h * 0.9, 0, -h * 0.6)
    g.add_color_stop_rgb(0, 0.28, 0.33, 0.5); g.add_color_stop_rgb(1, 0.1, 0.12, 0.2)
    piece(c, win, g, lw=2.5, shadow=False)
    c.move_to(-w * 0.05, -h * 0.9); c.line_to(-w * 0.05, -h * 0.6); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    for wx in (-w * 0.3, w * 0.3):
        piece(c, lambda wx=wx: circle(c, wx, -h * 0.12, h * 0.2), (0.08, 0.08, 0.1), lw=3, shadow=False)
        piece(c, lambda wx=wx: circle(c, wx, -h * 0.12, h * 0.1), (0.55, 0.56, 0.6), lw=2, shadow=False)
    ell(c, w * 0.46, -h * 0.34, 16, 9); c.set_source_rgb(1, 0.96, 0.8); c.fill()          # phare
    ell(c, -w * 0.47, -h * 0.36, 8, 11); c.set_source_rgb(0.9, 0.1, 0.12); c.fill()        # feu arrière
    c.restore()


def build_bg():
    f = cairo.Context(FAR)
    g = cairo.LinearGradient(0, 0, 0, 1350)
    g.add_color_stop_rgb(0, 0.04, 0.035, 0.12); g.add_color_stop_rgb(0.5, 0.11, 0.08, 0.25); g.add_color_stop_rgb(0.85, 0.3, 0.16, 0.33); g.add_color_stop_rgb(1, 0.5, 0.25, 0.35)
    f.set_source(g); f.rectangle(0, 0, WW, 1420); f.fill()
    r = random.Random(11)
    for _ in range(80):
        f.set_source_rgba(1, 1, 1, r.uniform(0.12, 0.55)); circle(f, r.uniform(0, WW), r.uniform(0, 650), r.uniform(1.0, 2.4)); f.fill()
    glow(f, 1720, 360, 260, (0.95, 0.9, 1), 0.25)
    piece(f, lambda: circle(f, 1720, 360, 60), (0.97, 0.95, 0.88), lw=3, shadow=False)
    # silhouette lointaine de la ville (tour Eiffel minuscule au loin + tours) noyée dans la brume
    f.set_source_rgba(0.2, 0.13, 0.3, 1)
    for (x, w, h) in [(0, 180, 210), (170, 140, 280), (300, 220, 190), (520, 120, 320), (640, 260, 230), (900, 160, 300), (1070, 220, 210), (1290, 150, 350), (1440, 260, 240), (1700, 170, 300), (1870, 330, 220)]:
        f.rectangle(x, 1300 - h - 200, w, h + 220); f.fill()
    for (x, y, w, h, sd) in [(-30, 760, 330, 600, 1), (330, 620, 270, 740, 2), (640, 860, 320, 500, 3), (980, 690, 290, 670, 4),
                             (1300, 800, 320, 560, 5), (1650, 590, 300, 770, 6), (1950, 740, 320, 620, 7)]:
        draw_building(f, x, y, w, h, (0.15, 0.13, 0.27), None, sd * 5, 0.34)
        f.set_source_rgba(0.08, 0.05, 0.16, 0.9); f.rectangle(x + w - 34, y, 34, h); f.fill()      # face d'ombre = volume
        f.set_source_rgba(1, 0.2, 0.25, 0.9); circle(f, x + w / 2, y - 10, 5); f.fill()            # balise rouge
    g = cairo.LinearGradient(0, 900, 0, 1400)                                                     # brume orangée de la ville
    g.add_color_stop_rgba(0, 0.6, 0.3, 0.4, 0.0); g.add_color_stop_rgba(1, 0.75, 0.42, 0.42, 0.35)
    f.set_source(g); f.rectangle(0, 900, WW, 500); f.fill()

    c = cairo.Context(BG)
    # immeubles de la cité, proches : barres avec balcons
    for (x, y, w, h, sd) in [(-60, 980, 420, 420, 8), (300, 930, 460, 470, 9), (1250, 960, 400, 440, 10), (1600, 900, 460, 500, 11), (2010, 990, 260, 410, 12)]:
        draw_building(c, x, y, w, h, (0.11, 0.09, 0.2), None, sd * 9, 0.42)
        for j in range(int(h // 70)):
            c.set_source_rgba(0.04, 0.03, 0.09, 0.85); c.rectangle(x + 6, y + 62 + j * 70, w - 12, 8); c.fill()  # balcons
        c.set_source_rgba(0.03, 0.02, 0.08, 0.75); c.rectangle(x + w - 46, y, 46, h); c.fill()
    piece(c, lambda: c.rectangle(-20, 1300, WW + 40, 90), (0.19, 0.17, 0.25), lw=3.5, shadow=False)
    for i in range(0, WW, 46):
        c.set_source_rgb(0.08, 0.18, 0.14); ell(c, i + 20, 1296, 36, 26 + (i * 7 % 19)); c.fill()
        c.set_source_rgba(0.2, 0.4, 0.3, 0.5); ell(c, i + 14, 1286, 16, 10); c.fill()
    g = cairo.LinearGradient(0, 1380, 0, WH)
    g.add_color_stop_rgb(0, 0.15, 0.14, 0.22); g.add_color_stop_rgb(0.4, 0.09, 0.08, 0.15); g.add_color_stop_rgb(1, 0.05, 0.04, 0.09)
    c.set_source(g); c.rectangle(-20, 1385, WW + 40, WH); c.fill()
    r = random.Random(3)
    for _ in range(26):                                                    # flaques
        x, y = r.uniform(100, WW - 100), r.uniform(1620, 2150)
        c.set_source_rgba(0.02, 0.02, 0.06, 0.55); ell(c, x, y, r.uniform(60, 190), r.uniform(10, 26)); c.fill()
    c.set_source_rgba(0.9, 0.9, 0.95, 0.25)
    for i in range(-2, 20):
        x = i * 130
        c.move_to(x, 1405); c.line_to(x + 18, 1405); c.line_to(x - 72, 1560); c.line_to(x - 92, 1560); c.close_path(); c.fill()
    draw_car(c, 560, 1430, 1040, "hatch", (0.07, 0.07, 0.09), True)      # golf noire (derrière le groupe à gauche)
    draw_car(c, 1930, 1425, 1080, "suv", (0.55, 0.56, 0.6), False)
    for (lx, ly) in LAMPS:
        piece(c, lambda lx=lx, ly=ly: rrect(c, lx - 11, LAMP_TOP, 22, ly - LAMP_TOP, 6), (0.2, 0.2, 0.26), lw=3, shadow=False)
        piece(c, lambda lx=lx: rrect(c, lx - 80, LAMP_TOP - 14, 100, 26, 12), (0.2, 0.2, 0.26), lw=3, shadow=False)
        piece(c, lambda lx=lx: rrect(c, lx - 108, LAMP_TOP - 6, 56, 20, 9), (1, 0.93, 0.7), lw=3, shadow=False)


def blurred(src, k=7):
    small = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW // k, WH // k)
    c = cairo.Context(small); c.scale(1 / k, 1 / k); c.set_source_surface(src, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint()
    return small


build_bg()
FAR_B, BG_B = blurred(FAR, 6), blurred(BG, 4)


def lamp_lights(c, t):
    """Cônes et halos des lampadaires (au-dessus du décor, sous les gens)."""
    for i, (lx, ly) in enumerate(LAMPS):
        fl = 1.0 if i != 0 else (0.82 + 0.18 * (math.sin(t * 17) > -0.3) * (1 if int(t * 1.3) % 7 else 0.6))   # le lampadaire de gauche grésille
        k = (1.15 if i == 1 else 0.85) * fl
        x0, y0 = lx - 80, LAMP_TOP + 8
        g = cairo.LinearGradient(x0, y0, x0, 1560)
        g.add_color_stop_rgba(0, 1, 0.86, 0.5, 0.42 * k); g.add_color_stop_rgba(1, 1, 0.78, 0.4, 0.05 * k)
        c.move_to(x0 - 14, y0); c.line_to(x0 + 14, y0); c.line_to(x0 + 330, 1580); c.line_to(x0 - 330, 1580); c.close_path()
        c.set_source(g); c.fill()
        glow(c, x0, y0 + 4, 150, (1, 0.9, 0.6), 0.55 * k)
        c.save(); c.translate(x0, 1570); c.scale(1, 0.22); glow(c, 0, 0, 460, (1, 0.84, 0.5), 0.32 * k); c.restore()


# ------------------------------------------------------------------ personnages
RIM = {"l": (0.62, 0.42, 1.0), "r": (1.0, 0.72, 0.45), "k": 0.42}     # liseré de lumière (gauche froid, droite chaud), réglable par scénario


def head_path(c, hx, hy, R):
    """Tête en œuf : crâne rond, mâchoire marquée, menton."""
    c.new_sub_path()
    c.move_to(hx, hy - 1.04 * R)
    for sx in (1, -1):
        if sx == 1:
            c.curve_to(hx + 0.62 * R, hy - 1.04 * R, hx + 0.98 * R, hy - 0.6 * R, hx + 0.97 * R, hy - 0.05 * R)
            c.curve_to(hx + 0.96 * R, hy + 0.45 * R, hx + 0.74 * R, hy + 0.84 * R, hx + 0.34 * R, hy + 1.01 * R)
            c.curve_to(hx + 0.14 * R, hy + 1.09 * R, hx - 0.14 * R, hy + 1.09 * R, hx - 0.34 * R, hy + 1.01 * R)
        else:
            c.curve_to(hx - 0.74 * R, hy + 0.84 * R, hx - 0.96 * R, hy + 0.45 * R, hx - 0.97 * R, hy - 0.05 * R)
            c.curve_to(hx - 0.98 * R, hy - 0.6 * R, hx - 0.62 * R, hy - 1.04 * R, hx, hy - 1.04 * R)
    c.close_path()


def rim(c, path, x0, x1, k=1.0):
    """Liseré de lumière sur les deux bords d'une forme (donne du volume, effet « clip »)."""
    w = x1 - x0
    c.save(); path(); c.clip(); c.set_operator(cairo.OPERATOR_ADD)
    for (xa, xb, col) in ((x0, x0 + 0.3 * w, RIM["l"]), (x1, x1 - 0.3 * w, RIM["r"])):
        g = cairo.LinearGradient(xa, 0, xb, 0)
        g.add_color_stop_rgba(0, *col, RIM["k"] * k); g.add_color_stop_rgba(0.35, *col, RIM["k"] * k * 0.35); g.add_color_stop_rgba(1, *col, 0)
        c.set_source(g); c.paint()
    c.restore()


def draw_hand(c, x, y, skin, sx=1, r=24):
    """Main en papier découpé : paume + pouce."""
    piece(c, lambda: ell(c, x - sx * r * 0.72, y - r * 0.25, r * 0.36, r * 0.55, -sx * 0.5), lit(skin, 0.95), lw=2.6, shadow=False)
    piece(c, lambda: ell(c, x, y, r * 0.88, r * 1.02), skin, lw=3, shadow=False)
    c.move_to(x - r * 0.35, y + r * 0.55); c.line_to(x - r * 0.35, y + r * 0.9); c.move_to(x + r * 0.05, y + r * 0.62); c.line_to(x + r * 0.05, y + r * 0.98)
    c.set_source_rgba(*lit(skin, 0.6), 0.8); c.set_line_width(2.2); c.stroke()


def hair_back(c, p, hx, hy, R):
    h, col = p["hair"], p["hc"]
    if h == "afro":
        piece(c, lambda: ell(c, hx, hy - 18, R * 1.35, R * 1.3), col, lw=3, shadow=False)
    elif h == "hood":
        piece(c, lambda: ell(c, hx, hy - 4, R * 1.28, R * 1.22), p["fit"], lw=3.5, shadow=False)
    elif h == "tresses":
        for k in range(-3, 4):
            limb(c, (hx + k * R * 0.28, hy - R * 0.4), (hx + k * R * 0.36, hy + R * 1.5), col, 12)


def hair_front(c, p, hx, hy, R, t):
    h, col = p["hair"], p["hc"]
    if h in ("buzz", "taper", "cap", "boucles", "tresses", "afro"):
        def cap():
            c.new_sub_path(); c.arc(hx, hy - R * 0.02, R * 1.02, math.pi * 1.04, math.pi * 1.96); c.line_to(hx + R * 0.9, hy - R * 0.5 - (6 if h == "taper" else 0)); c.curve_to(hx + R * 0.4, hy - R * 0.72, hx - R * 0.4, hy - R * 0.72, hx - R * 0.9, hy - R * 0.5 - (6 if h == "taper" else 0)); c.close_path()
        if h == "cap":
            piece(c, cap, lit(p["fit"], 0.8), lw=3.5, shadow=False)
            piece(c, lambda: rrect(c, hx - R * 0.95, hy - R * 0.58, R * 1.9, R * 0.2, 8), lit(p["fit"], 0.62), lw=3, shadow=False)
            piece(c, lambda: ell(c, hx + R * 0.1, hy - R * 0.34, R * 1.1, R * 0.17), lit(p["fit"], 0.62), lw=3, shadow=False)
        else:
            vol = {"taper": 0.1, "buzz": 0.03, "boucles": 0.12, "tresses": 0.06, "afro": 0.05}.get(h, 0.06)
            def cap():
                c.save(); c.translate(hx, hy); c.scale(1 + vol * 0.4, 1 + vol); c.translate(-hx, -hy); head_path(c, hx, hy - R * vol * 0.3, R); c.restore()
            def line():                                                  # ligne d'implantation : tempes plus basses
                c.move_to(hx - R * 1.2, hy + R * 0.05); c.line_to(hx - R * 0.98, hy - R * 0.12)
                c.curve_to(hx - R * 0.82, hy - R * 0.55, hx - R * 0.4, hy - R * 0.6, hx, hy - R * 0.58)
                c.curve_to(hx + R * 0.4, hy - R * 0.6, hx + R * 0.82, hy - R * 0.55, hx + R * 0.98, hy - R * 0.12)
                c.line_to(hx + R * 1.2, hy + R * 0.05); c.line_to(hx + R * 1.2, hy - R * 1.6); c.line_to(hx - R * 1.2, hy - R * 1.6); c.close_path()
            c.save(); line(); c.clip()
            piece(c, cap, col, lw=3, shadow=False)
            c.restore()
            c.save(); line(); c.clip(); cap(); c.clip()                                    # reflet brillant dans les cheveux
            c.set_source_rgba(*lit(col, 1.0, 0.35), 0.35)
            c.move_to(hx - R * 0.5, hy - R * 0.9); c.curve_to(hx - R * 0.1, hy - R * 1.02, hx + R * 0.3, hy - R * 0.98, hx + R * 0.55, hy - R * 0.82)
            c.set_line_width(R * 0.12); c.stroke()
            for k in range(-5, 6):                                       # mèches (texture)
                c.move_to(hx + k * R * 0.16, hy - R * 0.62); c.line_to(hx + k * R * 0.19, hy - R * 0.95)
            c.set_source_rgba(*lit(col, 1.0, 0.18), 0.35); c.set_line_width(2.2); c.stroke()
            if h == "taper":                                             # dégradé sur les côtés
                for sx in (-1, 1):
                    g = cairo.LinearGradient(0, hy + R * 0.1, 0, hy - R * 0.5)
                    c.save(); c.rectangle(hx + (R * 0.55 if sx > 0 else -R * 1.3), hy - R * 0.6, R * 0.75, R * 0.8); c.clip()
                    g.add_color_stop_rgba(0, *p["skin"], 0.6); g.add_color_stop_rgba(1, *p["skin"], 0)
                    c.set_source(g); c.paint(); c.restore()
                    continue
                    c.set_source(g); c.paint()
            c.restore()
            if h == "boucles":
                for k in range(-4, 5):
                    piece(c, lambda k=k: circle(c, hx + k * R * 0.21, hy - R * 0.86 + abs(k) * 4, R * 0.26), col, lw=2.5, shadow=False)
    if h == "hood":
        def hole():
            ell(c, hx, hy + 2, R * 0.92, R * 0.95)
        c.save(); hole(); c.clip(); c.restore()


def face(c, p, hx, hy, R, mouth, eyes_open, gaze_x, gaze_y, brow, t, smile=0.0):
    skin, tu = p["skin"], p.get("turn", 0.0)
    for sx in (-1, 1):                                   # oreilles : celle du côté où il tourne la tête se cache
        vis = 1 - max(0.0, sx * tu) * 1.6
        if vis > 0.15:
            piece(c, lambda sx=sx, vis=vis: ell(c, hx + sx * R * (0.97 - 0.1 * abs(tu)), hy + R * 0.08, R * 0.16 * vis, R * 0.24), lit(skin, 0.9), lw=3, shadow=False)
    for sx in (-1, 1):                                    # creux de l'oreille
        vis = 1 - max(0.0, sx * tu) * 1.6
        if vis > 0.4:
            ell(c, hx + sx * R * (0.97 - 0.1 * abs(tu)), hy + R * 0.1, R * 0.07 * vis, R * 0.13); c.set_source_rgba(*lit(skin, 0.6), 0.8); c.fill()
    piece(c, lambda: head_path(c, hx, hy, R), skin, lw=3.5, shadow=False)
    c.save(); head_path(c, hx, hy, R); c.clip()
    fx = hx + tu * R * 0.34
    for sx in (-1, 1):                                    # joues
        ell(c, fx + sx * R * 0.5, hy + R * 0.32, R * 0.2, R * 0.12); c.set_source_rgba(0.85, 0.3, 0.3, 0.06); c.fill()
    beard = p.get("beard")
    if beard:                                             # barbe courte / mal rasé
        c.move_to(hx - R, hy + R * 0.25); c.curve_to(hx - R * 0.6, hy + R * 0.42, hx - R * 0.25, hy + R * 0.38, hx, hy + R * 0.4)
        c.curve_to(hx + R * 0.25, hy + R * 0.38, hx + R * 0.6, hy + R * 0.42, hx + R, hy + R * 0.25); c.line_to(hx + R, hy + 1.3 * R); c.line_to(hx - R, hy + 1.3 * R); c.close_path()
        c.set_source_rgba(*p["hc"], 0.85 if beard == "courte" else 0.32); c.fill()
        ell(c, fx + tu * R * 0.06, hy + R * 0.56, R * 0.3, R * 0.11); c.set_source_rgb(*skin); c.fill()   # autour de la bouche
    c.restore()
    rim(c, lambda: head_path(c, hx, hy, R), hx - R, hx + R)
    # ombre douce du côté opposé à la lumière (lampadaire au-dessus) : bas du visage
    c.save(); head_path(c, hx, hy, R); c.clip()
    g = cairo.LinearGradient(0, hy - R, 0, hy + R)
    g.add_color_stop_rgba(0, 1, 0.9, 0.7, 0.10); g.add_color_stop_rgba(0.6, 0, 0, 0, 0.0); g.add_color_stop_rgba(1, 0.1, 0.0, 0.15, 0.22)
    c.set_source(g); c.paint(); c.restore()
    return skin


def face_details(c, p, hx, hy, R, mouth, eyes_open, gx, gy, brow, smile):
    tu = p.get("turn", 0.0)
    fx = hx + tu * R * 0.34                              # le visage glisse vers le côté où il regarde (3/4)
    lid = 0.42 if p["role"] == "listener" else 0.25       # paupières lourdes = air posé
    for sx in (-1, 1):
        far = max(0.0, sx * tu)                          # l'œil côté rotation est plus étroit
        ex, ey = fx + sx * R * 0.34 * (1 - 0.3 * abs(tu)), hy - R * 0.02
        rx, ry = R * 0.16 * (1 - 0.45 * far), R * 0.15
        if eyes_open > 0.25:
            ell(c, ex, ey, rx, ry); c.set_source_rgb(0.98, 0.97, 0.95); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke()
            c.save(); ell(c, ex, ey, rx, ry); c.clip()
            px_, py_ = ex + (gx + tu * 0.8) * rx * 0.55, ey + gy * ry * 0.4 + ry * 0.12
            circle(c, px_, py_, R * 0.11); c.set_source_rgb(*p.get("iris", (0.36, 0.22, 0.12))); c.fill()
            circle(c, px_, py_, R * 0.06); c.set_source_rgb(0.05, 0.03, 0.03); c.fill()
            circle(c, ex + (gx + tu * 0.8) * rx * 0.55 - R * 0.03, ey + gy * ry * 0.4 - R * 0.0, R * 0.025); c.set_source_rgb(1, 1, 1); c.fill()
            c.rectangle(ex - rx * 1.2, ey - ry * 1.2, rx * 2.4, ry * 2.4 * lid); c.set_source_rgb(*lit(p["skin"], 0.88)); c.fill()   # paupière
            c.restore()
            c.move_to(ex - rx * 1.05, ey - ry * (1 - 2.4 * lid) - ry * 0.2); c.line_to(ex + rx * 1.05, ey - ry * (1 - 2.4 * lid) - ry * 0.2)
            c.set_source_rgb(*INK); c.set_line_width(3.2); c.stroke()
        else:
            c.move_to(ex - rx, ey); c.curve_to(ex - rx * 0.4, ey + ry * 0.7, ex + rx * 0.4, ey + ry * 0.7, ex + rx, ey)
            c.set_source_rgb(*INK); c.set_line_width(3.8); c.stroke()
        bx = ex
        c.move_to(bx - rx * 1.3, ey - R * 0.27 + sx * brow * 3); c.curve_to(bx - rx * 0.4, ey - R * 0.35 - brow * 7, bx + rx * 0.5, ey - R * 0.35 - brow * 7, bx + rx * 1.3, ey - R * 0.28 - sx * brow * 3)
        c.set_source_rgb(*lit(p["hc"], 1.0)); c.set_line_width(7.5); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    nx = fx + tu * R * 0.18                              # nez
    c.move_to(nx - R * 0.02 * (1 if tu >= 0 else -1), hy + R * 0.02); c.curve_to(nx + tu * R * 0.16, hy + R * 0.22, nx + tu * R * 0.1, hy + R * 0.3, nx - tu * R * 0.08, hy + R * 0.3)
    c.set_source_rgba(*lit(p["skin"], 0.55), 0.95); c.set_line_width(3.4); c.stroke()
    for sx in (-1, 1):                                    # narines
        ell(c, nx + sx * R * 0.09, hy + R * 0.3, R * 0.045, R * 0.025); c.set_source_rgba(*lit(p["skin"], 0.45), 0.8); c.fill()
    mx, my = fx + tu * R * 0.06, hy + R * 0.56
    mw = R * (0.2 + 0.1 * mouth + 0.05 * smile) * (1 - 0.25 * abs(tu))
    if mouth > 0.08:
        ell(c, mx, my, mw, R * (0.04 + 0.19 * mouth)); c.set_source_rgb(0.25, 0.06, 0.08); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke()
        if mouth > 0.3:
            c.save(); ell(c, mx, my, mw, R * (0.04 + 0.19 * mouth)); c.clip()
            c.rectangle(mx - R * 0.4, my - R * 0.3, R * 0.8, R * 0.12 + 2); c.set_source_rgb(0.97, 0.97, 0.97); c.fill(); c.restore()
    else:
        c.move_to(mx - mw, my - smile * R * 0.05); c.curve_to(mx - mw * 0.4, my + R * (0.05 + 0.1 * smile), mx + mw * 0.4, my + R * (0.05 + 0.1 * smile), mx + mw, my - smile * R * 0.05)
        c.set_source_rgb(*INK); c.set_line_width(3.5); c.stroke()
        c.save(); ell(c, mx, my + R * 0.09, mw * 0.55, R * 0.05); c.set_source_rgba(*lit(p["skin"], 0.78), 0.9); c.fill(); c.restore()   # lèvre du bas


def talk_amount(t, seed):
    """Bouche qui parle (indépendante de la musique) : salves de syllabes."""
    n = math.floor((t + seed) / 1.7)
    on = random.Random(n * 17 + int(seed * 10)).random() < 0.72
    if not on:
        return 0.0
    return max(0.0, 0.5 + 0.5 * math.sin((t + seed) * 17)) * 0.8


def blink_on(t, seed, period=3.4):
    u = t + seed
    n = math.floor(u / period)
    bt = random.Random(n * 31 + int(seed * 100)).uniform(0.2, period - 0.3)
    return 0 <= (u - n * period) - bt < 0.13


PUFFS = []   # nuages de vape : (x, y, t0)


def sneaker(c, x, y, sx, col):
    piece(c, lambda: (c.move_to(x - sx * 30, y - 22), c.curve_to(x - sx * 10, y - 34, x + sx * 30, y - 26, x + sx * 46, y - 6), c.line_to(x + sx * 46, y + 8), c.line_to(x - sx * 40, y + 8), c.curve_to(x - sx * 44, y - 4, x - sx * 40, y - 18, x - sx * 30, y - 22), c.close_path()), col, lw=3, shadow=False)
    c.rectangle(min(x - sx * 40, x + sx * 46), y + 1, 86, 8); c.set_source_rgb(0.96, 0.96, 0.95) if sum(col) < 1.5 else c.set_source_rgb(0.82, 0.82, 0.84); c.fill()
    acc = (0.95, 0.95, 0.95) if sum(col) < 1.5 else (0.15, 0.15, 0.18)
    c.move_to(x - sx * 18, y - 4); c.curve_to(x, y - 8, x + sx * 14, y - 16, x + sx * 30, y - 20); c.set_source_rgba(*acc, 0.85); c.set_line_width(4); c.stroke()


def person(c, p, t, shade=1.0):
    """Dessine un personnage debout, de face. (x, y) = centre des pieds. Les poses dépendent du rôle."""
    role, s, seed = p["role"], p["s"], p["seed"]
    ph, idx = beat_phase(t)
    bass = fv(BASS, t)
    c.save(); c.translate(p["x"], p["y"]); c.scale(s, s)
    # ombre au sol
    c.save(); c.scale(1, 0.18); glow(c, 0, 0, 150, (0, 0, 0), 0.55); c.restore()
    fit, pants, skin = lit(p["fit"], shade), lit(p["pants"], shade), p["skin"]
    sway = 0.0; bounce = 0.0; head_tilt = 0.0; lean = 0.0
    mouth = 0.0; eyes = 1.0; gx = gy = 0.0; brow = 0.0; smile = 0.0
    arm_l = arm_r = None      # cibles des mains (coords locales, y négatif vers le haut)
    SH_L, SH_R = (-78, -452), (78, -452)
    L1, L2 = 125, 118
    if role == "listener":
        nod = math.exp(-ph * 5) * (1.0 if idx % 2 == 0 else 0.55)
        bounce = 3 * nod
        head_tilt = 0.025 * math.sin(t * 0.9) + 0.03 * nod
        eyes = 0.0 if (int(t / 3.1) % 3 == 1 and (t % 3.1) < 2.2) else 1.0     # yeux fermés par moments
        if blink_on(t, seed):
            eyes = 0.0
        gx, gy = 0.2 * math.sin(t * 0.5), 0.1
        mouth = min(0.55, fv(ENV, t) * 0.5)                                   # il murmure les paroles
        arm_l, arm_r = (-60, -285), (60, -285)                                # mains dans la poche kangourou
        smile = 0.3
    elif role == "talker":
        head_tilt = 0.06 * math.sin(t * 2.1 + seed)
        mouth = talk_amount(t, seed)
        brow = 0.5 * math.sin(t * 3 + seed)
        a = t * 4.3 + seed
        arm_r = (150 + 40 * math.sin(a), -520 + 70 * math.sin(a * 0.7 + 1))
        arm_l = (-60, -285)
        gx = 0.4 * math.sin(t * 0.8)
    elif role == "laugher":
        burst = max(0.0, math.sin((t + seed) * 0.75)) ** 2
        shake = math.sin((t + seed) * 26) * burst
        bounce = 9 * abs(shake); lean = 0.05 * shake; head_tilt = -0.12 * burst + 0.04 * shake
        mouth = 0.55 + 0.45 * burst; eyes = 0.0 if burst > 0.35 else 1.0; smile = 1.0
        arm_r = (95, -345 + 18 * shake); arm_l = (-120, -330)               # une main sur le ventre
    elif role == "vaper":
        cyc = (t + seed * 2) % 9.0
        up = ease((cyc - 1.0) / 0.5) - ease((cyc - 3.3) / 0.6)
        tu = p.get("turn", 0)
        arm_r = (20 + tu * 25 + 80 * (1 - up), -505 + 230 * (1 - up))
        arm_l = (-60, -285)
        head_tilt = -0.05 * up
        eyes = 0.0 if up > 0.9 else 1.0
        mouth = 0.18 * up
        if 3.3 < cyc < 3.34 and not any(abs(pf[2] - t) < 1.0 for pf in PUFFS):
            PUFFS.append((p["x"] + 40 * s, p["y"] - 530 * s, t))
        if 3.4 < cyc < 3.55:
            mouth = 0.7
    elif role == "phone":
        head_tilt = 0.08; lean = 0.02
        arm_l, arm_r = (-34, -400), (34, -398 + 3 * math.sin(t * 5))
        gy = 0.9; mouth = 0.0 if (t // 4) % 2 else 0.4 * max(0, math.sin(t * 9))
        smile = 0.3
    elif role == "cook":
        gy = 0.7; mouth = talk_amount(t, seed) * 0.4; head_tilt = 0.06
    elif role == "balcon":
        cyc = (t + seed * 2) % 9.0
        up = ease((cyc - 1.0) / 0.5) - ease((cyc - 3.3) / 0.6)
        arm_r = (70 - 50 * up, -330 - 175 * up)
        head_tilt = -0.05 * up; eyes = 0.0 if up > 0.9 else 1.0
        mouth = 0.7 if 3.4 < cyc < 3.6 else 0.15 * up
        gx, gy = 0.3 * math.sin(t * 0.4), 0.2
    elif role in ("leaner", "leaner2", "leaner3"):
        sg = 1 if p.get("turn", 0) > 0 else -1
        lean = 0.07 * sg; head_tilt = 0.05 * sg * math.sin(t * 1.2 + seed)
        arm_l, arm_r = (-62, -290), (62, -290)
        mouth = talk_amount(t, seed + 3) * 0.6; smile = 0.4
        gx = -sg * 0.5
    # jambes
    c.save(); c.rotate(lean * 0.4)
    for sx in (-1, 1):
        limb(c, (sx * 34, -260), (sx * 40, -34), pants, 58)
        c.move_to(sx * 22, -250); c.line_to(sx * 30, -60); c.set_source_rgba(1, 1, 1, 0.1); c.set_line_width(10); c.stroke()      # pli du pantalon
        limb(c, (sx * 38, -58), (sx * 42, -40), lit(pants, 0.8), 64)                                                            # bas qui tombe sur la basket
        sneaker(c, sx * 44, -12, sx, p["shoes"])
    c.restore()
    # buste (légère inclinaison)
    c.save(); c.translate(0, -260 + bounce); c.rotate(lean); c.translate(0, 260)
    c.translate(0, -bounce * 0.5)
    # bras : (côté, cible de la main, "poche" | "libre" | "vape" | "tel")
    POCHE = {-1: (-66, -302), 1: (66, -302)}
    PEND = {-1: (-104, -262), 1: (104, -262)}
    arms = {-1: ("poche", POCHE[-1]), 1: ("poche", POCHE[1])}
    if role == "talker":
        a_ = t * 3.6 + seed
        arms = {-1: ("libre", PEND[-1]), 1: ("libre", (150 + 34 * math.sin(a_), -470 + 55 * math.sin(a_ * 0.7 + 1)))}
    elif role == "laugher":
        arms = {-1: ("libre", (-30, -345 + 14 * math.sin(t * 26) * bounce / 9)), 1: ("libre", PEND[1])}
    elif role == "vaper":
        arms = {-1: ("poche", POCHE[-1]), 1: ("vape", arm_r)}
    elif role == "phone":
        arms = {-1: ("tel", arm_l), 1: ("tel", arm_r)}
    elif role in ("leaner2",):
        arms = {-1: ("libre", PEND[-1]), 1: ("poche", POCHE[1])}
    elif role == "cook":
        arms = {-1: ("libre", (-118, -350)), 1: ("libre", (140 + 45 * math.sin(t * 7), -352 + 10 * math.sin(t * 14)))}
    elif role == "balcon":
        arms = {-1: ("libre", (-74, -332)), 1: ("vape", arm_r)}
    torso = lambda: (c.move_to(-92, -470), c.curve_to(-100, -430, -104, -330, -88, -258), c.line_to(88, -258), c.curve_to(104, -330, 100, -430, 92, -470), c.curve_to(42, -500, -42, -500, -92, -470), c.close_path())
    if not p.get("apron_only"):
        piece(c, lambda: ell(c, 0, -484, 82, 32), lit(fit, 0.8), lw=3, shadow=False)       # capuche posée sur les épaules
    piece(c, lambda: rrect(c, -24, -522, 48, 66, 14), lit(skin, 0.86), lw=3, shadow=False)
    ell(c, 0, -505, 26, 10); c.set_source_rgba(0, 0, 0, 0.25); c.fill()                     # ombre du menton sur le cou
    piece(c, torso, fit, lw=3.5)
    rim(c, torso, -104, 104, 0.8)
    c.save(); torso(); c.clip()                                            # volume du sweat : ombre sur les côtés
    g = cairo.LinearGradient(-100, 0, 100, 0)
    g.add_color_stop_rgba(0, 0, 0, 0.05, 0.28); g.add_color_stop_rgba(0.3, 0, 0, 0, 0); g.add_color_stop_rgba(0.75, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0.05, 0.22)
    c.set_source(g); c.paint(); c.restore()
    c.move_to(-50, -494); c.curve_to(-30, -450, 30, -450, 50, -494); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    for sx in (-1, 1):
        c.move_to(sx * 17, -468); c.line_to(sx * 21, -408); c.set_source_rgba(0.95, 0.95, 0.95, 0.9); c.set_line_width(4); c.stroke()
    if p.get("vest"):                                                       # gilet haute visibilité (retour du taff)
        vc = lit((1.0, 0.45, 0.08), shade)
        for sx in (-1, 1):
            piece(c, lambda sx=sx: (c.move_to(sx * 22, -470), c.line_to(sx * 88, -466), c.curve_to(sx * 100, -400, sx * 102, -320, sx * 88, -262), c.line_to(sx * 22, -262), c.close_path()), vc, lw=3, shadow=False)
            for yb in (-400, -330):
                c.rectangle(min(sx * 24, sx * 96), yb, 72, 13); c.set_source_rgba(0.85, 0.88, 0.9, 0.95); c.fill()
    pocket = lambda: (c.move_to(-58, -336), c.curve_to(-30, -342, 30, -342, 58, -336), c.curve_to(70, -312, 80, -290, 86, -268), c.line_to(-86, -268), c.curve_to(-80, -290, -70, -312, -58, -336), c.close_path())
    hands = {}
    for sx in (-1, 1):
        mode, tg = arms[sx]
        shd = (sx * 88, -456)
        if mode == "poche":
            limb2(c, shd, (sx * 116, -372), tg, lit(fit, 0.96), 46)
        else:
            el, hand = ik(shd, tg, L1, L2, bend=-sx if mode != "tel" else sx)
            limb2(c, shd, el, hand, fit, 48)
            cx_ = (hand[0] * 0.8 + el[0] * 0.2, hand[1] * 0.8 + el[1] * 0.2)
            limb(c, cx_, (hand[0] * 0.95 + el[0] * 0.05, hand[1] * 0.95 + el[1] * 0.05), lit(fit, 0.78), 46)   # bord-côte de la manche
            draw_hand(c, hand[0], hand[1], skin, sx)
            hands[sx] = hand
    if any(arms[sx][0] == "poche" for sx in (-1, 1)):                     # la poche recouvre les mains
        pocket(); c.set_source_rgb(*fit); c.fill_preserve(); c.set_source_rgba(*INK, 0.85); c.set_line_width(2.6); c.stroke()
        for sx in (-1, 1):                                                  # ouvertures de la poche
            c.move_to(sx * 58, -336); c.curve_to(sx * 70, -312, sx * 80, -290, sx * 86, -268); c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(7); c.stroke()
    else:
        pocket(); c.set_source_rgb(*fit); c.fill_preserve(); c.set_source_rgba(*INK, 0.85); c.set_line_width(2.6); c.stroke()
    piece(c, lambda: rrect(c, -90, -284, 180, 26, 10), lit(fit, 0.82), lw=2.6, shadow=False)    # bas du sweat (côtes)
    if p.get("apron"):                                                       # tablier (le cuistot du snack)
        piece(c, lambda: (c.move_to(-62, -440), c.line_to(62, -440), c.line_to(80, -150), c.line_to(-80, -150), c.close_path()), (0.95, 0.95, 0.93), lw=3, shadow=False)
        c.move_to(-62, -440); c.line_to(-40, -500); c.move_to(62, -440); c.line_to(40, -500); c.set_source_rgb(0.9, 0.9, 0.88); c.set_line_width(7); c.stroke()
    if role == "phone":
        h = ((hands[-1][0] + hands[1][0]) / 2, (hands[-1][1] + hands[1][1]) / 2)
        piece(c, lambda: rrect(c, h[0] - 24, h[1] - 54, 48, 84, 9), (0.1, 0.1, 0.13), lw=3, shadow=False)
        c.rectangle(h[0] - 19, h[1] - 48, 38, 72); c.set_source_rgb(0.6, 0.82, 1); c.fill()
        for sx in (-1, 1):
            draw_hand(c, hands[sx][0], hands[sx][1], skin, sx, 22)
    if role == "cook":
        hd_ = hands[1]
        piece(c, lambda: (c.move_to(hd_[0], hd_[1] - 10), c.line_to(hd_[0] + 90, hd_[1] - 30), c.line_to(hd_[0] + 92, hd_[1] - 14), c.line_to(hd_[0], hd_[1] + 6), c.close_path()), (0.82, 0.84, 0.88), lw=2.5, shadow=False)
    if role in ("vaper", "balcon"):
        hand = hands[1]
        piece(c, lambda: rrect(c, hand[0] - 10, hand[1] - 54, 20, 70, 9), (0.15, 0.15, 0.2), lw=3, shadow=False)
        draw_hand(c, hand[0], hand[1], skin, 1)
        glow(c, hand[0], hand[1] - 54, 20, (0.5, 0.9, 1), 0.7 if arm_r[1] < -480 else 0.3)
    # tête
    R = 66
    hx, hy = 0, -548
    head_tilt += p.get("head_lean", 0.0)
    c.save(); c.translate(hx, hy + 40); c.rotate(head_tilt); c.translate(-hx, -(hy + 40))
    hair_back(c, p, hx, hy, R)
    if p.get("back"):                                                    # vue de dos : nuque + arrière du crâne
        for sx in (-1, 1):
            piece(c, lambda sx=sx: ell(c, hx + sx * R * 0.97, hy + R * 0.08, R * 0.15, R * 0.24), lit(skin, 0.85), lw=3, shadow=False)
        piece(c, lambda: head_path(c, hx, hy, R), lit(skin, 0.85), lw=3.5, shadow=False)
        c.save(); head_path(c, hx, hy, R); c.clip()
        if p["hair"] == "hood":
            c.set_source_rgb(*p["fit"]); c.paint()
            c.move_to(hx, hy - R); c.line_to(hx, hy + R); c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(4); c.stroke()
        else:
            c.rectangle(hx - 2 * R, hy - 2 * R, 4 * R, R * (2 + (0.55 if p["hair"] in ("taper", "buzz") else 1.3))); c.set_source_rgb(*p["hc"]); c.fill()
            if p["hair"] == "taper":
                g = cairo.LinearGradient(0, hy + R * 0.1, 0, hy + R * 0.6); g.add_color_stop_rgba(0, *p["hc"], 0.0); g.add_color_stop_rgba(1, *p["hc"], 0.5)
                c.rectangle(hx - 2 * R, hy + R * 0.1, 4 * R, R); c.set_source(g); c.fill()
        c.restore()
        rim(c, lambda: head_path(c, hx, hy, R), hx - R, hx + R)
        if role == "listener":
            for sx in (-1, 1):
                c.move_to(hx + sx * R * 0.98, hy + R * 0.3); c.curve_to(hx + sx * R * 1.05, hy + R * 1.4, hx + sx * 40, -440, hx + sx * 30, -380)
                c.set_source_rgb(0.97, 0.97, 1); c.set_line_width(3); c.stroke()
        c.restore(); c.restore(); c.restore()
        return
    skin_c = face(c, p, hx, hy, R, mouth, eyes, gx, gy, brow, t, smile)
    face_details(c, p, hx, hy, R, mouth, eyes, gx, gy, brow, smile)
    hair_front(c, p, hx, hy, R, t)
    if role == "phone":                                         # lueur d'écran sur le visage
        glow(c, hx, hy + 20, 100, (0.5, 0.78, 1), 0.28)
    if role == "listener":                                      # écouteurs filaires blancs
        for sx in (-1, 1):
            piece(c, lambda sx=sx: ell(c, hx + sx * R * 0.98, hy + R * 0.16, 11, 14), (0.98, 0.98, 1), lw=2.5, shadow=False)
        for sx in (-1, 1):
            c.move_to(hx + sx * R * 0.98, hy + R * 0.3)
            c.curve_to(hx + sx * R * 1.05, hy + R * 1.5, hx + sx * 40, -440, hx + sx * 36, -334)
            c.set_source_rgba(*INK, 0.8); c.set_line_width(5); c.stroke_preserve(); c.set_source_rgb(0.97, 0.97, 1); c.set_line_width(2.6); c.stroke()
    c.restore()
    c.restore()
    c.restore()


def vape_cloud(c, x, y, t, seed, k=1.0):
    """Nuage de vape déterministe (marche aussi pour les images fixes). (x, y) = bouche."""
    cyc = (t + seed * 2) % 9.0
    if cyc < 3.35:
        return
    u = cyc - 3.35
    for j in range(7):
        r = (24 + 40 * u + j * 7) * k
        a = max(0, 0.4 * (1 - u / 5.5) * (1 - j * 0.11))
        c.set_source_rgba(0.93, 0.95, 1, a); circle(c, x + (30 * u * (j % 3 - 1) + 14 * math.sin(t * 1.5 + j)) * k, y - (80 * u + j * 14) * k, r); c.fill()


def seated(c, p, t, shade=1.0, legs="avant", bag=False):
    """Personnage assis, de face (ou de dos si p['back']). Origine = sous le bassin, au niveau de l'assise (y=0)."""
    c.save(); c.translate(0, 255)
    c.save(); c.rectangle(-400, -1300, 800, 1300 - 255 + 8); c.clip()                 # on garde le haut du corps
    person(c, dict(p, x=0, y=0, s=1.0), t, shade)
    c.restore(); c.restore()
    pants = lit(p["pants"], shade)
    if p.get("back"):
        return
    if legs == "avant":                                                               # cuisses vers nous puis tibias
        for sx in (-1, 1):
            limb(c, (sx * 40, -10), (sx * 48, 40), pants, 74)
            limb(c, (sx * 48, 44), (sx * 52, 230), pants, 58)
            limb(c, (sx * 52, 214), (sx * 54, 232), lit(pants, 0.8), 64)
            sneaker(c, sx * 56, 258, sx, p["shoes"])
    elif legs == "vide":                                                              # jambes qui pendent dans le vide (bord du toit)
        sw = 0.12 * math.sin(t * 1.6)
        for sx in (-1, 1):
            a = sw * sx
            kx, ky = sx * 46, 30
            fx, fy = kx + math.sin(a) * 230, ky + math.cos(a) * 230
            limb(c, (sx * 40, -10), (kx, ky), pants, 74)
            limb(c, (kx, ky), (fx, fy), pants, 58)
            sneaker(c, fx, fy + 22, sx, p["shoes"])
    if bag:
        piece(c, lambda: rrect(c, -118, -20, 236, 170, 44), (0.13, 0.14, 0.18), lw=3.5)
        piece(c, lambda: rrect(c, -80, 40, 160, 80, 24), (0.17, 0.18, 0.23), lw=2.5, shadow=False)
        c.move_to(-60, -18); c.curve_to(-60, -50, 60, -50, 60, -18); c.set_source_rgb(*INK); c.set_line_width(12); c.stroke()
        for sx in (-1, 1):
            draw_hand(c, sx * 52, -12, p["skin"], sx)


def draw_puffs(c, t):
    for (x, y, t0) in list(PUFFS):
        u = t - t0
        if u < 0 or u > 3.2:
            if u > 3.2:
                PUFFS.remove((x, y, t0))
            continue
        for k in range(6):
            r = 26 + 34 * u + k * 6
            c.set_source_rgba(0.92, 0.94, 1, max(0, 0.38 * (1 - u / 3.2) * (1 - k * 0.12)))
            circle(c, x + 24 * u * (k % 2 * 2 - 1) * 0.6 + 12 * math.sin(t * 2 + k), y - 90 * u - k * 12, r); c.fill()


# ------------------------------------------------------------------ caméra : plans
# (centre x, centre y, zoom début, zoom fin, flou de l'arrière-plan 0/1/2)
from persos import person, seated, vape_cloud, camping_chair   # remplace les anciennes versions définies plus haut

SHOTS = {
    "W": (1060, 1110, 1.1, 1.17, 0),      # plan large
    "M": (1100, 1300, 1.7, 1.85, 1),      # lui sur sa chaise, les potes autour
    "C": (1100, 1090, 3.0, 3.3, 2),       # gros plan visage, écouteurs
    "L": (520, 1250, 1.45, 1.6, 1),       # coffre + vape + face à face
    "R": (1700, 1250, 1.55, 1.7, 1),      # chaise, foot
    "F": (1920, 1190, 2.0, 2.15, 2),      # la brésilienne + le partenaire
}
PATTERN = ["W", "M", "L", "C", "R", "F", "W", "C", "L", "M", "R", "C"]
DURB = {"W": 12, "M": 10, "L": 8, "C": 10, "R": 8, "F": 6}


def make_cuts():
    cuts, b = [], 0
    for i in range(200):
        b += 14 if i == 0 else DURB[PATTERN[i % len(PATTERN)]]
        if b >= len(BEATS) - 6:
            break
        cuts.append(float(BEATS[b]))
    seq = [PATTERN[i % len(PATTERN)] for i in range(len(cuts) + 1)]
    return cuts, seq


CUTS, SEQ = make_cuts()


def shot_at(t):
    return sum(1 for x in CUTS if t >= x)


def paint_layer(c, surf, small, k, blur):
    if blur and small is not None:
        c.save(); c.scale(k, k); c.set_source_surface(small, 0, 0); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.paint(); c.restore()
    else:
        c.set_source_surface(surf, 0, 0); c.paint()


def lamp_shade(x):
    return 0.74 + 0.26 * max(math.exp(-((x - (lx - 80)) / 300) ** 2) for lx, _ in LAMPS)


def world_extras_back(c, t):
    """Lumières vivantes posées sur le décor : phares qui passent derrière le mur, reflets sur le bitume mouillé."""
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    per = 7.3
    u = ((t + 2.0) % per) / 2.6
    if u <= 1:
        x = -400 + u * (WW + 800)
        c.save(); c.translate(x, 1290); c.scale(1, 0.25); glow(c, 0, 0, 420, (1, 0.95, 0.8), 0.32); c.restore()
        glow(c, x + 60, 1282, 46, (1, 1, 0.9), 0.8)
    for i, (lx, _) in enumerate(LAMPS):                                   # reflets verticaux des lampadaires
        x0 = lx - 80
        for k in range(9):
            y = 1640 + k * 52
            w = 28 + 10 * math.sin(t * 3 + k * 1.7 + i)
            a = (0.2 if i == 1 else 0.13) * (1 - k / 9)
            c.save(); c.translate(x0 + 8 * math.sin(t * 2.3 + k), y); c.scale(1, 0.18); glow(c, 0, 0, w * 2.2, (1, 0.8, 0.45), a); c.restore()
    c.restore()


def dust(c, t):
    r = random.Random(5)
    for i, (lx, _) in enumerate(LAMPS):
        x0 = lx - 80
        for k in range(14):
            ph = r.uniform(0, 100); sp = r.uniform(0.05, 0.14)
            yy = LAMP_TOP + 60 + ((ph * 40 + t * 40 * sp * 10) % 950)
            spread = (yy - LAMP_TOP) / 1060 * 300
            xx = x0 + spread * math.sin(ph + t * sp)
            c.set_source_rgba(1, 0.92, 0.7, 0.35 * (1 - (yy - LAMP_TOP) / 1100)); circle(c, xx, yy, 2.4); c.fill()


def foreground(c, t):
    """Potelets flous au premier plan (cadre le plan large, donne la profondeur)."""
    for (x, y) in ((790, 1990), (1420, 2010)):
        for k in range(7, 0, -1):
            c.set_source_rgba(0.06, 0.05, 0.1, 0.2); rrect(c, x - 48 - k * 6, y - 300 - k * 6, 96 + k * 12, 520 + k * 12, 46 + k * 6); c.fill()
        c.set_source_rgba(0.1, 0.09, 0.15, 0.9); rrect(c, x - 46, y - 296, 92, 520, 44); c.fill()
        c.set_source_rgba(1, 0.75, 0.4, 0.35); rrect(c, x - 40, y - 250, 80, 30, 10); c.fill()
        c.set_source_rgba(1, 0.85, 0.6, 0.12); rrect(c, x - 40, y - 290, 22, 500, 11); c.fill()


def draw_member(c, p, t, sh):
    if p["kind"] == "chaise":                                   # chaise de pêche pliante
        sc = p["s"]
        c.save(); c.translate(p["x"], p["y"] - 200 * sc); c.scale(sc, sc)
        c.save(); c.scale(1, 0.2); c.translate(0, 262 * 5); glow(c, 0, 0, 200, (0, 0, 0), 0.6); c.restore()
        camping_chair(c, True, p["chair"])
        camping_chair(c, False, p["chair"])                      # cadre + toile + accoudoirs derrière lui : il est assis dessus
        seated(c, p, t, sh, "avant")
        if p.get("hero"):                                       # canette posée dans le porte-gobelet + sac par terre
            K_ = (171, -96)
            piece(c, lambda: rrect(c, K_[0] - 18, K_[1] - 10, 36, 62, 6), (0.75, 0.12, 0.15), lw=2.5, shadow=False)
            c.rectangle(K_[0] - 18, K_[1] + 8, 36, 10); c.set_source_rgb(0.95, 0.95, 0.95); c.fill()
        c.restore()
    elif p["kind"] == "coffre":                                 # assis sur l'arrière de la voiture, jambes qui pendent
        c.save(); c.translate(p["x"], p["y"]); c.scale(p["s"], p["s"]); seated(c, p, t, sh, "vide"); c.restore()
    else:
        person(c, p, t, sh)


def draw_world(c, t, shot, u, k_shot):
    cx, cy, z0, z1, blur = SHOTS[shot]
    z = z0 + (z1 - z0) * ease(u)
    pan = (1 if k_shot % 2 == 0 else -1) * 70 * (ease(u) - 0.5)          # travelling latéral lent = parallaxe
    cx = cx + pan
    ph, idx = beat_phase(t)
    nod = math.exp(-ph * 5) * (1 if idx % 2 == 0 else 0.5)
    rot = 0.007 * math.sin(t * 1.1) + 0.004 * nod
    hx, hy = 6 * math.sin(t * 0.7), 4 * math.sin(t * 1.3) + 4 * nod
    # plan lointain : bouge moitié moins
    zf = 1 + (z - 1) * 0.45
    c.save(); c.translate(W / 2, H / 2); c.rotate(rot); c.scale(zf, zf)
    c.translate(-(1100 + (cx - 1100) * 0.45) + hx * 0.5, -(1150 + (cy - 1150) * 0.6) + hy * 0.5)
    paint_layer(c, FAR, FAR_B, 6, blur > 0)
    c.restore()
    c.save()
    c.translate(W / 2, H / 2); c.rotate(rot); c.scale(z, z); c.translate(-cx + hx, -cy + hy)
    paint_layer(c, BG, BG_B, 4, blur > 1)
    world_extras_back(c, t)
    lamp_lights(c, t)
    dust(c, t)
    for p in sorted(CAST, key=lambda q: q["y"]):
        sh = 1.0 if p.get("hero") else lamp_shade(p["x"]) * (0.9 if p["y"] < 1500 else 1.0)
        draw_member(c, p, t, sh)
    # le héros : halo du lampadaire sur la tête + liseré violet
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, 1100, 1020, 170, (1, 0.85, 0.55), 0.14)
    bass = fv(BASS, t)
    glow(c, 1100, 1060, 300, (0.6, 0.3, 1), 0.06 + 0.13 * bass)      # sa bulle : pulse sur les basses

    c.restore()
    g = cairo.LinearGradient(0, 1380, 0, 1700)
    g.add_color_stop_rgba(0, 0.45, 0.4, 0.6, 0.0); g.add_color_stop_rgba(0.4, 0.45, 0.4, 0.6, 0.08); g.add_color_stop_rgba(1, 0.2, 0.15, 0.3, 0.0)
    c.set_source(g); c.rectangle(0, 1380, WW, 320); c.fill()
    c.restore()
    if False:                                                                # (ancien premier plan flou, remplacé par le pote de dos) : un pote de dos, bouge plus vite
        fg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 6, H // 6)
        fc = cairo.Context(fg); fc.scale(1 / 6, 1 / 6)
        fc.translate(W / 2, H / 2); fc.rotate(rot); fc.scale(z * 1.12, z * 1.12); fc.translate(-(1100 + (cx - 1100) * 1.6) + hx * 1.5, -cy + hy)
        person(fc, FG, t, 0.45)
        c.save(); c.scale(6, 6); c.set_source_surface(fg, 0, 0); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.paint_with_alpha(0.95); c.restore()


def caption(c, t):
    a = min(1, t / 0.4)
    c.select_font_face(FONT_TITLE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if sys.platform == "win32" else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(58)
    line = f"{ARTISTE} – {MORCEAU}"
    e = c.text_extents(line)
    if e.x_advance > W - 220:
        c.set_font_size(58 * (W - 220) / e.x_advance); e = c.text_extents(line)
    note_w = 70
    tw = e.x_advance + note_w
    x, y = (W - tw) / 2, 300
    c.save(); c.set_source_rgba(1, 1, 1, 0.95 * a)
    rr_, bx, by, bw, bh = 26, x - 34, y - 70, tw + 68, 100
    c.new_sub_path()
    c.arc(bx + bw - rr_, by + rr_, rr_, -math.pi / 2, 0); c.arc(bx + bw - rr_, by + bh - rr_, rr_, 0, math.pi / 2)
    c.arc(bx + rr_, by + bh - rr_, rr_, math.pi / 2, math.pi); c.arc(bx + rr_, by + rr_, rr_, math.pi, 3 * math.pi / 2)
    c.close_path(); c.fill()
    ph, _ = beat_phase(t)
    ny = y - 22 - 8 * math.exp(-ph * 5)
    c.set_source_rgba(0.55, 0.2, 0.9, a)
    c.save(); c.translate(x + 18, ny + 12); c.scale(1.2, 0.9); c.arc(0, 0, 13, 0, 2 * math.pi); c.restore(); c.fill()
    c.rectangle(x + 30, ny - 40, 7, 52); c.fill()
    c.move_to(x + 37, ny - 40); c.curve_to(x + 55, ny - 30, x + 60, ny - 20, x + 52, ny - 8); c.set_line_width(6); c.stroke()
    c.move_to(x + note_w, y); c.set_source_rgba(*INK, a); c.show_text(line)
    c.set_font_size(30)
    sub = f"{VILLE.upper().replace(chr(95), chr(32))} · {HEURE}"
    e2 = c.text_extents(sub)
    c.move_to((W - e2.x_advance) / 2, y + 80); c.set_source_rgba(1, 1, 1, 0.85 * a); c.show_text(sub)
    c.restore()


def frame(surf, t):
    c = cairo.Context(surf)
    c.set_source_rgb(0.05, 0.04, 0.07); c.paint()
    k = shot_at(t)
    st = ([0.0] + CUTS)[k]; en = (CUTS + [DUR])[k]
    u = (t - st) / max(0.5, en - st)
    draw_world(c, t, SEQ[k], u, k)
    caption(c, t)
    # petit flash blanc/doux sur la coupe pour le rythme
    for ct in CUTS:
        if 0 <= t - ct < 0.1:
            c.set_source_rgba(1, 1, 1, 0.12 * (1 - (t - ct) / 0.1)); c.paint()
    if t > DUR - 0.6:
        c.set_source_rgba(0, 0, 0, min(1, (t - (DUR - 0.6)) / 0.6)); c.paint()
    g = cairo.RadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1150)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.55)
    c.set_source(g); c.paint()
    surf.flush()


def main():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    if "--plan" in sys.argv:
        json.dump({"seq": SEQ, "cuts": CUTS, "decors": ["parking"], "vapes": [], "look": {}, "danse": "parking", "bpm": 0}, open("plan.json", "w"))
        return
    if "--still" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--still") + 1].split(",")]
        for t in sorted(ts):
            for tt in np.arange(max(0, t - 4.0), t, 1 / FPS):    # fait « tourner » les fumées/état pour que l'image soit juste
                pass
            frame(surf, t)
            surf.write_to_png(f"still_{t:05.1f}.png")
        return
    plan = {"seq": SEQ, "cuts": CUTS, "decors": ["parking"], "vapes": [], "look": {k: str(v) for k, v in LOOK.items()}, "danse": "parking", "bpm": 0}
    json.dump(plan, open("plan.json", "w"))
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "extract.wav",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT],
                          stdin=subprocess.PIPE)
    import time
    t0 = time.time()
    n = int(DUR * FPS)
    for f in range(n):
        frame(surf, f / FPS)
        ff.stdin.write(bytes(surf.get_data()))
        if f % 30 == 0:
            el = time.time() - t0
            print(f"  [{'#' * int(20 * f / n):-<20}] {100 * f // n:3d} %  -  video {f / FPS:.0f}s / {DUR:.0f}s  -  ecoule {int(el // 60)}:{int(el % 60):02d}  -  reste ~{int(el / max(1, f) * (n - f) // 60)}:{int(el / max(1, f) * (n - f) % 60):02d}", flush=True)
    ff.stdin.close(); ff.wait()
    print(f"  Termine en {int((time.time() - t0) // 60)}:{int((time.time() - t0) % 60):02d}")


if __name__ == "__main__":
    main()
