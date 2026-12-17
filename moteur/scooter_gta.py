"""Scooter T-Max qui roule dans Rotterdam (vue 3e personne, style jeu).
Monde = rue 3D procédurale de pov.py (immeubles, lampadaires, trafic, pont Erasmus) qui défile vraiment ;
scooter + passagers = détourage rembg de l'image ChatGPT, posé par-dessus (slalom, inclinaison, roue, basse).
Usage (dans un dossier qui contient drive.npz) :
  python3 scooter_gta.py sprite_rgba.png extrait.wav sortie.mp4 duree_s [version] [echelle]
"""
import sys, os, math, random, subprocess
SPRITE, WAV, OUT, DUR = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
VER = int(sys.argv[5]) if len(sys.argv) > 5 else 5
SCALE = float(sys.argv[6]) if len(sys.argv) > 6 else 0.5
STILLS = os.environ.get("STILLS", "")
sys.argv = [sys.argv[0], OUT, str(DUR)]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cairo
import numpy as np
import pov as P
import scene as S
from scene import frame_val, glow, W, H, FPS

# ---------- caméra : horizon plus bas (vue derrière le scooter), décalage latéral, virages ----------
CAM = dict(x=0.0, curve=0.0, head=0.0)
P.VPY = 980 if VER >= 6 else 1000


def proj(X, Y, z):
    if VER == 6.5 and z == 0.8:
        z = 0.22
    z = max(0.2 if VER >= 6 else 0.3, z)
    xw = X - CAM["x"] + CAM["curve"] * z * z      # route qui tourne au loin
    return P.VPX + xw * P.F / z - CAM["head"] * P.F, P.VPY + (Y + CAM.get("dh", 0.0)) * P.F / z


P.proj = proj

# ---------- ville ----------
import importlib
VILLE = os.environ.get("VILLE", "rotterdam")
CITY = dict(palms=False)
if VILLE in ("paris", "miami", "los_angeles", "las_vegas"):
    _m = importlib.import_module(VILLE)                 # ces modules règlent déjà ciel, skyline, monument et immeubles
    CITY = {"paris": dict(palms=False), "miami": dict(palms=True, rim=(1, 0.45, 0.7), palm_spacing=11),
            "los_angeles": dict(palms=True, rim=(1, 0.6, 0.4), palm_spacing=11),
            "las_vegas": dict(palms=True, rim=(1, 0.4, 0.6), palm_spacing=13)}[VILLE]
    if VILLE == "paris":                                # tour Eiffel dorée qui scintille (charte)
        def _pre(t, m=_m):
            m._BR.save(); m._BR.set_operator(cairo.OPERATOR_CLEAR); m._BR.paint(); m._BR.restore()
            m.eiffel(m._BR, 620, 990, 900, t, sparkle=1.0 if (t % 12) < 4 else 0.0); S.BRIDGE.flush()
        CITY["pre"] = _pre
elif VILLE != "rotterdam":
    import villes_scooter as VS
    CITY = VS.SETUP[VILLE]()


def palms(c, t):
    import decor_commun as D
    sp = CITY.get("palm_spacing", 11)
    off = (t * P.SPEED) % sp
    items = []
    for i in range(int(90 / sp) + 1):
        z = i * sp - off + 1
        if z > 0.6:
            items += [(z, -1), (z, 1)]
    for z, side in sorted(items, key=lambda v: -v[0]):
        bx, by = proj(8.6 * side, 1.3, z); tx, ty = proj(8.6 * side, 1.3 - CITY.get("palm_h", 5.2), z)
        hpx = by - ty
        if hpx < 18 or bx < -hpx or bx > W + hpx:
            continue
        sway = 6 * math.sin(t * 0.8 + z * 0.4) * hpx / 400
        D.palm(c, bx, by, hpx, lean=-side * hpx * 0.06, sway=sway, rim=CITY.get("rim") if z > 14 else None)

# ---------- sprite ----------
from PIL import Image
spr = np.array(Image.open(SPRITE).convert("RGBA")).astype(np.float32)
a = spr[:, :, 3:4] / 255.0
pre = np.concatenate([spr[:, :, 2:3] * a, spr[:, :, 1:2] * a, spr[:, :, 0:1] * a, spr[:, :, 3:4]], 2).astype(np.uint8)
SPR = cairo.ImageSurface.create_for_data(bytearray(pre.tobytes()), cairo.FORMAT_ARGB32, spr.shape[1], spr.shape[0])
TIRE = (468, 1495, 612, 1835)
TAIL = (540, 1210)
SK = 0.64 if VER >= 8 else 0.78 if VER >= 6 else 0.85          # taille du scooter dans l'image
ANCH = (540, 1840)                         # point de contact de la roue dans le sprite


def sky(c):
    # ciel de scene.py étiré pour couvrir le haut de l'image (évite la bande vide)
    c.save(); c.scale(1, (P.VPY + 150) / 1150.0); c.set_source_surface(S.SKY, 0, 0); c.paint(); c.restore()


def world_v5(c, t):
    g = cairo.LinearGradient(0, 0, 0, P.VPY)
    g.add_color_stop_rgb(0, 0.05, 0.02, 0.14); g.add_color_stop_rgb(1, 0.5, 0.2, 0.45)
    c.set_source(g); c.paint()
    c.save(); c.translate(0, P.VPY - 700); vpy = P.VPY; P.VPY = 700
    P.draw_outside_forward(c, t, yaw=CAM["head"] * 900)
    c.restore(); P.VPY = vpy


class Zneg(float):
    """Distance négative (immeuble déjà en partie derrière nous) : le brouillard la compte comme 0."""
    def __truediv__(self, o):
        return 0.0


APPROCHE_CYCLE = int(os.environ.get("APPROCHE_CYCLE", "0"))   # 17 déc. : vidéos longues -> le monument repart au loin toutes les N coupes (0 = comme avant)


def t_approche(t):
    if not APPROCHE_CYCLE or os.environ.get("MODE", "dos") != "montage":
        return t
    cuts = [0.0] + [float(b_) for b_ in S.BEATS[8::9]]
    k = sum(1 for x in cuts if x <= t) - 1
    return t - cuts[(k // APPROCHE_CYCLE) * APPROCHE_CYCLE]


def world(c, t):
    c.set_source_rgb(0, 0, 0); c.paint()
    """Version 6+ : copie de pov.draw_outside_forward, avec ciel plein écran et route qui suit les virages."""
    if VER < 6:
        return world_v5(c, t)
    VPX, VPY = P.VPX, P.VPY
    if "pre" in CITY:
        CITY["pre"](t)
    sky(c)
    yaw = CAM["head"] * 900
    c.save(); c.translate(VPX - 650 - yaw * 0.2, VPY - 520); c.scale(0.5, 0.5)
    c.set_source_surface(S.NEAR, -900, 0); c.paint(); c.restore()
    k = 0.42 + 0.02 * t_approche(t)
    c.save(); c.translate(VPX - 620 * k - yaw * 0.3, VPY - 990 * k + 2); c.scale(k, k)
    c.set_source_surface(S.BRIDGE, 0, 0); c.paint(); c.restore()
    c.rectangle(0, VPY, W, H); c.set_source_rgb(0.06, 0.04, 0.1); c.fill()
    zs = [60 * (0.2 / 60) ** (i / 40) for i in range(41)]          # route échantillonnée -> elle peut tourner
    pts = [proj(-10.5, 1.3, z) for z in zs] + [proj(5.5, 1.3, z) for z in reversed(zs)]
    c.move_to(*pts[0]); [c.line_to(*q) for q in pts[1:]]; c.close_path()
    c.set_source_rgb(0.11, 0.09, 0.15); c.fill()
    off = (t * P.SPEED) % 8
    for i in range(10):
        z1 = i * 8 - off + 1
        z2 = z1 + 3
        if z2 < 0.25:
            continue
        z1 = max(z1, 0.25)
        for X in (-1.8, 1.8, 5.4, -6.7):
            q = [proj(X - 0.08, 1.3, z2), proj(X + 0.08, 1.3, z2), proj(X + 0.08, 1.3, z1), proj(X - 0.08, 1.3, z1)]
            c.move_to(*q[0]); [c.line_to(*r) for r in q[1:]]; c.close_path()
            c.set_source_rgba(1, 1, 0.9, 0.7); c.fill()
    zc = t * P.SPEED
    vis = []
    for bl in P.BLOCKS:
        if VER >= 8:      # l'immeuble reste dessiné tant que sa façade est encore à l'écran (avant : il sautait)
            z1 = (bl["z"] - zc + 25) % P.BLOCK_LOOP - 25
            if z1 < 90 and z1 + bl["len"] > 0.4:
                vis.append((z1, bl))
            continue
        z1 = (bl["z"] - zc) % P.BLOCK_LOOP
        if z1 < 90:
            vis.append((z1, bl))
    for z1, bl in sorted(vis, key=lambda v: -v[0]):
        P.draw_block_3d(c, bl, Zneg(z1) if z1 < 0 else z1, t)
    off = (t * P.SPEED) % 14
    for i in range(7):
        z = i * 14 - off + 2
        if z < 0.5:
            continue
        for side in (-1, 1):
            X = 7.5 * side
            bx, by = proj(X, 1.3, z); tx, ty = proj(X, -5, z)
            c.move_to(bx, by); c.line_to(tx, ty); c.set_source_rgb(0.05, 0.04, 0.08); c.set_line_width(max(2, 40 / z)); c.stroke()
            lx, ly = proj(X - 1.2 * side, -5, z)
            glow(c, lx, ly, 900 / z, (1, 0.8, 0.5), 0.6)
            c.arc(lx, ly, max(2, 50 / z), 0, 2 * math.pi); c.set_source_rgb(1, 0.95, 0.8); c.fill()
    if CITY.get("palms"):
        palms(c, t)
    traffic(c, t) if VER >= 8 else P.draw_traffic(c, t)


def onscreen(X, z):
    cx, gy = proj(X, 1.3, z)
    w = 1.95 * P.F / max(z, 0.3)
    return cx + w / 2 > -60 and cx - w / 2 < W + 60 and gy - w < H + 60


rt = random.Random(21)
LANES = []                       # interfile : files de voitures dans notre voie (X=0) et à droite (X=3.6), qu'on remonte entre les deux
for X, vrel in ((0.0, -5.0), (3.6, -3.6)):
    z = 4.0
    while z < 92:
        LANES.append(dict(X=X, z0=z, v=vrel, col=rt.randrange(len(P.CAR_COLS)), ph=rt.uniform(0, 6), u=rt.random(), u2=rt.random()))
        z += rt.uniform(9, 16)       # jamais deux voitures l'une dans l'autre
LOOPZ = 92.0


# v9 : voitures différentes selon la ville (silhouette + couleurs)
# silhouettes : (largeur, hauteur) appliquées au dessin de pov.py autour du point au sol
SHAPES = {"berline": (1.0, 1.0), "suv": (1.06, 1.22), "sport": (1.04, 0.78), "van": (1.02, 1.42), "citadine": (0.86, 0.95)}
CARS_CITY = {
    "rotterdam": (["berline", "suv", "citadine", "van"], [(0.08, 0.08, 0.1), (0.85, 0.86, 0.9), (0.4, 0.42, 0.48), (0.15, 0.2, 0.45)]),
    "los_angeles": (["suv", "suv", "sport", "berline"], [(0.04, 0.04, 0.05), (0.92, 0.92, 0.94), (0.55, 0.56, 0.6), (0.6, 0.08, 0.1)]),
    "miami": (["sport", "sport", "suv", "berline"], [(0.95, 0.4, 0.65), (0.2, 0.85, 0.85), (0.95, 0.95, 0.97), (0.98, 0.75, 0.2), (0.05, 0.05, 0.06)]),
    "paris": (["citadine", "citadine", "berline", "van"], [(0.85, 0.86, 0.9), (0.08, 0.08, 0.1), (0.4, 0.42, 0.48), (0.55, 0.1, 0.12)]),
    "tokyo": (["citadine", "van", "berline"], [(0.95, 0.95, 0.97), (0.08, 0.08, 0.1), (0.2, 0.25, 0.55)]),
    "dubai": (["suv", "sport", "suv"], [(0.95, 0.95, 0.97), (0.04, 0.04, 0.05), (0.85, 0.7, 0.35)]),
}


def car_look(d):
    shapes, cols = CARS_CITY.get(VILLE, CARS_CITY["rotterdam"])
    return SHAPES[shapes[int(d["u"] * len(shapes))]], cols[int(d["u2"] * len(cols))]


def traffic(c, t):
    """Trafic v8 : files de voitures qu'on remonte en interfile + voitures en face.
    Une voiture n'est retirée que quand elle est entièrement sortie de l'image ; au fond elle apparaît en fondu."""
    cars = []
    for d in LANES:
        z = 0.3 + (d["z0"] - 0.3 + d["v"] * t) % (LOOPZ - 0.3)
        cars.append((z, "r", d, math.sin(t * 0.7 + d["ph"]) > 0.6))
    for d in P.ONC:
        z = 0.3 + (d["z0"] - (P.SPEED + 13) * t) % 86.6
        cars.append((z, "f", d, False))
    a, b = proj(-2.6, 1.3, 70), proj(-2.6, 1.3, 0.4)
    a2, b2 = proj(-2.6, 0.5, 70), proj(-2.6, 0.5, 0.4)
    c.move_to(*a); c.line_to(*b); c.line_to(*b2); c.line_to(*a2); c.close_path(); c.set_source_rgb(0.25, 0.24, 0.3); c.fill()
    for z, kind, d, brake in sorted(cars, key=lambda v: -v[0]):
        al = P.car_alpha(z, 86.6 if kind == "f" else LOOPZ)
        if al <= 0 or z < 0.32 or not onscreen(d["X"], z):
            continue
        col = P.CAR_COLS[d["col"]]
        c.push_group()
        if kind == "r" and VER >= 9:
            (sx, sy), col = car_look(d)
            gx, gy = proj(d["X"], 1.3, z)
            c.save(); c.translate(gx, gy); c.scale(sx, sy); c.translate(-gx, -gy)
            P.draw_car_rear(c, d["X"], z, col, t, brake)
            c.restore()
        elif kind == "r":
            P.draw_car_rear(c, d["X"], z, col, t, brake)
        else:
            P.draw_car_front(c, d["X"], z, col, t)
        c.pop_group_to_source(); c.paint_with_alpha(al)


def grade(c, t, bv):
    """v6 : étalonnage violet/néon + reflets mouillés."""
    c.save(); c.set_operator(cairo.OPERATOR_SOFT_LIGHT)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, 0.35, 0.1, 0.7, 0.55); g.add_color_stop_rgba(0.5, 0.75, 0.2, 0.7, 0.45); g.add_color_stop_rgba(1, 0.2, 0.15, 0.6, 0.5)
    c.set_source(g); c.paint(); c.restore()


SMALL = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 8, H // 40)


def wet(c, src):
    """Reflets mouillés : l'image retournée, écrasée puis ré-étirée -> traînées verticales floues sur le bitume."""
    cs = cairo.Context(SMALL); cs.set_operator(cairo.OPERATOR_SOURCE)
    cs.scale(1 / 8, 1 / 40); cs.set_source_surface(src, 0, 0); cs.get_source().set_filter(cairo.FILTER_GOOD); cs.paint()
    SMALL.flush()
    c.save()
    c.rectangle(0, P.VPY, W, H - P.VPY); c.clip()
    c.translate(0, 2 * P.VPY); c.scale(1, -1)
    c.scale(8, 40); c.set_source_surface(SMALL, 0, 0); c.get_source().set_filter(cairo.FILTER_BILINEAR)
    c.set_operator(cairo.OPERATOR_ADD); c.paint_with_alpha(0.28)
    c.restore()


def beam(c, bx, z0=0.5, z1=26.0):
    """Phare LED du T-Max : faisceau blanc-bleuté sur le bitume mouillé, devant le scooter (v9)."""
    if VER < 9:
        return
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    for zz, wid, a in ((z1, 2.6, 0.05), (z1 * 0.6, 1.9, 0.08), (z1 * 0.35, 1.3, 0.10)):
        q = [proj(bx - 0.35, 1.3, z0), proj(bx + 0.35, 1.3, z0), proj(bx + wid, 1.3, zz), proj(bx - wid, 1.3, zz)]
        g = cairo.LinearGradient(0, q[0][1], 0, q[2][1])
        g.add_color_stop_rgba(0, 0.85, 0.9, 1, a * 1.6); g.add_color_stop_rgba(1, 0.85, 0.9, 1, 0)
        c.move_to(*q[0]); [c.line_to(*r) for r in q[1:]]; c.close_path(); c.set_source(g); c.fill()
    c.restore()


def bike(c, t, bv, xs, lean):
    c.save()
    c.translate(xs, 1880); c.rotate(lean); c.scale(SK, SK)
    c.translate(0, -8 * bv + 2 * math.sin(t * 17))
    # ombre au sol
    if VER >= 6:
        g = cairo.RadialGradient(0, -10, 10, 0, -10, 260)
        g.add_color_stop_rgba(0, 0, 0, 0, 0.75); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.save(); c.scale(1.4, 0.35); c.set_source(g); c.arc(0, -10, 260, 0, 2 * math.pi); c.fill(); c.restore()
    c.translate(-ANCH[0], -ANCH[1])
    c.set_source_surface(SPR, 0, 0); c.paint()
    x0, y0, x1, y1 = TIRE
    c.save(); c.translate((x0 + x1) / 2, (y0 + y1) / 2); c.scale((x1 - x0) / 2, (y1 - y0) / 2)
    c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.clip()
    ph = (t * 9.0) % 1.0
    for i in range(-1, 12):
        yy = y0 + (i + ph) * (y1 - y0) / 11
        c.move_to(x0, yy); c.curve_to((x0 + x1) / 2 - 20, yy + 18, (x0 + x1) / 2 + 20, yy + 18, x1, yy)
        c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(7); c.stroke()
    c.reset_clip()
    c.set_operator(cairo.OPERATOR_ADD)
    glow(c, *TAIL, 160, (1, 0.1, 0.15), 0.15 + 0.4 * bv)
    glow(c, TAIL[0], 1800, 300, (1, 0.1, 0.2), 0.10 + 0.15 * bv)   # rouge du feu sur le bitume
    c.restore()


if VER >= 9 and VILLE == "los_angeles":          # LA : grands palmiers fins, immeubles bas
    CITY["palm_h"] = 11.0; CITY["palm_spacing"] = 9
if VER >= 9 and VILLE == "miami":                # Miami : façades Art déco pastel + néons partout
    _rm = random.Random(77)
    for bl_ in P.BLOCKS:
        bl_["col"] = _rm.choice([(0.42, 0.22, 0.36), (0.2, 0.34, 0.38), (0.4, 0.32, 0.26), (0.3, 0.24, 0.42)])
        bl_["neon"] = True
        bl_["ncol"] = _rm.choice([(1, 0.35, 0.7), (0.25, 0.95, 0.9), (0.6, 0.45, 1)])
        bl_.pop("grid", None); _g = P._grid(bl_); _g["sign"] = _rm.random() < 0.8
if VER >= 7:                                       # immeubles moins hauts : on voit le ciel et le pont
    for bl_ in P.BLOCKS:
        bl_["h"] = min(bl_["h"], 26)

# ---------- vue visière (depuis le casque du pilote) ----------
def blur_surface(src, k):
    sm = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // k, H // k)
    cs = cairo.Context(sm); cs.scale(1 / k, 1 / k); cs.set_source_surface(src, 0, 0); cs.get_source().set_filter(cairo.FILTER_GOOD); cs.paint()
    out_ = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    co = cairo.Context(out_); co.scale(k, k); co.set_source_surface(sm, 0, 0); co.get_source().set_filter(cairo.FILTER_BILINEAR); co.paint()
    return out_


def make_helmet():
    """Intérieur du casque intégral : bords sombres flous autour de l'ouverture de la visière."""
    m = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(m)
    c.set_source_rgb(0.015, 0.01, 0.025); c.paint()
    c.set_operator(cairo.OPERATOR_CLEAR)
    P.rrect(c, -60, 250, W + 120, 1420, 360); c.fill()
    c.set_operator(cairo.OPERATOR_OVER)
    m = blur_surface(m, 24)
    c = cairo.Context(m)
    # mousse / joint du casque : liseré gris en haut et en bas de l'ouverture
    for y0, sgn in ((250, 1), (1670, -1)):
        g = cairo.LinearGradient(0, y0 - 60 * sgn, 0, y0 + 40 * sgn)
        g.add_color_stop_rgba(0, 0.1, 0.09, 0.12, 0); g.add_color_stop_rgba(0.6, 0.16, 0.14, 0.2, 0.55); g.add_color_stop_rgba(1, 0.1, 0.09, 0.12, 0)
        c.rectangle(0, min(y0 - 60 * sgn, y0 + 40 * sgn), W, 100); c.set_source(g); c.fill()
    return m


def make_dash():
    """Tableau de bord du T-Max vu depuis le casque, flou (hors mise au point) : bulle, compteur TFT, rétros."""
    d = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(d)
    # carénage avant
    c.move_to(-50, H); c.line_to(-50, 1520); c.curve_to(250, 1380, 830, 1380, W + 50, 1520); c.line_to(W + 50, H); c.close_path()
    g = cairo.LinearGradient(0, 1380, 0, H); g.add_color_stop_rgb(0, 0.09, 0.08, 0.12); g.add_color_stop_rgb(1, 0.02, 0.02, 0.03)
    c.set_source(g); c.fill()
    # bord de la bulle (pare-brise) avec reflet violet
    c.move_to(120, 1450); c.curve_to(330, 1250, 750, 1250, 960, 1450)
    c.set_source_rgba(0.6, 0.45, 0.9, 0.35); c.set_line_width(10); c.stroke()
    c.move_to(120, 1450); c.curve_to(330, 1250, 750, 1250, 960, 1450); c.line_to(960, 1520); c.curve_to(750, 1400, 330, 1400, 120, 1520); c.close_path()
    c.set_source_rgba(0.3, 0.25, 0.5, 0.18); c.fill()
    # compteur TFT
    P.rrect(c, 400, 1440, 280, 120, 24); c.set_source_rgb(0.02, 0.03, 0.06); c.fill()
    P.rrect(c, 415, 1455, 250, 90, 16); g = cairo.LinearGradient(415, 0, 665, 0)
    g.add_color_stop_rgb(0, 0.1, 0.5, 0.9); g.add_color_stop_rgb(1, 0.5, 0.2, 0.9); c.set_source(g); c.fill()
    glow(c, 540, 1500, 200, (0.3, 0.5, 1), 0.35)
    return blur_surface(d, 6)


HELMET = make_helmet() if os.environ.get("MODE", "dos") != "dos" else None
DASH = make_dash() if HELMET else None
rd = random.Random(11)
DROPS_V = [dict(x=rd.uniform(60, W - 60), y=rd.uniform(380, 1500), r=rd.uniform(6, 22), v=rd.uniform(40, 160), b=rd.uniform(0, 12)) for _ in range(70)]


def visor(c, t, bv, roll, src):
    """Gouttes sur la visière (elles glissent vers les bords à cause du vent), teinte fumée, reflet, bords du casque."""
    c.save(); c.translate(0, 6 * bv); c.set_source_surface(DASH, 0, 0); c.paint(); c.restore()
    c.set_source_rgba(0.12, 0.05, 0.2, 0.16); c.paint()                 # visière légèrement fumée
    g = cairo.LinearGradient(100, 300, 900, 1500)                          # reflet en biais
    g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(0.45, 1, 0.9, 1, 0.07); g.add_color_stop_rgba(0.55, 1, 0.9, 1, 0.0)
    c.set_source(g); c.paint()
    for d in DROPS_V:
        age = (t + d["b"]) % 12
        sx = 1 if d["x"] > 540 else -1
        x = d["x"] + sx * d["v"] * age * 0.6
        y = d["y"] - 25 * age
        if x < 20 or x > W - 20:
            continue
        r = d["r"]
        # la goutte renverse l'image derrière elle : on la remplit avec le décor flouté retourné
        c.save(); c.arc(x, y, r, 0, 2 * math.pi); c.clip()
        c.translate(x, y); c.scale(-0.25, -0.25); c.translate(-x, -y)
        c.set_operator(cairo.OPERATOR_ADD); c.set_source_surface(src, 0, 0); c.paint_with_alpha(0.45); c.restore()
        c.arc(x, y + r * 0.1, r * 0.92, 0.15 * math.pi, 0.85 * math.pi); c.set_source_rgba(1, 0.9, 1, 0.35); c.set_line_width(max(1.2, r * 0.12)); c.stroke()
        c.arc(x - r * 0.35, y - r * 0.35, r * 0.18, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.55); c.fill()
    c.set_source_surface(HELMET, 0, 0); c.paint()


rnd = random.Random(5)
drops = [(rnd.random(), rnd.random(), rnd.random()) for _ in range(140)]


def fx(c, t, bv, speed):
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    vx, vy = P.VPX, P.VPY - 150
    for k in range(18 if VER >= 7 else 10):
        side = -1 if k % 2 else 1
        u_ = ((t * 2.6 * speed + k * 0.137) % 1.0)
        ang = -0.9 + 1.8 * ((k * 0.61) % 1.0)
        r0 = 300 + 900 * u_; r1 = r0 + 160 + 400 * u_
        c.move_to(vx + side * r0 * math.cos(ang * 0.5), vy + r0 * math.sin(ang))
        c.line_to(vx + side * r1 * math.cos(ang * 0.5), vy + r1 * math.sin(ang))
        c.set_source_rgba(0.85, 0.8, 1, 0.12 * u_); c.set_line_width(2 + 3 * u_); c.stroke()
    for dx, dyy, sp in drops:
        x = (dx * W + t * 120) % W; yy = (dyy * H + t * (1000 + 700 * sp)) % H
        c.move_to(x, yy); c.line_to(x - 7, yy + 38); c.set_source_rgba(0.8, 0.8, 1, 0.22); c.set_line_width(1.6); c.stroke()
    c.restore()
    g = cairo.RadialGradient(W / 2, H / 2, 600, W / 2, H / 2, 1250)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    c.set_source(g); c.paint()


# ---------- trajectoire ----------
def path(t):
    """Retourne position latérale du scooter (m), courbure de route, inclinaison."""
    w = math.sin(2 * math.pi * t / 4.2)
    if VER >= 8:                                    # interfile : on reste sur la ligne entre les deux files (±25 cm)
        bx = 1.8 + 0.25 * math.sin(2 * math.pi * t / 3.1)
        curve = 0.0016 * math.sin(2 * math.pi * t / 7.0)
        dbx = 0.25 * 2 * math.pi / 3.1 * math.cos(2 * math.pi * t / 3.1)
        return bx, curve, -0.25 * dbx - curve * 60
    bx = 0.9 + 0.9 * w                              # entre notre voie (0) et la voie de droite (1.8)
    curve = 0.0
    if VER >= 7:                                    # virages larges : la rue tourne à gauche puis à droite
        curve = 0.0016 * math.sin(2 * math.pi * t / 7.0)
    dbx = 0.9 * 2 * math.pi / 4.2 * math.cos(2 * math.pi * t / 4.2)
    lean = -0.09 * dbx - curve * 60
    return bx, curve, lean


N = int(DUR * FPS)
SW, SH = int(W * SCALE), int(H * SCALE)
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{SW}x{SH}", "-r", str(FPS), "-i", "-",
                       "-i", WAV, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "veryfast",
                       "-c:a", "aac", "-shortest", OUT], stdin=subprocess.PIPE)
full = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
out = cairo.ImageSurface(cairo.FORMAT_ARGB32, SW, SH)
camx = 1.8 if VER >= 8 else 0.9
stills = [int(s) for s in STILLS.split(",") if s]
MODE = os.environ.get("MODE", "dos")
CUTS = [0.0]
if MODE == "montage":                     # changement de plan toutes les 9 temps, pile sur le temps
    CUTS += [float(b_) for b_ in S.BEATS[8::9]]


def shot_at(t):
    if MODE != "montage":
        return MODE
    k = sum(1 for x in CUTS if x <= t) - 1
    return "dos" if k % 2 == 0 else "visiere"


VPY_DOS = 820 if VER >= 8 else P.VPY
for fi in range(N):
    t = fi / FPS
    bv = frame_val(S.BASS, t)
    bx, curve, lean = path(t)
    camx += (bx - camx) * (0.08 if VER >= 7 else 0.2)     # caméra qui suit avec un temps de retard
    shot = shot_at(t)
    c = cairo.Context(full)
    if shot == "visiere":
        P.VPY = 900
        CAM["dh"] = 0.0
        CAM.update(x=bx - 0.35, curve=curve, head=curve * 25)   # tête un peu à gauche de la ligne : la ligne passe à droite du compteur
        zk = 1.15 + (0.035 * bv if VER >= 9 else 0)       # v9 : petit coup de zoom sur chaque basse
        c.save(); c.translate(540, 900); c.rotate(-1.4 * lean); c.scale(zk, zk); c.translate(-540, -900)
        c.translate(4 * math.sin(t * 23) + 3 * bv * math.sin(t * 41), 5 * bv)   # vibrations moteur + basse
        world(c, t)
        beam(c, bx, 0.35)
        c.restore()
        snap = full.create_similar_image(cairo.FORMAT_ARGB32, W, H)
        cc = cairo.Context(snap); cc.set_source_surface(full, 0, 0); cc.paint()
        wet(c, snap); grade(c, t, bv)
        fx(c, t, bv, 1.6)
        visor(c, t, bv, lean, snap)
    else:
        P.VPY = VPY_DOS
        CAM["dh"] = 1.0 if VER >= 8 else 0.0      # caméra un peu plus haute : on voit les files de voitures au-dessus du scooter
        if VER >= 6:
            CAM.update(x=camx, curve=curve, head=curve * 25)
        else:
            CAM.update(x=camx * 0.4, curve=curve, head=curve * 25)
        if VER >= 7:                                   # la caméra roule un peu avec le scooter (effet jeu)
            zk = 1.08 + (0.025 * bv if VER >= 9 else 0)
            c.save(); c.translate(540, P.VPY); c.rotate(-0.3 * lean); c.scale(zk, zk); c.translate(-540, -P.VPY)
        world(c, t)
        beam(c, bx, 1.2)
        if VER >= 7:
            c.restore()
        if VER >= 6:
            snap = full.create_similar_image(cairo.FORMAT_ARGB32, W, H)
            cc = cairo.Context(snap); cc.set_source_surface(full, 0, 0); cc.paint()
            wet(c, snap)
            grade(c, t, bv)
        xs = 540 + (bx - CAM["x"]) * (260 if VER >= 6 else 200) - CAM["head"] * 60
        bike(c, t, bv, xs, lean)
        fx(c, t, bv, 1.3 if VER >= 7 else 1.0)
    if t < 0.3:
        c.set_source_rgba(0, 0, 0, 1 - t / 0.3); c.paint()
    if t > DUR - 0.5:
        c.set_source_rgba(0, 0, 0, (t - DUR + 0.5) / 0.5); c.paint()
    full.flush()
    co = cairo.Context(out); co.scale(SCALE, SCALE); co.set_source_surface(full, 0, 0)
    co.get_source().set_filter(cairo.FILTER_GOOD); co.paint(); out.flush()
    ff.stdin.write(bytes(out.get_data()))
    if fi in stills:
        out.write_to_png(os.environ.get("STILLPFX", f"s{VER}_") + f"{fi}.png")
ff.stdin.close(); ff.wait(); print("ok", OUT)
