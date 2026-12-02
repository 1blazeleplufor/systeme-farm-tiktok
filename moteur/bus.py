"""Scénario « bus de nuit » : il rentre tard du taff, assis contre la vitre, écouteurs.
Autour de lui tout va en accéléré (passagers qui montent/descendent, lumières de la ville) ; lui ne bouge pas.

Même entrées/sorties que parking.py :  python bus.py video.mp4 <durée> [--still t1,t2] [--plan]
"""
import cairo, json, math, os, random, subprocess, sys
import numpy as np
import parking as K          # personnages, outils de dessin, données audio, titre
from parking import (W, H, FPS, DUR, OUT, INK, piece, limb, ell, rrect, circle, glow, lit, ease, fv, beat_phase,
                     SKINS, HAIRCOLS, FITS, PANTS, caption, BEATS, ENV, BASS)

TL = 3.2            # facteur d'accéléré du monde autour de lui
rr = random.Random(int(K.hashlib.md5(K.SEED.encode()).hexdigest()[:8], 16) + 77)

# ------------------------------------------------------------------ le héros
HERO = dict(role="listener", x=0, y=0, s=1.0, fit=FITS["noir"], hair=K.LOOK.get("hair", rr.choice(["taper", "buzz", "boucles", "hood"])),
            skin=SKINS[K.LOOK.get("skin", rr.choice(["mate", "metisse", "foncee", "claire"]))], hc=HAIRCOLS["noir"], pants=PANTS["gris"],
            shoes=(0.15, 0.15, 0.18), seed=4.2, turn=-0.25, vest=True, head_lean=-0.16)

# ------------------------------------------------------------------ géométrie de l'intérieur (m)
XW = 1.25                      # demi-largeur
YC = 2.25                      # plafond
ROWS = [2.5 + 0.95 * k for k in range(8)]
SEATX = {"LW": -0.92, "LA": -0.48, "RA": 0.48, "RW": 0.92}
HERO_SEAT = (ROWS[0], "LW")

CAM = dict(cx=0.0, cy=1.45, cz=0.0, F=820.0, Y0=900.0)


def proj(x, y, z):
    d = max(0.15, z - CAM["cz"])
    return W / 2 + (x - CAM["cx"]) * CAM["F"] / d, CAM["Y0"] - (y - CAM["cy"]) * CAM["F"] / d


def quad(c, pts):
    c.move_to(*pts[0])
    for q in pts[1:]:
        c.line_to(*q)
    c.close_path()


def unit_scale(z):
    """Personnage dessiné en unités (640 = 1,75 m) -> pixels à la profondeur z."""
    return CAM["F"] / max(0.15, z - CAM["cz"]) * 1.75 / 640


# ------------------------------------------------------------------ passagers en accéléré
def make_slots():
    slots = []
    for k, z in enumerate(ROWS):
        for key, x in SEATX.items():
            if (z, key) == HERO_SEAT:
                continue
            slots.append(dict(kind="assis", x=x, z=z + 0.05, per=rr.uniform(1.4, 2.8), off=rr.uniform(0, 9), p_on=0.9 if k < 2 else 0.62 if k < 4 else 0.5))
    for z in (3.35, 4.7, 6.1, 7.4):
        slots.append(dict(kind="debout", x=rr.uniform(-0.12, 0.15), z=z, per=rr.uniform(0.9, 1.8), off=rr.uniform(0, 9), p_on=0.7))
    return slots


SLOTS = make_slots()
ROLES_ASSIS = ["phone", "phone", "talker", "leaner", "leaner2", "laugher"]
ROLES_DEBOUT = ["phone", "talker", "leaner", "leaner3"]


def occupant(sl, i, tt):
    n = math.floor((tt + sl["off"]) / sl["per"])
    u = ((tt + sl["off"]) / sl["per"]) - n
    r = random.Random(n * 977 + i * 31)
    if r.random() > sl["p_on"]:
        return None, 0, 0
    a = ease(u / 0.14) * ease((1 - u) / 0.14)
    slide = (1 - ease(u / 0.14)) * 0.5 - (1 - ease((1 - u) / 0.14)) * 0.5     # entre/sort par l'allée
    p = dict(role=r.choice(ROLES_ASSIS if sl["kind"] == "assis" else ROLES_DEBOUT), x=0, y=0, s=1.0,
             fit=r.choice(list(FITS.values())), hair=r.choice(["buzz", "taper", "boucles", "afro", "tresses", "cap", "hood"]),
             skin=r.choice(list(SKINS.values())), hc=r.choice(list(HAIRCOLS.values())), pants=r.choice(list(PANTS.values())),
             shoes=(0.9, 0.9, 0.92) if r.random() < 0.5 else (0.12, 0.12, 0.15), seed=r.uniform(0, 9), turn=r.uniform(-0.6, 0.6))
    return p, a, slide


def draw_person_at(c, p, x, z, tt, seated, alpha=1.0, shade=0.92, ghost=False):
    fx, fy = proj(x, 0.0, z)
    k = unit_scale(z)
    c.save()
    c.push_group()
    c.translate(fx, fy); c.scale(k, k)
    if seated:
        c.save(); c.translate(0, 95)
        c.rectangle(-400, -1200, 800, 1200 - 248); c.clip()          # on ne garde que le haut du corps
        K.person(c, p, tt, shade)
        c.restore()
        pants = lit(p["pants"], shade)
        for sx in (-1, 1):                                                       # jambes assises (cuisses vers nous, tibias)
            K.limb(c, (sx * 36, -168), (sx * 44, -120), pants, 70)
            K.limb(c, (sx * 44, -118), (sx * 48, -30), pants, 56)
            piece(c, lambda sx=sx: ell(c, sx * 50, -12, 44, 22), p["shoes"], lw=3, shadow=False)
        if p.get("vest"):                                                        # son sac à dos sur les genoux, mains posées dessus
            piece(c, lambda: rrect(c, -118, -270, 236, 170, 44), (0.13, 0.14, 0.18), lw=3.5)
            piece(c, lambda: rrect(c, -80, -210, 160, 80, 24), (0.17, 0.18, 0.23), lw=2.5, shadow=False)
            c.move_to(-60, -268); c.curve_to(-60, -300, 60, -300, 60, -268); c.set_source_rgb(*INK); c.set_line_width(12); c.stroke()
            c.rectangle(-70, -170, 140, 8); c.set_source_rgba(0.85, 0.88, 0.9, 0.8); c.fill()
            for sx in (-1, 1):
                piece(c, lambda sx=sx: circle(c, sx * 52, -262, 24), p["skin"], lw=3, shadow=False)
    else:
        K.person(c, p, tt, shade)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ------------------------------------------------------------------ dehors : lumières de la ville qui défilent
STREET = [dict(z0=rr.uniform(0, 40), y=rr.uniform(0.6, 3.2), d=rr.uniform(2.5, 9), col=rr.choice([(1, 0.75, 0.4), (1, 0.85, 0.55), (0.7, 0.85, 1), (1, 0.3, 0.4), (0.5, 1, 0.8)]),
               r=rr.uniform(0.05, 0.16)) for _ in range(70)]
VOUT = 9.0 * TL / 3.2           # vitesse apparente des lumières (m/s) en accéléré


def outside(c, t, side):
    """Ce qu'on voit par les vitres d'un côté : nuit + lumières en traînées (dessiné dans le clip des vitres)."""
    xs = side * XW
    pts = [proj(xs, 0.85, 1.0), proj(xs, 0.85, 14), proj(xs, 1.95, 14), proj(xs, 1.95, 1.0)]
    quad(c, pts)
    g = cairo.LinearGradient(0, pts[2][1], 0, pts[1][1])
    g.add_color_stop_rgb(0, 0.05, 0.04, 0.15); g.add_color_stop_rgb(1, 0.2, 0.1, 0.25)
    c.set_source(g); c.fill()
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    for L in STREET:
        z = 1.0 + (L["z0"] + t * VOUT) % 40
        x = xs + side * L["d"]
        y = L["y"]
        a, b = proj(x, y, z), proj(x, y, z - 1.4)                       # traînée vers l'avant (le bus avance)
        rad = max(1.5, L["r"] * CAM["F"] / max(0.3, z - CAM["cz"]))
        c.move_to(*a); c.line_to(*b); c.set_source_rgba(*L["col"], 0.5); c.set_line_width(rad * 1.6); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        glow(c, a[0], a[1], rad * 4, L["col"], 0.5)
    c.restore()


# ------------------------------------------------------------------ intérieur
def interior(c, t):
    tt = t * TL
    # fond (vitre arrière)
    c.set_source_rgb(0.05, 0.05, 0.09); c.paint()
    zb = 10.0
    back = [proj(-XW, 0, zb), proj(XW, 0, zb), proj(XW, YC, zb), proj(-XW, YC, zb)]
    quad(c, back); c.set_source_rgb(0.12, 0.13, 0.17); c.fill()
    wb = [proj(-XW + 0.2, 0.95, zb), proj(XW - 0.2, 0.95, zb), proj(XW - 0.2, 1.9, zb), proj(-XW + 0.2, 1.9, zb)]
    quad(c, wb); c.set_source_rgb(0.04, 0.03, 0.1); c.fill()
    # vitres des côtés (dehors qui défile), clippées dans les fenêtres
    for side in (-1, 1):
        xs = side * XW
        wall = [proj(xs, 0, 0.5), proj(xs, 0, zb), proj(xs, YC, zb), proj(xs, YC, 0.5)]
        quad(c, wall); c.set_source_rgb(0.2, 0.22, 0.27) if side < 0 else c.set_source_rgb(0.18, 0.2, 0.25); c.fill()
        c.save()
        for zs in np.arange(0.6, zb, 1.15):
            quad(c, [proj(xs, 0.92, zs + 0.06), proj(xs, 0.92, zs + 1.06), proj(xs, 1.92, zs + 1.06), proj(xs, 1.92, zs + 0.06)])
        c.clip()
        outside(c, tt, side)
        c.restore()
        for zs in np.arange(0.6, zb, 1.15):                              # montants entre les vitres
            quad(c, [proj(xs, 0.88, zs - 0.03), proj(xs, 0.88, zs + 0.06), proj(xs, 1.96, zs + 0.06), proj(xs, 1.96, zs - 0.03)])
            c.set_source_rgb(0.09, 0.09, 0.12); c.fill()
        a_, b_ = proj(xs, 0.9, 0.5), proj(xs, 0.9, zb)
        c.move_to(*a_); c.line_to(*b_); c.set_source_rgb(0.08, 0.08, 0.1); c.set_line_width(5); c.stroke()
    # plafond + rampes lumineuses
    ceil = [proj(-XW, YC, 0.5), proj(XW, YC, 0.5), proj(XW, YC, zb), proj(-XW, YC, zb)]
    quad(c, ceil); c.set_source_rgb(0.32, 0.34, 0.38); c.fill()
    for xl in (-0.62, 0.62):
        a_, b_ = proj(xl, YC - 0.01, 0.6), proj(xl, YC - 0.01, zb)
        c.move_to(*a_); c.line_to(*b_); c.set_source_rgb(0.92, 0.97, 1); c.set_line_width(14); c.stroke()
        c.save(); c.set_operator(cairo.OPERATOR_ADD); c.move_to(*a_); c.line_to(*b_); c.set_source_rgba(0.6, 0.8, 1, 0.18); c.set_line_width(60); c.stroke(); c.restore()
    # sol
    floor = [proj(-XW, 0, 0.5), proj(XW, 0, 0.5), proj(XW, 0, zb), proj(-XW, 0, zb)]
    quad(c, floor); c.set_source_rgb(0.22, 0.23, 0.28); c.fill()
    for zz in np.arange(1, zb, 0.6):
        a_, b_ = proj(-XW, 0, zz), proj(XW, 0, zz)
        c.move_to(*a_); c.line_to(*b_); c.set_source_rgba(0, 0, 0, 0.12); c.set_line_width(2); c.stroke()
    # rangées de loin vers près : dossiers, occupants, barres
    stand = [(i, sl) for i, sl in enumerate(SLOTS) if sl["kind"] == "debout"]
    for k in range(len(ROWS) - 1, -1, -1):
        z = ROWS[k]
        for (i, sl) in stand:                                                  # debout entre cette rangée et la suivante
            if z < sl["z"] < z + 0.95:
                p, a, slide = occupant(sl, i, tt)
                if p:
                    sway = 0.04 * math.sin(tt * 2.2 + i)
                    draw_person_at(c, p, sl["x"] + slide + sway, sl["z"], tt, False, a * 0.92, 0.88)
        for side in (-1, 1):                                                   # dossiers (derrière les passagers de la rangée)
            xa, xb = (-XW + 0.06, -0.24) if side < 0 else (0.24, XW - 0.06)
            bk = [proj(xa, 0.42, z + 0.28), proj(xb, 0.42, z + 0.28), proj(xb, 1.18, z + 0.28), proj(xa, 1.18, z + 0.28)]
            piece(c, lambda bk=bk: quad(c, bk), (0.12, 0.2, 0.45), lw=2.5, shadow=False)
            c.save(); quad(c, bk); c.clip()                                    # motif du tissu
            for j in range(12):
                xx = xa + (xb - xa) * j / 11
                p1, p2 = proj(xx, 0.42, z + 0.28), proj(xx + 0.1, 1.18, z + 0.28)
                c.move_to(*p1); c.line_to(*p2); c.set_source_rgba(0.95, 0.3, 0.4, 0.35); c.set_line_width(max(1, 8 / z)); c.stroke()
            c.restore()
            hd = [proj(xa + 0.05, 1.18, z + 0.28), proj(xb - 0.05, 1.18, z + 0.28), proj(xb - 0.05, 1.26, z + 0.3), proj(xa + 0.05, 1.26, z + 0.3)]
            quad(c, hd); c.set_source_rgb(0.08, 0.1, 0.2); c.fill()
            cu = [proj(xa, 0.42, z - 0.22), proj(xb, 0.42, z - 0.22), proj(xb, 0.45, z + 0.28), proj(xa, 0.45, z + 0.28)]
            quad(c, cu); c.set_source_rgb(0.1, 0.17, 0.38); c.fill()
        for (i, sl) in enumerate(SLOTS):
            if sl["kind"] == "assis" and abs(sl["z"] - z - 0.05) < 1e-6:
                p, a, slide = occupant(sl, i, tt)
                if p:
                    draw_person_at(c, p, sl["x"] + slide * (1 if sl["x"] > 0 else -1) * -1, sl["z"], tt, True, a, 0.9)
        if (z, "LW") == HERO_SEAT:
            draw_person_at(c, HERO, SEATX["LW"], z + 0.05, t, True, 1.0, 1.0)
        if k % 2 == 0:                                                          # barres jaunes
            for xp in (-0.22, 0.22):
                a_, b_ = proj(xp, 0, z - 0.3), proj(xp, YC, z - 0.3)
                c.move_to(*a_); c.line_to(*b_); c.set_source_rgb(*INK); c.set_line_width(max(3, 46 / (z - 0.3 - CAM["cz"]))); c.stroke()
                c.move_to(*a_); c.line_to(*b_); c.set_source_rgb(0.98, 0.78, 0.1); c.set_line_width(max(2, 30 / (z - 0.3 - CAM["cz"]))); c.stroke()
    # balayage des lampadaires (orange) qui traverse le bus vers l'arrière, en accéléré
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    per = 0.9
    for kk in range(2):
        u = ((tt + kk * per / 2) % per) / per
        zz = 0.8 + u * 10
        a_ = proj(-XW, 1.4, zz)
        g = cairo.RadialGradient(a_[0], a_[1], 0, a_[0], a_[1], 900 / max(0.5, zz - CAM["cz"]) * 1.8)
        g.add_color_stop_rgba(0, 1, 0.65, 0.3, 0.22); g.add_color_stop_rgba(1, 1, 0.65, 0.3, 0)
        c.set_source(g); c.paint()
    c.restore()


# ------------------------------------------------------------------ reflet dans la vitre (gros plan graphique)
REFL_STRIP = None


def city_strip():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 3200, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.04, 0.03, 0.12); g.add_color_stop_rgb(0.6, 0.16, 0.08, 0.26); g.add_color_stop_rgb(1, 0.35, 0.16, 0.3)
    c.set_source(g); c.paint()
    r = random.Random(9); x = 0
    while x < 3200:
        w = r.uniform(180, 380); h = r.uniform(500, 1300)
        K.draw_building(c, x, H - h - 250, w, h + 260, r.choice([(0.13, 0.1, 0.24), (0.1, 0.09, 0.2), (0.16, 0.1, 0.22)]), None, int(x), 0.45)
        x += w + r.uniform(0, 40)
    return s


def reflection_shot(c, t):
    global REFL_STRIP
    if REFL_STRIP is None:
        REFL_STRIP = city_strip()
    tt = t * TL
    off = (tt * 420) % 3200
    for k in range(4):                                       # flou de mouvement
        for dx in (0, 3200):
            c.set_source_surface(REFL_STRIP, -off - k * 22 + dx, 0); c.paint_with_alpha(0.3 if k else 0.55)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    for i in range(6):                                       # lampadaires qui passent en traînées
        x = W + 300 - ((tt * 1300 + i * 520) % (W + 900))
        c.rectangle(x, 0, 160, H); g = cairo.LinearGradient(x, 0, x + 160, 0)
        g.add_color_stop_rgba(0, 1, 0.7, 0.35, 0); g.add_color_stop_rgba(0.5, 1, 0.7, 0.35, 0.18); g.add_color_stop_rgba(1, 1, 0.7, 0.35, 0)
        c.set_source(g); c.fill()
    c.restore()
    # son reflet, immobile, sur la vitre
    c.push_group()
    c.translate(W * 0.52, H * 1.08); c.scale(2.6, 2.6)
    K.person(c, HERO, t, 1.0)
    g = c.pop_group()
    c.save(); c.set_source(g); c.paint_with_alpha(0.42); c.restore()
    c.set_source_rgba(0.5, 0.7, 1, 0.06); c.paint()
    for yy in range(0, H, 6):                                # gouttes / texture de vitre très légère
        pass


# ------------------------------------------------------------------ extérieur : le bus passe dans la rue
BUS_STRIP = None


def exterior_shot(c, t, u):
    global BUS_STRIP
    if BUS_STRIP is None:
        BUS_STRIP = city_strip()
    tt = t * TL
    off = (tt * 260) % 3200                                  # la ville défile derrière (le bus roule)
    for k in range(3):
        for dx in (0, 3200):
            c.set_source_surface(BUS_STRIP, -off - k * 18 + dx, -300); c.paint_with_alpha(0.55 if k == 0 else 0.25)
    c.rectangle(0, 1500, W, 420); c.set_source_rgb(0.07, 0.06, 0.11); c.fill()                 # chaussée
    c.rectangle(0, 1470, W, 34); c.set_source_rgb(0.28, 0.26, 0.34); c.fill()                  # bordure de trottoir
    for i in range(4):                                       # lampadaires qui défilent devant
        x = W + 200 - ((tt * 700 + i * 420) % (W + 500))
        c.rectangle(x - 9, 600, 18, 880); c.set_source_rgb(0.08, 0.07, 0.12); c.fill()
        glow(c, x - 60, 600, 260, (1, 0.78, 0.45), 0.35)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    c.save(); c.translate(W / 2, 1640); c.scale(1, 0.15); glow(c, 0, 0, 700, (0.8, 0.95, 0.9), 0.25); c.restore()   # reflet du bus sur la route
    c.restore()
    c.save(); c.translate(W / 2, 1150); c.scale(1.45, 1.45); c.translate(-W / 2, -1150)
    L, Hh = 2400, 640
    bx = W / 2 + 330 - u * 120                                # sa fenêtre reste presque au centre
    by = 1560
    c.save(); c.translate(bx, by)
    piece(c, lambda: rrect(c, -L / 2, -Hh, L, Hh - 50, 46), (0.86, 0.89, 0.9), lw=4)
    c.rectangle(-L / 2, -190, L, 60); c.set_source_rgb(0.1, 0.45, 0.4); c.fill()
    c.rectangle(-L / 2, -Hh + 4, L, 30); c.set_source_rgb(0.75, 0.78, 0.8); c.fill()
    for i in range(8):
        wx = -L / 2 + 90 + i * 285
        rrect(c, wx, -Hh + 60, 250, 300, 16); c.set_source_rgb(0.82, 0.92, 0.9); c.fill()
        c.save(); rrect(c, wx, -Hh + 60, 250, 300, 16); c.clip()
        c.set_source_rgba(0.55, 0.75, 0.85, 0.35); c.rectangle(wx, -Hh + 60, 250, 300); c.fill()
        c.rectangle(wx, -Hh + 250, 250, 110); c.set_source_rgb(0.12, 0.2, 0.45); c.fill()      # dossiers bleus
        if i == 3:                                               # lui, tête contre la vitre
            c.translate(wx + 120, -Hh + 60 + 405); c.scale(0.55, 0.55); K.person(c, HERO, t, 0.95)
        else:
            r = random.Random(int(tt / 1.1) * 7 + i)
            if r.random() < 0.6:                                 # silhouettes en accéléré
                c.set_source_rgba(0.08, 0.08, 0.12, 0.75); circle(c, wx + 125 + r.uniform(-40, 40), -Hh + 175, 42); c.fill()
                rrect(c, wx + 70 + r.uniform(-30, 30), -Hh + 215, 110, 160, 40); c.fill()
        c.restore()
        rrect(c, wx, -Hh + 60, 250, 300, 16); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
        c.save(); c.set_operator(cairo.OPERATOR_ADD)
        c.move_to(wx + 40, -Hh + 60); c.line_to(wx + 110, -Hh + 60); c.line_to(wx + 30, -Hh + 360); c.line_to(wx - 40, -Hh + 360); c.close_path()
        c.set_source_rgba(1, 1, 1, 0.07); c.fill(); c.restore()
    for wx_ in (-L / 2 + 380, L / 2 - 420):
        piece(c, lambda wx_=wx_: circle(c, wx_, -50, 92), (0.05, 0.05, 0.07), lw=3, shadow=False)
        piece(c, lambda wx_=wx_: circle(c, wx_, -50, 44), (0.5, 0.5, 0.55), lw=2, shadow=False)
        ang = tt * 9
        for k in range(5):
            c.move_to(wx_, -50); c.line_to(wx_ + 40 * math.cos(ang + k * 1.26), -50 + 40 * math.sin(ang + k * 1.26)); c.set_source_rgb(0.3, 0.3, 0.34); c.set_line_width(5); c.stroke()
    c.restore()
    c.restore()


# ------------------------------------------------------------------ plans
# W : allée (tout le bus) | M : lui en plan moyen | C : gros plan visage contre la vitre | R : son reflet sur la vitre | E : le bus vu de la rue
SHOTDEF = {
    "W": dict(cx=-0.32, cy=1.35, cz=0.55, F=900, Y0=980, push=0.45),
    "M": dict(cx=-0.6, cy=1.05, cz=1.15, F=760, Y0=1010, push=0.25),
    "C": dict(cx=-0.88, cy=1.2, cz=1.75, F=640, Y0=930, push=0.12),
}
PATTERN = ["W", "M", "C", "R", "W", "E", "M", "C", "W", "R", "M", "C"]
DURB = {"W": 12, "M": 10, "C": 10, "R": 8, "E": 10}


def make_cuts():
    cuts, b = [], 0
    for i in range(200):
        b += 14 if i == 0 else DURB[PATTERN[i % len(PATTERN)]]
        if b >= len(BEATS) - 6:
            break
        cuts.append(float(BEATS[b]))
    return cuts, [PATTERN[i % len(PATTERN)] for i in range(len(cuts) + 1)]


CUTS, SEQ = make_cuts()


def frame(surf, t):
    c = cairo.Context(surf)
    c.set_source_rgb(0.05, 0.04, 0.07); c.paint()
    k = sum(1 for x in CUTS if t >= x)
    st = ([0.0] + CUTS)[k]; en = (CUTS + [DUR])[k]
    u = ease((t - st) / max(0.5, en - st))
    shot = SEQ[k]
    bump = 0.006 * math.sin(t * 9.1) * math.sin(t * 1.7) + 0.004 * math.sin(t * 23)      # vibration du bus
    c.save()
    c.translate(W / 2, H / 2); c.rotate(0.004 * math.sin(t * 0.8)); c.translate(-W / 2, -H / 2 + bump * 400)
    if shot in SHOTDEF:
        d = SHOTDEF[shot]
        CAM.update(cx=d["cx"], cy=d["cy"], cz=d["cz"] + d["push"] * u, F=d["F"], Y0=d["Y0"])
        interior(c, t)
    elif shot == "R":
        reflection_shot(c, t)
    else:
        exterior_shot(c, t, u)
    c.restore()
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, W * 0.2, H * 0.45, 420, (0.6, 0.3, 1), 0.04 + 0.08 * fv(BASS, t))               # pulse violet sur les basses
    c.restore()
    caption(c, t)
    for ct in CUTS:
        if 0 <= t - ct < 0.1:
            c.set_source_rgba(1, 1, 1, 0.1 * (1 - (t - ct) / 0.1)); c.paint()
    if t > DUR - 0.6:
        c.set_source_rgba(0, 0, 0, min(1, (t - (DUR - 0.6)) / 0.6)); c.paint()
    g = cairo.RadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1150)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.55)
    c.set_source(g); c.paint()
    surf.flush()


def main():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    if "--plan" in sys.argv:
        json.dump({"seq": SEQ, "cuts": CUTS, "decors": ["bus"], "vapes": [], "look": {}, "danse": "bus", "bpm": 0}, open("plan.json", "w"))
        return
    if "--still" in sys.argv:
        for t in [float(x) for x in sys.argv[sys.argv.index("--still") + 1].split(",")]:
            frame(surf, t); surf.write_to_png(f"still_{t:05.1f}.png")
        return
    json.dump({"seq": SEQ, "cuts": CUTS, "decors": ["bus"]}, open("plan.json", "w"))
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "extract.wav",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], stdin=subprocess.PIPE)
    import time
    t0 = time.time(); n = int(DUR * FPS)
    for f in range(n):
        frame(surf, f / FPS); ff.stdin.write(bytes(surf.get_data()))
        if f % 30 == 0:
            el = time.time() - t0
            print(f"  [{'#' * int(20 * f / n):-<20}] {100 * f // n:3d} %  -  video {f / FPS:.0f}s / {DUR:.0f}s  -  ecoule {int(el // 60)}:{int(el % 60):02d}", flush=True)
    ff.stdin.close(); ff.wait()
    print(f"  Termine en {int((time.time() - t0) // 60)}:{int((time.time() - t0) % 60):02d}")


if __name__ == "__main__":
    main()
