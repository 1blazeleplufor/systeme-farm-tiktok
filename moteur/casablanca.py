"""Décors de Casablanca, DE JOUR (après-midi, ~15h30) : Corniche d'Aïn Diab, mosquée Hassan II, Twin Center + tramway, boulevard Art déco / médina.

Ville « jour » : JOUR = True. Les lueurs nocturnes (glow) sont adoucies, la vue pare-brise est redessinée en plein jour,
les plans vitre n'ont ni pluie ni bokeh de nuit (voir window_shot.py et cut.py, qui testent JOUR).
"""
import cairo, math, random
import scene as S
import pov as P
from scene import W, H
import decor_commun as D

JOUR = True
P.JOUR = True
R = random.Random(212)

# ---------------------------------------------------------------- palette de jour
BLANC = (0.96, 0.94, 0.89)
CREME = (0.94, 0.88, 0.75)
OCRE = (0.87, 0.70, 0.50)
TERRE = (0.80, 0.53, 0.40)
SABLE = (0.93, 0.84, 0.66)
MURS = [BLANC, CREME, BLANC, OCRE, CREME, TERRE]
VERT_ZELLIGE = (0.12, 0.47, 0.42)
BLEU_PORTE = (0.15, 0.38, 0.66)
VERRE = (0.36, 0.52, 0.66)
FEUILLE = (0.22, 0.42, 0.22)
TRONC = (0.48, 0.36, 0.25)
SOLEIL = (1.0, 0.88, 0.62)
LIGHTS = [(1.0, 0.86, 0.6), (1.0, 0.93, 0.78)]  # bandes de soleil dans l'habitacle
ORDER = ["corniche", "hassan2", "twin_center", "boulevard"]

_glow = S.glow


def dayglow(c, x, y, r, col, a):
    """En plein jour les lumières artificielles se voient à peine."""
    _glow(c, x, y, r, col, a * 0.28)


for _m in (P, D):
    _m.glow = dayglow
import window_shot as _ws  # noqa: E402  (chargé ici pour adoucir aussi ses lueurs)
_ws.glow = dayglow


def ombre(col, k=0.78):
    return tuple(v * k for v in col)


def surf(w, h=1100):
    return D.surf(w, h)


def palmier(c, x, by, h, lean=0.0, sway=0.0):
    D.palm(c, x, by, h, lean, sway, col=TRONC)
    # feuillage vert par-dessus le tronc brun
    tx, ty = x + lean + sway * 0.4, by - h
    L = h * 0.42
    for k in range(9):
        a = -math.pi * 0.98 + k * (math.pi * 1.96) / 8.0
        wob = sway * 0.015 * (1 if k % 2 else -1)
        ex, ey = tx + math.cos(a + wob) * L, ty + math.sin(a + wob) * L * 0.5 + L * 0.42
        c1 = (tx + math.cos(a) * L * 0.55, ty + math.sin(a) * L * 0.6 - L * 0.12)
        c.move_to(tx, ty)
        c.curve_to(c1[0], c1[1] - L * 0.08, ex - (ex - tx) * 0.15, ey - L * 0.35, ex, ey)
        c.curve_to(ex - (ex - tx) * 0.15, ey - L * 0.18, c1[0], c1[1] + L * 0.1, tx, ty)
        c.close_path(); c.set_source_rgb(*(FEUILLE if k % 2 else ombre(FEUILLE, 0.8))); c.fill()


def fenetres(c, rr, x, y, w, h, cell=(34, 46), volets=0.3, arc=False):
    nx, ny = max(1, int(w / cell[0])), max(1, int(h / cell[1]))
    for i in range(nx):
        for j in range(ny):
            fx, fy = x + 6 + i * w / nx, y + 8 + j * h / ny
            fw, fh = w / nx - 12, h / ny - 18
            if fw < 4 or fh < 4:
                continue
            if arc:
                c.move_to(fx, fy + fh); c.line_to(fx, fy + fw / 2); c.arc(fx + fw / 2, fy + fw / 2, fw / 2, math.pi, 0)
                c.line_to(fx + fw, fy + fh); c.close_path()
            else:
                c.rectangle(fx, fy, fw, fh)
            if rr.random() < volets:
                c.set_source_rgb(*rr.choice([BLEU_PORTE, VERT_ZELLIGE, (0.55, 0.62, 0.66)])); c.fill()
            else:
                c.set_source_rgb(0.24, 0.27, 0.33); c.fill()
                c.rectangle(fx + 2, fy + 2, fw * 0.35, fh * 0.3); c.set_source_rgba(1, 1, 1, 0.22); c.fill()


def immeuble(c, rr, x, base, w, h, col=None, arc=False, volets=0.3, toit=True):
    col = col or rr.choice(MURS)
    c.rectangle(x, base - h, w, h); c.set_source_rgb(*col); c.fill()
    c.rectangle(x + w * 0.82, base - h, w * 0.18, h); c.set_source_rgba(0, 0, 0, 0.10); c.fill()  # côté à l'ombre
    fenetres(c, rr, x + 8, base - h + 14, w * 0.8 - 8, h - 50, volets=volets, arc=arc)
    if toit:  # terrasse : petit parapet + réservoir / parabole
        c.rectangle(x - 3, base - h - 8, w + 6, 10); c.set_source_rgb(*ombre(col, 0.9)); c.fill()
        if rr.random() < 0.5:
            c.rectangle(x + w * rr.uniform(0.2, 0.6), base - h - 30, 22, 22); c.set_source_rgb(0.85, 0.85, 0.86); c.fill()


def ciel():
    s, c = surf(W, H)
    g = cairo.LinearGradient(0, 0, 0, 1250)
    g.add_color_stop_rgb(0, 0.28, 0.55, 0.86); g.add_color_stop_rgb(0.45, 0.50, 0.72, 0.93)
    g.add_color_stop_rgb(0.8, 0.78, 0.86, 0.93); g.add_color_stop_rgb(1, 0.98, 0.90, 0.76)
    c.set_source(g); c.paint()
    sx, sy = 830, 430  # soleil de l'après-midi
    for r, a in ((520, 0.18), (260, 0.28), (120, 0.5)):
        _glow(c, sx, sy, r, SOLEIL, a)
    c.arc(sx, sy, 52, 0, 2 * math.pi); c.set_source_rgb(1, 0.98, 0.9); c.fill()
    rr = random.Random(9)
    for _ in range(7):  # nuages papier découpé
        cx, cy, k = rr.uniform(-100, W + 100), rr.uniform(120, 640), rr.uniform(0.6, 1.3)
        for dx, dy, r in ((0, 0, 60), (55, -22, 52), (110, 0, 58), (55, 12, 60), (-50, 10, 40), (160, 12, 38)):
            c.arc(cx + dx * k, cy + dy * k, r * k, 0, 2 * math.pi)
        c.set_source_rgba(1, 1, 1, 0.85); c.fill()
        c.rectangle(cx - 90 * k, cy + 30 * k, 290 * k, 6); c.set_source_rgba(0.75, 0.82, 0.92, 0.5); c.fill()
    return s


def make_far():
    s, c = surf(2600)
    rr = random.Random(2)
    x = 0
    while x < 2600:
        w, h = rr.uniform(60, 140), rr.uniform(60, 220)
        c.rectangle(x, 1050 - h, w, h); c.set_source_rgb(*rr.choice([(0.84, 0.84, 0.86), (0.86, 0.82, 0.76), (0.80, 0.82, 0.86)])); c.fill()
        x += w + rr.uniform(-5, 15)
    return s


def tour_twin(c, x, base, w, h):
    """Une tour du Twin Center : blanche, bandeaux vitrés, pyramide au sommet."""
    c.rectangle(x, base - h, w, h); c.set_source_rgb(0.93, 0.92, 0.90); c.fill()
    c.rectangle(x + w * 0.75, base - h, w * 0.25, h); c.set_source_rgba(0, 0, 0, 0.12); c.fill()
    for j in range(int(h / 26)):
        c.rectangle(x + 8, base - h + 16 + j * 26, w - 16, 12); c.set_source_rgb(*VERRE); c.fill()
    c.rectangle(x + w * 0.45, base - h, w * 0.1, h); c.set_source_rgb(0.93, 0.92, 0.90); c.fill()
    c.move_to(x - 6, base - h); c.line_to(x + w / 2, base - h - w * 0.55); c.line_to(x + w + 6, base - h); c.close_path()
    c.set_source_rgb(0.74, 0.78, 0.82); c.fill()
    c.rectangle(x + w / 2 - 2, base - h - w * 0.55 - 40, 4, 40); c.set_source_rgb(0.4, 0.4, 0.42); c.fill()


def make_near():
    """Skyline vue de loin pour le pare-brise : Twin Center au centre, immeubles blancs."""
    s, c = surf(3000)
    rr = random.Random(4)
    base = 1060
    x = 0
    while x < 3000:
        if 1300 < x < 1700:
            x = 1700
        w, h = rr.uniform(90, 170), rr.uniform(140, 380)
        immeuble(c, rr, x, base, w, h, volets=0.2)
        x += w + rr.uniform(4, 24)
    tour_twin(c, 1380, base, 120, 760)
    tour_twin(c, 1540, base, 120, 760)
    return s


def minaret(c, x, base, w, h):
    """Minaret de la mosquée Hassan II : fût beige, panneaux de zellige verts, lanterne et épi doré."""
    c.rectangle(x, base - h, w, h); c.set_source_rgb(0.92, 0.86, 0.74); c.fill()
    c.rectangle(x + w * 0.72, base - h, w * 0.28, h); c.set_source_rgba(0, 0, 0, 0.12); c.fill()
    for j in range(4):  # panneaux de zellige
        py = base - h + h * (0.08 + j * 0.22)
        c.rectangle(x + w * 0.15, py, w * 0.7, h * 0.15); c.set_source_rgb(*VERT_ZELLIGE); c.fill()
        for q in range(4):  # entrelacs (losanges)
            cx, cy, rr_ = x + w * (0.27 + q * 0.155), py + h * 0.075, w * 0.07
            c.move_to(cx, cy - rr_); c.line_to(cx + rr_, cy); c.line_to(cx, cy + rr_); c.line_to(cx - rr_, cy); c.close_path()
            c.set_source_rgb(0.85, 0.78, 0.55); c.fill()
    c.rectangle(x - w * 0.06, base - h - 10, w * 1.12, 14); c.set_source_rgb(*VERT_ZELLIGE); c.fill()
    lx, lw, lh = x + w * 0.27, w * 0.46, h * 0.16  # lanterne
    c.rectangle(lx, base - h - 10 - lh, lw, lh); c.set_source_rgb(0.92, 0.86, 0.74); c.fill()
    c.rectangle(lx + lw * 0.3, base - h - 10 - lh * 0.8, lw * 0.4, lh * 0.55); c.set_source_rgb(*VERT_ZELLIGE); c.fill()
    c.move_to(lx - 4, base - h - 10 - lh); c.line_to(lx + lw / 2, base - h - 10 - lh - lw * 0.45); c.line_to(lx + lw + 4, base - h - 10 - lh); c.close_path()
    c.set_source_rgb(*VERT_ZELLIGE); c.fill()
    top = base - h - 10 - lh - lw * 0.45
    for k, r in enumerate((w * 0.09, w * 0.07, w * 0.05)):  # jamour (boules dorées)
        c.arc(x + w / 2, top - 10 - k * r * 2.2, r, 0, 2 * math.pi); c.set_source_rgb(0.95, 0.75, 0.25); c.fill()


def salle_priere(c, x, base, w, h):
    c.rectangle(x, base - h, w, h); c.set_source_rgb(0.93, 0.88, 0.77); c.fill()
    n = int(w / 70)
    for i in range(n):  # arcades
        ax = x + 20 + i * (w - 40) / n
        aw = (w - 40) / n - 18
        c.move_to(ax, base); c.line_to(ax, base - h * 0.45); c.arc(ax + aw / 2, base - h * 0.45, aw / 2, math.pi, 0); c.line_to(ax + aw, base); c.close_path()
        c.set_source_rgb(0.55, 0.47, 0.38); c.fill()
    c.move_to(x - 10, base - h); c.line_to(x + 30, base - h - h * 0.35); c.line_to(x + w - 30, base - h - h * 0.35); c.line_to(x + w + 10, base - h); c.close_path()
    c.set_source_rgb(*VERT_ZELLIGE); c.fill()
    for i in range(int(w / 24)):  # tuiles vernissées
        c.move_to(x + 10 + i * 24, base - h); c.line_to(x + 34 + i * 24, base - h - h * 0.33)
    c.set_source_rgba(0, 0, 0, 0.15); c.set_line_width(3); c.stroke()


def make_bridge():
    """Vue lointaine droit devant (pare-brise) : la mosquée Hassan II au bord de l'océan."""
    s, c = surf(1600)
    deck = 990
    c.rectangle(0, deck - 30, 1600, 30); c.set_source_rgb(0.35, 0.58, 0.72); c.fill()  # bande d'océan
    salle_priere(c, 520, deck - 20, 520, 90)
    minaret(c, 930, deck - 20, 64, 560)
    return s


# ---------------------------------------------------------------- décors des vitres (2800 px de large, défilent)
def make_corniche():
    s, c = surf(2800)
    rr = random.Random(31)
    base = 1000
    g = cairo.LinearGradient(0, base - 260, 0, base - 60)  # océan
    g.add_color_stop_rgb(0, 0.20, 0.50, 0.70); g.add_color_stop_rgb(1, 0.35, 0.72, 0.78)
    c.rectangle(0, base - 260, 2800, 200); c.set_source(g); c.fill()
    for k in range(60):  # écume / reflets du soleil
        x, y = rr.uniform(0, 2800), rr.uniform(base - 250, base - 80)
        c.rectangle(x, y, rr.uniform(20, 70), 4); c.set_source_rgba(1, 1, 1, rr.uniform(0.3, 0.7)); c.fill()
    c.rectangle(0, base - 80, 2800, 100); c.set_source_rgb(*SABLE); c.fill()  # plage
    for k, lx in enumerate(range(160, 2800, 330)):  # parasols
        col = [(0.95, 0.35, 0.3), (0.15, 0.5, 0.75), (0.98, 0.8, 0.25), (1, 1, 1)][k % 4]
        c.rectangle(lx - 2, base - 140, 4, 80); c.set_source_rgb(0.4, 0.33, 0.25); c.fill()
        c.move_to(lx - 60, base - 130); c.curve_to(lx - 40, base - 175, lx + 40, base - 175, lx + 60, base - 130); c.close_path()
        c.set_source_rgb(*col); c.fill()
    for bx in range(80, 2800, 700):  # clubs de plage blancs à toits plats
        c.rectangle(bx, base - 150, 260, 110); c.set_source_rgb(*BLANC); c.fill()
        for q in range(4):
            c.move_to(bx + 18 + q * 62, base - 40); c.line_to(bx + 18 + q * 62, base - 100); c.arc(bx + 40 + q * 62, base - 100, 22, math.pi, 0)
            c.line_to(bx + 62 + q * 62, base - 40); c.close_path(); c.set_source_rgb(*BLEU_PORTE); c.fill()
    for px in range(60, 2800, 380):
        palmier(c, px, base + 20, rr.uniform(430, 560), rr.uniform(-40, 40))
    return s


def make_hassan2():
    s, c = surf(2800)
    base = 1000
    c.rectangle(0, base - 230, 2800, 180); c.set_source_rgb(0.24, 0.55, 0.72); c.fill()  # océan derrière
    for k in range(40):
        x = (k * 173) % 2800
        c.rectangle(x, base - 220 + (k * 37) % 150, 50, 4); c.set_source_rgba(1, 1, 1, 0.5); c.fill()
    c.rectangle(0, base - 50, 2800, 70); c.set_source_rgb(0.90, 0.86, 0.78); c.fill()  # esplanade
    for ax in range(0, 2800, 120):  # arcades de l'esplanade
        c.move_to(ax + 12, base + 20); c.line_to(ax + 12, base - 20); c.arc(ax + 60, base - 20, 48, math.pi, 0); c.line_to(ax + 108, base + 20); c.close_path()
        c.set_source_rgb(0.62, 0.55, 0.45); c.fill()
    for lx in range(200, 2800, 420):  # lampadaires de l'esplanade
        c.rectangle(lx - 4, base - 260, 8, 230); c.set_source_rgb(0.25, 0.22, 0.18); c.fill()
        c.rectangle(lx - 12, base - 290, 24, 32); c.set_source_rgb(0.95, 0.75, 0.25); c.fill()
    return s


def tram(c, x, y, k=1.0):
    """Tramway de Casablanca : blanc, bandeau orangé, vitres sombres."""
    L, Hh = 900 * k, 190 * k
    P.rrect(c, x, y - Hh, L, Hh, 40 * k); c.set_source_rgb(0.96, 0.96, 0.95); c.fill()
    c.rectangle(x + 10 * k, y - Hh * 0.28, L - 20 * k, 18 * k); c.set_source_rgb(0.95, 0.5, 0.15); c.fill()
    for q in range(7):
        P.rrect(c, x + 40 * k + q * 120 * k, y - Hh * 0.85, 90 * k, Hh * 0.45, 12 * k); c.set_source_rgb(0.18, 0.22, 0.28); c.fill()
    c.rectangle(x + 30 * k, y - Hh - 40 * k, 6 * k, 40 * k); c.set_source_rgb(0.3, 0.3, 0.32); c.fill()


def make_twin_center():
    s, c = surf(2800)
    rr = random.Random(41)
    base = 1000
    x = 0
    while x < 2800:
        w, h = rr.uniform(140, 240), rr.uniform(200, 380)
        if rr.random() < 0.4:  # tour de bureaux vitrée (Casablanca Finance City)
            c.rectangle(x, base - h, w, h); c.set_source_rgb(*VERRE); c.fill()
            for j in range(int(h / 30)):
                c.rectangle(x, base - h + j * 30, w, 3); c.set_source_rgba(1, 1, 1, 0.35); c.fill()
            c.move_to(x + w * 0.1, base - h); c.line_to(x + w * 0.4, base - h); c.line_to(x + w * 0.05, base); c.line_to(x - w * 0.25 + w * 0.1, base); c.close_path()
            c.set_source_rgba(1, 1, 1, 0.12); c.fill()
        else:
            immeuble(c, rr, x, base, w, h, volets=0.15)
        x += w + rr.uniform(10, 40)
    return s


def make_boulevard():
    """Boulevard Mohammed V : immeubles Art déco blancs, arcades, fer forgé, portes bleues."""
    s, c = surf(2800)
    rr = random.Random(51)
    base = 1000
    x = 0
    while x < 2800:
        w, h = rr.uniform(260, 380), rr.uniform(380, 560)
        col = rr.choice([BLANC, CREME, BLANC, (0.95, 0.9, 0.84)])
        immeuble(c, rr, x, base, w, h, col=col, arc=rr.random() < 0.5, volets=0.45)
        for j in range(3):  # balcons en fer forgé
            by = base - h + 120 + j * 120
            if by > base - 150:
                break
            c.rectangle(x + 20, by, w * 0.75, 6); c.set_source_rgb(0.15, 0.14, 0.14); c.fill()
            for q in range(int(w * 0.75 / 14)):
                c.rectangle(x + 22 + q * 14, by - 30, 3, 30); c.fill()
        c.rectangle(x + w * 0.35, base - h - 40, w * 0.3, 40); c.set_source_rgb(*col); c.fill()  # fronton Art déco
        for q in range(3):
            c.rectangle(x + w * 0.38 + q * w * 0.09, base - h - 30, w * 0.05, 30); c.set_source_rgb(*ombre(col, 0.85)); c.fill()
        for q in range(int(w / 90)):  # arcades du rez-de-chaussée avec boutiques
            ax = x + 15 + q * 90
            c.move_to(ax, base); c.line_to(ax, base - 90); c.arc(ax + 35, base - 90, 35, math.pi, 0); c.line_to(ax + 70, base); c.close_path()
            c.set_source_rgb(*rr.choice([BLEU_PORTE, (0.35, 0.28, 0.22), (0.22, 0.25, 0.3)])); c.fill()
        if rr.random() < 0.4:  # drapeau marocain
            fx = x + w * 0.5
            c.rectangle(fx, base - h - 150, 4, 110); c.set_source_rgb(0.3, 0.3, 0.3); c.fill()
            c.rectangle(fx + 4, base - h - 150, 70, 46); c.set_source_rgb(0.78, 0.1, 0.14); c.fill()
            cx, cy, r = fx + 39, base - h - 127, 14
            c.move_to(cx + r * math.cos(-math.pi / 2), cy + r * math.sin(-math.pi / 2))
            for q in range(1, 6):
                a = -math.pi / 2 + q * 4 * math.pi / 5
                c.line_to(cx + r * math.cos(a), cy + r * math.sin(a))
            c.close_path(); c.set_source_rgb(0.05, 0.45, 0.2); c.set_line_width(3); c.stroke()
        x += w + rr.uniform(0, 10)
    for px in range(150, 2800, 520):
        palmier(c, px, base + 30, rr.uniform(560, 700), rr.uniform(-30, 30))
    return s


SCENES = {"corniche": make_corniche(), "hassan2": make_hassan2(), "twin_center": make_twin_center(), "boulevard": make_boulevard()}
S.SKY = ciel()
S.FAR, S.NEAR, S.BRIDGE = make_far(), make_near(), make_bridge()
_br = random.Random(8)
for b in P.BLOCKS:  # immeubles le long de la route (pare-brise) : murs clairs, moins hauts
    b["h"] = max(8, b["h"] * (0.45 if b["z"] % 3 else 0.7))
    b["col"] = _br.choice(MURS)
    b["neon"] = False
    b["wc"] = (0.24, 0.27, 0.33)


# ---------------------------------------------------------------- vue pare-brise de jour
def draw_outside_forward(c, t, yaw=0):
    proj = P.proj
    c.set_source_surface(S.SKY, 0, -150); c.paint()
    c.save(); c.translate(P.VPX - 650 - yaw * 0.2, P.VPY - 520); c.scale(0.5, 0.5)
    c.set_source_surface(S.NEAR, -900, 0); c.paint(); c.restore()
    k = 0.42 + 0.02 * t
    c.save(); c.translate(P.VPX - 620 * k - yaw * 0.3, P.VPY - 990 * k + 2); c.scale(k, k)
    c.set_source_surface(S.BRIDGE, 0, 0); c.paint(); c.restore()
    c.rectangle(0, P.VPY, W, H); c.set_source_rgb(*SABLE); c.fill()  # trottoirs
    a, b = proj(-10.5, 1.3, 60), proj(5.5, 1.3, 60)
    cc, d = proj(5.5, 1.3, 0.8), proj(-10.5, 1.3, 0.8)
    c.move_to(*a); c.line_to(*b); c.line_to(*cc); c.line_to(*d); c.close_path()
    g = cairo.LinearGradient(0, P.VPY, 0, H)
    g.add_color_stop_rgb(0, 0.62, 0.60, 0.60); g.add_color_stop_rgb(1, 0.33, 0.32, 0.34)
    c.set_source(g); c.fill()
    off = (t * P.SPEED) % 8
    for i in range(10):
        z1 = i * 8 - off + 1
        z2 = z1 + 3
        if z1 < 0.5:
            continue
        for X in (-1.8, 1.8, 5.4, -6.7):
            p1, p2, p3, p4 = proj(X - 0.08, 1.3, z2), proj(X + 0.08, 1.3, z2), proj(X + 0.08, 1.3, z1), proj(X - 0.08, 1.3, z1)
            c.move_to(*p1); c.line_to(*p2); c.line_to(*p3); c.line_to(*p4); c.close_path()
            c.set_source_rgba(1, 1, 1, 0.85); c.fill()
    zc = t * P.SPEED
    vis = []
    for bl in P.BLOCKS:
        z1 = (bl["z"] - zc) % P.BLOCK_LOOP
        if z1 < 90:
            vis.append((z1, bl))
    for z1, bl in sorted(vis, key=lambda v: -v[0]):
        z2 = z1 + bl["len"]
        X = 11 * bl["side"]
        top = 1.3 - bl["h"]
        a, b = proj(X, 1.3, max(z1, 0.5)), proj(X, 1.3, z2)
        a2, b2 = proj(X, top, max(z1, 0.5)), proj(X, top, z2)
        c.move_to(*a); c.line_to(*b); c.line_to(*b2); c.line_to(*a2); c.close_path()
        col = bl["col"] if bl["side"] > 0 else ombre(bl["col"], 0.86)  # le soleil vient de la droite
        c.set_source_rgb(*col); c.fill_preserve()
        c.set_source_rgba(0, 0, 0, 0.18); c.set_line_width(2); c.stroke()
        for i in range(4):
            for j in range(10):
                if j % 2 or not bl["lit"][i][j]:
                    continue
                zz = z1 + (i + 0.3) / 4 * bl["len"]
                if zz < 0.8:
                    continue
                yy = 1.3 - (j + 0.5) / 10 * bl["h"]
                x0, y0 = proj(X, yy, zz)
                x1, y1 = proj(X, yy - bl["h"] / 14, zz + bl["len"] / 7)
                c.rectangle(min(x0, x1), min(y0, y1), abs(x1 - x0) + 1, abs(y1 - y0) + 1)
                c.set_source_rgb(*(BLEU_PORTE if (i + j) % 3 == 0 else bl["wc"])); c.fill()
    # palmiers d'alignement + lampadaires éteints
    spacing = 11
    off = zc % spacing
    items = []
    for i in range(9):
        z = i * spacing - off + 3
        if z >= 1.2:
            items += [(z, -1), (z, 1)]
    for z, side in sorted(items, key=lambda v: -v[0]):
        bx, by = proj(8.6 * side, 1.3, z)
        tx, ty = proj(8.6 * side, -3.9, z)
        hpx = by - ty
        if hpx < 18:
            continue
        c.save(); c.translate(bx, by); c.scale(1, 0.18); c.arc(-side * hpx * 0.3, 0, hpx * 0.35, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(0, 0, 0, 0.18); c.fill()  # ombre portée
        palmier(c, bx, by, hpx, lean=-side * hpx * 0.06, sway=6 * math.sin(t * 0.8 + z * 0.4) * hpx / 400)
    P.draw_traffic(c, t)
    c.rectangle(0, 1330, W, H); c.set_source_rgb(0.06, 0.05, 0.08); c.fill()  # plancher de l'habitacle (hors pare-brise)


P.draw_outside_forward = draw_outside_forward


# ---------------------------------------------------------------- plans vitre
def rue(c, t, side):
    c.rectangle(0, 1000, W, 600); c.set_source_rgb(0.38, 0.37, 0.39); c.fill()
    c.rectangle(0, 1000, W, 44); c.set_source_rgb(*SABLE); c.fill()
    c.rectangle(0, 1040, W, 8); c.set_source_rgb(0.75, 0.72, 0.66); c.fill()
    for k in range(10):
        x = (k * 140 - side * t * 1500) % 1400 - 160
        c.rectangle(x, 1090, 70, 8); c.set_source_rgba(1, 1, 1, 0.8); c.fill()


def mer(c, t, side):
    g = cairo.LinearGradient(0, 1000, 0, 1600)
    g.add_color_stop_rgb(0, 0.30, 0.62, 0.76); g.add_color_stop_rgb(1, 0.14, 0.38, 0.58)
    c.rectangle(0, 1000, W, 600); c.set_source(g); c.fill()
    for k in range(14):  # reflet du soleil
        y = 1020 + k * 15
        wv = 140 - k * 6
        x = 830 + 25 * math.sin(t * 1.7 + k)
        c.rectangle(x - wv / 2, y, wv, 4); c.set_source_rgba(1, 0.97, 0.85, 0.6 - k * 0.035); c.fill()
    for k in range(40):
        x = (k * 97 - side * t * 380) % 1200 - 60
        c.rectangle(x, 1015 + (k * 37) % 300, 16 + (k % 5) * 7, 3); c.set_source_rgba(1, 1, 1, 0.5); c.fill()
    for k in range(8):  # rambarde blanche de la corniche
        x = (k * 170 - side * t * 1400) % 1360 - 140
        c.rectangle(x, 1250, 16, 160); c.set_source_rgb(0.95, 0.95, 0.94); c.fill()
    c.rectangle(0, 1250, W, 14); c.set_source_rgb(0.95, 0.95, 0.94); c.fill()


def lampadaires(c, t, side):
    for k in range(3):
        x = (k * 520 - side * t * 900) % 1560 - 240
        c.rectangle(x - 8, 500, 16, 1000); c.set_source_rgb(0.22, 0.24, 0.26); c.fill()
        c.rectangle(x - 26, 470, 52, 40); c.set_source_rgb(0.22, 0.24, 0.26); c.fill()


def shot_window_scene(c, t, side):
    name = getattr(P, "_SCENE", "corniche")
    tt = t * 6
    c.save(); c.translate(0, -120)
    c.set_source_surface(S.SKY, 0, 0); c.paint()
    c.set_source_surface(S.FAR, D.scroll(S.FAR.get_width(), 10, 300, tt, side), 0); c.paint()
    sf = SCENES[name]
    c.set_source_surface(sf, D.scroll(sf.get_width(), 60, 200, tt, side), 0); c.paint()
    if name == "hassan2":  # la mosquée entière, minaret compris, qui glisse lentement
        x = D.drift(t, side, 40, 200)
        salle_priere(c, x - 480, 955, 620, 150)
        minaret(c, x + 250, 955, 74, 340)
    elif name == "twin_center":
        x = D.drift(t, side, 45, 220)
        tour_twin(c, x - 110, 1000, 150, 470)
        tour_twin(c, x + 110, 1000, 150, 470)
    if name == "corniche":
        mer(c, t, side)
    else:
        rue(c, t, side)
        if name == "twin_center":  # le tramway passe en sens inverse
            u = ((t + 1.5) % 9.0) / 3.0
            if u < 1:
                x = 1400 - u * 2600 if side > 0 else -1300 + u * 2600
                tram(c, x, 1260, 1.0)
        else:
            for k in range(2):
                x = (k * 720 - side * t * 520) % 1500 - 260
                palmier(c, x, 1330, 880, -side * 40, 10 * math.sin(t + k))
    lampadaires(c, t, side)
    if name != "corniche":
        D.cars(c, t, side)
    c.restore()


P.shot_window = shot_window_scene
