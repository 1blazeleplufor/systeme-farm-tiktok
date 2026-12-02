"""Version papier découpé : conducteur + passagère vus de dos, plans rétro, vitres. Usage: py cut.py sortie.mp4 60"""
import math, random, cairo, sys
import pov as P
import scene as S
from scene import glow, beat_phase, frame_val, INK, W, H

STEP = 12.0  # characters animated "on twos" like real cut-out animation
import os
MOOD = os.environ.get("AMBIANCE", "chill")  # chill | hype
CHILL = MOOD == "chill"


# ---- style de danse selon la musique : calme / chill / dansant / rapide ----
import numpy as _np
_b = _np.asarray(S.BEATS)
BPM = float(60 / _np.median(_np.diff(_b))) if len(_b) > 4 else 120.0
_bpm_n = BPM / 2 if BPM > 140 else BPM
_energie = float(_np.mean(S.BASS))


def _style_auto():
    if os.environ.get("DANSE"):
        return os.environ["DANSE"]
    if not CHILL:
        return "rapide" if _bpm_n >= 128 else "dansant"
    if _bpm_n >= 118 and _energie >= 0.22:
        return "dansant"
    if _bpm_n >= 128:
        return "rapide"
    if _energie < 0.19 and _bpm_n < 120:
        return "calme"
    return "chill"


DANSE = _style_auto()
# nod : force des hochements ; per : temps par balancement ; amp : ampleur du balancement ;
# bras : bras en l'air possibles ; tous_temps : hochement fort à chaque temps ; rebond : épaules qui rebondissent
DS = {"calme": dict(nod=0.35, per=8, amp=0.7, bras=False, tous_temps=False, rebond=0),
      "chill": dict(nod=0.55, per=4, amp=1.0, bras=False, tous_temps=False, rebond=0),
      "dansant": dict(nod=1.0, per=2, amp=1.35, bras=True, tous_temps=False, rebond=10),
      "rapide": dict(nod=1.1, per=4, amp=0.8, bras=False, tous_temps=True, rebond=6)}[DANSE]
print("Danse :", DANSE, f"({BPM:.0f} bpm, énergie {_energie:.2f})", file=sys.stderr)



# ---- look de la vidéo : coupes de cheveux et couleurs (tiré au sort par projet, parfois le look classique) ----
import hashlib, json as _jl
DRV_COLS = {"noir": (0.13, 0.13, 0.15), "marine": (0.1, 0.14, 0.27), "kaki": (0.3, 0.31, 0.21), "bordeaux": (0.38, 0.1, 0.15),
            "gris": (0.44, 0.44, 0.47), "creme": (0.86, 0.82, 0.73), "blanc": (0.93, 0.93, 0.94)}
GRL_COLS = {"rose": (0.97, 0.83, 0.86), "creme": (0.95, 0.9, 0.8), "ciel": (0.74, 0.84, 0.96), "sauge": (0.73, 0.81, 0.68),
            "lilas": (0.83, 0.77, 0.94), "camel": (0.8, 0.62, 0.43), "noir": (0.15, 0.14, 0.17), "rouge": (0.7, 0.12, 0.18)}
SKINS = {"claire": (0.97, 0.82, 0.71), "doree": (0.95, 0.8, 0.63), "mate": (0.86, 0.66, 0.5), "metisse": (0.73, 0.5, 0.34),
         "foncee": (0.47, 0.3, 0.2), "ebene": (0.36, 0.22, 0.15)}
HAIRCOLS = {"brun": (0.16, 0.1, 0.07), "noir": (0.06, 0.045, 0.05), "chatain": (0.32, 0.19, 0.1), "blond": (0.74, 0.58, 0.33),
            "brun_fonce": (0.1, 0.07, 0.05)}
# profils de la passagère : (peaux, coiffures, couleurs de cheveux)
GRL_PROFILS = {
    "maghrebine": (["mate"], ["chignon", "queue", "longs", "boucles"], ["brun", "noir"]),
    "asiatique": (["doree", "claire"], ["carre", "longs", "queue", "chignon"], ["noir"]),
    "metisse": (["metisse"], ["boucles", "afro", "chignon", "queue", "tresses"], ["brun", "noir", "chatain"]),
    "africaine": (["foncee", "ebene"], ["tresses", "afro", "carre", "chignon"], ["noir", "brun"]),
    "europeenne": (["claire"], ["longs", "queue", "carre", "chignon"], ["chatain", "blond", "brun"]),
}
DRV_PROFILS = {
    "maghrebin": (["mate"], ["taper", "buzz", "boucles"], ["brun_fonce", "noir"]),
    "asiatique": (["doree"], ["taper", "buzz"], ["noir"]),
    "metisse": (["metisse"], ["boucles", "buzz", "taper"], ["noir", "brun_fonce"]),
    "africain": (["foncee", "ebene"], ["buzz", "boucles"], ["noir"]),
    "europeen": (["claire"], ["taper", "buzz", "boucles"], ["chatain", "brun_fonce", "blond"]),
}
CLASSIC = dict(drv_profil="maghrebin", drv_skin="mate", drv_hair="taper", drv_col="noir", drv_haircol="brun_fonce",
               grl_profil="maghrebine", grl_skin="mate", grl_hair="chignon", grl_col="rose", grl_haircol="brun")


def _tirer_look():
    if os.environ.get("LOOK"):
        return {**CLASSIC, **_jl.loads(os.environ["LOOK"])}
    seed = os.environ.get("LOOK_SEED", "")
    if not seed:
        return dict(CLASSIC)
    r = random.Random(int(hashlib.md5(seed.encode()).hexdigest()[:8], 16))
    if r.random() < 0.15:
        return dict(CLASSIC)
    gp, dp = r.choice(list(GRL_PROFILS)), r.choice(list(DRV_PROFILS))
    gs, gh, gc = GRL_PROFILS[gp]; ds, dh, dc = DRV_PROFILS[dp]
    return dict(drv_profil=dp, drv_skin=r.choice(ds), drv_hair=r.choice(dh), drv_col=r.choice(list(DRV_COLS)), drv_haircol=r.choice(dc),
                grl_profil=gp, grl_skin=r.choice(gs), grl_hair=r.choice(gh), grl_col=r.choice(list(GRL_COLS)), grl_haircol=r.choice(gc))


LOOK = _tirer_look()
print("Look :", LOOK, file=sys.stderr)


def _lit(col, f, add=0.0):
    return tuple(min(1.0, v * f + add) for v in col)


def anim_index(t, offset):
    _, idx = beat_phase(t)
    return (max(0, idx) // 8 + offset) % 4


def blink(t, seed, period=3.4):
    u = t + seed
    n = math.floor(u / period)
    bt = random.Random(n * 31 + int(seed * 100)).uniform(0.2, period - 0.3)
    return 0 <= (u - n * period) - bt < 0.13


def expression(t, seed, options):
    seg = 2.6
    n = math.floor((t + seed * 3) / seg)
    return options[random.Random(n * 13 + int(seed * 7)).randrange(len(options))]


def gaze(t, seed, targets):
    seg = 1.6
    n = math.floor((t + seed) / seg)
    a = targets[random.Random(n * 7 + int(seed * 10)).randrange(len(targets))]
    b = targets[random.Random((n + 1) * 7 + int(seed * 10)).randrange(len(targets))]
    u = ((t + seed) / seg) - n
    u = 0 if u < 0.75 else (u - 0.75) / 0.25
    u = u * u * (3 - 2 * u)
    return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u



def look(t, who):
    """Tourne la tête vers la vitre de temps en temps (elle à droite, lui plus rarement à gauche)."""
    per, off, amp = {"driver": (7.9, 3.1, -0.10), "girl": (5.6, 1.2, 0.16)}[who]
    u = (t + off) % per
    if u < 0.45:
        v = P.ease(u / 0.45)
    elif u < 1.7:
        v = 1.0
    elif u < 2.25:
        v = 1 - P.ease((u - 1.7) / 0.55)
    else:
        v = 0.0
    return amp * v


def ts_(t):
    return math.floor(t * STEP) / STEP


def piece(c, build, fill, ink=INK, lw=3.5, shadow=True):
    """Paper piece: drop shadow + flat fill + thin outline."""
    if shadow:
        c.save(); c.translate(6, 7); build(); c.set_source_rgba(0, 0, 0, 0.35); c.fill(); c.restore()
    build()
    if isinstance(fill, cairo.Pattern):
        c.set_source(fill)
    else:
        c.set_source_rgb(*fill)
    c.fill_preserve(); c.set_source_rgb(*ink); c.set_line_width(lw); c.stroke()


def circle(c, x, y, r):
    c.new_sub_path(); c.arc(x, y, r, 0, 2 * math.pi)


def limb(c, a, b, col, w):
    for ww, cc in ((w + 7, INK), (w, col)):
        c.move_to(*a); c.line_to(*b); c.set_source_rgb(*cc); c.set_line_width(ww); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()


def mitt(c, x, y, r, col=(0.97, 0.97, 0.97)):
    piece(c, lambda: circle(c, x, y, r), col, lw=3)


class Cut:
    def __init__(self, kind, cx, base, k):
        self.kind, self.cx, self.base, self.k = kind, cx, base, k
        if kind == "driver":
            self.skin, self.coat, self.inner = SKINS[LOOK["drv_skin"]], DRV_COLS[LOOK["drv_col"]], (0.07, 0.07, 0.08)
            self.hair, self.style = HAIRCOLS[LOOK["drv_haircol"]], LOOK["drv_hair"]
        else:
            self.skin, self.coat, self.inner = SKINS[LOOK["grl_skin"]], GRL_COLS[LOOK["grl_col"]], (0.06, 0.06, 0.07)
            self.hair, self.style = HAIRCOLS[LOOK["grl_haircol"]], LOOK["grl_hair"]
        self.hl = _lit(self.hair, 1.5, 0.16)  # mèches plus claires

    def pose(self, t):
        ts = ts_(t)
        lk = look(t, self.kind)
        ph, idx = beat_phase(ts)
        heavy = idx % 2 == 0
        nod = math.exp(-ph * (7 if DS['tous_temps'] else 5)) * (1 if (heavy or DS['tous_temps']) else 0.5) * DS['nod']
        sway = DS['amp'] * math.sin(math.pi * ts * BPM / 60 / DS['per'])
        if self.kind == "girl":
            amp = 1.4 if (not DS['bras'] and anim_index(t, 1) == 0) else 1.0
            return dict(nod=nod, rot=(0.1 * sway + 0.05 * nod) * amp + lk, lean=22 * sway * amp + 40 * lk, ts=ts, t=t)
        return dict(nod=nod, rot=0.05 * sway + 0.07 * nod + lk, lean=8 * sway + 30 * lk, ts=ts, t=t)


    # ---------- cheveux vus de dos ----------
    def _hair_back_driver(self, c, hy, k):
        Hc = self.hair
        piece(c, lambda: circle(c, 0, hy, 120 * k), self.skin)
        c.save(); circle(c, 0, hy, 118 * k); c.clip()
        if self.style == "buzz":  # tondeuse : cheveux ras, la peau se devine
            g = cairo.LinearGradient(0, hy - 120 * k, 0, hy + 118 * k)
            g.add_color_stop_rgba(0, *Hc, 0.92); g.add_color_stop_rgba(0.8, *Hc, 0.85); g.add_color_stop_rgba(0.95, *Hc, 0.25); g.add_color_stop_rgba(1, *Hc, 0.05)
            c.set_source(g); c.paint()
            rr_ = random.Random(4)
            for _ in range(160):
                c.arc(rr_.uniform(-110, 110) * k, hy + rr_.uniform(-115, 75) * k, 1.6 * k, 0, 2 * math.pi)
            c.set_source_rgba(*self.hl, 0.35); c.fill()
        else:  # taper (défaut) ou boucles : nuque dégradée
            g = cairo.LinearGradient(0, hy - 120 * k, 0, hy + 118 * k)
            g.add_color_stop_rgba(0, *Hc, 1); g.add_color_stop_rgba(0.78, *Hc, 1)
            g.add_color_stop_rgba(0.9, *Hc, 0.45); g.add_color_stop_rgba(1, *Hc, 0.05)
            c.set_source(g); c.paint()
            if self.style == "taper":
                for q in range(11):
                    xx = -100 * k + q * 20 * k
                    c.move_to(xx, hy - 105 * k + abs(q - 5) * 5 * k); c.curve_to(xx + 10 * k, hy - 60 * k, xx - 6 * k, hy - 10 * k, xx + 4 * k, hy + 40 * k)
                c.set_source_rgba(*self.hl, 0.55); c.set_line_width(3); c.stroke()
            else:
                rr_ = random.Random(9)
                for _ in range(55):
                    x_, y_ = rr_.uniform(-105, 105) * k, hy + rr_.uniform(-118, 55) * k
                    a_ = rr_.uniform(0, 6)
                    c.arc(x_, y_, 9 * k, a_, a_ + 4.2); c.new_sub_path()
                c.set_source_rgba(*self.hl, 0.6); c.set_line_width(2.6); c.stroke()
        c.restore()
        circle(c, 0, hy, 120 * k); c.set_source_rgb(*INK); c.set_line_width(3.5); c.stroke()
        if self.style == "boucles":  # volume qui dépasse en haut
            for q in range(9):
                a_ = math.pi * (1.12 + q * 0.095)
                cx_, cy_ = 118 * k * math.cos(a_), hy + 118 * k * math.sin(a_)
                c.arc(cx_, cy_, 19 * k, 0, 2 * math.pi); c.set_source_rgb(*Hc); c.fill_preserve()
                c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke()
            for q in range(9):
                a_ = math.pi * (1.12 + q * 0.095)
                c.arc(118 * k * math.cos(a_), hy + 118 * k * math.sin(a_) + 4 * k, 14 * k, 0, 2 * math.pi)
            c.set_source_rgb(*Hc); c.fill()

    def _hair_back_girl(self, c, hy, k, p):
        Hc, hl = self.hair, self.hl
        sw = 5 * k * math.sin(p["ts"] * 5)
        if self.style == "afro":  # grosse touffe ronde
            piece(c, lambda: (c.save(), c.translate(sw * 0.5, hy - 25 * k), c.scale(175 * k, 160 * k), c.new_sub_path(), c.arc(0, 0, 1, 0, 2 * math.pi), c.restore()), Hc)
            rr_ = random.Random(12)
            for _ in range(90):
                a_, r_ = rr_.uniform(0, 6.28), rr_.uniform(0, 1) ** 0.5
                x_, y_ = sw * 0.5 + 160 * k * r_ * math.cos(a_), hy - 25 * k + 145 * k * r_ * math.sin(a_)
                b_ = rr_.uniform(0, 6)
                c.arc(x_, y_, 9 * k, b_, b_ + 3.6); c.new_sub_path()
            c.set_source_rgba(*hl, 0.5); c.set_line_width(2.4); c.stroke()
            return
        if self.style in ("longs", "tresses", "boucles", "carre"):
            bot = {"carre": 85, "boucles": 245}.get(self.style, 275)
            def mass():
                c.move_to(-118 * k, hy - 10 * k)
                c.curve_to(-140 * k, hy + 0.35 * bot * k, -150 * k + sw, hy + 0.7 * bot * k, -138 * k + sw, hy + bot * k)
                for q in range(7):
                    x0 = -138 + q * 46
                    dip = 6 if self.style == "carre" else (34 if self.style == "boucles" else 25)
                    c.curve_to((x0 + 10) * k + sw, hy + (bot + dip) * k, (x0 + 34) * k + sw, hy + (bot + dip) * k, (x0 + 46) * k + sw, hy + bot * k)
                c.curve_to(150 * k + sw, hy + 0.7 * bot * k, 140 * k, hy + 0.35 * bot * k, 118 * k, hy - 10 * k)
                c.close_path()
            piece(c, mass, Hc)
            piece(c, lambda: circle(c, 0, hy, 120 * k), Hc)
            if self.style == "tresses":  # tresses : rangées de petites mailles
                for q in range(12):
                    x0 = -120 + q * 21.8
                    for m in range(17):
                        yy = hy - 105 * k + m * 22 * k
                        if yy > hy + bot * k:
                            break
                        xx = x0 * k * (0.55 + 0.45 * min(1, m / 5)) + sw * min(1, m / 8)
                        c.move_to(xx - 7 * k, yy); c.line_to(xx + 7 * k, yy + 9 * k)
                c.set_source_rgba(*hl, 0.55); c.set_line_width(2.6); c.stroke()
            elif self.style == "boucles":
                rr_ = random.Random(7)
                for _ in range(75):
                    x_, y_, b_ = rr_.uniform(-135, 135) * k + sw, hy + rr_.uniform(-110, bot) * k, rr_.uniform(0, 6)
                    c.arc(x_, y_, 11 * k, b_, b_ + 3.8); c.new_sub_path()
                c.set_source_rgba(*hl, 0.55); c.set_line_width(2.6); c.stroke()
            else:
                for q in range(11):
                    xx = -110 * k + q * 22 * k
                    c.move_to(xx * 0.3, hy - 110 * k); c.curve_to(xx * 0.9, hy - 20 * k, xx * 1.15 + sw, hy + 0.45 * bot * k, xx * 1.15 + sw, hy + (bot - 5) * k)
                c.set_source_rgba(*hl, 0.55); c.set_line_width(3); c.stroke()
            if self.style == "carre":
                for sx in (-1, 1):
                    c.arc(sx * 122 * k, hy + 20 * k + 3 * k * math.sin(p["ts"] * 8 + sx), 11 * k, 0, 2 * math.pi)
                    c.set_source_rgb(1, 0.84, 0.35); c.set_line_width(3.5 * k); c.stroke()
            return
        for sx in (-1, 1):  # créoles
            c.arc(sx * 120 * k, hy + 30 * k + 4 * k * math.sin(p["ts"] * 8 + sx), 13 * k, 0, 2 * math.pi)
            c.set_source_rgb(1, 0.84, 0.35); c.set_line_width(3.5 * k); c.stroke()
        piece(c, lambda: circle(c, 0, hy, 120 * k), self.skin)
        # cheveux tirés vers le haut, nuque visible
        c.save(); circle(c, 0, hy, 118 * k); c.clip()
        c.move_to(-130 * k, hy + 45 * k); c.curve_to(-60 * k, hy + 20 * k, 60 * k, hy + 20 * k, 130 * k, hy + 45 * k); c.line_to(130 * k, hy - 130 * k); c.line_to(-130 * k, hy - 130 * k); c.close_path()
        c.set_source_rgb(*Hc); c.fill()
        for q in range(9):
            xx = -95 * k + q * 24 * k
            c.move_to(xx * 1.1, hy + 30 * k); c.curve_to(xx, hy - 20 * k, xx * 0.4, hy - 80 * k, 0, hy - 118 * k)
        c.set_source_rgba(*hl, 0.6); c.set_line_width(3); c.stroke()
        c.restore()
        circle(c, 0, hy, 120 * k); c.set_source_rgb(*INK); c.set_line_width(3.5); c.stroke()
        if self.style == "queue":  # queue de cheval haute qui retombe dans le dos
            def tail():
                c.move_to(-26 * k, hy - 112 * k)
                c.curve_to(-60 * k + sw, hy - 40 * k, -50 * k + sw * 2, hy + 90 * k, -10 * k + sw * 2.5, hy + 190 * k)
                c.curve_to(8 * k + sw * 2.5, hy + 210 * k, 22 * k + sw * 2.5, hy + 200 * k, 26 * k + sw * 2.5, hy + 180 * k)
                c.curve_to(48 * k + sw * 2, hy + 90 * k, 52 * k + sw, hy - 40 * k, 26 * k, hy - 112 * k)
                c.close_path()
            piece(c, tail, Hc)
            for q in range(4):
                c.move_to((-12 + q * 8) * k, hy - 100 * k); c.curve_to((-30 + q * 14) * k + sw, hy, (-20 + q * 12) * k + sw * 2, hy + 100 * k, (-5 + q * 6) * k + sw * 2.5, hy + 185 * k)
            c.set_source_rgba(*hl, 0.6); c.set_line_width(2.6); c.stroke()
            piece(c, lambda: (c.save(), c.translate(0, hy - 112 * k), c.scale(30 * k, 15 * k), c.new_sub_path(), c.arc(0, 0, 1, 0, 2 * math.pi), c.restore()),
                  _lit(self.coat, 0.8), lw=2.5, shadow=False)
            return
        # chignon haut flou avec mèches (défaut)
        bx, by = sw, hy - 140 * k
        piece(c, lambda: (c.save(), c.translate(bx, by), c.scale(70 * k, 58 * k), c.new_sub_path(), c.arc(0, 0, 1, 0, 2 * math.pi), c.restore()), Hc)
        for q in range(5):
            a0 = q * 1.25
            c.arc(bx + 6 * k * math.cos(a0), by + 4 * k * math.sin(a0), (22 + q * 8) * k, a0, a0 + 2.6)
            c.set_source_rgba(*hl, 0.7); c.set_line_width(3); c.stroke()
        for (dx, dy, ex, ey) in ((-40, -30, -80, -70), (35, -35, 75, -60), (-10, -50, -25, -95)):
            c.move_to(bx + dx * k, by + dy * k); c.curve_to(bx + (dx + ex) / 2 * k, by + (dy + ey) / 2 * k - 10 * k, bx + ex * k, by + ey * k + 15 * k, bx + ex * k + sw, by + ey * k)
            c.set_source_rgb(*Hc); c.set_line_width(3.5); c.stroke()
        for sx in (-1, 1):
            c.move_to(sx * 60 * k, hy + 40 * k); c.curve_to(sx * 70 * k, hy + 70 * k, sx * 55 * k + sw, hy + 95 * k, sx * 65 * k + sw, hy + 120 * k)
            c.set_source_rgb(*Hc); c.set_line_width(3); c.stroke()

    # ---- seen from behind (interior shot) ----
    def body_pts(self, p):
        k, x, b = self.k, self.cx + p["lean"] * 0.4, self.base + (6 + DS["rebond"]) * p["nod"] * self.k
        return [(x - 135 * k, b), (x - 110 * k, b - 230 * k), (x + 110 * k, b - 230 * k), (x + 135 * k, b)]

    def neck(self, p):
        k = self.k
        return self.cx + p["lean"] * 0.6, self.base - 230 * k + (6 + DS["rebond"]) * p["nod"] * k

    def draw_back(self, c, t):
        p = self.pose(t)
        k = self.k
        pts = self.body_pts(p)

        bx0, by0 = pts[0]; bx3 = pts[3][0]
        sx0, sy0 = pts[1]; sx1 = pts[2][0]
        nx, ny = self.neck(p)
        wide = 32 * k  # dropped, oversized shoulders

        def body():
            c.move_to(bx0 - 10 * k, by0)
            c.curve_to(bx0 - 22 * k, by0 - 120 * k, sx0 - wide, sy0 + 60 * k, sx0 - wide * 0.6, sy0 + 12 * k)
            c.curve_to(sx0, sy0 - 6 * k, nx - 60 * k, sy0 - 10 * k, nx, sy0 - 8 * k)
            c.curve_to(nx + 60 * k, sy0 - 10 * k, sx1, sy0 - 6 * k, sx1 + wide * 0.6, sy0 + 12 * k)
            c.curve_to(sx1 + wide, sy0 + 60 * k, bx3 + 22 * k, by0 - 120 * k, bx3 + 10 * k, by0)
            c.close_path()
        g = cairo.LinearGradient(sx0 - wide, 0, sx1 + wide, 0)
        g.add_color_stop_rgb(0, *[v * 0.82 for v in self.coat]); g.add_color_stop_rgb(0.5, *[min(1, v * 1.08) for v in self.coat]); g.add_color_stop_rgb(1, *[v * 0.78 for v in self.coat])
        piece(c, body, g)
        # centre back seam + vent, shoulder seams
        c.move_to(nx, sy0 + 20 * k); c.line_to(nx, self.base); c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(2.5); c.stroke()
        for sx_, sgn in ((sx0, -1), (sx1, 1)):
            c.move_to(sx_ + sgn * 5 * k, sy0 + 5 * k); c.curve_to(sx_ + sgn * 15 * k, sy0 + 60 * k, sx_ + sgn * 10 * k, sy0 + 120 * k, sx_ + sgn * 20 * k, sy0 + 170 * k)
            c.set_source_rgba(0, 0, 0, 0.18); c.set_line_width(2.5); c.stroke()
        # collar at the back of the neck
        def collar():
            c.move_to(nx - 78 * k, sy0 + 4 * k); c.curve_to(nx - 60 * k, sy0 - 34 * k, nx + 60 * k, sy0 - 34 * k, nx + 78 * k, sy0 + 4 * k)
            c.curve_to(nx + 40 * k, sy0 + 22 * k, nx - 40 * k, sy0 + 22 * k, nx - 78 * k, sy0 + 4 * k); c.close_path()
        piece(c, collar, [v * 0.9 for v in self.coat] if self.kind == "girl" else _lit(self.coat, 1.25, 0.05), lw=2.5, shadow=False)
        # head, rotated around the neck
        c.save(); c.translate(nx, ny); c.rotate(p["rot"]); c.translate(0, 14 * k * p["nod"])
        hy = -105 * k
        if self.kind == "driver":
            for sx in (-1, 1):
                piece(c, lambda sx=sx: (c.save(), c.translate(sx * 124 * k, hy + 20 * k), c.rotate(sx * 0.18), c.scale(15 * k, 26 * k),
                                        c.new_sub_path(), c.arc(0, 0, 1, 0, 2 * math.pi), c.restore()), [v * 0.92 for v in self.skin], lw=2.5, shadow=False)
                c.move_to(sx * 118 * k, hy + 2 * k); c.curve_to(sx * 124 * k, hy + 14 * k, sx * 122 * k, hy + 28 * k, sx * 116 * k, hy + 36 * k)
                c.set_source_rgba(0.5, 0.3, 0.2, 0.6); c.set_line_width(2); c.stroke()
            piece(c, lambda: circle(c, 0, hy, 120 * k), self.skin)
            self._hair_back_driver(c, hy, k)
        else:
            self._hair_back_girl(c, hy, k, p)
        c.restore()
        return p

    def arms_back(self, c, t, p):
        k = self.k
        pts = self.body_pts(p)
        shL = (pts[1][0] + 10 * k, pts[1][1] + 30 * k)
        shR = (pts[2][0] - 10 * k, pts[2][1] + 30 * k)
        nod = p["nod"]
        ts = p["ts"]
        nx, ny = self.neck(p)

        def arm2(sh, el, hd, w=26):
            limb(c, sh, el, self.coat, (w + 6) * k); limb(c, el, hd, self.coat, (w + 3) * k)
            mitt(c, hd[0], hd[1], 21 * k, self.skin)

        if self.kind == "driver":
            st = 10 * math.sin(ts * 0.8)
            lift = P.vape_lift(t)
            hl, hr = (72, 1285 + st), (508, 1285 - st)
            mode = anim_index(t, 0)
            if DANSE == "calme" and mode == 3:
                mode = 0  # calme : pas de tambour sur le volant
            if DANSE in ("dansant", "rapide") and mode == 1:
                mode = 2  # pas de tête posée sur la main quand ça bouge : doigt qui bat la mesure
            if lift > 0:
                face = (nx - 120 * k, ny - 80 * k)
                hl = (hl[0] + (face[0] - hl[0]) * lift, hl[1] + (face[1] - hl[1]) * lift)
                mode = -1
            if mode == 3:  # drumming on the wheel with the beat
                _, idx = beat_phase(ts)
                hl = (hl[0], hl[1] - 26 * nod * (idx % 2 == 0))
                hr = (hr[0], hr[1] - 26 * nod * (idx % 2 == 1))
            if mode == 1:  # chill: head resting on the left hand, elbow on the door
                arm2(shL, (shL[0] - 105 * k, shL[1] + 35 * k), (nx - 125 * k, ny - 95 * k))
            elif mode == 2:  # left hand up, finger bouncing on the beat
                arm2(shL, (shL[0] - 70 * k, shL[1] - 50 * k), (shL[0] - 45 * k, shL[1] - 175 * k + 22 * k * nod))
            else:
                limb(c, shL, hl, self.coat, 30 * k); mitt(c, hl[0], hl[1], 22 * k, self.skin)
            limb(c, shR, hr, self.coat, 30 * k); mitt(c, hr[0], hr[1], 22 * k, self.skin)
            # silver watch on the right wrist
            c.save(); c.translate(hr[0] - 20 * k, hr[1] - 14 * k); c.rotate(0.6); P.rrect(c, -10 * k, -6 * k, 20 * k, 12 * k, 3 * k); c.restore()
            c.set_source_rgb(0.82, 0.83, 0.88); c.fill()
            if lift > 0:
                c.save(); c.translate(hl[0] + 6, hl[1] - 30 * k); c.rotate(-0.35)
                P.rrect(c, -9 * k, -42 * k, 18 * k, 50 * k, 7 * k); c.set_source_rgb(0.15, 0.15, 0.2); c.fill_preserve()
                c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
                if P.vape_inhale(t):
                    glow(c, 0, -36 * k, 30 * k, (0.4, 0.9, 1), 0.8)
                c.restore()
        else:
            mode = anim_index(t, 1)
            if DS['bras'] and mode == 0:  # dansant : les deux bras en l'air
                g = math.sin(math.pi * ts * BPM / 60)
                for sh, side in ((shL, -1), (shR, 1)):
                    a1 = -math.pi / 2 + side * (0.55 + 0.25 * g * side)
                    el = (sh[0] + 95 * k * math.cos(a1), sh[1] + 95 * k * math.sin(a1))
                    a2 = a1 - side * (0.6 + 0.3 * g)
                    arm2(sh, el, (el[0] + 85 * k * math.cos(a2), el[1] + 85 * k * math.sin(a2)))
            elif mode == 0:  # chill sway: hands in her lap (hidden), body does the work
                pass
            elif mode == 1:  # filming with her phone
                sh_ = 4 * k * math.sin(ts * 9)
                hd = (shR[0] + 30 * k + sh_, shR[1] - 215 * k + sh_)
                arm2(shR, (shR[0] + 75 * k, shR[1] - 95 * k), hd)
                c.save(); c.translate(hd[0], hd[1] - 40 * k); c.rotate(0.08)
                glow(c, 0, 0, 120 * k, (0.7, 0.85, 1), 0.25)
                P.rrect(c, -30 * k, -55 * k, 60 * k, 110 * k, 10 * k); c.set_source_rgb(0.05, 0.05, 0.07); c.fill()
                P.rrect(c, -25 * k, -49 * k, 50 * k, 98 * k, 7 * k)
                gg = cairo.LinearGradient(0, -49 * k, 0, 49 * k)
                gg.add_color_stop_rgb(0, 0.35, 0.25, 0.7); gg.add_color_stop_rgb(0.6, 0.9, 0.5, 0.6); gg.add_color_stop_rgb(1, 0.15, 0.1, 0.3)
                c.set_source(gg); c.fill()
                c.arc(0, 30 * k, 7 * k, 0, 2 * math.pi); c.set_source_rgb(1, 0.2, 0.25); c.fill()  # recording dot
                c.restore()
                mitt(c, hd[0], hd[1], 21 * k, self.skin)
            elif mode == 2:  # running a hand through her hair
                u = 0.5 + 0.5 * math.sin(ts * 1.6)
                hd = (nx + (20 + 60 * u) * k, ny - (230 - 120 * u) * k)
                arm2(shR, (shR[0] + 95 * k, shR[1] - 90 * k), hd)
            else:  # slow wave, one arm up following the groove
                sw = math.sin(math.pi * ts * BPM / 60 / 4)
                el = (shL[0] - 55 * k, shL[1] - 115 * k)
                arm2(shL, el, (el[0] + 55 * k * sw, el[1] - 110 * k))

    # ---- driver face in the rear-view mirror ----
    def draw_outfit(self, c, x, y, k, p):
        x = x + p["lean"] * 0.25
        top = y + 178 * k

        def torso():
            c.move_to(x - 260 * k, y + 380 * k)
            c.curve_to(x - 262 * k, y + 270 * k, x - 230 * k, top + 8 * k, x - 150 * k, top)
            c.curve_to(x - 100 * k, top - 6 * k, x + 100 * k, top - 6 * k, x + 150 * k, top)
            c.curve_to(x + 230 * k, top + 8 * k, x + 262 * k, y + 270 * k, x + 260 * k, y + 380 * k); c.close_path()
        g = cairo.LinearGradient(x - 260 * k, 0, x + 260 * k, 0)
        g.add_color_stop_rgb(0, *[v * 0.8 for v in self.coat]); g.add_color_stop_rgb(0.5, *[min(1, v * 1.06 + 0.03) for v in self.coat]); g.add_color_stop_rgb(1, *[v * 0.78 for v in self.coat])
        piece(c, torso, g)
        # neck with a soft shadow under the chin
        c.rectangle(x - 46 * k, y + 95 * k, 92 * k, top - y - 70 * k)
        g = cairo.LinearGradient(0, y + 95 * k, 0, top + 20 * k)
        g.add_color_stop_rgb(0, *[v * 0.72 for v in self.skin]); g.add_color_stop_rgb(0.5, *[v * 0.9 for v in self.skin]); g.add_color_stop_rgb(1, *self.skin)
        c.set_source(g); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
        if self.kind == "driver":  # zip-up stand collar wrapping the neck
            def back_col():
                c.move_to(x - 62 * k, top + 4 * k); c.curve_to(x - 60 * k, top - 40 * k, x + 60 * k, top - 40 * k, x + 62 * k, top + 4 * k); c.close_path()
            piece(c, back_col, _lit(self.coat, 1.4, 0.06), lw=2.5, shadow=False)
            c.rectangle(x - 46 * k, top - 34 * k, 92 * k, 40 * k); c.set_source_rgb(*[v * 0.85 for v in self.skin]); c.fill()
            def front_col():
                c.move_to(x - 72 * k, top - 22 * k); c.curve_to(x - 50 * k, top + 6 * k, x + 50 * k, top + 6 * k, x + 72 * k, top - 22 * k)
                c.line_to(x + 80 * k, top + 14 * k); c.curve_to(x + 50 * k, top + 44 * k, x - 50 * k, top + 44 * k, x - 80 * k, top + 14 * k); c.close_path()
            piece(c, front_col, _lit(self.coat, 1.3, 0.05), lw=2.5, shadow=False)
            c.move_to(x, top + 4 * k); c.line_to(x, y + 380 * k); c.set_source_rgb(0.55, 0.55, 0.6); c.set_line_width(4 * k); c.stroke()
            P.rrect(c, x - 7 * k, top + 26 * k, 14 * k, 30 * k, 4 * k); c.set_source_rgb(0.72, 0.72, 0.78); c.fill()
        else:  # pale pink knit: ribbing + crew neck around the base of the neck, necklace on the skin
            c.save(); torso(); c.clip()
            for q in range(-13, 14):
                c.move_to(x + q * 20 * k, top); c.line_to(x + q * 20 * k * 1.08, y + 380 * k)
            c.set_source_rgba(*_lit(self.coat, 0.75), 0.45); c.set_line_width(2.5); c.stroke()
            c.restore()
            c.move_to(x - 42 * k, y + 150 * k); c.curve_to(x - 25 * k, top + 12 * k, x + 25 * k, top + 12 * k, x + 42 * k, y + 150 * k)
            c.set_source_rgb(1, 0.84, 0.35); c.set_line_width(2.5 * k); c.stroke()
            c.arc(x, top + 4 * k, 6 * k, 0, 2 * math.pi); c.set_source_rgb(1, 0.84, 0.35); c.fill()

            def neckband():
                c.move_to(x - 88 * k, top - 4 * k); c.curve_to(x - 55 * k, top + 34 * k, x + 55 * k, top + 34 * k, x + 88 * k, top - 4 * k)
                c.line_to(x + 92 * k, top + 12 * k); c.curve_to(x + 55 * k, top + 52 * k, x - 55 * k, top + 52 * k, x - 92 * k, top + 12 * k); c.close_path()
            piece(c, neckband, _lit(self.coat, 0.95), lw=2.5, shadow=False)

    def draw_face(self, c, t, x, y, k):
        p = self.pose(t)
        ts = p["ts"]
        self.draw_outfit(c, x, y, k, p)
        lg = 0.07 * math.sin(t * 11) if getattr(self, "_expr", "") == "laugh" else 0
        c.save(); c.translate(x + p["lean"] * 0.5, y + 10 * k * p["nod"]); c.rotate(p["rot"] * 0.6 + lg)
        girl = self.kind == "girl"
        if girl:
            sw = 6 * k * math.sin(ts * 4)
            for sx in ((-1, 1) if self.style not in ("longs", "tresses", "boucles") else ()):  # small gold hoops
                c.arc(sx * 150 * k, 62 * k + 4 * k * math.sin(ts * 6 + sx), 17 * k, 0, 2 * math.pi)
                c.set_source_rgb(1, 0.84, 0.35); c.set_line_width(4.5 * k); c.stroke()
            if self.style == "afro":
                piece(c, lambda: (c.save(), c.translate(sw * 0.5, -55 * k), c.scale(225 * k, 205 * k), c.new_sub_path(), c.arc(0, 0, 1, 0, 2 * math.pi), c.restore()), self.hair)
                rr_ = random.Random(13)
                for _ in range(110):
                    a_, r_ = rr_.uniform(0, 6.28), rr_.uniform(0.3, 1) ** 0.5
                    b_ = rr_.uniform(0, 6)
                    c.arc(sw * 0.5 + 210 * k * r_ * math.cos(a_), -55 * k + 190 * k * r_ * math.sin(a_), 10 * k, b_, b_ + 3.6); c.new_sub_path()
                c.set_source_rgba(*self.hl, 0.5); c.set_line_width(2.6); c.stroke()
            elif self.style in ("longs", "tresses", "boucles", "carre"):  # masse derrière la tête
                bot = 110 if self.style == "carre" else 300
                wid = 215 if self.style == "boucles" else 185
                def back_mass():
                    c.move_to(-160 * k, -40 * k); c.curve_to(-175 * k, -230 * k, 175 * k, -230 * k, 160 * k, -40 * k)
                    c.curve_to((wid) * k + sw, 0.3 * bot * k, (wid + 10) * k + sw, 0.73 * bot * k, (wid - 10) * k + sw, bot * k)
                    c.line_to(-(wid - 10) * k + sw, bot * k); c.curve_to(-(wid + 10) * k + sw, 0.73 * bot * k, -wid * k + sw, 0.3 * bot * k, -160 * k, -40 * k); c.close_path()
                piece(c, back_mass, self.hair)
                if self.style == "boucles":
                    for q in range(14):
                        a_ = math.pi * (1.0 + q * 0.072)
                        c.arc(195 * k * math.cos(a_), -40 * k + 190 * k * math.sin(a_), 26 * k, 0, 2 * math.pi); c.set_source_rgb(*self.hair); c.fill()
            elif self.style == "queue":  # queue de cheval qui dépasse sur le côté
                def tail():
                    c.move_to(60 * k, -175 * k)
                    c.curve_to(200 * k + sw, -190 * k, 230 * k + sw * 2, -40 * k, 205 * k + sw * 2, 110 * k)
                    c.curve_to(195 * k + sw * 2, 150 * k, 175 * k + sw * 2, 140 * k, 172 * k + sw * 2, 110 * k)
                    c.curve_to(180 * k + sw, -20 * k, 150 * k, -120 * k, 40 * k, -140 * k); c.close_path()
                piece(c, tail, self.hair)
                for q in range(3):
                    c.move_to((80 + q * 10) * k, -165 * k); c.curve_to((190 + q * 6) * k + sw, -150 * k, (205 - q * 8) * k + sw * 2, -20 * k, (190 - q * 6) * k + sw * 2, 110 * k)
                c.set_source_rgba(*self.hl, 0.6); c.set_line_width(3); c.stroke()
            else:  # chignon haut flou
                piece(c, lambda: (c.save(), c.translate(sw, -185 * k), c.scale(82 * k, 66 * k), c.new_sub_path(), c.arc(0, 0, 1, 0, 2 * math.pi), c.restore()), self.hair)
                for q in range(4):
                    c.arc(sw + 5 * k, -185 * k, (25 + q * 12) * k, q * 1.4, q * 1.4 + 2.4)
                    c.set_source_rgba(*self.hl, 0.7); c.set_line_width(3); c.stroke()
        piece(c, lambda: circle(c, 0, 0, 150 * k), self.skin)
        for sx in (-1, 1):
            g = cairo.RadialGradient(sx * 78 * k, 48 * k, 0, sx * 78 * k, 48 * k, 34 * k)
            g.add_color_stop_rgba(0, 0.95, 0.4, 0.4, 0.35 if girl else 0.22); g.add_color_stop_rgba(1, 0.95, 0.4, 0.4, 0)
            c.set_source(g); c.arc(sx * 78 * k, 48 * k, 34 * k, 0, 2 * math.pi); c.fill()
        if girl:
            def pulled():  # hair pulled back, middle part
                c.move_to(-150 * k, -30 * k); c.curve_to(-150 * k, -200 * k, 150 * k, -200 * k, 150 * k, -30 * k)
                c.curve_to(110 * k, -95 * k, 40 * k, -110 * k, 0, -120 * k); c.curve_to(-40 * k, -110 * k, -110 * k, -95 * k, -150 * k, -30 * k); c.close_path()
            piece(c, pulled, self.hair, shadow=False)
            c.move_to(0, -150 * k); c.line_to(0, -122 * k); c.set_source_rgb(*self.skin); c.set_line_width(4 * k); c.stroke()
            if self.style == "carre":  # carré avec frange droite
                for sx in (-1, 1):
                    def side(sx=sx):
                        c.move_to(sx * 90 * k, -150 * k); c.curve_to(sx * 160 * k, -120 * k, sx * 165 * k, -20 * k, sx * 160 * k + sw, 110 * k)
                        c.line_to(sx * 128 * k + sw, 110 * k); c.curve_to(sx * 135 * k, 20 * k, sx * 130 * k, -60 * k, sx * 100 * k, -95 * k); c.close_path()
                    piece(c, side, self.hair, shadow=False)
                def bangs():
                    c.move_to(-135 * k, -55 * k); c.curve_to(-150 * k, -200 * k, 150 * k, -200 * k, 135 * k, -55 * k)
                    for q in range(9):
                        c.line_to((135 - (q + 0.5) * 30) * k, (-60 if q % 2 else -48) * k)
                    c.close_path()
                piece(c, bangs, self.hair, shadow=False)
                for q in range(10):
                    xx = -120 * k + q * 26 * k
                    c.move_to(xx * 0.5, -170 * k); c.line_to(xx, -60 * k)
                c.set_source_rgba(*self.hl, 0.5); c.set_line_width(2.5); c.stroke()
            elif self.style == "afro":  # racines : ligne du front douce
                c.move_to(-150 * k, -40 * k); c.curve_to(-120 * k, -120 * k, 120 * k, -120 * k, 150 * k, -40 * k)
                c.curve_to(150 * k, -210 * k, -150 * k, -210 * k, -150 * k, -40 * k); c.close_path(); c.set_source_rgb(*self.hair); c.fill()
            elif self.style in ("longs", "tresses", "boucles"):  # mèches qui encadrent le visage et tombent sur les épaules
                for sx in (-1, 1):
                    def lock(sx=sx):
                        c.move_to(sx * 20 * k, -122 * k)
                        c.curve_to(sx * 120 * k, -110 * k, sx * 150 * k, -40 * k, sx * 140 * k + sw, 60 * k)
                        c.curve_to(sx * 135 * k + sw, 160 * k, sx * 160 * k + sw, 240 * k, sx * 150 * k + sw, 300 * k)
                        c.line_to(sx * 185 * k + sw, 300 * k)
                        c.curve_to(sx * 195 * k + sw, 200 * k, sx * 175 * k, 0, sx * 155 * k, -60 * k)
                        c.curve_to(sx * 150 * k, -160 * k, sx * 60 * k, -175 * k, sx * 20 * k, -150 * k); c.close_path()
                    piece(c, lock, self.hair, shadow=False)
                    if self.style == "tresses":
                        for m in range(14):
                            yy = -110 * k + m * 29 * k
                            xx = sx * (150 + min(m, 6) * 3) * k + sw * min(1, m / 4)
                            c.move_to(xx - 9 * k, yy); c.line_to(xx + 9 * k, yy + 12 * k)
                        c.set_source_rgba(*self.hl, 0.6); c.set_line_width(2.6); c.stroke()
                    elif self.style == "boucles":
                        for m in range(10):
                            yy = -100 * k + m * 40 * k
                            c.arc(sx * 160 * k + sw, yy, 13 * k, m, m + 3.6); c.new_sub_path()
                        c.set_source_rgba(*self.hl, 0.6); c.set_line_width(2.6); c.stroke()
                    else:
                        c.move_to(sx * 60 * k, -135 * k); c.curve_to(sx * 150 * k, -80 * k, sx * 150 * k + sw, 120 * k, sx * 168 * k + sw, 290 * k)
                        c.set_source_rgba(*self.hl, 0.55); c.set_line_width(3); c.stroke()
            else:
                for sx in (-1, 1):  # face-framing tendrils
                    c.move_to(sx * 105 * k, -100 * k)
                    c.curve_to(sx * 150 * k + sw, -40 * k, sx * 120 * k - sw, 30 * k, sx * 145 * k + sw, 90 * k)
                    c.set_source_rgb(*self.hair); c.set_line_width(7 * k); c.stroke()
        else:  # low taper with a textured fringe
            def top():
                c.move_to(-145 * k, -40 * k); c.curve_to(-150 * k, -205 * k, 150 * k, -205 * k, 145 * k, -40 * k)
                c.line_to(120 * k, -55 * k)
                pts_ = [(95, -42), (70, -60), (45, -38), (20, -58), (-5, -36), (-30, -56), (-55, -36), (-80, -58), (-105, -40), (-125, -58)]
                for (fx, fy) in pts_:
                    c.line_to(fx * k, fy * k)
                c.close_path()
            if self.style == "buzz":  # ras, ligne nette
                def cap():
                    c.move_to(-147 * k, -30 * k); c.curve_to(-150 * k, -205 * k, 150 * k, -205 * k, 147 * k, -30 * k)
                    c.line_to(128 * k, -38 * k); c.line_to(118 * k, -82 * k); c.curve_to(60 * k, -96 * k, -60 * k, -96 * k, -118 * k, -82 * k)
                    c.line_to(-128 * k, -38 * k); c.close_path()
                c.save(); cap(); c.set_source_rgba(*self.hair, 0.88); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke(); c.restore()
                rr_ = random.Random(3)
                for _ in range(90):
                    c.arc(rr_.uniform(-120, 120) * k, rr_.uniform(-170, -95) * k, 1.6 * k, 0, 2 * math.pi)
                c.set_source_rgba(*self.hl, 0.35); c.fill()
            elif self.style == "boucles":  # boucles serrées sur le dessus, côtés courts
                def cap():
                    c.move_to(-147 * k, -30 * k); c.curve_to(-150 * k, -205 * k, 150 * k, -205 * k, 147 * k, -30 * k)
                    c.line_to(125 * k, -45 * k); c.curve_to(70 * k, -78 * k, -70 * k, -78 * k, -125 * k, -45 * k); c.close_path()
                piece(c, cap, self.hair, shadow=False)
                for q in range(11):
                    a_ = math.pi * (1.06 + q * 0.088)
                    cx_, cy_ = 150 * k * math.cos(a_), -40 * k + 150 * k * math.sin(a_)
                    c.arc(cx_, cy_, 24 * k, 0, 2 * math.pi); c.set_source_rgb(*self.hair); c.fill_preserve()
                    c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke()
                for q in range(11):
                    a_ = math.pi * (1.06 + q * 0.088)
                    c.arc(150 * k * math.cos(a_), -34 * k + 150 * k * math.sin(a_), 19 * k, 0, 2 * math.pi)
                c.set_source_rgb(*self.hair); c.fill()
                rr_ = random.Random(6)
                for _ in range(30):
                    x_, y_, a_ = rr_.uniform(-115, 115) * k, rr_.uniform(-175, -85) * k, rr_.uniform(0, 6)
                    c.arc(x_, y_, 10 * k, a_, a_ + 4); c.new_sub_path()
                c.set_source_rgba(*self.hl, 0.6); c.set_line_width(2.6); c.stroke()
            else:
                piece(c, top, self.hair, shadow=False)
                for q in range(8):
                    xx = -95 * k + q * 27 * k
                    c.move_to(xx, -165 * k); c.curve_to(xx + 12 * k, -130 * k, xx - 6 * k, -95 * k, xx + 6 * k, -60 * k)
                c.set_source_rgba(*self.hl, 0.65); c.set_line_width(3); c.stroke()
        # brows bounce with the beat
        o_b = frame_val(S.ENV, t + 0.06)
        raise_ = 10 * k * o_b + 12 * k * p["nod"]
        for sx in (-1, 1):
            extra = 14 * k if (not girl and sx < 0 and math.sin(t * 0.45) > 0.85) else 0
            if girl:  # soft arched brows
                c.move_to(sx * 74 * k, -72 * k - raise_); c.curve_to(sx * 58 * k, -92 * k - raise_, sx * 32 * k, -92 * k - raise_, sx * 18 * k, -80 * k - raise_)
            else:  # flat, relaxed, one raises sometimes
                c.move_to(sx * 70 * k, -38 * k - raise_ - extra); c.line_to(sx * 15 * k, -41 * k - raise_ * 0.7 - extra * 0.5)
            c.set_source_rgb(*INK); c.set_line_width((4.5 if girl else 9) * k); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        seed = 0.0 if not girl else 1.37
        if girl:
            ex_ = expression(t, seed, ["smile", "sing", "laugh", "look", "smile", "vibe", "sing"])
        else:
            ex_ = expression(t, seed, ["chill", "smile", "smile", "laugh", "sing", "look", "chill"])
        self._expr = ex_
        if ex_ == "look":  # they look at each other in the mirror
            gx, gy = (-1, 0.1) if girl else (1, 0.05)
        elif girl:
            gx, gy = gaze(t, seed, [(0, 0), (-1, 0.1), (0.5, -0.4), (0, 0.3)])
        else:
            gx, gy = gaze(t, seed, [(0.3, -0.5), (0.3, -0.5), (0, 0), (-0.6, -0.3)])
        o_now = frame_val(S.ENV, t + 0.06)
        happy = ex_ in ("laugh",) or (ex_ == "smile" and o_now < 0.3 and (t * 0.5 + seed) % 1 < 0.35)
        closed = P.vape_inhale(t) or blink(t, seed) or ex_ == "vibe" or (ex_ == "sing" and o_now > 0.7)
        lidcut = {"chill": 0.42, "sing": 0.2}.get(ex_, 0.05)
        for sx in (-1, 1):
            ex = sx * 40 * k
            if happy:  # ^ ^ smiling eyes
                c.move_to(ex - 30 * k, 8 * k); c.curve_to(ex - 15 * k, -18 * k, ex + 15 * k, -18 * k, ex + 30 * k, 8 * k)
                c.set_source_rgb(*INK); c.set_line_width(7 * k); c.stroke()
                continue
            if closed:
                c.move_to(ex - 32 * k, 2 * k); c.curve_to(ex - 10 * k, 14 * k, ex + 10 * k, 14 * k, ex + 32 * k, 2 * k)
                c.set_source_rgb(*INK); c.set_line_width(6 * k); c.stroke()
                continue
            piece(c, lambda ex=ex: (c.save(), c.translate(ex, 0), c.scale(37 * k, 45 * k), c.new_sub_path(),
                                     c.arc(0, 0, 1, 0, 2 * math.pi), c.restore()), (1, 1, 1), lw=3, shadow=False)
            circle(c, ex + gx * 16 * k, 5 * k + gy * 18 * k, 10 * k); c.set_source_rgb(*INK); c.fill()
            circle(c, ex + gx * 16 * k + 3 * k, gy * 18 * k, 3 * k); c.set_source_rgb(1, 1, 1); c.fill()
            if lidcut > 0.06:  # relaxed heavy eyelids
                c.save(); c.translate(ex, 0); c.scale(37 * k, 45 * k); c.arc(0, 0, 1.02, 0, 2 * math.pi); c.restore()
                c.save(); c.clip()
                c.rectangle(ex - 40 * k, -50 * k, 80 * k, 90 * k * lidcut + 4 * k); c.set_source_rgb(*self.skin); c.fill()
                c.restore()
                c.move_to(ex - 37 * k, -45 * k + 90 * k * lidcut); c.line_to(ex + 37 * k, -45 * k + 90 * k * lidcut)
                c.set_source_rgb(*INK); c.set_line_width(5 * k); c.stroke()
            if girl:  # two small lashes at the outer corner
                for q in (0, 1):
                    c.move_to(sx * (62 + q * 10) * k, -28 * k + q * 12 * k); c.line_to(sx * (78 + q * 12) * k, -38 * k + q * 12 * k)
                c.set_source_rgb(*INK); c.set_line_width(4 * k); c.stroke()
        # lip-sync mouth
        o = max(0.0, min(1.0, frame_val(S.ENV, t + (0.03 if girl else 0.06)) * (0.85 if girl else 1)))
        c.save(); c.translate(0, 85 * k)
        ex_ = getattr(self, "_expr", "smile")
        if ex_ == "laugh":
            o = max(o, 0.55 + 0.25 * abs(math.sin(t * 9)))
        if o < 0.08:
            curve = {"chill": 6, "sing": 4}.get(ex_, 18) * k  # smile by default
            c.move_to(-42 * k, -4 * k); c.curve_to(-20 * k, curve, 20 * k, curve, 42 * k, -4 * k)
            c.set_source_rgb(*((0.8, 0.15, 0.3) if girl else INK)); c.set_line_width((9 if girl else 6) * k); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        else:
            wdt, hgt = (40 + 14 * o) * k, (8 + 52 * o) * k

            def mouth():
                c.move_to(-wdt, -6 * k); c.line_to(wdt, -6 * k); c.curve_to(wdt, hgt, -wdt, hgt, -wdt, -6 * k); c.close_path()
            piece(c, mouth, (0.35, 0.05, 0.1), ink=((0.8, 0.15, 0.3) if girl else INK), lw=(6 * k if girl else 3), shadow=False)
            c.rectangle(-wdt + 6 * k, -4 * k, 2 * wdt - 12 * k, 12 * k); c.set_source_rgb(1, 1, 1); c.fill()
        c.restore()
        c.restore()


DRV = Cut("driver", 270, 1400, 1.0)
GRL = Cut("girl", 800, 1440, 0.95)


def vape_clouds_cut(c, t):
    u = P._vk(t)
    if u is None or u < 1.5:
        return
    nx, ny = DRV.neck(DRV.pose(t))
    ox, oy = nx, ny - 240
    rnd2 = random.Random(int(min(P.VAPES, key=lambda v: abs(t - v)) * 10))
    for i in range(16):
        age = u - (1.5 + i * 0.07)
        if age < 0:
            continue
        life = age / 2.4
        if life > 1:
            continue
        x = ox + rnd2.uniform(-1, 1) * 170 * life + 50 * math.sin(age * 1.5 + i)
        y = oy - 360 * life ** 0.8
        r = 40 + 130 * life
        a = 0.5 * (1 - life) ** 1.3
        g = cairo.RadialGradient(x, y, 0, x, y, r)
        g.add_color_stop_rgba(0, 0.96, 0.95, 1, a); g.add_color_stop_rgba(1, 0.9, 0.85, 1, 0)
        c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()


P.DRIVER.draw = lambda c, t, bob: DRV.draw_back(c, t)
P.PASS.draw = lambda c, t, bob: GRL.draw_back(c, t)
P.DRIVER.arms = lambda c, t, p, bob, wheel=None: DRV.arms_back(c, t, p)
P.PASS.arms = lambda c, t, p, bob, wheel=None: GRL.arms_back(c, t, p)
P.vape_clouds = lambda c, t, sl, p, bob: vape_clouds_cut(c, t)
shot_interior_cut = P.shot_interior


def shot_mirror(c, t):
    """Looking up at the rear-view mirror: the driver raps in it."""
    c.save(); c.translate(0, 350)
    P.draw_outside_forward(c, t)
    c.restore()
    # headliner
    c.rectangle(0, 0, W, 420); c.set_source(P.leather(c, 0, 0, 0, 420, (0.1, 0.09, 0.12))); c.fill()
    P.amb_strip(c, [(40, 330), (540, 270), (1040, 330)], t, 6)
    sw = 0.02 * math.sin(t * 2.1) + 0.012 * frame_val(S.BASS, t)
    c.save(); c.translate(540, 470); c.rotate(sw)
    c.move_to(0, -60); c.line_to(0, 60); c.set_source_rgb(*INK); c.set_line_width(30); c.stroke()
    mx, my, mw, mh = -470, 60, 940, 560
    P.rrect(c, mx - 22, my - 22, mw + 44, mh + 44, 120); c.set_source_rgb(0.06, 0.05, 0.08); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.save(); P.rrect(c, mx, my, mw, mh, 100); c.clip()
    # reflection: interior + rear window with city streaks behind
    g = P.leather(c, 0, my, 0, my + mh, (0.12, 0.09, 0.16)); c.set_source(g); c.paint()
    if getattr(RT, "JOUR", False):  # lunette arrière de jour : ciel clair, façades qui défilent
        g2 = cairo.LinearGradient(0, my + 40, 0, my + 270); g2.add_color_stop_rgb(0, 0.55, 0.72, 0.88); g2.add_color_stop_rgb(1, 0.85, 0.82, 0.75)
        c.rectangle(mx + 120, my + 40, mw - 240, 230); c.set_source(g2); c.fill()
        c.save(); c.rectangle(mx + 120, my + 40, mw - 240, 230); c.clip()
        for i in range(9):
            x = mx + 120 + ((i * 131 + t * 300) % (mw - 120)) - 60
            hh = 60 + (i * 37) % 110
            c.rectangle(x, my + 270 - hh, 70 + (i * 23) % 50, hh); c.set_source_rgb(*[(0.95, 0.93, 0.88), (0.9, 0.82, 0.68), (0.86, 0.7, 0.52)][i % 3]); c.fill()
        c.restore()
    else:
        c.rectangle(mx + 120, my + 40, mw - 240, 230); c.set_source_rgb(0.08, 0.05, 0.18); c.fill()
        for i in range(14):
            x = mx + 120 + ((i * 83 + t * 420) % (mw - 240))
            glow(c, x, my + 120 + (i * 29) % 120, 26, S.WARM[i % 4], 0.8)
    P.amb_strip(c, [(mx + 40, my + 300), (mx + mw - 40, my + 290)], t, 5)
    DRV.draw_face(c, t, -215, my + 270, 0.86)
    GRL.draw_face(c, t, 215, my + 285, 0.84)
    c.move_to(mx + 60, my); c.line_to(mx + 200, my); c.line_to(mx + 40, my + mh); c.line_to(mx - 100, my + mh); c.close_path()
    c.set_source_rgba(1, 1, 1, 0.06); c.fill()
    c.restore()
    c.restore()
    # dashboard edge at the bottom
    c.move_to(0, 1560); c.curve_to(300, 1500, 780, 1500, W, 1560); c.line_to(W, H); c.line_to(0, H); c.close_path()
    c.set_source(P.leather(c, 0, 1500, 0, H, (0.1, 0.08, 0.12))); c.fill()
    P.amb_strip(c, [(20, 1590), (540, 1540), (1060, 1590)], t, 6)


# ---- shot list: change every 16 beats ----
import importlib
RT = importlib.import_module(S.VILLE)
import window_shot

LIGHTS = getattr(RT, "LIGHTS", [(1, 0.8, 0.5), (0.6, 0.8, 1)])


def _bump(u):
    return math.sin(math.pi * u) ** 2 if 0 <= u <= 1 else 0.0


def _band(c, cx, wid, col, a):
    c.save(); c.translate(cx, H / 2); c.transform(cairo.Matrix(1, 0, -0.32, 1, 0, 0))
    g = cairo.LinearGradient(-wid, 0, wid, 0)
    g.add_color_stop_rgba(0, *col, 0); g.add_color_stop_rgba(0.5, *col, a); g.add_color_stop_rgba(1, *col, 0)
    c.rectangle(-wid, -H / 2 - 200, 2 * wid, H + 400); c.set_source(g); c.fill(); c.restore()


def cabin_light(c, t, k=1.0, windshield=True):
    """Lampadaires et phares qui glissent sur sièges, tableau de bord et visages : relie l'intérieur à la ville."""
    c.save()
    if windshield:  # on n'éclaire pas la vitre : seulement l'habitacle
        c.rectangle(0, 0, W, H)
        c.move_to(120, 300); c.curve_to(400, 250, 680, 250, 960, 300); c.line_to(1080, 1020); c.line_to(0, 1020); c.close_path()
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.clip(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
    c.set_operator(cairo.OPERATOR_ADD)
    if getattr(RT, "JOUR", False):  # plein jour : habitacle baigné de soleil, ombres des palmiers/immeubles qui passent
        c.set_source_rgba(1, 0.9, 0.72, 0.11 * k); c.paint()
        u = (t % 3.4) / 3.4
        _band(c, W + 400 - u * (W + 800), 330, (1, 0.9, 0.7), 0.16 * k)
        c.set_operator(cairo.OPERATOR_OVER)
        T3 = 1.9
        u3 = (t % T3) / 0.5
        if u3 <= 1:
            _band(c, -300 + u3 * (W + 600), 120, (0, 0, 0), 0.10 * k * _bump(u3))
        c.restore()
        return
    T = 2.6
    n = math.floor(t / T)
    u = (t - n * T) / 1.0
    if u <= 1:  # lampadaire : balayage gauche -> droite
        _band(c, -350 + u * (W + 700), 240, LIGHTS[n % len(LIGHTS)], 0.22 * k * _bump(u))
    T2 = 4.7
    n2 = math.floor((t + 1.3) / T2)
    u2 = ((t + 1.3) - n2 * T2) / 0.8
    if u2 <= 1:  # phares d'une voiture en face : balayage droite -> gauche, blanc froid
        _band(c, W + 350 - u2 * (W + 700), 200, (0.85, 0.93, 1), 0.28 * k * _bump(u2))
    c.restore()


def shot_interior_lit(c, t):
    shot_interior_cut(c, t); cabin_light(c, t, 1.0, True)


def shot_mirror_lit(c, t):
    shot_mirror(c, t); cabin_light(c, t, 0.55, False)



def _win(scene, mirrored):
    def f(c, t):
        P._SCENE = scene
        (P.shot_side_left if mirrored else P.shot_side)(c, t)
    return f


base = ["I", "S", "M", "L"]
DURB = {"I": 12, "S": 16, "L": 16, "M": 12}  # durée des plans en temps : intérieur court, vitres longues
cuts, _b = [], 0
for _i in range(200):
    _b += 16 if _i == 0 else DURB[base[_i % len(base)]]
    if _b >= len(S.BEATS) - 8:
        break
    cuts.append(S.BEATS[_b])
SEQ, nwin = [], 0
P.SHOTS = {"I": shot_interior_lit, "M": shot_mirror_lit}
for i in range(len(cuts) + 1):
    kind = base[i % len(base)]
    if kind in ("S", "L"):
        key = f"{kind}{nwin}"
        P.SHOTS[key] = _win(RT.ORDER[nwin % len(RT.ORDER)], kind == "L")
        nwin += 1
        SEQ.append(key)
    else:
        SEQ.append(kind)
dirs = {("I", "S"): 1, ("S", "M"): -1, ("M", "L"): -1, ("L", "I"): 1, ("I", "L"): -1, ("L", "M"): 1, ("M", "I"): 1}
P.cuts, P.SEQ = cuts, SEQ
P.DIRS = [dirs.get((SEQ[i][0], SEQ[i + 1][0]), 1) for i in range(len(cuts))]
starts = [0.0] + list(cuts)
P.VAPES[:] = [starts[i] + (1.6 if i == 0 else 1.2) for i in range(len(SEQ)) if SEQ[i] == "I"][:3]
print("Plans :", " ".join(SEQ), file=sys.stderr)
import sys
P.STILLS = set(int(x) for x in sys.argv[3].split(",")) if len(sys.argv) > 3 else set()

import json as _json
try:
    _json.dump({"danse": DANSE, "bpm": round(BPM), "look": LOOK, "seq": SEQ, "cuts": [float(x) for x in cuts], "vapes": [float(v) for v in P.VAPES],
                "decors": [RT.ORDER[i % len(RT.ORDER)] for i in range(sum(1 for q in SEQ if q[0] in "SL"))]},
               open("plan.json", "w"), indent=1)
except Exception as _e:
    print("plan.json non ecrit:", _e, file=sys.stderr)

if __name__ == "__main__":
    P.render()
