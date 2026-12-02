"""Décors de Paris : tour Eiffel qui scintille, quais de Seine, Champs-Élysées et Arc de Triomphe, La Défense."""
import cairo, math, random
import scene as S
import pov as P
from scene import glow, W, H
import decor_commun as D

R = random.Random(81)
GOLD = (1, 0.78, 0.4)
LIGHTS = [(1, 0.78, 0.45), (1, 0.85, 0.6), (0.6, 0.75, 1)]
ORDER = ["eiffel", "champs", "seine", "defense"]
STONE = (0.2, 0.16, 0.22)


def haussmann(c, rr, x, base, w, h, lit=0.55):
    """Immeuble haussmannien : pierre, balcons filants, toit en zinc avec lucarnes."""
    c.rectangle(x, base - h, w, h); c.set_source_rgb(*STONE); c.fill()
    floors = 6
    fh = h / floors
    for f in range(floors):
        y = base - h + f * fh
        if f in (1, 4):  # balcons filants
            c.rectangle(x, y + fh - 8, w, 6); c.set_source_rgb(0.08, 0.06, 0.1); c.fill()
        n = max(2, int(w / 46))
        for i in range(n):
            wx = x + 10 + i * (w - 20) / n
            if rr.random() < lit:
                c.rectangle(wx + 6, y + 10, (w - 20) / n - 12, fh - 22); c.set_source_rgba(*GOLD, rr.uniform(0.5, 0.95)); c.fill()
    c.move_to(x - 6, base - h); c.line_to(x + 18, base - h - 55); c.line_to(x + w - 18, base - h - 55); c.line_to(x + w + 6, base - h); c.close_path()
    c.set_source_rgb(0.15, 0.15, 0.22); c.fill()  # toit en zinc
    for i in range(max(1, int(w / 70))):
        lx = x + 30 + i * 70
        c.rectangle(lx, base - h - 40, 18, 24); c.set_source_rgba(*GOLD, 0.7 if rr.random() < 0.5 else 0.15); c.fill()


def eiffel(c, cx, base, hgt, t=None, sparkle=0.0):
    """Tour Eiffel dorée (silhouette + treillis)."""
    def side(sx):
        c.move_to(cx + sx * hgt * 0.32, base)
        c.curve_to(cx + sx * hgt * 0.2, base - hgt * 0.2, cx + sx * hgt * 0.07, base - hgt * 0.55, cx + sx * hgt * 0.025, base - hgt * 0.92)
    c.move_to(cx - hgt * 0.32, base)
    c.curve_to(cx - hgt * 0.2, base - hgt * 0.2, cx - hgt * 0.07, base - hgt * 0.55, cx - hgt * 0.02, base - hgt * 0.92)
    c.line_to(cx, base - hgt); c.line_to(cx + hgt * 0.02, base - hgt * 0.92)
    c.curve_to(cx + hgt * 0.07, base - hgt * 0.55, cx + hgt * 0.2, base - hgt * 0.2, cx + hgt * 0.32, base)
    c.line_to(cx + hgt * 0.2, base)
    c.curve_to(cx + hgt * 0.12, base - hgt * 0.12, cx - hgt * 0.12, base - hgt * 0.12, cx - hgt * 0.2, base)  # arche
    c.close_path()
    g = cairo.LinearGradient(0, base - hgt, 0, base)
    g.add_color_stop_rgb(0, 0.9, 0.65, 0.3); g.add_color_stop_rgb(1, 0.75, 0.45, 0.18)
    c.set_source(g); c.fill()
    c.set_line_width(max(1, hgt / 300))
    for k in range(1, 14):  # treillis
        y = base - hgt * k / 14 * 0.92
        hw = hgt * (0.32 * (1 - k / 14) ** 1.6 + 0.02)
        c.move_to(cx - hw, y); c.line_to(cx + hw, y)
    c.set_source_rgba(0.35, 0.2, 0.08, 0.6); c.stroke()
    for f in (0.28, 0.52):  # plateformes
        hw = hgt * (0.32 * (1 - f) ** 1.6 + 0.02)
        c.rectangle(cx - hw - 6, base - hgt * f, 2 * hw + 12, max(3, hgt / 90)); c.set_source_rgb(1, 0.8, 0.45); c.fill()
    glow(c, cx, base - hgt * 0.4, hgt * 0.55, GOLD, 0.22)
    glow(c, cx, base - hgt, hgt * 0.1, (1, 1, 0.95), 0.8)  # phare
    if sparkle > 0:  # scintillement des heures pleines
        rr = random.Random(int(t * 12) if t is not None else 0)
        for _ in range(int(70 * sparkle)):
            f = rr.uniform(0.05, 0.95)
            hw = hgt * (0.32 * (1 - f) ** 1.6 + 0.02)
            x_, y_ = cx + rr.uniform(-hw, hw), base - hgt * f * 0.95
            c.arc(x_, y_, max(1.5, hgt / 260), 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.95); c.fill()
            glow(c, x_, y_, max(6, hgt / 60), (1, 1, 0.95), 0.6)


def make_far():
    s, c = D.surf(2600, 1100)
    rr = random.Random(2)
    x = 0
    while x < 2600:
        w, h = rr.uniform(70, 160), rr.uniform(60, 160)
        c.rectangle(x, 1050 - h, w, h); c.set_source_rgb(0.12, 0.08, 0.2); c.fill()
        D.windows(c, rr, x, 1050 - h, w, h, 0.3, cols=GOLD)
        x += w + rr.uniform(0, 20)
    return s


def make_near():
    s, c = D.surf(3000, 1100)
    rr = random.Random(4)
    x = 0
    while x < 3000:
        w = rr.uniform(160, 260)
        haussmann(c, rr, x, 1060, w, rr.uniform(240, 300), 0.45)
        x += w
    return s


def make_bridge():
    """Vue pare-brise : la tour Eiffel au bout de l'avenue."""
    s, c = D.surf(1600)
    eiffel(c, 620, 990, 900)
    c.rectangle(0, 990, 1600, 30); c.set_source_rgb(0.08, 0.06, 0.12); c.fill()
    return s


def make_eiffel():
    s, c = D.surf(2800)
    rr = random.Random(31)
    base = 1000
    x = 0
    while x < 2800:  # toits de Paris
        w = rr.uniform(150, 260)
        haussmann(c, rr, x, base + 20, w, rr.uniform(180, 260), 0.5)
        x += w
    return s


def make_champs():
    s, c = D.surf(2800)
    rr = random.Random(41)
    base = 1000
    # Arc de Triomphe au loin
    ax = 1400
    c.rectangle(ax - 190, base - 420, 380, 420); c.set_source_rgb(0.78, 0.68, 0.55); c.fill()
    c.move_to(ax - 75, base); c.line_to(ax - 75, base - 230); c.curve_to(ax - 75, base - 330, ax + 75, base - 330, ax + 75, base - 230); c.line_to(ax + 75, base)
    c.close_path(); c.set_source_rgb(0.12, 0.07, 0.16); c.fill()
    c.rectangle(ax - 200, base - 440, 400, 30); c.set_source_rgb(0.88, 0.78, 0.62); c.fill()
    glow(c, ax, base - 220, 420, GOLD, 0.35)
    # arbres illuminés + immeubles
    x = 0
    while x < 2800:
        w = rr.uniform(180, 260)
        if abs(x + w / 2 - ax) > 330:
            haussmann(c, rr, x, base + 20, w, rr.uniform(230, 290), 0.6)
        x += w
    for tx in range(80, 2800, 170):  # guirlandes dans les arbres
        if abs(tx - ax) < 300:
            continue
        c.arc(tx, base - 120, 70, 0, 2 * math.pi); c.set_source_rgb(0.06, 0.05, 0.09); c.fill()
        for _ in range(22):
            a_, r_ = rr.uniform(0, 6.28), rr.uniform(0, 65)
            c.arc(tx + r_ * math.cos(a_), base - 120 + r_ * math.sin(a_), 3, 0, 2 * math.pi)
            c.set_source_rgb(1, 0.92, 0.7); c.fill()
        glow(c, tx, base - 120, 110, (1, 0.85, 0.6), 0.2)
    return s


def make_seine():
    s, c = D.surf(2800)
    rr = random.Random(51)
    base = 1000
    x = 0
    while x < 2800:  # rive d'en face
        w = rr.uniform(160, 260)
        haussmann(c, rr, x, base - 90, w, rr.uniform(200, 260), 0.55)
        x += w
    c.rectangle(0, base - 90, 2800, 30); c.set_source_rgb(0.25, 0.22, 0.26); c.fill()  # quai
    # pont en pierre à arches
    bx = 1700
    c.rectangle(bx, base - 120, 800, 40); c.set_source_rgb(0.55, 0.5, 0.48); c.fill()
    for k in range(4):
        c.arc(bx + 100 + k * 200, base - 70, 80, math.pi, 2 * math.pi); c.set_source_rgb(0.1, 0.07, 0.15); c.fill()
    for k in range(9):
        lx = bx + 20 + k * 95
        c.rectangle(lx - 3, base - 175, 6, 55); c.set_source_rgb(0.1, 0.08, 0.1); c.fill()
        glow(c, lx, base - 180, 40, GOLD, 0.7)
    return s


def make_defense():
    s, c = D.surf(2800)
    rr = random.Random(61)
    base = 1000
    x = 0
    while x < 2800:  # tours de verre
        w, h = rr.uniform(140, 240), rr.uniform(450, 900)
        D.tower(c, rr, x, base + 20, w, h, rr.choice([(0.08, 0.11, 0.22), (0.1, 0.1, 0.2), (0.07, 0.09, 0.18)]), rr.uniform(0.4, 0.65),
                cols=rr.choice([(0.75, 0.88, 1), (1, 0.9, 0.7), None]), cell=(14, 16))
        if rr.random() < 0.3:
            c.move_to(x, base + 20 - h); c.line_to(x + w, base + 20 - h - 60); c.line_to(x + w, base + 20 - h); c.close_path()
            c.set_source_rgb(0.1, 0.12, 0.24); c.fill()
        glow(c, x + w / 2, base + 20 - h, 40, (1, 0.25, 0.3), 0.8)  # balises rouges
        x += w + rr.uniform(10, 60)
    # Grande Arche
    gx = 1300
    c.rectangle(gx - 260, base - 460, 520, 480); c.set_source_rgb(0.85, 0.87, 0.9); c.fill()
    c.rectangle(gx - 190, base - 390, 380, 410); c.set_source_rgb(0.08, 0.07, 0.15); c.fill()
    D.windows(c, rr, gx - 255, base - 455, 60, 470, 0.5, cell=(12, 14), cols=(1, 0.95, 0.85))
    D.windows(c, rr, gx + 195, base - 455, 60, 470, 0.5, cell=(12, 14), cols=(1, 0.95, 0.85))
    glow(c, gx, base - 230, 500, (0.85, 0.9, 1), 0.2)
    return s


SCENES = {"eiffel": make_eiffel(), "champs": make_champs(), "seine": make_seine(), "defense": make_defense()}
S.SKY = D.sky((0.02, 0.03, 0.1), (0.1, 0.07, 0.24), (0.32, 0.17, 0.36), (0.72, 0.42, 0.38), moon=(860, 460), stars=40, seed=11, haze=(1, 0.6, 0.35))
S.FAR, S.NEAR, S.BRIDGE = make_far(), make_near(), make_bridge()
D.recolor_blocks(R, [STONE, (0.18, 0.14, 0.2), (0.22, 0.18, 0.24)], [GOLD, (1, 0.85, 0.6)], low=(0.55, 0.6))
for _b in P.BLOCKS:
    _b["wc"] = GOLD
    _b["neon"] = False


def shot_window_scene(c, t, side):
    name = getattr(P, "_SCENE", "eiffel")
    tt = t * 6
    c.save(); c.translate(0, -120)
    c.set_source_surface(S.SKY, 0, 0); c.paint()
    if name == "eiffel":  # la tour défile lentement au loin, scintille par moments
        ex = 540 + side * ((t * 25) % 900 - 450) * -1
        eiffel(c, ex, 1010, 760, t, sparkle=1.0 if (t % 10) < 4 else 0.0)
    c.set_source_surface(S.FAR, D.scroll(S.FAR.get_width(), 10, 300, tt, side), 0); c.paint()
    sf = SCENES[name]
    c.set_source_surface(sf, D.scroll(sf.get_width(), 60, 200, tt, side), 0); c.paint()
    if name == "seine":
        D.water(c, 1000, t, side, [GOLD, (1, 0.9, 0.7), (0.6, 0.75, 1)], moon_x=None)
        bx = (900 - side * t * 160) % 1800 - 400  # bateau-mouche
        c.rectangle(bx, 1080, 420, 50); c.set_source_rgb(0.85, 0.85, 0.9); c.fill()
        c.rectangle(bx + 40, 1045, 340, 40); c.set_source_rgba(0.6, 0.75, 0.9, 0.6); c.fill()
        for k in range(14):
            c.rectangle(bx + 50 + k * 23, 1052, 14, 24); c.set_source_rgb(1, 0.88, 0.6); c.fill()
        glow(c, bx + 210, 1070, 260, (1, 0.88, 0.6), 0.3)
        D.railing(c, t, side)
    else:
        D.street(c, t, side, [GOLD, (1, 0.85, 0.6), (1, 0.7, 0.4)])
    D.lamps(c, t, side, GOLD)
    D.cars(c, t, side)
    c.restore()


P.shot_window = shot_window_scene
