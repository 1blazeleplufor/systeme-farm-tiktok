"""Décors de Miami : Ocean Drive (hôtels Art déco néon), Brickell, la plage, la baie et son pont."""
import cairo, math, random
import scene as S
import pov as P
from scene import glow, W, H
import decor_commun as D

R = random.Random(71)
NEON = [(1, 0.35, 0.7), (0.25, 0.95, 0.9), (0.6, 0.45, 1), (1, 0.6, 0.35)]
PASTEL = [(0.95, 0.75, 0.82), (0.7, 0.9, 0.88), (0.98, 0.9, 0.7), (0.82, 0.78, 0.96)]
LIGHTS = [(1, 0.45, 0.75), (0.35, 0.95, 0.9), (1, 0.74, 0.42)]
ORDER = ["ocean_drive", "brickell", "plage", "baie"]


def make_far():
    s, c = D.surf(2600, 1100)
    rr = random.Random(2)
    x = 0
    while x < 2600:
        w, h = rr.uniform(50, 120), rr.uniform(80, 260)
        D.tower(c, rr, x, 1050, w, h, (0.12, 0.07, 0.22), 0.3)
        x += w + rr.uniform(0, 30)
    return s


def make_near():
    s, c = D.surf(3000, 1100)
    rr = random.Random(4)
    base = 1060
    x = 0
    while x < 3000:
        w = rr.uniform(70, 150)
        h = rr.uniform(300, 600) if 1200 < x < 2600 else rr.uniform(120, 300)
        D.tower(c, rr, x, base, w, h, (0.1, 0.1, 0.24), 0.5, cols=rr.choice([None, (0.5, 0.95, 0.95)]))
        if rr.random() < 0.35:  # liseré néon en haut des tours
            col = rr.choice(NEON)
            c.rectangle(x, base - h, w, 6); c.set_source_rgb(*col); c.fill()
            glow(c, x + w / 2, base - h, w, col, 0.3)
        x += w + rr.uniform(6, 30)
    c.rectangle(0, base - 6, 3000, 80); c.set_source_rgb(0.05, 0.03, 0.09); c.fill()
    return s


def make_bridge():
    """Viaduc éclairé au-dessus de la baie, tours de Brickell derrière."""
    s, c = D.surf(1600)
    rr = random.Random(5)
    deck = 990
    for hx, hh, hw, col in ((420, 600, 120, NEON[1]), (600, 680, 100, NEON[0]), (790, 560, 130, NEON[2]), (230, 420, 110, NEON[3]), (1050, 470, 120, NEON[1])):
        D.tower(c, rr, hx - hw / 2, deck, hw, hh, (0.1, 0.1, 0.26), 0.5)
        c.set_line_width(5); c.rectangle(hx - hw / 2 + 6, deck - hh + 6, hw - 12, hh - 10); c.set_source_rgba(*col, 0.55); c.stroke()
        glow(c, hx, deck - hh, hw * 1.2, col, 0.35)
    c.rectangle(0, deck, 1600, 26); c.set_source_rgb(0.12, 0.1, 0.18); c.fill()
    for i in range(0, 1600, 32):  # guirlande bleue du pont
        c.arc(i + 16, deck - 4, 4, 0, 2 * math.pi); c.set_source_rgb(0.4, 0.85, 1); c.fill()
    glow(c, 800, deck, 900, (0.3, 0.8, 1), 0.18)
    for px in range(100, 1600, 260):
        c.rectangle(px - 20, deck + 26, 40, 70); c.set_source_rgb(0.08, 0.06, 0.12); c.fill()
    return s


def make_ocean_drive():
    s, c = D.surf(2800)
    rr = random.Random(31)
    base = 1000
    x = 0
    while x < 2800:
        w, h = rr.uniform(240, 340), rr.uniform(230, 360)
        col = rr.choice(PASTEL)
        night = tuple(v * 0.42 for v in col)
        top = base + 20 - h
        c.rectangle(x, top, w, h); c.set_source_rgb(*night); c.fill()
        c.rectangle(x + w * 0.35, top - 60, w * 0.3, 60); c.set_source_rgb(*night); c.fill()
        for k in range(3):  # bandeaux Art déco
            c.rectangle(x + 10, top + 60 + k * 70, w - 20, 8); c.set_source_rgb(*[min(1, v * 0.62) for v in col]); c.fill()
        D.windows(c, rr, x + 15, top + 20, w - 30, h - 120, 0.45, cell=(26, 34), cols=(1, 0.85, 0.6))
        neon = rr.choice(NEON)
        c.set_line_width(6)
        c.move_to(x + 6, top); c.line_to(x + w - 6, top); c.set_source_rgb(*neon); c.stroke()
        glow(c, x + w / 2, top + h * 0.4, w * 0.8, neon, 0.32)
        c.rectangle(x + w / 2 - 18, top - 50, 36, 160); c.set_source_rgb(0.08, 0.05, 0.1); c.fill()  # enseigne verticale
        for k in range(5):
            c.rectangle(x + w / 2 - 10, top - 40 + k * 30, 20, 18); c.set_source_rgb(*neon); c.fill()
        glow(c, x + w / 2, top + 30, 70, neon, 0.5)
        x += w + rr.uniform(4, 20)
    for px in range(120, 2800, 300):
        D.palm(c, px + rr.uniform(-30, 30), base + 30, rr.uniform(520, 680), rr.uniform(-40, 40), 0, rim=(1, 0.45, 0.75))
    return s


def make_brickell():
    s, c = D.surf(2800)
    rr = random.Random(41)
    base = 1000
    x = 0
    while x < 2800:
        w, h = rr.uniform(120, 220), rr.uniform(400, 900)
        D.tower(c, rr, x, base + 20, w, h, rr.choice([(0.08, 0.1, 0.22), (0.1, 0.08, 0.2), (0.07, 0.12, 0.22)]), rr.uniform(0.35, 0.6),
                cols=rr.choice([None, (0.55, 0.95, 1), (1, 0.8, 0.55)]))
        if rr.random() < 0.5:  # arêtes LED colorées
            col = rr.choice(NEON)
            c.set_line_width(5)
            c.move_to(x + 2, base + 20); c.line_to(x + 2, base + 20 - h); c.move_to(x + w - 2, base + 20); c.line_to(x + w - 2, base + 20 - h)
            c.set_source_rgba(*col, 0.85); c.stroke()
            glow(c, x + w / 2, base + 20 - h, w, col, 0.35)
        x += w + rr.uniform(6, 30)
    return s


def make_plage():
    s, c = D.surf(2800)
    rr = random.Random(51)
    base = 1000
    x = 0
    while x < 2800:  # hôtels au loin
        w, h = rr.uniform(90, 180), rr.uniform(150, 380)
        D.tower(c, rr, x, base - 140, w, h, (0.12, 0.08, 0.22), 0.4)
        x += w + rr.uniform(10, 60)
    c.rectangle(0, base - 140, 2800, 160); c.set_source_rgb(0.3, 0.22, 0.3); c.fill()  # sable
    for k, lx in enumerate(range(250, 2800, 560)):  # cabanes de sauveteurs
        col = PASTEL[k % 4]
        c.move_to(lx - 60, base - 70); c.line_to(lx + 60, base - 70); c.line_to(lx + 70, base - 140); c.line_to(lx - 70, base - 140); c.close_path()
        c.set_source_rgb(*[v * 0.55 for v in col]); c.fill()
        c.move_to(lx - 80, base - 140); c.line_to(lx, base - 175); c.line_to(lx + 80, base - 140); c.close_path(); c.set_source_rgb(*[v * 0.7 for v in col]); c.fill()
        for dx in (-45, 45):
            c.rectangle(lx + dx - 4, base - 70, 8, 70); c.set_source_rgb(0.1, 0.07, 0.12); c.fill()
        glow(c, lx, base - 105, 90, NEON[k % 4], 0.3)
    for px in range(60, 2800, 420):
        D.palm(c, px, base - 60, rr.uniform(380, 520), rr.uniform(-40, 40), 0, rim=(1, 0.5, 0.6))
    return s


def make_baie():
    s, c = D.surf(2800)
    rr = random.Random(61)
    base = 1000
    x = 0
    while x < 2800:  # skyline de l'autre côté de l'eau
        w, h = rr.uniform(70, 160), rr.uniform(200, 620)
        D.tower(c, rr, x, base - 100, w, h, (0.09, 0.09, 0.23), 0.5)
        if rr.random() < 0.4:
            glow(c, x + w / 2, base - 100 - h, w, rr.choice(NEON), 0.4)
        x += w + rr.uniform(4, 30)
    sx = 1500  # paquebot illuminé
    c.move_to(sx, base - 100); c.line_to(sx + 700, base - 100); c.line_to(sx + 660, base - 30); c.line_to(sx + 40, base - 30); c.close_path()
    c.set_source_rgb(0.9, 0.9, 0.95); c.fill()
    for k in range(4):
        c.rectangle(sx + 80 + k * 30, base - 160 - k * 25, 520 - k * 60, 60); c.set_source_rgb(0.92, 0.92, 0.96); c.fill()
        for q in range(26 - k * 3):
            c.rectangle(sx + 95 + k * 30 + q * 19, base - 145 - k * 25, 10, 8); c.set_source_rgb(1, 0.85, 0.55); c.fill()
    glow(c, sx + 350, base - 150, 450, (1, 0.85, 0.6), 0.25)
    return s


SCENES = {"ocean_drive": make_ocean_drive(), "brickell": make_brickell(), "plage": make_plage(), "baie": make_baie()}
S.SKY = D.sky((0.02, 0.04, 0.12), (0.12, 0.06, 0.28), (0.55, 0.2, 0.45), (0.95, 0.45, 0.45), moon=(860, 500), seed=8, haze=(1, 0.4, 0.6))
S.FAR, S.NEAR, S.BRIDGE = make_far(), make_near(), make_bridge()
D.recolor_blocks(R, [(0.14, 0.08, 0.22), (0.1, 0.1, 0.24), (0.16, 0.08, 0.2)], NEON, low=(0.5, 0.8))
D.roadside_palms(rim=(1, 0.45, 0.7))


def shot_window_scene(c, t, side):
    name = getattr(P, "_SCENE", "ocean_drive")
    tt = t * 6
    c.save(); c.translate(0, -120)
    c.set_source_surface(S.SKY, 0, 0); c.paint()
    c.set_source_surface(S.FAR, D.scroll(S.FAR.get_width(), 10, 300, tt, side), 0); c.paint()
    sf = SCENES[name]
    c.set_source_surface(sf, D.scroll(sf.get_width(), 60, 200, tt, side), 0); c.paint()
    if name in ("plage", "baie"):
        D.water(c, 1000, t, side, NEON, moon_x=860)
        D.railing(c, t, side)
    else:
        D.street(c, t, side, NEON if name == "ocean_drive" else None)
        for k in range(2):
            x = (k * 720 - side * t * 520) % 1500 - 260
            D.palm(c, x, 1330, 880, -side * 40, 10 * math.sin(t + k), rim=(1, 0.45, 0.75))
    D.lamps(c, t, side, (1, 0.6, 0.75) if name == "ocean_drive" else (1, 0.74, 0.4))
    D.cars(c, t, side)
    c.restore()


P.shot_window = shot_window_scene
