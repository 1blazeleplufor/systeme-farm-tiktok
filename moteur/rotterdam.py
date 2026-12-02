"""Décors de Rotterdam pour les plans de vitre (pré-rendus, défilent en parallaxe)."""
import cairo, math, random
import scene as S
import pov as P
from scene import glow, W, H, INK

R = random.Random(11)
WARM = S.WARM


def surf(w, h=1100):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    return s, cairo.Context(s)


def windows(c, x, y, w, h, lit=0.5, cell=(18, 22), cols=None):
    nx, ny = max(1, int(w / cell[0])), max(1, int(h / cell[1]))
    for i in range(nx):
        for j in range(ny):
            if R.random() < lit:
                c.rectangle(x + 4 + i * w / nx, y + 6 + j * h / ny, w / nx - 6, h / ny - 10)
                c.set_source_rgba(*(cols or R.choice(WARM)), R.uniform(0.5, 1)); c.fill()


def tower(c, x, base, w, h, body=(0.12, 0.09, 0.2), lit=0.5):
    c.rectangle(x, base - h, w, h); c.set_source_rgb(*body); c.fill()
    windows(c, x, base - h, w, h, lit)


# ---------- B: Markthal + cube houses (street level, no water) ----------
def make_markthal():
    s, c = surf(3200)
    base = 1060
    x = 0
    while x < 3200:
        w, h = R.uniform(100, 180), R.uniform(250, 520)
        tower(c, x, base - 60, w, h, (0.1, 0.07, 0.18), 0.35)
        x += w + R.uniform(10, 40)
    # Markthal: big horseshoe arch, apartments in the shell, glowing mural inside
    mx, mw, mh = 300, 900, 520
    c.move_to(mx, base); c.line_to(mx, base - mh * 0.55)
    c.curve_to(mx, base - mh * 1.25, mx + mw, base - mh * 1.25, mx + mw, base - mh * 0.55)
    c.line_to(mx + mw, base); c.close_path()
    c.set_source_rgb(0.36, 0.35, 0.44); c.fill()
    inset = 95
    c.move_to(mx + inset, base); c.line_to(mx + inset, base - mh * 0.5)
    c.curve_to(mx + inset, base - mh * 1.05, mx + mw - inset, base - mh * 1.05, mx + mw - inset, base - mh * 0.5)
    c.line_to(mx + mw - inset, base); c.close_path()
    c.save(); c.clip_preserve()
    g = cairo.LinearGradient(mx, base - mh, mx + mw, base)
    for k, col in enumerate([(1, 0.35, 0.2), (1, 0.75, 0.2), (0.4, 0.8, 0.3), (0.2, 0.6, 1), (0.9, 0.3, 0.7)]):
        g.add_color_stop_rgb(k / 4, *col)
    c.set_source(g); c.paint()
    for _ in range(60):  # giant fruit / flowers of the mural
        x0, y0, r = R.uniform(mx, mx + mw), R.uniform(base - mh, base), R.uniform(15, 55)
        c.arc(x0, y0, r, 0, 2 * math.pi); c.set_source_rgba(*R.choice([(1, 0.9, 0.3), (1, 0.3, 0.3), (0.3, 1, 0.5), (0.6, 0.3, 1)]), 0.45); c.fill()
    for i in range(12):  # glass facade cables
        xx = mx + inset + i * (mw - 2 * inset) / 11
        c.move_to(xx, base - mh); c.line_to(xx, base); c.set_source_rgba(0.1, 0.1, 0.15, 0.6); c.set_line_width(4); c.stroke()
    c.set_source_rgba(0.1, 0.05, 0.25, 0.4); c.paint()
    for j in range(8):
        yy = base - j * 60
        c.move_to(mx, yy); c.line_to(mx + mw, yy); c.set_source_rgba(0.1, 0.1, 0.15, 0.5); c.set_line_width(3); c.stroke()
    c.restore()
    c.new_path()
    # apartment windows along the shell
    for k in range(40):
        a = math.pi * (k + 0.5) / 40
        rx, ry = mw / 2 - inset / 2, mh * 0.62
        x0 = mx + mw / 2 - rx * math.cos(a)
        y0 = base - mh * 0.5 - ry * math.sin(a) * 0.95
        c.rectangle(x0 - 9, y0 - 7, 18, 14); c.set_source_rgba(*R.choice(WARM), 0.9 if R.random() < 0.7 else 0.2); c.fill()
    for side in (0, 1):
        xx = mx + (8 if side == 0 else mw - inset + 8)
        for j in range(9):
            c.rectangle(xx, base - 40 - j * 34, inset - 16, 20); c.set_source_rgba(*R.choice(WARM), 0.85 if R.random() < 0.7 else 0.2); c.fill()
    glow(c, mx + mw / 2, base - mh * 0.4, 520, (1, 0.6, 0.3), 0.25)
    # cube houses (Kubuswoningen): big clean cubes balanced on a corner, shaded faces, few windows
    def quad(pts, src):
        c.move_to(*pts[0])
        for q in pts[1:]:
            c.line_to(*q)
        c.close_path(); c.set_source(src) if isinstance(src, cairo.Pattern) else c.set_source_rgb(*src)
        c.fill_preserve(); c.set_source_rgba(0.06, 0.04, 0.14, 0.8); c.set_line_width(1.5); c.stroke()

    def lerp(p, q, u):
        return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u)

    def face_win(p0, p1, p3, u0, v0, du, dv, lit):
        f = lambda u, v: (p0[0] + (p1[0] - p0[0]) * u + (p3[0] - p0[0]) * v, p0[1] + (p1[1] - p0[1]) * u + (p3[1] - p0[1]) * v)
        pts = [f(u0, v0), f(u0 + du, v0), f(u0 + du, v0 + dv), f(u0, v0 + dv)]
        c.move_to(*pts[0])
        for q in pts[1:]:
            c.line_to(*q)
        c.close_path()
        c.set_source_rgba(*(lit if lit else (0.12, 0.12, 0.2)), 1); c.fill_preserve()
        c.set_source_rgb(0.97, 0.97, 0.95); c.set_line_width(4); c.stroke()

    def cube(cx, cy, sz, dim=1.0):
        # seen from the street: a diamond, grey roof planes above, yellow walls below
        top, rt, bot, lf = (cx, cy - sz), (cx + sz, cy), (cx, cy + sz), (cx - sz, cy)
        ctr = (cx + 0.05 * sz, cy - 0.3 * sz)
        d = lambda col: tuple(v * dim for v in col)

        def grad(p, q, c0, c1):
            g = cairo.LinearGradient(p[0], p[1], q[0], q[1]); g.add_color_stop_rgb(0, *d(c0)); g.add_color_stop_rgb(1, *d(c1)); return g
        quad([top, ctr, lf], grad(top, lf, (0.26, 0.25, 0.34), (0.18, 0.17, 0.26)))
        quad([top, rt, ctr], grad(top, rt, (0.17, 0.16, 0.24), (0.11, 0.1, 0.18)))
        quad([lf, ctr, bot], grad(lf, bot, (0.72, 0.58, 0.25), (0.55, 0.42, 0.14)))
        quad([ctr, rt, bot], grad(rt, bot, (0.48, 0.36, 0.12), (0.34, 0.25, 0.1)))

        def tri_win(a_, b_, c_, s0, s1, w, h, lit):
            # window as a parallelogram inside triangle (a,b,c), aligned with edge a->b
            def P_(u, v):
                return (a_[0] + (b_[0] - a_[0]) * u + (c_[0] - a_[0]) * v, a_[1] + (b_[1] - a_[1]) * u + (c_[1] - a_[1]) * v)
            pts = [P_(s0, s1), P_(s0 + w, s1), P_(s0 + w, s1 + h), P_(s0, s1 + h)]
            c.move_to(*pts[0])
            for q in pts[1:]:
                c.line_to(*q)
            c.close_path()
            if lit:
                mx_ = sum(p[0] for p in pts) / 4; my_ = sum(p[1] for p in pts) / 4
                c.save(); c.new_path(); glow(c, mx_, my_, 55, lit, 0.35); c.restore()
                c.move_to(*pts[0])
                for q in pts[1:]:
                    c.line_to(*q)
                c.close_path()
            c.set_source_rgb(*(lit if lit else (0.08, 0.07, 0.15))); c.fill_preserve()
            c.set_source_rgba(0.75, 0.72, 0.8, 0.6); c.set_line_width(1.8); c.stroke()
        for (a_, b_, c_) in ((lf, ctr, bot), (bot, ctr, rt)):
            tri_win(a_, b_, c_, 0.18, 0.12, 0.32, 0.22, R.choice(WARM) if R.random() < 0.75 else None)
            tri_win(a_, b_, c_, 0.18, 0.42, 0.32, 0.2, R.choice(WARM) if R.random() < 0.6 else None)
        tri_win(lf, ctr, top, 0.3, 0.25, 0.3, 0.25, (1, 0.85, 0.55) if R.random() < 0.5 else None)
        c.move_to(*lf); c.line_to(*bot); c.line_to(*rt); c.set_source_rgba(1, 0.75, 0.45, 0.35 * dim); c.set_line_width(2.5); c.stroke()
        glow(c, bot[0], bot[1] - 0.2 * sz, sz * 1.1, (1, 0.65, 0.35), 0.18 * dim)

    def pillar(x, ytop, ybot, dim=1.0):
        c.rectangle(x - 34, ytop, 68, ybot - ytop)
        g = cairo.LinearGradient(x - 34, 0, x + 34, 0)
        g.add_color_stop_rgb(0, 0.42 * dim, 0.42 * dim, 0.45 * dim); g.add_color_stop_rgb(0.45, 0.8 * dim, 0.8 * dim, 0.82 * dim); g.add_color_stop_rgb(1, 0.38 * dim, 0.38 * dim, 0.42 * dim)
        c.set_source(g); c.fill()
        c.move_to(x, ytop); c.line_to(x, ybot); c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(2); c.stroke()
        for j in range(int((ybot - ytop) / 60)):
            c.rectangle(x - 20, ytop + 18 + j * 60, 40, 28); c.set_source_rgba(*R.choice(WARM), 0.85 * dim if R.random() < 0.6 else 0.12); c.fill()

    sz = 150
    step = 2 * sz
    for row, (yc, dim, x0, n) in enumerate(((base - 440, 0.55, 1500 + sz, 4), (base - 340, 1.0, 1500, 4))):
        for k in range(n):
            pillar(x0 + k * step, yc + sz - 6, base, dim)
        for k in range(n):
            cube(x0 + k * step, yc, sz, dim)
    g = cairo.LinearGradient(0, base - 620, 0, base)
    g.add_color_stop_rgba(0, 0.1, 0.05, 0.25, 0.45); g.add_color_stop_rgba(0.6, 0.1, 0.05, 0.25, 0.15); g.add_color_stop_rgba(1, 0.1, 0.05, 0.25, 0.35)
    c.rectangle(1300, base - 620, 1500, 620); c.set_source(g); c.fill()
    glow(c, 1500 + 1.5 * step, base - 40, 650, (1, 0.7, 0.4), 0.16)
    return s


# ---------- C: port with cranes and containers ----------
def make_port():
    s, c = surf(3200)
    base = 1000
    CONT = [(0.85, 0.2, 0.2), (0.2, 0.45, 0.85), (0.95, 0.6, 0.15), (0.2, 0.65, 0.4), (0.85, 0.85, 0.85), (0.5, 0.25, 0.6)]
    x = 0
    while x < 3200:  # container stacks
        n = R.randint(2, 6)
        for j in range(n):
            col = R.choice(CONT)
            c.rectangle(x, base - (j + 1) * 34, 120, 32); c.set_source_rgb(*[v * 0.6 for v in col]); c.fill()
            for q in range(1, 8):
                c.move_to(x + q * 15, base - (j + 1) * 34); c.line_to(x + q * 15, base - j * 34 - 2)
            c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(2); c.stroke()
        x += 124
    for k in range(7):  # giant cranes
        cx = 150 + k * 450
        c.set_source_rgb(0.75, 0.3, 0.2) if k % 2 else c.set_source_rgb(0.25, 0.4, 0.75)
        for lx in (-70, 70):
            c.rectangle(cx + lx - 8, base - 420, 16, 420); c.fill()
        c.rectangle(cx - 80, base - 440, 160, 26); c.fill()
        c.rectangle(cx - 260, base - 520, 520, 18); c.fill()
        c.move_to(cx, base - 640); c.line_to(cx - 250, base - 520); c.move_to(cx, base - 640); c.line_to(cx + 250, base - 520)
        c.set_line_width(5); c.stroke()
        c.rectangle(cx - 10, base - 650, 20, 230); c.fill()
        c.rectangle(cx - 40, base - 470, 60, 36); c.fill()
        c.rectangle(cx - 35, base - 465, 50, 18); c.set_source_rgba(1, 0.85, 0.5, 0.9); c.fill()
        glow(c, cx, base - 652, 40, (1, 0.1, 0.1), 0.9)
        c.arc(cx, base - 652, 6, 0, 2 * math.pi); c.set_source_rgb(1, 0.2, 0.2); c.fill()
        glow(c, cx + 240, base - 515, 120, (1, 0.75, 0.4), 0.5)
    # cargo ship along the quay
    sx = 900
    c.move_to(sx, base - 10); c.line_to(sx + 1300, base - 10); c.line_to(sx + 1240, base + 60); c.line_to(sx + 40, base + 60); c.close_path()
    c.set_source_rgb(0.12, 0.12, 0.16); c.fill()
    c.rectangle(sx, base - 10, 1300, 10); c.set_source_rgb(0.7, 0.15, 0.15); c.fill()
    c.rectangle(sx + 1080, base - 150, 120, 140); c.set_source_rgb(0.85, 0.85, 0.88); c.fill()
    windows(c, sx + 1085, base - 145, 110, 120, 0.7, (22, 24))
    return s


# ---------- D: Willemsbrug (red bridge) + Euromast ----------
def make_willems():
    s, c = surf(2800)
    base = 1000
    x = 0
    while x < 2800:
        w, h = R.uniform(80, 160), R.uniform(120, 300)
        tower(c, x, base + 30, w, h, (0.1, 0.07, 0.18), 0.3)
        x += w + R.uniform(10, 50)
    # Euromast far away
    ex = 2200
    c.rectangle(ex - 14, base - 620, 28, 650); c.set_source_rgb(0.8, 0.8, 0.85); c.fill()
    c.save(); c.translate(ex, base - 430); c.scale(1, 0.3); c.arc(0, 0, 70, 0, 2 * math.pi); c.restore(); c.set_source_rgb(0.85, 0.85, 0.9); c.fill()
    for k in range(10):
        c.rectangle(ex - 60 + k * 12, base - 438, 6, 8); c.set_source_rgb(1, 0.85, 0.5); c.fill()
    c.rectangle(ex - 6, base - 760, 12, 150); c.set_source_rgb(0.85, 0.85, 0.9); c.fill()
    glow(c, ex, base - 765, 50, (1, 0.2, 0.2), 0.9)
    glow(c, ex, base - 430, 160, (1, 0.9, 0.7), 0.3)
    # red bridge: two red pylons with cables, deck
    deck = base - 40
    c.rectangle(0, deck, 2800, 26); c.set_source_rgb(0.65, 0.1, 0.12); c.fill()
    for px in (700, 1500):
        for lx in (-28, 28):
            c.rectangle(px + lx - 12, deck - 430, 24, 430); c.set_source_rgb(0.85, 0.12, 0.15); c.fill()
        c.rectangle(px - 45, deck - 430, 90, 22); c.set_source_rgb(0.85, 0.12, 0.15); c.fill()
        c.rectangle(px - 45, deck - 250, 90, 16); c.fill()
        glow(c, px, deck - 300, 260, (1, 0.2, 0.25), 0.35)
        c.set_line_width(3)
        for k in range(1, 9):
            c.move_to(px, deck - 420 + k * 10); c.line_to(px - k * 48, deck)
            c.move_to(px, deck - 420 + k * 10); c.line_to(px + k * 48, deck)
        c.set_source_rgba(1, 0.45, 0.45, 0.8); c.stroke()
    for i in range(0, 2800, 60):
        c.arc(i, deck - 4, 4, 0, 2 * math.pi); c.set_source_rgb(1, 0.85, 0.6); c.fill()
    return s


SCENES = {
    "pont": None,  # original river + Erasmus bridge layers
    "markthal": make_markthal(),
    "port": make_port(),
    "willems": make_willems(),
}
ORDER = ["pont", "markthal", "port", "willems"]


def _scroll(sw, v, off, tt, side):
    M = sw - W
    A = (off + v * tt) % M
    return -A if side > 0 else -(M - A)


def water(c, top, t, side, cols):
    g = cairo.LinearGradient(0, top, 0, top + 600)
    g.add_color_stop_rgb(0, 0.12, 0.06, 0.25); g.add_color_stop_rgb(1, 0.03, 0.02, 0.09)
    c.rectangle(0, top, W, 600); c.set_source(g); c.fill()
    for k in range(50):
        x = (k * 97 - side * t * 380) % 1200 - 60
        yy = top + 15 + (k * 37) % 260
        c.rectangle(x, yy, 18 + (k % 5) * 7, 3); c.set_source_rgba(*cols[k % len(cols)], 0.5); c.fill()


def shot_window_scene(c, t, side):
    name = getattr(P, "_SCENE", "pont")
    if name == "pont":
        return _orig_window(c, t, side)
    tt = t * 6
    c.save(); c.translate(0, -120)
    c.set_source_surface(S.SKY, 0, 0); c.paint()
    c.set_source_surface(S.FAR, _scroll(S.FAR.get_width(), 12, 300, tt, side), 0); c.paint()
    sf = SCENES[name]
    c.set_source_surface(sf, _scroll(sf.get_width(), 60, 200, tt, side), 0); c.paint()
    if name == "markthal":
        # street: sidewalk + road, shop lights
        c.rectangle(0, 1000, W, 600); c.set_source_rgb(0.1, 0.08, 0.13); c.fill()
        c.rectangle(0, 1000, W, 40); c.set_source_rgb(0.2, 0.17, 0.25); c.fill()
        for k in range(8):
            x = (k * 160 - side * t * 600) % 1280 - 100
            glow(c, x, 1030, 90, WARM[k % 4], 0.4)
        for k in range(10):
            x = (k * 140 - side * t * 1500) % 1400 - 160
            c.rectangle(x, 1080, 70, 8); c.set_source_rgba(1, 1, 0.9, 0.5); c.fill()
    else:
        water(c, 1000 if name == "port" else 960, t, side,
              [(1, 0.6, 0.3), (1, 0.2, 0.2), (0.3, 0.6, 1)] if name == "port" else [(1, 0.25, 0.3), (1, 0.8, 0.5)])
        for k in range(8):  # quay railing
            x = (k * 170 - side * t * 1400) % 1360 - 140
            c.rectangle(x, 1250, 16, 160); c.set_source_rgb(0.05, 0.04, 0.08); c.fill()
        c.rectangle(0, 1250, W, 14); c.set_source_rgb(0.05, 0.04, 0.08); c.fill()
    for k in range(3):  # street lamps whizzing by
        x = (k * 520 - side * t * 900) % 1560 - 240
        glow(c, x, 500, 220, (1, 0.8, 0.5), 0.5)
        c.rectangle(x - 8, 500, 16, 1000); c.set_source_rgb(0.04, 0.03, 0.06); c.fill()
    for j, (period, off, kk, colid) in enumerate(((5.0, 0.8, 1.15, 1), (7.0, 3.4, 1.0, 3), (6.0, 2.0, 1.25, 4))):
        u = ((t + off) % period) / 1.6
        if u < 1:
            x = -400 + u * 1900 if j != 1 else 1500 - u * 1900
            facing = (-side if j != 1 else side)
            P.draw_side_car(c, x if side < 0 else W - x, 1265, kk, P.CAR_COLS[colid], facing)
    c.restore()


_orig_window = P.shot_window
P.shot_window = shot_window_scene
