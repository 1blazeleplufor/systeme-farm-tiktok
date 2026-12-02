"""Slimes en voiture la nuit à Rotterdam — rendu 2D cairo -> ffmpeg."""
import cairo, math, random, subprocess, sys
import numpy as np

W, H, FPS = 1080, 1920, 30
DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 18.0
OUT = sys.argv[1] if len(sys.argv) > 1 else "slime.mp4"
INK = (0.05, 0.03, 0.1)
import os as _os
ARTISTE = _os.environ.get("ARTISTE", "Bouss")
MORCEAU = _os.environ.get("MORCEAU", "Pas de rôle")
VILLE = _os.environ.get("VILLE", "rotterdam")
HEURE = _os.environ.get("HEURE", "02:14")
FONT_TITLE = "Arial" if sys.platform == "win32" else "Archivo Black"
FONT_SUB = "Segoe UI" if sys.platform == "win32" else "DejaVu Sans"
ROAD_Y = 1500
rnd = random.Random(7)

# ---------- audio-driven data ----------
D = np.load("drive.npz")
BEATS = D["beats"]          # beat times (s) in the extract
ENV = D["env"]              # vocal openness per frame 0..1
BASS = D["bass"]            # bass punch per frame 0..1


def frame_val(arr, t):
    i = min(len(arr) - 1, max(0, int(t * FPS)))
    return float(arr[i])


def beat_phase(t):
    idx = np.searchsorted(BEATS, t) - 1
    if idx < 0:
        return 0.0, 0
    nxt = BEATS[idx + 1] if idx + 1 < len(BEATS) else BEATS[idx] + 0.44
    return (t - BEATS[idx]) / max(0.05, nxt - BEATS[idx]), idx


def smooth_path(ctx, pts):
    n = len(pts)
    ctx.move_to(*pts[0])
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        ctx.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6,
                     p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2)
    ctx.close_path()


def glow(ctx, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, a)
    g.add_color_stop_rgba(1, *col, 0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()


# ---------- static layers (pre-rendered, wider than the screen) ----------
LIGHTS = []  # (layer, x, y, col) light sources for water reflections


def make_sky():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, 1150)
    g.add_color_stop_rgb(0, 0.03, 0.03, 0.12)
    g.add_color_stop_rgb(0.55, 0.12, 0.06, 0.28)
    g.add_color_stop_rgb(1, 0.45, 0.16, 0.42)
    c.set_source(g); c.paint()
    for _ in range(140):
        x, y = rnd.uniform(0, W), rnd.uniform(0, 700)
        c.arc(x, y, rnd.uniform(0.8, 2.2), 0, 2 * math.pi)
        c.set_source_rgba(1, 1, 1, rnd.uniform(0.25, 0.8)); c.fill()
    glow(c, 150, 560, 160, (1, 0.9, 0.95), 0.12)
    c.arc(150, 560, 46, 0, 2 * math.pi); c.set_source_rgb(0.98, 0.95, 0.9); c.fill()
    c.arc(168, 550, 40, 0, 2 * math.pi); c.set_source_rgb(0.10, 0.05, 0.25); c.fill()
    return s


WARM = [(1, 0.82, 0.45), (1, 0.7, 0.35), (0.95, 0.92, 0.8), (0.6, 0.85, 1)]


def building(c, x, base, w, h, body, layer, lit=0.55, top=None, setbacks=()):
    blocks = [(x, base - h, w, h)] + list(setbacks)
    for bx, by, bw, bh in blocks:
        c.rectangle(bx, by, bw, bh); c.set_source_rgb(*body); c.fill()
        c.rectangle(bx, by, bw, 4); c.set_source_rgba(1, 1, 1, 0.12); c.fill()
        cols, rows = max(2, int(bw / 18)), max(2, int(bh / 22))
        for i in range(cols):
            for j in range(rows):
                if rnd.random() < lit:
                    col = rnd.choice(WARM)
                    wx, wy = bx + 6 + i * (bw - 10) / cols, by + 10 + j * (bh - 14) / rows
                    c.rectangle(wx, wy, (bw - 10) / cols - 5, 9)
                    c.set_source_rgba(*col, rnd.uniform(0.55, 1)); c.fill()
                    if rnd.random() < 0.08:
                        LIGHTS.append((layer, wx, wy, col))
    if top:
        tx, ty, tc = top
        glow(c, tx, ty, 60, tc, 0.55)
        c.arc(tx, ty, 6, 0, 2 * math.pi); c.set_source_rgb(*tc); c.fill()
        LIGHTS.append((layer, tx, ty, tc))


def make_far():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2600, 1100)
    c = cairo.Context(s)
    x = 0
    while x < 2600:
        w, h = rnd.uniform(60, 140), rnd.uniform(120, 330)
        building(c, x, 1050, w, h, (0.10, 0.06, 0.2), "far", lit=0.25)
        x += w + rnd.uniform(-10, 20)
    return s


def make_near():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 3000, 1100)
    c = cairo.Context(s)
    base = 1060
    # "De Rotterdam"-like stacked towers
    for k, (dx, h1, h2) in enumerate([(0, 520, 300), (150, 600, 260), (300, 480, 330)]):
        bx = 1450 + dx
        building(c, bx, base, 140, h1, (0.13, 0.12, 0.22), "near", lit=0.6,
                 setbacks=[(bx + (25 if k % 2 else -25), base - h1 - h2 + 5, 140, h2)])
    # tower with red-lit roof (Montevideo-ish)
    building(c, 2000, base, 120, 640, (0.16, 0.1, 0.18), "near", lit=0.5, top=(2060, base - 660, (1, 0.25, 0.3)))
    c.move_to(2000, base - 640); c.line_to(2060, base - 700); c.line_to(2120, base - 640); c.close_path()
    c.set_source_rgb(0.9, 0.2, 0.3); c.fill()
    # slim blue-lit tower
    building(c, 2250, base, 100, 700, (0.1, 0.13, 0.25), "near", lit=0.45, top=(2300, base - 730, (0.3, 0.8, 1)))
    c.rectangle(2296, base - 760, 8, 60); c.set_source_rgb(0.3, 0.8, 1); c.fill()
    x = 0
    while x < 3000:
        if 1380 < x < 2400:
            x = 2400
        w, h = rnd.uniform(90, 170), rnd.uniform(220, 470)
        building(c, x, base, w, h, (0.12, 0.08, 0.2), "near", lit=0.5,
                 top=(x + w / 2, base - h - 8, rnd.choice([(1, 0.3, 0.6), (0.3, 0.9, 1), (1, 0.8, 0.3)])) if rnd.random() < 0.35 else None)
        x += w + rnd.uniform(15, 50)
    return s


def make_bridge():
    """Erasmus bridge-like: white kinked pylon, fan cables, blue-lit deck."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1600, 1100)
    c = cairo.Context(s)
    deck = 990
    c.rectangle(0, deck, 1600, 22); c.set_source_rgb(0.2, 0.35, 0.75); c.fill()
    c.rectangle(0, deck + 22, 1600, 10); c.set_source_rgb(0.08, 0.1, 0.3); c.fill()
    for i in range(0, 1600, 40):
        c.arc(i + 20, deck - 3, 3, 0, 2 * math.pi); c.set_source_rgb(0.8, 0.95, 1); c.fill()
        if i % 160 == 0:
            LIGHTS.append(("bridge", i + 20, deck, (0.6, 0.85, 1)))
    # pylon: two legs going up then kinked
    px = 620
    base_l, base_r = (px - 70, deck), (px + 70, deck)
    kink = (px + 10, deck - 330)
    topp = (px - 70, deck - 640)
    c.move_to(*base_l); c.line_to(kink[0] - 30, kink[1]); c.line_to(topp[0] - 14, topp[1])
    c.line_to(topp[0] + 14, topp[1] - 6); c.line_to(kink[0] + 30, kink[1]); c.line_to(*base_r); c.close_path()
    g = cairo.LinearGradient(px - 80, 0, px + 80, 0)
    g.add_color_stop_rgb(0, 0.75, 0.85, 1); g.add_color_stop_rgb(1, 0.95, 0.98, 1)
    c.set_source(g); c.fill()
    # cables
    c.set_line_width(2.2)
    for k in range(1, 17):
        ax, ay = topp[0] + 4, topp[1] + 18 + k * 6
        c.move_to(ax, ay); c.line_to(px - 60 - k * 46, deck)
        c.move_to(ax, ay); c.line_to(px + 30 + k * 50, deck)
    c.set_source_rgba(0.85, 0.93, 1, 0.75); c.stroke()
    for k in range(5):
        glow(c, topp[0], topp[1] + k * 120, 70, (0.5, 0.75, 1), 0.25)
    LIGHTS.append(("bridge", px, deck - 300, (0.8, 0.9, 1)))
    LIGHTS.append(("bridge", topp[0], topp[1], (0.8, 0.9, 1)))
    return s


SKY, FAR, NEAR, BRIDGE = make_sky(), make_far(), make_near(), make_bridge()
# layer speeds (px/s) and starting offsets
LAYER = {"far": (12, 300, 0), "near": (28, 1150, 0), "bridge": (45, 180, 0)}
WATER_TOP = 1060


def layer_x(name, t):
    v, off, _ = LAYER[name]
    return -(off + v * t)


def draw_background(c, t):
    c.set_source_surface(SKY, 0, 0); c.paint()
    c.set_source_surface(FAR, layer_x("far", t), 0); c.paint()
    c.set_source_surface(NEAR, layer_x("near", t), 0); c.paint()
    c.set_source_surface(BRIDGE, layer_x("bridge", t), 0); c.paint()
    # water
    g = cairo.LinearGradient(0, WATER_TOP, 0, ROAD_Y)
    g.add_color_stop_rgb(0, 0.12, 0.06, 0.25); g.add_color_stop_rgb(1, 0.03, 0.02, 0.09)
    c.rectangle(0, WATER_TOP, W, ROAD_Y - WATER_TOP); c.set_source(g); c.fill()
    # reflections: shimmering streaks under each light
    for layer, lx, ly, col in LIGHTS:
        sx = lx + layer_x(layer, t)
        if not -40 < sx < W + 40:
            continue
        depth = 1060 - ly
        for k in range(7):
            yy = WATER_TOP + 8 + (k * 0.14 + 0.02) * min(380, depth + 80)
            if yy > ROAD_Y - 90:
                break
            wob = 6 * math.sin(t * 3 + k * 1.7 + lx * 0.05)
            ww = (8 + k * 4) * (0.6 + 0.4 * math.sin(t * 5 + k + lx))
            c.rectangle(sx + wob - ww / 2, yy, ww, 3)
            c.set_source_rgba(*col, 0.5 - k * 0.06); c.fill()
    # quay wall + road
    c.rectangle(0, ROAD_Y - 90, W, 30); c.set_source_rgb(0.1, 0.07, 0.16); c.fill()
    c.rectangle(0, ROAD_Y - 60, W, H - ROAD_Y + 60)
    g = cairo.LinearGradient(0, ROAD_Y - 60, 0, H)
    g.add_color_stop_rgb(0, 0.13, 0.11, 0.18); g.add_color_stop_rgb(1, 0.04, 0.03, 0.07)
    c.set_source(g); c.fill()
    # lane dashes (fast)
    off = (t * 900) % 260
    for i in range(-1, 6):
        x = i * 260 - off
        c.rectangle(x, ROAD_Y + 120, 140, 12); c.set_source_rgba(1, 1, 0.9, 0.5); c.fill()


def draw_foreground_posts(c, t, front):
    """Lamp posts along the quay (behind car) or railing posts in front."""
    if not front:
        off = (t * 700) % 620
        for i in range(-1, 3):
            x = i * 620 - off + 300
            c.rectangle(x - 7, 760, 14, ROAD_Y - 60 - 760); c.set_source_rgb(0.08, 0.06, 0.12); c.fill()
            c.move_to(x, 770); c.curve_to(x, 730, x + 40, 720, x + 70, 735)
            c.set_source_rgb(0.08, 0.06, 0.12); c.set_line_width(10); c.stroke()
            glow(c, x + 72, 748, 150, (1, 0.8, 0.5), 0.35)
            c.arc(x + 72, 745, 13, 0, 2 * math.pi); c.set_source_rgb(1, 0.92, 0.7); c.fill()
            glow(c, x + 72, ROAD_Y - 40, 120, (1, 0.75, 0.45), 0.12)


# ---------- the car ----------
def car_path(c, ox, oy):
    pts = [(120, 1250), (300, 1238), (720, 1238), (800, 1252), (930, 1285), (965, 1320),
           (968, 1395), (940, 1425), (150, 1425), (110, 1395), (105, 1300)]
    c.move_to(ox + pts[0][0], oy + pts[0][1])
    c.curve_to(ox + 200, oy + 1236, ox + 260, oy + 1238, ox + 300, oy + 1238)
    c.line_to(ox + 720, oy + 1238)
    c.curve_to(ox + 800, oy + 1240, ox + 900, oy + 1265, ox + 950, oy + 1295)
    c.curve_to(ox + 972, oy + 1310, ox + 972, oy + 1390, ox + 950, oy + 1420)
    c.line_to(ox + 140, oy + 1425)
    c.curve_to(ox + 112, oy + 1420, ox + 104, oy + 1330, ox + 120, oy + 1250)
    c.close_path()


def draw_car_body(c, t, bob):
    ox, oy = -10, bob
    # underglow
    glow(c, 540, ROAD_Y + 10, 520, (0.75, 0.2, 1), 0.35)
    c.save(); c.translate(540, ROAD_Y + 8); c.scale(1, 0.12)
    c.arc(0, 0, 470, 0, 2 * math.pi); c.restore(); c.set_source_rgba(0, 0, 0, 0.55); c.fill()
    # body with wheel arches cut
    c.save()
    car_path(c, ox, oy)
    for wx in (280, 800):
        c.new_sub_path(); c.arc_negative(ox + wx, oy + 1430, 92, 0, math.pi)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    g = cairo.LinearGradient(0, oy + 1235, 0, oy + 1425)
    g.add_color_stop_rgb(0, 0.32, 0.12, 0.55)
    g.add_color_stop_rgb(0.18, 0.15, 0.05, 0.3)
    g.add_color_stop_rgb(0.55, 0.06, 0.02, 0.13)
    g.add_color_stop_rgb(1, 0.02, 0.01, 0.05)
    c.set_source(g); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.restore()
    # chrome + reflection lines
    c.move_to(ox + 130, oy + 1300); c.line_to(ox + 940, oy + 1310)
    c.set_source_rgba(1, 0.5, 0.9, 0.55); c.set_line_width(4); c.stroke()
    # moving city reflections on the door
    c.save(); car_path(c, ox, oy); c.clip()
    for k in range(5):
        x = (k * 260 - t * 500) % 1300 - 150
        c.move_to(x, oy + 1250); c.line_to(x + 60, oy + 1250); c.line_to(x - 20, oy + 1420); c.line_to(x - 80, oy + 1420)
        c.close_path(); c.set_source_rgba(1, 1, 1, 0.07); c.fill()
    c.restore()
    # door line + handle
    c.move_to(ox + 540, oy + 1245); c.curve_to(ox + 545, oy + 1330, ox + 540, oy + 1380, ox + 525, oy + 1418)
    c.set_source_rgba(0, 0, 0, 0.6); c.set_line_width(4); c.stroke()
    c.rectangle(ox + 440, oy + 1275, 50, 10); c.set_source_rgb(0.75, 0.75, 0.85); c.fill()
    # lights
    glow(c, ox + 975, oy + 1320, 230, (1, 0.95, 0.8), 0.35)
    c.move_to(ox + 935, oy + 1300); c.line_to(ox + 968, oy + 1318); c.line_to(ox + 966, oy + 1338); c.line_to(ox + 930, oy + 1325)
    c.close_path(); c.set_source_rgb(1, 0.98, 0.85); c.fill()
    glow(c, ox + 112, oy + 1290, 90, (1, 0.1, 0.2), 0.5)
    c.rectangle(ox + 106, oy + 1272, 16, 34); c.set_source_rgb(1, 0.15, 0.25); c.fill()
    # windshield frame
    c.move_to(ox + 845, oy + 1250); c.line_to(ox + 800, oy + 1110)
    c.set_source_rgb(*INK); c.set_line_width(9); c.stroke()
    c.move_to(ox + 852, oy + 1248); c.line_to(ox + 810, oy + 1112)
    c.set_source_rgba(0.7, 0.9, 1, 0.5); c.set_line_width(3); c.stroke()
    # wheels
    for wx in (280, 800):
        cx, cy = ox + wx, ROAD_Y - 70
        c.arc(cx, cy, 78, 0, 2 * math.pi); c.set_source_rgb(0.04, 0.03, 0.06); c.fill()
        c.arc(cx, cy, 50, 0, 2 * math.pi); c.set_source_rgb(0.55, 0.55, 0.65); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
        a0 = t * 14
        for k in range(5):
            a = a0 + k * 2 * math.pi / 5
            c.move_to(cx, cy); c.line_to(cx + 46 * math.cos(a), cy + 46 * math.sin(a))
        c.set_source_rgb(0.2, 0.2, 0.28); c.set_line_width(9); c.stroke()
        c.arc(cx, cy, 12, 0, 2 * math.pi); c.set_source_rgb(0.85, 0.85, 0.95); c.fill()


# ---------- slimes ----------
class Slime:
    def __init__(self, name, cx, base, w, h, color, rim, seed):
        self.name, self.cx, self.base, self.w, self.h = name, cx, base, w, h
        self.color, self.rim, self.seed = color, rim, seed

    def pose(self, t):
        ph, idx = beat_phase(t)
        bass = frame_val(BASS, t)
        # damped jiggle after each beat (slime wobble)
        jig = math.exp(-ph * 3.2) * math.cos(ph * 9)
        heavy = idx % 2 == 0  # bigger nod every other beat (half-time feel)
        amp = 0.11 if heavy else 0.05
        p = {"squash": 1 - amp * jig - 0.03 * bass, "lean": 0, "hip": 0, "nod": 0}
        nodv = math.exp(-ph * 5) * (1 if heavy else 0.45)
        p["nod"] = nodv
        s = self.seed
        if self.name == "driver":
            p["lean"] = 10 * math.sin(math.pi * (t * 136 / 60 / 2) + s) + 14 * nodv
            p["armR"] = 0.55
            p["armL"] = -0.3 + 0.15 * math.sin(t * 2)
        elif self.name == "passenger":
            p["lean"] = 16 * math.sin(math.pi * (t * 136 / 60 / 2) + s) + 18 * nodv
            g = math.sin(math.pi * t * 136 / 60)
            p["armR"] = -1.25 + 0.3 * g          # rap hand pumping (up)
            p["armL"] = 0.35 + 0.15 * max(0, -g)
        else:  # rear: hands up, swaying
            p["lean"] = 26 * math.sin(math.pi * (t * 136 / 60 / 2) + s) + 10 * nodv
            g = math.sin(math.pi * t * 136 / 60)
            p["armR"] = -1.2 + 0.25 * g
            p["armL"] = -1.2 - 0.25 * g
        return p

    def to_screen(self, x, y, p, bob):
        hf = max(0.0, min(1.2, y / self.h))
        s = p["squash"]
        y2 = y * s
        x2 = x * (1 + (1 - s) * 0.9) + p["lean"] * hf ** 1.5
        return self.cx + x2, self.base + bob - y2

    def outline(self, p, t, bob):
        pts = []
        n = 34
        for i in range(n):
            th = 2 * math.pi * i / n
            cth, sth = math.cos(th), math.sin(th)
            wob = 1 + 0.025 * math.sin(3 * th + t * 4 + self.seed) + 0.02 * math.sin(5 * th - t * 3)
            x = self.w * cth * (1 + 0.14 * max(0, -sth)) * wob
            y = self.h * 0.5 * (1 + sth) if sth >= 0 else self.h * 0.5 * (1 + 0.9 * sth)
            y = y * wob + self.h * 0.05
            pts.append(self.to_screen(x, y, p, bob))
        return pts

    def lighter(self, k=0.5):
        return tuple(min(1, a * (1 - k) + k) for a in self.color)

    def darker(self, k=0.5):
        return tuple(a * k for a in self.color)

    def draw(self, c, t, bob):
        p = self.pose(t)
        pts = self.outline(p, t, bob)
        top = min(y for _, y in pts)
        smooth_path(c, pts)
        g = cairo.LinearGradient(0, top, 0, self.base + bob)
        g.add_color_stop_rgb(0, *self.lighter(0.35))
        g.add_color_stop_rgb(0.6, *self.color)
        g.add_color_stop_rgb(1, *self.darker(0.45))
        c.set_source(g); c.fill_preserve()
        c.save(); c.clip_preserve()
        # rim light from the city (side) + inner translucency
        rx, ry = self.to_screen(-self.w * 1.05, self.h * 0.6, p, bob)
        glow(c, rx, ry, self.w * 0.9, self.rim, 0.55)
        ix, iy = self.to_screen(self.w * 0.2, self.h * 0.35, p, bob)
        glow(c, ix, iy, self.w * 0.8, self.lighter(0.6), 0.25)
        c.restore()
        c.set_source_rgb(*INK); c.set_line_width(7); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
        # slime drips at the edge
        for side, hh, ln in ((-1, 0.5, 26), (1, 0.42, 18)):
            dx, dy = self.to_screen(side * self.w * 0.98, self.h * hh, p, bob)
            l = ln + 6 * math.sin(t * 2 + self.seed + side)
            c.move_to(dx - 9, dy - 6); c.curve_to(dx - 8, dy + l, dx + 8, dy + l, dx + 9, dy - 6)
            c.set_source_rgb(*self.color); c.fill_preserve()
            c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
        # glossy highlights
        hx, hy = self.to_screen(-self.w * 0.45, self.h * 0.86, p, bob)
        c.save(); c.translate(hx, hy); c.rotate(-0.55); c.scale(1, 0.45)
        c.arc(0, 0, self.w * 0.22, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(1, 1, 1, 0.65); c.fill()
        hx, hy = self.to_screen(-self.w * 0.15, self.h * 0.96, p, bob)
        c.arc(hx, hy, 7, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.7); c.fill()
        self.face(c, t, p, bob)
        self.accessory(c, t, p, bob)
        return p

    def mouth_open(self, t):
        e = frame_val(ENV, t)
        if self.name == "driver":
            e = frame_val(ENV, t - 0.03) * 0.8
        elif self.name == "rear":
            e = frame_val(ENV, t - 0.05) * 0.85
        return max(0.0, min(1.0, e))

    def face(self, c, t, p, bob):
        nd = p["nod"] * 8
        ey = self.h * 0.7
        # eyes
        for side in (-1, 1):
            x, y = self.to_screen(side * self.w * 0.34, ey, p, bob)
            y += nd
            if self.name == "passenger":
                continue  # sunglasses instead
            if self.name == "rear" and p["nod"] > 0.55:
                c.arc(x, y + 6, 15, math.pi * 1.15, math.pi * 1.85)
                c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
                continue
            c.save(); c.translate(x, y); c.scale(1, 1.15)
            c.arc(0, 0, 17, 0, 2 * math.pi); c.restore()
            c.set_source_rgb(1, 1, 1); c.fill_preserve()
            c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
            c.arc(x + 4, y + 3, 9, 0, 2 * math.pi); c.set_source_rgb(*INK); c.fill()
            c.arc(x + 7, y - 1, 3, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill()
            if self.name == "driver":  # chill half-lidded
                c.save(); c.translate(x, y); c.scale(1, 1.15)
                c.rectangle(-20, -22, 40, 17); c.set_source_rgb(*self.darker(0.8)); c.fill()
                c.move_to(-19, -5); c.line_to(19, -5); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
                c.restore()
        # cheeks blush
        for side in (-1, 1):
            x, y = self.to_screen(side * self.w * 0.62, self.h * 0.55, p, bob)
            c.save(); c.translate(x, y + nd); c.scale(1, 0.55)
            c.arc(0, 0, 14, 0, 2 * math.pi); c.restore()
            c.set_source_rgba(1, 0.4, 0.5, 0.35); c.fill()
        # mouth (lip-sync)
        o = self.mouth_open(t)
        mx, my = self.to_screen(0, self.h * 0.5, p, bob)
        my += nd
        wdt = 26 + 10 * o
        hgt = 3 + 44 * o
        c.save(); c.translate(mx, my)
        if o < 0.08:
            c.move_to(-wdt * 0.8, -2); c.curve_to(-8, 8, 8, 8, wdt * 0.8, -2)
            c.set_source_rgb(*INK); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        else:
            c.move_to(-wdt, -4)
            c.curve_to(-wdt * 0.6, -hgt * 0.25 - 4, wdt * 0.6, -hgt * 0.25 - 4, wdt, -4)
            c.curve_to(wdt * 0.9, hgt, -wdt * 0.9, hgt, -wdt, -4)
            c.close_path()
            c.set_source_rgb(0.3, 0.02, 0.08); c.fill_preserve()
            c.save(); c.clip_preserve()
            c.rectangle(-wdt, -hgt, 2 * wdt, hgt * 0.15 + 8); c.set_source_rgb(1, 1, 1); c.fill()
            c.arc(0, hgt * 0.85, wdt * 0.55, 0, 2 * math.pi); c.set_source_rgb(1, 0.4, 0.5); c.fill()
            c.restore()
            c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
        c.restore()

    def accessory(self, c, t, p, bob):
        nd = p["nod"] * 8
        if self.name == "passenger":  # sunglasses + gold chain
            y = self.h * 0.72
            l = self.to_screen(-self.w * 0.62, y, p, bob)
            r = self.to_screen(self.w * 0.62, y, p, bob)
            cy = (l[1] + r[1]) / 2 + nd
            for (x, _) in (self.to_screen(-self.w * 0.33, y, p, bob), self.to_screen(self.w * 0.33, y, p, bob)):
                c.move_to(x - 30, cy - 14); c.line_to(x + 30, cy - 14); c.curve_to(x + 30, cy + 18, x - 30, cy + 22, x - 30, cy - 14)
                c.set_source_rgb(0.04, 0.03, 0.08); c.fill_preserve()
                c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
                c.move_to(x - 18, cy - 6); c.line_to(x - 4, cy - 6)
                c.set_source_rgba(1, 0.6, 1, 0.8); c.set_line_width(4); c.stroke()
            c.move_to(l[0], cy - 12); c.line_to(r[0], cy - 12); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
            # chain
            a = self.to_screen(-self.w * 0.55, self.h * 0.4, p, bob)
            b = self.to_screen(self.w * 0.55, self.h * 0.4, p, bob)
            m = self.to_screen(0, self.h * 0.22, p, bob)
            for k in range(13):
                u = k / 12
                x = (1 - u) ** 2 * a[0] + 2 * u * (1 - u) * m[0] + u * u * b[0]
                yy = (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * m[1] + u * u * b[1]
                c.arc(x, yy, 6, 0, 2 * math.pi); c.set_source_rgb(1, 0.82, 0.25); c.fill_preserve()
                c.set_source_rgb(0.5, 0.35, 0.05); c.set_line_width(2); c.stroke()
        elif self.name == "driver":  # cap backwards
            pts = [self.to_screen(x, y, p, bob) for x, y in
                   [(-self.w * 0.85, self.h * 0.9), (-self.w * 0.6, self.h * 1.16), (self.w * 0.6, self.h * 1.16), (self.w * 0.85, self.h * 0.9)]]
            c.move_to(*pts[0]); c.curve_to(*pts[1], *pts[2], *pts[3]); c.close_path()
            c.set_source_rgb(0.08, 0.08, 0.1); c.fill_preserve()
            c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
            bx, by = pts[0]
            c.move_to(bx + 6, by - 4); c.line_to(bx - 60, by + 10); c.line_to(bx - 50, by - 12); c.close_path()
            c.set_source_rgb(0.12, 0.12, 0.15); c.fill_preserve(); c.set_source_rgb(*INK); c.stroke()
            mx, my = self.to_screen(0, self.h * 1.04, p, bob)
            c.rectangle(mx - 20, my - 5, 40, 10); c.set_source_rgb(0.9, 0.2, 0.3); c.fill()
        else:  # beanie
            pts = [self.to_screen(x, y, p, bob) for x, y in
                   [(-self.w * 0.9, self.h * 0.88), (-self.w * 0.7, self.h * 1.3), (self.w * 0.7, self.h * 1.3), (self.w * 0.9, self.h * 0.88)]]
            c.move_to(*pts[0]); c.curve_to(*pts[1], *pts[2], *pts[3]); c.close_path()
            c.set_source_rgb(0.15, 0.55, 0.95); c.fill_preserve()
            c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
            a, b = pts[0], pts[3]
            c.move_to(a[0], a[1]); c.line_to(b[0], b[1]); c.set_source_rgb(0.1, 0.4, 0.8); c.set_line_width(22); c.stroke()
            c.move_to(a[0], a[1] - 11); c.line_to(b[0], b[1] - 11); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
            tx, ty = self.to_screen(0, self.h * 1.3, p, bob)
            c.arc(tx, ty - 8, 16, 0, 2 * math.pi); c.set_source_rgb(0.95, 0.95, 1); c.fill_preserve()
            c.set_source_rgb(*INK); c.stroke()

    def arms(self, c, t, p, bob, wheel=None):
        for side, ang in ((-1, p["armL"]), (1, p["armR"])):
            sx, sy = self.to_screen(side * self.w * 0.9, self.h * 0.38, p, bob)
            L = self.w * 1.05
            if self.name == "driver" and side == 1 and wheel:
                ex, ey = wheel
            else:
                a = ang if side > 0 else math.pi - ang
                ex, ey = sx + L * math.cos(a), sy + L * math.sin(a)
            mx, my = (sx + ex) / 2 + side * 14, (sy + ey) / 2 + 14
            for wdt, col in ((20, INK), (11, self.color)):
                c.move_to(sx, sy); c.curve_to(mx, my, mx, my, ex, ey)
                c.set_source_rgb(*col); c.set_line_width(wdt); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
            c.arc(ex, ey, 15, 0, 2 * math.pi); c.set_source_rgb(*self.color); c.fill_preserve()
            c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()


SLIMES = [
    Slime("rear", 235, 1285, 104, 285, (1.0, 0.55, 0.15), (1, 0.3, 0.7), 0.3),
    Slime("passenger", 465, 1300, 112, 300, (0.6, 0.35, 1.0), (0.3, 0.85, 1), 1.7),
    Slime("driver", 690, 1305, 104, 280, (0.25, 0.9, 0.5), (1, 0.35, 0.8), 2.9),
]


def caption(c, t):
    a = min(1, t / 0.4)
    c.select_font_face(FONT_TITLE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if sys.platform == "win32" else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(58)
    line = f"{ARTISTE} – {MORCEAU}"
    e = c.text_extents(line)
    if e.x_advance > W - 220:  # titre long : on réduit la police pour qu'il tienne dans le cadre
        c.set_font_size(58 * (W - 220) / e.x_advance)
        e = c.text_extents(line)
    note_w = 70
    tw = e.x_advance + note_w
    x, y = (W - tw) / 2, 300
    c.save()
    c.set_source_rgba(1, 1, 1, 0.95 * a)
    rr, bx, by, bw, bh = 26, x - 34, y - 70, tw + 68, 100
    c.new_sub_path()
    c.arc(bx + bw - rr, by + rr, rr, -math.pi / 2, 0); c.arc(bx + bw - rr, by + bh - rr, rr, 0, math.pi / 2)
    c.arc(bx + rr, by + bh - rr, rr, math.pi / 2, math.pi); c.arc(bx + rr, by + rr, rr, math.pi, 3 * math.pi / 2)
    c.close_path(); c.fill()
    # music note icon that bounces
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


def render(out, dur, stills=()):
    audio = ["-i", "extract.wav", "-c:a", "aac", "-b:a", "192k", "-shortest"] if "--mute" not in sys.argv else []
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-"] + audio[:2] + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p"]
                          + audio[2:] + [out], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    for f in range(int(dur * FPS)):
        t = f / FPS
        c = cairo.Context(surf)
        draw_background(c, t)
        draw_foreground_posts(c, t, False)
        ph, idx = beat_phase(t)
        bob = 5 * math.sin(t * 9) * 0.3 + 7 * frame_val(BASS, t)
        wheel = (812, 1195 + bob)
        c.save(); c.translate(540, ROAD_Y); c.scale(1.14, 1.14); c.translate(-540, -ROAD_Y)
        for s in SLIMES:
            p = s.draw(c, t, bob)
            s._p = p
        # steering wheel (behind car body top edge)
        c.save(); c.translate(*wheel); c.rotate(-0.5); c.scale(0.35, 1)
        c.arc(0, 0, 50, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*INK); c.set_line_width(9); c.stroke()
        draw_car_body(c, t, bob)
        for s in SLIMES:
            s.arms(c, t, s._p, bob, wheel=wheel)
        c.restore()
        caption(c, t)
        surf.flush()
        ff.stdin.write(bytes(surf.get_data()))
        if f in stills:
            surf.write_to_png(f"still_{f}.png")
    ff.stdin.close(); ff.wait()


if __name__ == "__main__":
    render(OUT, DUR, stills=(45, 200))
