"""Plan vitre « classe » : perspective, flou de profondeur, bokeh, pluie fine, reflets, porte premium."""
import cairo, math, random
import scene as S
import pov as P
from scene import glow, frame_val, W, H, INK

AMB1, AMB2 = P.AMB1, P.AMB2
_rain = random.Random(5)
DROPS = [(_rain.uniform(0, 1), _rain.uniform(0, 1), _rain.uniform(4, 11), _rain.uniform(0.3, 1.6)) for _ in range(70)]
BOKEH = [(_rain.uniform(0, 1), _rain.uniform(0.15, 0.85), _rain.uniform(18, 55), _rain.choice(S.WARM + [AMB1, AMB2]), _rain.uniform(0.6, 1.4)) for _ in range(26)]
LOW = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2)

# window outline (right-hand rear door, seen at a slight angle)
WIN = [(120, 470), (900, 360), (1010, 420), (1010, 1130), (100, 1190)]


def win_path(c):
    pts = WIN
    n = len(pts)
    r = 46
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        d1 = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); d2 = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
        a = (p1[0] + (p0[0] - p1[0]) * r / d1, p1[1] + (p0[1] - p1[1]) * r / d1)
        b = (p1[0] + (p2[0] - p1[0]) * r / d2, p1[1] + (p2[1] - p1[1]) * r / d2)
        if i == 0:
            c.move_to(*a)
        else:
            c.line_to(*a)
        c.curve_to(*p1, *p1, *b)
    c.close_path()


def leather(y0, y1, base=(0.11, 0.08, 0.13)):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *[min(1, v * 1.7) for v in base]); g.add_color_stop_rgb(1, *[v * 0.45 for v in base])
    return g


def shot_side_classy(c, t, mirrored=False):
    side = -1
    # --- outside, rendered at half resolution => soft depth of field ---
    lc = cairo.Context(LOW)
    lc.set_source_rgb(0, 0, 0); lc.paint()
    lc.scale(0.5, 0.5)
    lc.translate(0, 60)
    P.shot_window(lc, t, side)
    LOW.flush()
    # interior base
    c.set_source(leather(0, H, (0.09, 0.07, 0.11))); c.paint()
    c.save(); win_path(c); c.clip()
    c.save(); c.scale(2, 2); c.set_source_surface(LOW, 0, 0); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.paint(); c.restore()
    jour = getattr(P, "JOUR", False)
    # bokeh of city lights drifting past (la nuit seulement)
    for (u, v, r, col, sp) in ([] if jour else BOKEH):
        x = ((u * 1400 + t * 260 * sp) % 1400) - 150
        y = 360 + v * 800
        g = cairo.RadialGradient(x, y, r * 0.6, x, y, r)
        g.add_color_stop_rgba(0, *col, 0.22); g.add_color_stop_rgba(0.85, *col, 0.3); g.add_color_stop_rgba(1, *col, 0)
        c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    # glass tint + gradient
    g = cairo.LinearGradient(0, 360, 0, 1190)
    if jour:  # vitre teintée légère + reflet du soleil
        g.add_color_stop_rgba(0, 0.1, 0.15, 0.2, 0.18); g.add_color_stop_rgba(0.5, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.1, 0.12, 0.15, 0.2)
    else:
        g.add_color_stop_rgba(0, 0.05, 0.0, 0.12, 0.35); g.add_color_stop_rgba(0.5, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.1, 0.0, 0.15, 0.35)
    c.set_source(g); c.paint()
    # fine rain: drops sliding backwards with the speed
    for (u, v, r, sp) in ([] if jour else DROPS):
        x = ((u * 1100 + t * 90 * sp) % 1100) - 20
        y = 380 + v * 780 + 6 * math.sin(t * 2 + u * 10)
        c.move_to(x - r * 5 * sp, y + 1); c.line_to(x, y)
        c.set_source_rgba(1, 1, 1, 0.08); c.set_line_width(r * 0.6); c.stroke()
        c.save(); c.translate(x, y); c.scale(1, 0.85)
        c.arc(0, 0, r, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(0.6, 0.6, 0.8, 0.18); c.fill()
        c.arc(x - r * 0.3, y - r * 0.35, r * 0.3, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.55); c.fill()
    # reflections of the cabin on the glass: ambient strip + dashboard glow + sheen
    bass = frame_val(S.BASS, t)
    c.move_to(140, 1080); c.curve_to(400, 1060, 700, 1050, 1000, 1030)
    c.set_source_rgba(*AMB1, 0.18 + 0.12 * bass); c.set_line_width(6); c.stroke()
    glow(c, 200, 1150, 380, (0.5, 0.3, 1), 0.12)
    for k, (x0, w0, a) in enumerate(((250, 140, 0.07), (520, 60, 0.05), (760, 220, 0.04))):
        c.move_to(x0, 340); c.line_to(x0 + w0, 340); c.line_to(x0 + w0 - 260, 1200); c.line_to(x0 - 260, 1200); c.close_path()
        c.set_source_rgba(1, 1, 1, a); c.fill()
    c.restore()
    # --- window seals: black rubber + thin chrome ---
    win_path(c); c.set_source_rgb(0.02, 0.02, 0.03); c.set_line_width(30); c.stroke()
    win_path(c); c.set_source_rgb(0.75, 0.76, 0.82); c.set_line_width(5); c.stroke()
    # headliner + grab handle + ambient line
    c.move_to(0, 0); c.line_to(W, 0); c.line_to(W, 330); c.line_to(900, 330); c.line_to(100, 440); c.line_to(0, 450); c.close_path()
    c.set_source(leather(0, 450, (0.12, 0.11, 0.14))); c.fill()
    P.amb_strip(c, [(40, 300), (560, 235), (1060, 210)], t, 5)
    P.rrect(c, 430, 345, 230, 34, 17); c.set_source_rgb(0.05, 0.04, 0.07); c.fill()
    # --- door panel ---
    c.move_to(0, 1205); c.line_to(100, 1200); c.line_to(1010, 1140); c.line_to(W, 1140); c.line_to(W, H); c.line_to(0, H); c.close_path()
    c.set_source(leather(1140, H, (0.13, 0.09, 0.14))); c.fill()
    # brushed aluminium trim band
    c.move_to(0, 1260); c.line_to(W, 1205); c.line_to(W, 1255); c.line_to(0, 1310); c.close_path()
    g = cairo.LinearGradient(0, 0, W, 0)
    for k in range(9):
        v = 0.55 + 0.2 * ((k % 2) * 2 - 1) * 0.5
        g.add_color_stop_rgb(k / 8, v, v, v + 0.05)
    c.set_source(g); c.fill()
    c.move_to(0, 1262); c.line_to(W, 1207); c.set_source_rgba(1, 1, 1, 0.6); c.set_line_width(2); c.stroke()
    # ambient strip under the trim, glowing on the leather
    P.amb_strip(c, [(0, 1330), (W, 1275)], t, 7)
    g = cairo.LinearGradient(0, 1280, 0, 1460)
    g.add_color_stop_rgba(0, *AMB1, 0.12 + 0.1 * bass); g.add_color_stop_rgba(1, *AMB1, 0)
    c.move_to(0, 1330); c.line_to(W, 1275); c.line_to(W, 1460); c.line_to(0, 1460); c.close_path(); c.set_source(g); c.fill()
    # quilted leather insert with stitching
    P.rrect(c, 90, 1390, 900, 260, 40); c.set_source(leather(1390, 1650, (0.16, 0.1, 0.15))); c.fill()
    c.save(); P.rrect(c, 90, 1390, 900, 260, 40); c.clip()
    for i in range(-3, 14):
        c.move_to(90 + i * 80, 1390); c.line_to(90 + i * 80 + 260, 1650)
        c.move_to(90 + i * 80 + 260, 1390); c.line_to(90 + i * 80, 1650)
    c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(3); c.stroke()
    c.restore()
    P.rrect(c, 104, 1404, 872, 232, 32); c.set_dash([10, 8]); c.set_source_rgba(0.95, 0.85, 0.75, 0.55); c.set_line_width(2.5); c.stroke(); c.set_dash([])
    # chrome handle
    P.rrect(c, 640, 1330, 280, 46, 23)
    g = cairo.LinearGradient(0, 1330, 0, 1376); g.add_color_stop_rgb(0, 0.95, 0.95, 1); g.add_color_stop_rgb(0.5, 0.55, 0.55, 0.62); g.add_color_stop_rgb(1, 0.85, 0.85, 0.9)
    c.set_source(g); c.fill()
    # speaker with glowing ring that pulses
    sx, sy = 300, 1760
    glow(c, sx, sy, 190, AMB2, 0.15 + 0.25 * bass)
    c.arc(sx, sy, 125, 0, 2 * math.pi); c.set_source_rgb(0.62, 0.63, 0.68); c.fill()
    c.arc(sx, sy, 112, 0, 2 * math.pi); c.set_source_rgb(0.08, 0.08, 0.1); c.fill()
    pump = 1 + 0.05 * bass
    for r in range(1, 8):
        n = r * 9
        for k in range(n):
            a = k * 2 * math.pi / n
            c.arc(sx + r * 14 * pump * math.cos(a), sy + r * 14 * pump * math.sin(a), 2.6, 0, 2 * math.pi)
    c.set_source_rgb(0.5, 0.5, 0.56); c.fill()
    c.arc(sx, sy, 118, 0, 2 * math.pi); c.set_source_rgba(*AMB2, 0.6 + 0.4 * bass); c.set_line_width(4); c.stroke()
    # window switches with lit icons
    P.rrect(c, 640, 1700, 300, 110, 26); c.set_source_rgb(0.05, 0.05, 0.07); c.fill()
    for k in range(4):
        P.rrect(c, 660 + k * 70, 1720, 52, 70, 12); c.set_source_rgb(0.16, 0.16, 0.2); c.fill()
        c.move_to(686 + k * 70, 1740); c.line_to(676 + k * 70, 1756); c.line_to(696 + k * 70, 1756); c.close_path()
        c.set_source_rgba(1, 1, 1, 0.75); c.fill()
    # B-pillar + front headrest in the foreground (depth)
    c.move_to(0, 300); c.line_to(95, 300); c.line_to(85, 1210); c.line_to(0, 1215); c.close_path()
    c.set_source(leather(300, 1215, (0.08, 0.07, 0.1))); c.fill()
    P.rrect(c, -120, 520, 260, 330, 90); c.set_source(leather(520, 850, (0.15, 0.11, 0.15))); c.fill()
    c.move_to(110, 560); c.curve_to(135, 640, 135, 740, 110, 820); c.set_source_rgba(1, 1, 1, 0.07); c.set_line_width(8); c.stroke()
    for xx in (-40, 40):
        c.rectangle(xx - 8, 850, 16, 120); c.set_source_rgb(0.6, 0.6, 0.65); c.fill()


P.shot_side = shot_side_classy
