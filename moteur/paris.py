"""Décors de Paris la nuit (v2) : tour Eiffel dorée avec son phare, Champs-Élysées illuminés et Arc de Triomphe,
pyramide du Louvre, Seine et pont Alexandre III. Chaque vitre montre un monument ENTIER et reconnaissable,
qui glisse lentement au loin (couche à part) pendant que les façades haussmanniennes défilent devant."""
import cairo, math, random
import scene as S
import pov as P
from scene import glow, W, H
import decor_commun as D

R = random.Random(81)
GOLD = (1, 0.76, 0.36)
WARM_P = [(1, 0.8, 0.45), (1, 0.72, 0.38), (1, 0.88, 0.62), (0.98, 0.93, 0.8)]
LIGHTS = [(1, 0.78, 0.45), (1, 0.85, 0.6), (0.6, 0.75, 1)]
ORDER = ["eiffel", "champs", "louvre", "seine"]
ZINC = (0.2, 0.21, 0.3)


# ------------------------------------------------------------------ éléments
def haussmann(c, rr, x, base, w, h, lit=0.55, shops=True):
    """Immeuble haussmannien la nuit : pierre éclairée par la rue, balcons en fer forgé, boutiques, toit en zinc."""
    g = cairo.LinearGradient(0, base - h, 0, base)
    g.add_color_stop_rgb(0, 0.17, 0.13, 0.22); g.add_color_stop_rgb(0.6, 0.3, 0.22, 0.27); g.add_color_stop_rgb(1, 0.55, 0.4, 0.33)
    c.rectangle(x, base - h, w, h); c.set_source(g); c.fill()
    c.rectangle(x, base - h, 3, h); c.set_source_rgba(0, 0, 0, 0.35); c.fill()
    floors = 6
    gf = h * 0.2 if shops else 0
    fh = (h - gf) / floors
    n = max(2, int(w / 44))
    cw = (w - 16) / n
    for f in range(floors):
        y = base - h + f * fh
        c.rectangle(x, y + fh - 4, w, 3); c.set_source_rgba(0.75, 0.6, 0.45, 0.25); c.fill()  # corniche
        for i in range(n):
            wx = x + 8 + i * cw + cw * 0.2
            ww, wh = cw * 0.6, fh * 0.62
            if rr.random() < lit:
                col = rr.choice(WARM_P)
                gg = cairo.LinearGradient(0, y + 8, 0, y + 8 + wh)
                gg.add_color_stop_rgba(0, *col, 0.95); gg.add_color_stop_rgba(1, *[v * 0.8 for v in col], 0.8)
                c.rectangle(wx, y + 8, ww, wh); c.set_source(gg); c.fill()
                c.rectangle(wx + ww / 2 - 1, y + 8, 2, wh); c.set_source_rgba(0.3, 0.2, 0.15, 0.6); c.fill()  # croisée
            else:
                c.rectangle(wx, y + 8, ww, wh); c.set_source_rgb(0.08, 0.07, 0.13); c.fill()
                c.rectangle(wx + 2, y + 10, ww * 0.35, wh * 0.3); c.set_source_rgba(0.5, 0.5, 0.8, 0.12); c.fill()
        if f in (1, 4):  # balcons filants en fer forgé
            by = y + fh - 6
            c.rectangle(x + 2, by, w - 4, 4); c.set_source_rgb(0.06, 0.05, 0.08); c.fill()
            for q in range(int((w - 4) / 9)):
                c.rectangle(x + 4 + q * 9, by - 18, 2, 18)
            c.rectangle(x + 2, by - 20, w - 4, 3)
            c.set_source_rgb(0.06, 0.05, 0.08); c.fill()
    if shops:  # rez-de-chaussée : vitrines chaudes, auvents
        y0 = base - gf
        c.rectangle(x, y0, w, gf); c.set_source_rgb(0.13, 0.09, 0.12); c.fill()
        for i in range(max(1, int(w / 90))):
            sx = x + 10 + i * 90
            col = rr.choice(WARM_P)
            c.rectangle(sx, y0 + gf * 0.3, 70, gf * 0.7); c.set_source_rgba(*col, 0.9); c.fill()
            glow(c, sx + 35, base - 5, 80, col, 0.35)
            if rr.random() < 0.5:
                c.move_to(sx - 4, y0 + gf * 0.3); c.line_to(sx + 74, y0 + gf * 0.3); c.line_to(sx + 80, y0 + gf * 0.12); c.line_to(sx - 10, y0 + gf * 0.12)
                c.close_path(); c.set_source_rgb(*rr.choice([(0.45, 0.08, 0.12), (0.08, 0.25, 0.18), (0.1, 0.1, 0.12)])); c.fill()
    # toit mansardé en zinc + lucarnes + cheminées
    c.move_to(x - 4, base - h); c.line_to(x + 14, base - h - 60); c.line_to(x + w - 14, base - h - 60); c.line_to(x + w + 4, base - h); c.close_path()
    c.set_source_rgb(*ZINC); c.fill()
    c.move_to(x + 14, base - h - 60); c.line_to(x + w - 14, base - h - 60); c.set_source_rgba(0.6, 0.65, 0.85, 0.35); c.set_line_width(2); c.stroke()
    for i in range(max(1, int(w / 64))):
        lx = x + 22 + i * 64
        c.rectangle(lx, base - h - 46, 20, 28); c.set_source_rgb(0.25, 0.26, 0.36); c.fill()
        c.rectangle(lx + 4, base - h - 40, 12, 18); c.set_source_rgba(*GOLD, 0.85 if rr.random() < 0.45 else 0.12); c.fill()
    for i in range(rr.randint(1, 3)):
        cx = x + rr.uniform(10, w - 30)
        c.rectangle(cx, base - h - 82, 22, 26); c.set_source_rgb(0.22, 0.17, 0.22); c.fill()
        for q in range(3):
            c.rectangle(cx + 2 + q * 7, base - h - 90, 5, 9); c.set_source_rgb(0.45, 0.25, 0.2); c.fill()


def eiffel_path(c, cx, base, h):
    c.move_to(cx - h * 0.3, base)
    c.curve_to(cx - h * 0.2, base - h * 0.18, cx - h * 0.08, base - h * 0.5, cx - h * 0.028, base - h * 0.86)
    c.line_to(cx - h * 0.012, base - h * 0.96); c.line_to(cx + h * 0.012, base - h * 0.96); c.line_to(cx + h * 0.028, base - h * 0.86)
    c.curve_to(cx + h * 0.08, base - h * 0.5, cx + h * 0.2, base - h * 0.18, cx + h * 0.3, base)
    c.line_to(cx + h * 0.19, base)
    c.curve_to(cx + h * 0.15, base - h * 0.15, cx - h * 0.15, base - h * 0.15, cx - h * 0.19, base)  # grande arche
    c.close_path()


def half_width(h, f):
    return h * (0.3 * (1 - f) ** 1.75 + 0.022)


def eiffel(c, cx, base, h, t=0.0, sparkle=0.0, beacon=True):
    """Tour Eiffel dorée : treillis en croix, trois étages, phare tournant, scintillement."""
    glow(c, cx, base - h * 0.42, h * 0.7, GOLD, 0.28)
    eiffel_path(c, cx, base, h)
    g = cairo.LinearGradient(cx - h * 0.3, 0, cx + h * 0.3, 0)
    g.add_color_stop_rgb(0, 0.82, 0.5, 0.18); g.add_color_stop_rgb(0.5, 1, 0.78, 0.4); g.add_color_stop_rgb(1, 0.8, 0.48, 0.16)
    c.set_source(g); c.fill_preserve()
    c.save(); c.clip()
    c.set_line_width(max(1.2, h / 260)); c.set_source_rgba(0.42, 0.22, 0.07, 0.75)
    step = h / 26
    for k in range(-40, 40):  # croisillons
        x0 = cx + k * step
        c.move_to(x0, base); c.line_to(x0 + h * 1.2, base - h * 1.2)
        c.move_to(x0, base); c.line_to(x0 - h * 1.2, base - h * 1.2)
    c.stroke()
    for k in range(1, 22):  # traverses horizontales
        y = base - h * k / 22 * 0.9
        c.move_to(cx - h * 0.4, y); c.line_to(cx + h * 0.4, y)
    c.set_source_rgba(0.42, 0.22, 0.07, 0.5); c.stroke()
    c.restore()
    c.new_path()
    for f, thick in ((0.15, 1.6), (0.38, 1.2), (0.82, 0.8)):  # plateformes (1er, 2e, 3e étage)
        hw = half_width(h, f) + h * 0.012
        c.rectangle(cx - hw, base - h * f, 2 * hw, max(3, h / 70 * thick)); c.set_source_rgb(1, 0.86, 0.55); c.fill()
        glow(c, cx, base - h * f, hw * 1.4, GOLD, 0.25)
    c.rectangle(cx - h * 0.004, base - h * 1.04, h * 0.008, h * 0.08); c.set_source_rgb(0.9, 0.7, 0.4); c.fill()  # antenne
    top = (cx, base - h * 0.93)
    if beacon:  # phare : deux faisceaux qui tournent
        for k in range(2):
            a = t * 0.9 + k * math.pi
            ca = math.cos(a)
            L = h * 2.2
            ex, ey = top[0] + L * ca, top[1] - L * 0.12 * math.sin(a) - h * 0.05
            wid = h * 0.07 * (0.4 + 0.6 * abs(math.sin(a)))
            gg = cairo.LinearGradient(top[0], top[1], ex, ey)
            gg.add_color_stop_rgba(0, 1, 0.97, 0.85, 0.55 * (0.5 + 0.5 * abs(ca))); gg.add_color_stop_rgba(1, 1, 0.97, 0.85, 0)
            c.move_to(*top); c.line_to(ex, ey - wid); c.line_to(ex, ey + wid); c.close_path(); c.set_source(gg); c.fill()
    glow(c, top[0], top[1], h * 0.08, (1, 1, 0.92), 0.9)
    if sparkle > 0:  # scintillement (5 premières minutes de chaque heure)
        rr = random.Random(int(t * 15))
        for _ in range(int(110 * sparkle)):
            f = rr.uniform(0.02, 0.92)
            hw = half_width(h, f)
            x_, y_ = cx + rr.uniform(-hw, hw), base - h * f
            c.arc(x_, y_, max(1.6, h / 240), 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill()
            glow(c, x_, y_, max(6, h / 55), (0.9, 0.95, 1), 0.55)


def arc_triomphe(c, cx, base, w):
    """Arc de Triomphe éclairé par en dessous, drapeau tricolore sous la voûte."""
    h = w * 1.1
    x0, top = cx - w / 2, base - h
    glow(c, cx, base - h * 0.5, w * 1.2, GOLD, 0.35)
    g = cairo.LinearGradient(0, top, 0, base)
    g.add_color_stop_rgb(0, 0.72, 0.56, 0.38); g.add_color_stop_rgb(0.5, 0.9, 0.72, 0.48); g.add_color_stop_rgb(1, 1, 0.85, 0.6)
    c.rectangle(x0, top + h * 0.08, w, h * 0.92); c.set_source(g); c.fill()
    c.rectangle(x0 - w * 0.03, top, w * 1.06, h * 0.08); c.set_source_rgb(0.78, 0.6, 0.4); c.fill()  # attique
    for k in range(14):  # boucliers de l'attique
        c.arc(x0 + w * (0.06 + k * 0.064), top + h * 0.045, w * 0.018, 0, 2 * math.pi); c.set_source_rgba(0.45, 0.32, 0.2, 0.7); c.fill()
    for yy in (0.08, 0.13, 0.62):  # corniches
        c.rectangle(x0 - w * 0.02, top + h * yy, w * 1.04, h * 0.018); c.set_source_rgb(1, 0.9, 0.7); c.fill()
    aw, ah = w * 0.33, h * 0.58  # grande voûte
    ax = cx - aw / 2
    c.move_to(ax, base); c.line_to(ax, base - ah + aw / 2); c.arc(cx, base - ah + aw / 2, aw / 2, math.pi, 0); c.line_to(ax + aw, base); c.close_path()
    gv = cairo.LinearGradient(0, base - ah, 0, base); gv.add_color_stop_rgb(0, 0.18, 0.1, 0.2); gv.add_color_stop_rgb(1, 0.55, 0.35, 0.25)
    c.set_source(gv); c.fill()
    fw, fh = aw * 0.62, ah * 0.5  # drapeau tricolore
    fx, fy = cx - fw / 2, base - ah + aw / 2 - fh * 0.15
    for k, col in enumerate([(0.1, 0.2, 0.6), (0.95, 0.95, 0.95), (0.85, 0.12, 0.18)]):
        c.rectangle(fx + k * fw / 3, fy, fw / 3 + 1, fh); c.set_source_rgb(*col); c.fill()
    for sx in (-1, 1):  # bas-reliefs + petites voûtes latérales
        px = cx + sx * w * 0.33
        c.rectangle(px - w * 0.11, base - h * 0.55, w * 0.22, h * 0.2); c.set_source_rgba(0.55, 0.4, 0.26, 0.55); c.fill()
        c.rectangle(px - w * 0.09, base - h * 0.3, w * 0.18, h * 0.3); c.set_source_rgba(0.6, 0.45, 0.3, 0.35); c.fill()
    c.rectangle(cx - w * 0.06, base - 10, w * 0.12, 10); c.set_source_rgb(1, 0.55, 0.2); c.fill()  # flamme du soldat inconnu
    glow(c, cx, base - 8, w * 0.12, (1, 0.5, 0.2), 0.7)


def pyramide(c, cx, base, w, t=0.0):
    """Pyramide du Louvre illuminée : verre, armature en losanges, lumière intérieure."""
    h = w * 0.64
    glow(c, cx, base - h * 0.4, w * 0.95, (0.85, 0.9, 1), 0.32)
    for side, shade in ((-1, 0.85), (1, 1.0)):
        c.move_to(cx, base - h); c.line_to(cx + side * w / 2, base); c.line_to(cx, base); c.close_path()
        g = cairo.LinearGradient(0, base - h, 0, base)
        g.add_color_stop_rgb(0, 0.75 * shade, 0.85 * shade, 1 * shade); g.add_color_stop_rgb(1, 0.98 * shade, 0.88 * shade, 0.62 * shade)
        c.set_source(g); c.fill()
    c.save()
    c.move_to(cx, base - h); c.line_to(cx + w / 2, base); c.line_to(cx - w / 2, base); c.close_path(); c.clip()
    c.set_line_width(max(1, w / 260)); c.set_source_rgba(0.25, 0.3, 0.45, 0.75)
    for k in range(-12, 13):  # losanges de l'armature
        x0 = cx + k * w / 12
        c.move_to(x0, base); c.line_to(x0 + w * 0.7, base - h * 1.4)
        c.move_to(x0, base); c.line_to(x0 - w * 0.7, base - h * 1.4)
    c.stroke()
    for k in range(1, 9):
        y = base - h * k / 9
        c.move_to(cx - w, y); c.line_to(cx + w, y)
    c.set_source_rgba(0.3, 0.35, 0.5, 0.45); c.stroke()
    sh = (t * 0.3) % 1.6 - 0.3  # reflet qui glisse sur le verre
    c.move_to(cx - w * 0.5 + sh * w, base); c.line_to(cx - w * 0.38 + sh * w, base); c.line_to(cx + sh * w * 0.2, base - h); c.close_path()
    c.set_source_rgba(1, 1, 1, 0.18); c.fill()
    c.restore(); c.new_path()
    c.move_to(cx, base - h); c.line_to(cx, base); c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(2); c.stroke()
    glow(c, cx, base - h, w * 0.06, (1, 1, 1), 0.8)


def palais_louvre(c, rr, x, base, w, h):
    """Aile du palais du Louvre : colonnades éclairées, pavillons à toit en dôme carré."""
    g = cairo.LinearGradient(0, base - h, 0, base)
    g.add_color_stop_rgb(0, 0.42, 0.32, 0.3); g.add_color_stop_rgb(1, 0.85, 0.66, 0.45)
    c.rectangle(x, base - h, w, h); c.set_source(g); c.fill()
    for i in range(int(w / 38)):  # colonnes + fenêtres cintrées
        px = x + 10 + i * 38
        c.rectangle(px, base - h + 20, 6, h - 30); c.set_source_rgba(1, 0.92, 0.75, 0.6); c.fill()
        c.move_to(px + 11, base - 20); c.line_to(px + 11, base - h * 0.55); c.arc(px + 21, base - h * 0.55, 10, math.pi, 0); c.line_to(px + 31, base - 20); c.close_path()
        c.set_source_rgba(*rr.choice(WARM_P), 0.85); c.fill()
    c.rectangle(x, base - h - 6, w, 10); c.set_source_rgb(1, 0.88, 0.65); c.fill()
    c.move_to(x - 4, base - h - 6); c.line_to(x + 20, base - h - 50); c.line_to(x + w - 20, base - h - 50); c.line_to(x + w + 4, base - h - 6); c.close_path()
    c.set_source_rgb(0.22, 0.22, 0.32); c.fill()
    for px in (x + w * 0.1, x + w * 0.9):  # pavillons
        c.rectangle(px - 70, base - h - 60, 140, h + 60); c.set_source(g); c.fill()
        c.move_to(px - 78, base - h - 60); c.curve_to(px - 70, base - h - 150, px + 70, base - h - 150, px + 78, base - h - 60); c.close_path()
        c.set_source_rgb(0.22, 0.22, 0.32); c.fill()
        c.rectangle(px - 3, base - h - 160, 6, 40); c.set_source_rgb(0.9, 0.75, 0.4); c.fill()
    glow(c, x + w / 2, base - h * 0.3, w * 0.6, GOLD, 0.2)


def pont_alexandre(c, x, base, w):
    """Pont Alexandre III : arche basse en fer, lampadaires ornés, colonnes surmontées de statues dorées."""
    deck = base - 70
    c.move_to(x, deck + 50); c.curve_to(x + w * 0.3, deck - 20, x + w * 0.7, deck - 20, x + w, deck + 50)
    c.line_to(x + w, deck + 70); c.curve_to(x + w * 0.7, deck + 5, x + w * 0.3, deck + 5, x, deck + 70); c.close_path()
    c.set_source_rgb(0.3, 0.32, 0.4); c.fill()
    for k in range(18):  # décor de l'arche (dorures)
        u = (k + 0.5) / 18
        px = x + u * w
        py = deck + 50 - 70 * 4 * u * (1 - u) * 0.95 + 8
        c.arc(px, py, 5, 0, 2 * math.pi); c.set_source_rgb(1, 0.82, 0.45); c.fill()
    c.rectangle(x - 60, deck - 18, w + 120, 18); c.set_source_rgb(0.62, 0.55, 0.5); c.fill()  # tablier
    for k in range(int((w + 120) / 14)):
        c.rectangle(x - 58 + k * 14, deck - 40, 5, 22); c.set_source_rgb(0.5, 0.45, 0.42); c.fill()
    for k in range(9):  # candélabres
        lx = x + k * w / 8
        c.rectangle(lx - 3, deck - 120, 6, 100); c.set_source_rgb(0.15, 0.13, 0.15); c.fill()
        for dx in (-14, 0, 14):
            c.arc(lx + dx, deck - 124 + (6 if dx else 0), 7, 0, 2 * math.pi); c.set_source_rgb(1, 0.92, 0.7); c.fill()
        glow(c, lx, deck - 120, 60, GOLD, 0.6)
    for px in (x - 40, x + w + 40):  # colonnes + statue dorée (Pégase)
        c.rectangle(px - 26, deck - 360, 52, 342); c.set_source_rgb(0.7, 0.62, 0.55); c.fill()
        c.rectangle(px - 34, deck - 372, 68, 16); c.set_source_rgb(0.8, 0.72, 0.62); c.fill()
        c.move_to(px - 30, deck - 372); c.curve_to(px - 40, deck - 430, px + 10, deck - 470, px + 34, deck - 440)
        c.curve_to(px + 50, deck - 420, px + 20, deck - 400, px + 30, deck - 372); c.close_path()
        c.set_source_rgb(1, 0.78, 0.3); c.fill()
        c.move_to(px - 5, deck - 430); c.curve_to(px - 60, deck - 470, px - 70, deck - 500, px - 40, deck - 500); c.curve_to(px - 20, deck - 480, px, deck - 460, px + 5, deck - 440)
        c.close_path(); c.fill()  # aile
        glow(c, px, deck - 420, 120, GOLD, 0.6)


def reflets(c, items, top, t):
    """Reflets verticaux qui ondulent dans la Seine sous chaque source de lumière : items = [(x, largeur, couleur)]."""
    for x, wd, col in items:
        for k in range(16):
            y = top + 12 + k * 18
            ww = wd * (1 - k / 22) * (0.75 + 0.25 * math.sin(t * 3 + k * 1.7 + x * 0.01))
            c.rectangle(x - ww / 2 + 6 * math.sin(t * 2 + k), y, ww, 5)
            c.set_source_rgba(*col, 0.5 * (1 - k / 16)); c.fill()


# ------------------------------------------------------------------ couches défilantes
def make_far():
    s, c = D.surf(2600, 1100)
    rr = random.Random(2)
    x = 0
    while x < 2600:  # toits lointains : zinc bleuté et fenêtres dorées
        w, h = rr.uniform(70, 160), rr.uniform(70, 170)
        c.rectangle(x, 1050 - h, w, h); c.set_source_rgb(0.13, 0.09, 0.21); c.fill()
        c.move_to(x, 1050 - h); c.line_to(x + 8, 1050 - h - 22); c.line_to(x + w - 8, 1050 - h - 22); c.line_to(x + w, 1050 - h); c.close_path()
        c.set_source_rgb(0.16, 0.15, 0.27); c.fill()
        D.windows(c, rr, x, 1050 - h, w, h, 0.35, cols=GOLD)
        x += w + rr.uniform(0, 10)
    sx, top = 1900, 1050 - 150  # Sacré-Cœur au loin, sur la butte Montmartre
    c.move_to(sx - 520, 1050); c.curve_to(sx - 300, top + 20, sx + 300, top + 20, sx + 520, 1050); c.close_path()
    c.set_source_rgb(0.09, 0.06, 0.16); c.fill()
    D.windows(c, rr, sx - 380, top + 60, 760, 90, 0.25, cols=GOLD)
    stone = (0.62, 0.58, 0.62)
    c.rectangle(sx - 110, top - 60, 220, 70); c.set_source_rgb(*stone); c.fill()
    for dx, r, hh in ((0, 52, 70), (-80, 24, 30), (80, 24, 30)):  # dôme central + petits dômes
        c.rectangle(sx + dx - r * 0.8, top - 60 - hh, r * 1.6, hh); c.set_source_rgb(*stone); c.fill()
        c.save(); c.translate(sx + dx, top - 60 - hh); c.scale(1, 1.25); c.arc(0, 0, r, math.pi, 2 * math.pi); c.restore()
        c.set_source_rgb(*stone); c.fill()
        c.rectangle(sx + dx - 2, top - 60 - hh - r * 1.25 - 14, 4, 16); c.fill()
    c.rectangle(sx + 120, top - 150, 30, 160); c.set_source_rgb(*stone); c.fill()  # campanile
    c.arc(sx + 135, top - 150, 15, math.pi, 2 * math.pi); c.fill()
    glow(c, sx, top - 80, 220, (0.9, 0.88, 1), 0.18)
    return s


def make_near():
    s, c = D.surf(3000, 1100)
    rr = random.Random(4)
    x = 0
    while x < 3000:
        w = rr.uniform(180, 260)
        haussmann(c, rr, x, 1060, w, rr.uniform(250, 310), 0.5, shops=False)
        x += w
    return s


def make_bridge():
    """Vue pare-brise : la tour Eiffel au bout de l'avenue (le phare tourne dans draw_bridge_live)."""
    s, c = D.surf(1600)
    return s


def strip_facades(seed, lit=0.55, hmin=280, hmax=360, shops=True, width=2800):
    s, c = D.surf(width)
    rr = random.Random(seed)
    x = 0
    while x < width:
        w = rr.uniform(200, 280)
        haussmann(c, rr, x, 1020, w, rr.uniform(hmin, hmax), lit, shops)
        x += w
    return s


def strip_champs():
    """Arbres des Champs-Élysées habillés de lumières rouges et blanches (illuminations de Noël) devant les façades."""
    s, c = D.surf(2800)
    rr = random.Random(41)
    x = 0
    while x < 2800:
        w = rr.uniform(220, 300)
        haussmann(c, rr, x, 1020, w, rr.uniform(150, 200), 0.65, True)
        x += w
    for tx in range(60, 2800, 230):
        cy, r = 880, 88
        c.rectangle(tx - 7, cy, 14, 160); c.set_source_rgb(0.08, 0.05, 0.08); c.fill()
        c.save(); c.translate(tx, cy); c.scale(1, 1.15); c.arc(0, 0, r, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(0.06, 0.04, 0.08, 0.9); c.fill()
        for _ in range(130):
            a_, r_ = rr.uniform(0, 6.283), r * math.sqrt(rr.random())
            col = (1, 0.22, 0.3) if rr.random() < 0.7 else (1, 0.95, 0.9)
            c.arc(tx + r_ * math.cos(a_), cy + r_ * math.sin(a_) * 1.15, 3.2, 0, 2 * math.pi); c.set_source_rgb(*col); c.fill()
        glow(c, tx, cy, r * 1.5, (1, 0.3, 0.35), 0.3)
    return s


def strip_tuileries():
    """Jardin des Tuileries / cour du Louvre : grilles, réverbères, bassins (bas, pour laisser voir la pyramide)."""
    s, c = D.surf(2800)
    rr = random.Random(51)
    base = 1000
    c.rectangle(0, base - 40, 2800, 60); c.set_source_rgb(0.2, 0.16, 0.2); c.fill()
    for k in range(0, 2800, 16):
        c.rectangle(k, base - 110, 4, 72); c.set_source_rgb(0.05, 0.04, 0.07); c.fill()
        c.move_to(k - 3, base - 110); c.line_to(k + 2, base - 124); c.line_to(k + 7, base - 110); c.close_path(); c.set_source_rgb(0.9, 0.7, 0.35); c.fill()
    c.rectangle(0, base - 76, 2800, 5); c.set_source_rgb(0.05, 0.04, 0.07); c.fill()
    for lx in range(100, 2800, 340):
        c.rectangle(lx - 4, base - 300, 8, 260); c.set_source_rgb(0.05, 0.04, 0.07); c.fill()
        c.rectangle(lx - 16, base - 330, 32, 34); c.set_source_rgb(1, 0.88, 0.6); c.fill()
        glow(c, lx, base - 315, 110, GOLD, 0.6)
    return s


def strip_quai():
    """Quai de Seine : parapet en pierre, bouquinistes fermés, réverbères."""
    s, c = D.surf(2800)
    base = 1000
    c.rectangle(0, base - 60, 2800, 80); c.set_source_rgb(0.42, 0.34, 0.32); c.fill()
    c.rectangle(0, base - 64, 2800, 8); c.set_source_rgb(0.62, 0.5, 0.42); c.fill()
    for bx in range(40, 2800, 230):  # boîtes vertes des bouquinistes
        c.rectangle(bx, base - 100, 150, 38); c.set_source_rgb(0.08, 0.28, 0.2); c.fill()
        c.move_to(bx - 4, base - 100); c.line_to(bx + 154, base - 100); c.line_to(bx + 148, base - 112); c.line_to(bx + 2, base - 112); c.close_path()
        c.set_source_rgb(0.1, 0.34, 0.24); c.fill()
    for lx in range(150, 2800, 460):
        c.rectangle(lx - 4, base - 330, 8, 270); c.set_source_rgb(0.05, 0.04, 0.07); c.fill()
        c.rectangle(lx - 14, base - 356, 28, 30); c.set_source_rgb(1, 0.88, 0.6); c.fill()
        glow(c, lx, base - 340, 120, GOLD, 0.6)
    return s


SCENES = {"eiffel": strip_quai(), "champs": strip_champs(), "louvre": strip_tuileries(), "seine": strip_quai()}
LOUVRE_PALAIS = D.surf(2400)
palais_louvre(LOUVRE_PALAIS[1], random.Random(3), 0, 1000, 2400, 230)
LOUVRE_PALAIS = LOUVRE_PALAIS[0]

S.SKY = D.sky((0.02, 0.03, 0.11), (0.1, 0.07, 0.26), (0.34, 0.17, 0.38), (0.78, 0.44, 0.4), moon=(880, 430), stars=55, seed=11, haze=(1, 0.6, 0.35))
S.FAR, S.NEAR, S.BRIDGE = make_far(), make_near(), make_bridge()
D.recolor_blocks(R, [(0.3, 0.22, 0.27), (0.26, 0.2, 0.26), (0.34, 0.25, 0.28)], [GOLD, (1, 0.85, 0.6)], low=(0.55, 0.6))
for _b in P.BLOCKS:
    _b["wc"] = GOLD
    _b["neon"] = False


# ------------------------------------------------------------------ vue pare-brise : tour Eiffel vivante au bout de l'avenue
_orig_forward = P.draw_outside_forward
_BR = cairo.Context(S.BRIDGE)


def _forward_with_tower(c, t, yaw=0):
    _BR.save(); _BR.set_operator(cairo.OPERATOR_CLEAR); _BR.paint(); _BR.restore()
    eiffel(_BR, 620, 990, 900, t, sparkle=1.0 if (t % 12) < 4 else 0.0)
    S.BRIDGE.flush()
    _orig_forward(c, t, yaw)


P.draw_outside_forward = _forward_with_tower


# ------------------------------------------------------------------ plans vitre
def local_t(t):
    start = max([0.0] + [float(x) for x in getattr(P, "cuts", []) if x <= t])
    return t - start


def drift(t, side, speed=55, span=300):
    """Position d'un monument lointain : il traverse lentement la vitre pendant le plan."""
    return 540 + side * (span - speed * local_t(t))


def shot_window_scene(c, t, side):
    name = getattr(P, "_SCENE", "eiffel")
    tt = t * 6
    c.save(); c.translate(0, -120)
    c.set_source_surface(S.SKY, 0, 0); c.paint()
    sparkle = 1.0 if (t % 12) < 4 else 0.0
    if name == "eiffel":  # Trocadéro : la tour entière, de l'autre côté de la Seine
        c.set_source_surface(S.FAR, D.scroll(S.FAR.get_width(), 6, 300, tt, side), 0); c.paint()
        ex = drift(t, side, 40, 220)
        eiffel(c, ex, 975, 590, t, sparkle)
        water_top = 960
    elif name == "champs":
        c.set_source_surface(S.FAR, D.scroll(S.FAR.get_width(), 8, 300, tt, side), 0); c.paint()
        arc_triomphe(c, drift(t, side, 45, 260), 860, 400)
        water_top = None
    elif name == "louvre":
        c.set_source_surface(S.FAR, D.scroll(S.FAR.get_width(), 6, 300, tt, side), 0); c.paint()
        c.set_source_surface(LOUVRE_PALAIS, D.scroll(LOUVRE_PALAIS.get_width(), 14, 400, tt, side), 0); c.paint()
        pyramide(c, drift(t, side, 50, 260), 985, 520, t)
        water_top = None
    else:  # seine : pont Alexandre III, tour Eiffel au loin
        c.set_source_surface(S.FAR, D.scroll(S.FAR.get_width(), 6, 300, tt, side), 0); c.paint()
        eiffel(c, drift(t, side, 20, -260), 900, 330, t, sparkle)
        pont_alexandre(c, drift(t, side, 60, 300) - 380, 990, 760)
        water_top = 975
    sf = SCENES[name]
    if water_top is not None:
        g = cairo.LinearGradient(0, water_top, 0, water_top + 400)
        g.add_color_stop_rgb(0, 0.14, 0.09, 0.26); g.add_color_stop_rgb(1, 0.03, 0.03, 0.09)
        c.rectangle(0, water_top, W, 600); c.set_source(g); c.fill()
        if name == "eiffel":
            ex = drift(t, side, 40, 220)
            reflets(c, [(ex, 150, GOLD), (ex, 40, (1, 1, 0.9))], water_top, t)
        else:
            px = drift(t, side, 60, 300) - 380
            reflets(c, [(px + k * 95, 26, GOLD) for k in range(9)] + [(px - 40, 60, GOLD), (px + 800, 60, GOLD)], water_top, t)
        bx = (900 - side * t * 140) % 2000 - 500  # bateau-mouche avec ses projecteurs
        c.rectangle(bx, water_top + 70, 440, 46); c.set_source_rgb(0.85, 0.85, 0.9); c.fill()
        c.rectangle(bx + 40, water_top + 36, 360, 38); c.set_source_rgba(0.6, 0.75, 0.95, 0.65); c.fill()
        for k in range(15):
            c.rectangle(bx + 50 + k * 23, water_top + 43, 14, 22); c.set_source_rgb(1, 0.88, 0.6); c.fill()
        glow(c, bx + 220, water_top + 60, 300, (1, 0.9, 0.7), 0.35)
        c.set_source_surface(sf, D.scroll(sf.get_width(), 60, 200, tt, side), 360); c.paint()  # parapet du quai au premier plan
    else:
        c.set_source_surface(sf, D.scroll(sf.get_width(), 60, 200, tt, side), 0); c.paint()
        D.street(c, t, side, [GOLD, (1, 0.85, 0.6), (1, 0.3, 0.35)])
    D.lamps(c, t, side, GOLD)
    D.cars(c, t, side)
    c.restore()


P.shot_window = shot_window_scene
