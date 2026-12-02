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


# =============================================================== v2 : un monument entier par vitre (méthode Paris v2)
def hotel_deco(c, cx, base, t):
    """Hôtel Art déco d'Ocean Drive : façade pastel, bandeaux « sourcils », lame d'enseigne verticale en néon."""
    w, h = 600, 330
    x0 = cx - w / 2
    pink, cyan = (1, 0.38, 0.72), (0.3, 0.95, 0.92)
    flick = 0.85 + 0.15 * math.sin(t * 23) * (math.sin(t * 1.3) > 0.9)
    glow(c, cx, base - h * 0.5, w * 0.9, pink, 0.3)
    g = cairo.LinearGradient(0, base - h, 0, base)
    g.add_color_stop_rgb(0, 0.42, 0.3, 0.45); g.add_color_stop_rgb(1, 0.8, 0.55, 0.62)
    c.rectangle(x0, base - h, w, h); c.set_source(g); c.fill()
    c.rectangle(cx - 70, base - h - 90, 140, 90); c.set_source(g); c.fill()  # tour centrale à gradins
    c.rectangle(cx - 45, base - h - 140, 90, 50); c.set_source(g); c.fill()
    for k in range(3):  # sourcils au-dessus des fenêtres
        y = base - h + 70 + k * 85
        c.rectangle(x0 - 10, y, w + 20, 9); c.set_source_rgb(0.95, 0.85, 0.85); c.fill()
        for i in range(8):
            wx = x0 + 22 + i * 72
            if abs(wx + 22 - cx) < 60:
                continue
            c.rectangle(wx, y + 16, 44, 44); c.set_source_rgba(1, 0.82, 0.55, 0.9 if (i * 7 + k) % 3 else 0.25); c.fill()
    c.set_line_width(7)  # liserés néon
    for y in (base - h, base - h - 90, base - h - 140):
        c.move_to(cx - (300 if y == base - h else 70 if y == base - h - 90 else 45), y); c.line_to(cx + (300 if y == base - h else 70 if y == base - h - 90 else 45), y)
    c.set_source_rgba(*cyan, flick); c.stroke()
    bx, by = cx - 26, base - h - 130  # lame verticale « CORAL »
    c.rectangle(bx, by, 52, 300); c.set_source_rgb(0.12, 0.06, 0.12); c.fill()
    glow(c, cx, by + 150, 170, pink, 0.5 * flick)
    c.select_font_face(S.FONT_TITLE); c.set_font_size(42)
    for i, ch in enumerate("CORAL"):
        e = c.text_extents(ch)
        c.move_to(cx - e.x_advance / 2, by + 50 + i * 56); c.set_source_rgba(*pink, flick); c.show_text(ch)
    c.rectangle(x0 + 20, base - 60, w - 40, 60); c.set_source_rgb(0.15, 0.08, 0.14); c.fill()  # terrasse
    for i in range(6):
        ux = x0 + 60 + i * 96
        c.move_to(ux - 38, base - 50); c.curve_to(ux - 20, base - 80, ux + 20, base - 80, ux + 38, base - 50); c.close_path()
        c.set_source_rgb(*[(0.95, 0.4, 0.55), (0.35, 0.85, 0.8)][i % 2]); c.fill()
        glow(c, ux, base - 30, 50, (1, 0.8, 0.5), 0.5)


def miami_tower(c, cx, base, t):
    """Brickell : la Miami Tower (gradins arrondis qui changent de couleur), Panorama Tower et voisines."""
    rr = random.Random(7)
    for dx, w, h, col in ((-330, 120, 430, (0.07, 0.07, 0.18)), (-210, 100, 360, (0.08, 0.07, 0.17)), (250, 140, 500, (0.07, 0.08, 0.18)),
                          (390, 110, 400, (0.08, 0.06, 0.16)), (-450, 90, 300, (0.09, 0.06, 0.16))):
        D.tower(c, rr, cx + dx - w / 2, base, w, h, col, 0.3, cols=rr.choice([(0.6, 0.9, 1), (1, 0.85, 0.6)]))
        if dx == 250:  # Panorama Tower : couronne blanche
            c.rectangle(cx + dx - w / 2, base - h, w, 14); c.set_source_rgb(0.9, 0.95, 1); c.fill()
            glow(c, cx + dx, base - h, w, (0.8, 0.9, 1), 0.4)
    palette = [(1, 0.3, 0.6), (0.3, 0.9, 1), (0.65, 0.35, 1), (1, 0.6, 0.25), (0.35, 1, 0.6)]
    shift = int(t / 2.5)
    tiers = [(280, 230), (240, 95), (190, 85), (140, 75)]
    y = base
    for k, (w, hh) in enumerate(tiers):
        col = palette[(k + shift) % len(palette)]
        g = cairo.LinearGradient(cx - w / 2, 0, cx + w / 2, 0)
        g.add_color_stop_rgb(0, *[v * 0.45 for v in col]); g.add_color_stop_rgb(0.5, *col); g.add_color_stop_rgb(1, *[v * 0.4 for v in col])
        if k == 0:
            g = cairo.LinearGradient(cx - w / 2, 0, cx + w / 2, 0)
            g.add_color_stop_rgb(0, 0.08, 0.09, 0.2); g.add_color_stop_rgb(0.5, 0.18, 0.2, 0.36); g.add_color_stop_rgb(1, 0.07, 0.08, 0.18)
        c.rectangle(cx - w / 2, y - hh, w, hh); c.set_source(g); c.fill()
        c.save(); c.translate(cx, y - hh); c.scale(w / 2, 18); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore()
        c.set_source(g); c.fill()
        if k == 0:
            D.windows(c, rr, cx - w / 2, y - hh, w, hh, 0.6, cols=(1, 0.85, 0.6))
        else:
            for j in range(int(hh / 16)):
                c.rectangle(cx - w / 2 + 6, y - hh + 10 + j * 16, w - 12, 3); c.set_source_rgba(1, 1, 1, 0.25); c.fill()
            glow(c, cx, y - hh / 2, w, col, 0.35)
        y -= hh
    c.rectangle(cx - 2, y - 90, 4, 90); c.set_source_rgb(0.8, 0.8, 0.9); c.fill()
    glow(c, cx, y - 90, 20, (1, 0.2, 0.25), 0.9 if (t % 1.5) < 0.75 else 0.2)


def lifeguard(c, cx, base, t):
    """Cabane de sauveteur de South Beach, rayée arc-en-ciel, éclairée par un spot."""
    w, h = 300, 170
    glow(c, cx, base - 230, 360, (1, 0.8, 0.6), 0.3)
    for dx in (-110, -40, 40, 110):  # pilotis
        c.rectangle(cx + dx - 7, base - 120, 14, 120); c.set_source_rgb(0.55, 0.45, 0.42); c.fill()
    c.rectangle(cx - w / 2 - 30, base - 128, w + 60, 14); c.set_source_rgb(0.85, 0.75, 0.68); c.fill()  # plancher
    c.move_to(cx + w / 2 + 30, base - 120); c.line_to(cx + w / 2 + 180, base); c.line_to(cx + w / 2 + 150, base); c.line_to(cx + w / 2, base - 114); c.close_path()
    c.set_source_rgb(0.75, 0.65, 0.6); c.fill()  # rampe
    c.save()
    c.move_to(cx - w / 2, base - 128); c.line_to(cx + w / 2, base - 128); c.line_to(cx + w / 2 - 20, base - 128 - h); c.line_to(cx - w / 2 + 20, base - 128 - h); c.close_path()
    c.clip()
    cols = [(0.95, 0.3, 0.35), (1, 0.6, 0.25), (1, 0.9, 0.35), (0.35, 0.85, 0.5), (0.3, 0.6, 1), (0.6, 0.4, 0.95)]
    for i, col in enumerate(cols):
        c.rectangle(cx - w / 2 + i * w / 6, base - 140 - h, w / 6 + 1, h + 20); c.set_source_rgb(*[v * 0.85 for v in col]); c.fill()
    c.restore()
    c.rectangle(cx - 60, base - 128 - h + 40, 120, 60); c.set_source_rgb(0.15, 0.25, 0.4); c.fill()  # vitre
    c.rectangle(cx - 56, base - 128 - h + 44, 50, 52); c.set_source_rgba(1, 0.85, 0.55, 0.85); c.fill()
    c.move_to(cx - w / 2, base - 128 - h); c.line_to(cx, base - 128 - h - 70); c.line_to(cx + w / 2, base - 128 - h); c.close_path()
    c.set_source_rgb(0.9, 0.88, 0.92); c.fill()  # toit
    c.rectangle(cx - 2, base - 128 - h - 150, 4, 80); c.set_source_rgb(0.7, 0.7, 0.75); c.fill()
    fl = math.sin(t * 4) * 8
    c.move_to(cx + 2, base - 128 - h - 150); c.curve_to(cx + 30, base - 128 - h - 155 + fl, cx + 50, base - 128 - h - 140 - fl, cx + 70, base - 128 - h - 145)
    c.line_to(cx + 70, base - 128 - h - 115); c.curve_to(cx + 50, base - 128 - h - 110 - fl, cx + 30, base - 128 - h - 125 + fl, cx + 2, base - 128 - h - 120); c.close_path()
    c.set_source_rgb(0.95, 0.25, 0.3); c.fill()


def cruise_ship(c, cx, base, t):
    """Paquebot illuminé à quai dans la baie de Biscayne."""
    L = 820
    x0 = cx - L / 2
    glow(c, cx, base - 160, 560, (1, 0.85, 0.6), 0.18)
    hull = cairo.LinearGradient(0, base - 120, 0, base - 20)
    hull.add_color_stop_rgb(0, 0.62, 0.62, 0.74); hull.add_color_stop_rgb(1, 0.22, 0.22, 0.34)
    c.move_to(x0, base - 120); c.line_to(x0 + L, base - 120); c.line_to(x0 + L - 60, base - 20); c.line_to(x0 + 60, base - 20); c.close_path()
    c.set_source(hull); c.fill()
    for q in range(int((L - 140) / 26)):  # hublots de la coque
        c.arc(x0 + 80 + q * 26, base - 95, 4, 0, 2 * math.pi); c.set_source_rgba(1, 0.85, 0.55, 0.8); c.fill()
    c.rectangle(x0 + 40, base - 70, L - 80, 10); c.set_source_rgb(0.2, 0.35, 0.7); c.fill()
    for k in range(5):  # ponts superposés
        w = L - 130 - k * 80
        xx = cx - w / 2 + 40
        y = base - 160 - k * 38
        dg = cairo.LinearGradient(0, y, 0, y + 40); dg.add_color_stop_rgb(0, 0.58, 0.58, 0.7); dg.add_color_stop_rgb(1, 0.36, 0.36, 0.48)
        c.rectangle(xx, y, w, 40); c.set_source(dg); c.fill()
        c.rectangle(xx, y + 34, w, 4); c.set_source_rgba(0, 0, 0, 0.35); c.fill()
        for q in range(int(w / 20)):
            c.rectangle(xx + 6 + q * 20, y + 12, 11, 15); c.set_source_rgba(1, 0.85, 0.55, 0.95 if (q * 13 + k) % 5 else 0.3); c.fill()
    fx = cx + 200  # cheminée
    c.move_to(fx - 50, base - 350); c.line_to(fx + 60, base - 350); c.line_to(fx + 40, base - 430); c.line_to(fx - 40, base - 430); c.close_path()
    c.set_source_rgb(0.6, 0.1, 0.18); c.fill()
    for k in range(40):  # guirlandes
        u = k / 39
        c.arc(x0 + 80 + u * (L - 160), base - 360 + 140 * abs(u - 0.5) * 2, 3.5, 0, 2 * math.pi)
        c.set_source_rgb(*[(1, 0.4, 0.7), (0.4, 0.95, 1), (1, 0.85, 0.4)][k % 3]); c.fill()


def causeway(c, x, base, t):
    """MacArthur Causeway : pont bas éclairé de lampadaires."""
    c.rectangle(x - 1600, base - 40, 3200, 16); c.set_source_rgb(0.15, 0.13, 0.2); c.fill()
    for k in range(-20, 20):
        px = x + k * 90
        c.rectangle(px - 6, base - 24, 12, 60); c.set_source_rgb(0.1, 0.09, 0.15); c.fill()
        c.arc(px, base - 52, 4, 0, 2 * math.pi); c.set_source_rgb(1, 0.85, 0.6); c.fill()
        glow(c, px, base - 52, 30, (1, 0.8, 0.5), 0.5)


def shot_window_scene_v2(c, t, side):
    name = getattr(P, "_SCENE", "ocean_drive")
    tt = t * 6
    c.save(); c.translate(0, -120)
    c.set_source_surface(S.SKY, 0, 0); c.paint()
    if name in ("plage", "baie"):
        if name == "baie":
            c.set_source_surface(S.FAR, D.scroll(S.FAR.get_width(), 6, 300, tt, side), -60); c.paint()
            D.night_water(c, 930)
            x = D.drift(t, side, 45, 240)
            causeway(c, x + 200, 935, t)
            cruise_ship(c, x, 990, t)
            D.reflets(c, [(x + k * 90 - 380, 30, (1, 0.85, 0.55)) for k in range(9)] + [(x, 300, (1, 0.8, 0.5))], 990, t)
        else:
            D.night_water(c, 820, a=(0.12, 0.1, 0.28))
            D.reflets(c, [(860, 90, (1, 0.95, 0.85))], 820, t)  # reflet de la lune
            for k in range(30):
                xx = (k * 131 - side * t * 60) % 1200 - 60
                c.rectangle(xx, 840 + (k * 47) % 110, 30, 3); c.set_source_rgba(1, 1, 1, 0.35); c.fill()
            c.rectangle(0, 930, W, 80); c.set_source_rgb(0.42, 0.33, 0.4); c.fill()  # sable
            lifeguard(c, D.drift(t, side, 50, 240), 975, t)
    else:
        c.set_source_surface(S.FAR, D.scroll(S.FAR.get_width(), 8, 300, tt, side), 0); c.paint()
        if name == "ocean_drive":
            hotel_deco(c, D.drift(t, side, 55, 250), 1000, t)
        else:
            miami_tower(c, D.drift(t, side, 40, 200), 1000, t)
        D.street(c, t, side, NEON if name == "ocean_drive" else None)
    if name != "baie":
        for k in range(2):
            x = (k * 720 - side * t * 520) % 1500 - 260
            D.palm(c, x, 1330, 880, -side * 40, 10 * math.sin(t + k), rim=(1, 0.45, 0.75))
    else:
        D.railing(c, t, side)
    D.lamps(c, t, side, (1, 0.6, 0.75) if name == "ocean_drive" else (1, 0.74, 0.4))
    D.cars(c, t, side)
    c.restore()


P.shot_window = shot_window_scene_v2
