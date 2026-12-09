"""Mains du Plateau (9 déc. 2026, demande de Noë : mains tordues, tél et clopes mal tenus).

Bibliothèque commune, indépendante de persos.py (qu'on ne modifie pas).
Chaque main est dessinée dans un repère local :
  - origine = poignet, axe +x = du poignet vers les doigts, longueur de main ~100 unités ;
  - côté pouce = -y (main droite vue de dos). mirror=True retourne la main (main gauche).
  - `size` = longueur poignet -> bout du majeur, en pixels.

Poses :
  main_relax   main détendue (vue de dos), doigts serrés légèrement fléchis
  main_poing   main qui serre un objet vertical (verre, canette, rampe, tél vu de dos) :
               paume derrière, quatre doigts enroulés DEVANT l'objet, pouce derrière
  main_tel_dos téléphone tenu, vu de dos (coque + bloc photo), doigts sur la coque
  main_clope   main vue de profil (côté pouce), clope coincée entre index et majeur,
               près du filtre, la clope dépasse du dos de la main ; renvoie la braise
  main_tel_pov gros plan : tél tenu face à nous, pouce sur l'écran, bouts des doigts
               qui dépassent de l'autre bord, talon de la main sous le tél
"""
import math
import cairo

INK = (0.05, 0.03, 0.1)


def lit(col, f, add=0.0):
    return tuple(min(1.0, max(0.0, v * f + add)) for v in col)


# ---------------------------------------------------------------- outils
def _poly(c, pts, close=False):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    if close:
        c.close_path()


def _smooth(c, pts, close=True):
    """Courbe lisse (Catmull-Rom -> Bézier) passant par pts."""
    n = len(pts)
    P = pts + pts[:3] if close else [pts[0]] + pts + [pts[-1]]
    c.move_to(*P[1] if close else pts[0])
    rng = range(1, n + 1) if close else range(1, n)
    for i in rng:
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        c.curve_to(*c1, *c2, *p2)
    if close:
        c.close_path()


def _capsule(c, pts, w, fill, ink=INK, lw=2.2, ink_only=False, fill_only=False):
    """Doigt : polyligne épaisse à bouts ronds, avec son propre contour."""
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    if not fill_only:
        _poly(c, pts); c.set_source_rgb(*ink); c.set_line_width(w + 2 * lw); c.stroke()
    if not ink_only:
        _poly(c, pts); c.set_source_rgb(*fill); c.set_line_width(w); c.stroke()


def _frame(c, wrist, ang, size, mirror):
    s = size / 100.0
    c.save(); c.translate(*wrist); c.rotate(ang); c.scale(s, -s if mirror else s)
    return s


def _to_world(wrist, ang, size, mirror, p):
    s = size / 100.0
    x, y = p[0] * s, (-p[1] if mirror else p[1]) * s
    ca, sa = math.cos(ang), math.sin(ang)
    return (wrist[0] + x * ca - y * sa, wrist[1] + x * sa + y * ca)


def _lw(size, base=2.6):
    """Épaisseur de contour en unités locales pour garder ~base px à l'écran."""
    return base * 100.0 / max(size, 1)


def _nail(c, tip, d, w, skin, a=0.55):
    """Ongle : petite pastille claire près du bout du doigt (gros plans)."""
    x, y = tip; ux, uy = d
    c.save(); c.translate(x - ux * w * 0.55, y - uy * w * 0.55); c.rotate(math.atan2(uy, ux))
    c.scale(w * 0.42, w * 0.32); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(*lit(skin, 1.28, 0.06), a); c.fill()


# ---------------------------------------------------------------- main détendue (vue de dos)
FINGERS = (  # (base y, longueur, largeur, éventail)
    (-14.5, 38, 11.6, -0.07),   # index
    (-4.6, 43, 12.2, -0.01),    # majeur
    (5.2, 40, 11.6, 0.05),      # annulaire
    (14.0, 32, 10.2, 0.12),     # auriculaire
)


def _palm_path(c, w0=15.5, w1=21.5, x1=50):
    _smooth(c, [(0, -w0), (x1 * 0.55, -w1 - 1), (x1, -w1 + 2), (x1 + 3, 0), (x1, w1 - 1), (x1 * 0.55, w1 + 1), (0, w0)])


def main_relax(c, wrist, ang, size, skin, mirror=False, curl=0.25, ink=INK):
    """Main détendue vue de dos. curl 0 = doigts tendus, 1 = presque poing."""
    lw = _lw(size)
    _frame(c, wrist, ang, size, mirror)
    shade = lit(skin, 0.84)
    fingers = []
    for (by, L, w, fan) in FINGERS:
        L2 = L * (1 - 0.5 * curl)
        a1 = fan + 0.1 * curl
        k = (44 + L2 * 0.55 * math.cos(a1), by + L2 * 0.55 * math.sin(a1))
        a2 = a1 + 0.45 * curl
        tip = (k[0] + L2 * 0.45 * math.cos(a2), k[1] + L2 * 0.45 * math.sin(a2))
        fingers.append(([(40, by * 0.92), k, tip], w, (math.cos(a2), math.sin(a2))))
    thumb = [(10, -14), (24, -27), (40, -33)]
    # 1. silhouette (gros contour commun)
    c.set_source_rgb(*ink); c.set_line_width(2 * lw)
    _palm_path(c); c.stroke()
    for pts, w, _ in fingers:
        _capsule(c, pts, w, skin, ink, lw, ink_only=True)
    _capsule(c, thumb, 13.5, skin, ink, lw, ink_only=True)
    # 2. pouce, doigts (chacun son contour fin : on voit la séparation), paume par-dessus les bases
    _capsule(c, thumb, 13.5, lit(skin, 0.94), ink, lw * 0.7)
    for i, (pts, w, d) in enumerate(reversed(fingers)):
        _capsule(c, pts, w, skin if i % 2 else lit(skin, 0.97), ink, lw * 0.7)
    _palm_path(c); c.set_source_rgb(*skin); c.fill()
    c.save(); _palm_path(c); c.clip()
    g = cairo.LinearGradient(0, -22, 0, 22); g.add_color_stop_rgba(0, *shade, 0); g.add_color_stop_rgba(1, *shade, 0.8)
    c.set_source(g); c.paint(); c.restore()
    # 3. articulations : petits traits clairs + plis
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for (by, *_ ) in FINGERS[:3]:
        c.move_to(44, by - 3); c.line_to(46, by + 3)
        c.set_source_rgba(*lit(skin, 0.6), 0.55); c.set_line_width(lw * 0.6); c.stroke()
    if size >= 90:
        for pts, w, d in fingers:
            _nail(c, pts[-1], d, w, skin)
    c.restore()


# ---------------------------------------------------------------- poing autour d'un objet vertical
def main_poing(c, wrist, ang, size, skin, mirror=False, objet=None, ow=28, ink=INK, thumb_tip=True):
    """Main qui serre un objet dont l'axe est l'axe local y (vertical quand la main est horizontale).
    objet(c) dessine l'objet en coordonnées locales, centré sur (58, 0).
    Ordre : pouce et paume derrière, objet, puis les quatre doigts enroulés devant (index en haut)."""
    lw = _lw(size)
    _frame(c, wrist, ang, size, mirror)
    shade = lit(skin, 0.82)
    left, right = 58 - ow / 2, 58 + ow / 2
    # pouce derrière l'objet (on en voit le bout qui dépasse en haut)
    thumb = [(14, -14), (34, -24), (58, -25)]
    _capsule(c, thumb, 13, shade, ink, lw)
    # paume / tranche de la main
    def palm():
        _smooth(c, [(0, -15), (24, -19), (left + 6, -20), (left + 8, 0), (left + 6, 20), (24, 20), (0, 15)])
    palm(); c.set_source_rgb(*ink); c.set_line_width(2 * lw); c.stroke_preserve(); c.set_source_rgb(*skin); c.fill()
    c.save(); palm(); c.clip(); g = cairo.LinearGradient(0, -20, 0, 20)
    g.add_color_stop_rgba(0, *lit(skin, 1.12), 0.5); g.add_color_stop_rgba(1, *shade, 0.9); c.set_source(g); c.paint(); c.restore()
    if objet is not None:
        c.save(); objet(c); c.restore()
    # doigts enroulés devant : phalanges qui traversent l'objet, du haut (index) au bas (auriculaire)
    rows = ((-14.0, 11.2, 0.0), (-4.2, 11.8, 1.5), (5.6, 11.2, 1.0), (14.4, 9.8, -2.0))
    for i, (y, w, dx) in enumerate(reversed(rows)):
        x0 = left - 7
        x1 = right - 3 + dx - (3 if i == 0 else 0)
        mid = ((x0 + x1) / 2, y + 2.2)                    # légère courbe : le doigt fait le tour de l'objet
        col = lit(skin, 0.95 + 0.03 * i)
        _capsule(c, [(x0, y), mid, (x1, y)], w, col, ink, lw * 0.75)
        c.move_to(mid[0] - 2, y - w * 0.2); c.line_to(mid[0] + 1.5, y + w * 0.25)   # pli de la phalange
        c.set_source_rgba(*lit(skin, 0.6), 0.6); c.set_line_width(lw * 0.55); c.stroke()
    c.restore()


# ---------------------------------------------------------------- téléphone vu de dos dans la main
def main_tel_dos(c, wrist, ang, size, skin, mirror=False, coque=(0.15, 0.15, 0.19), lueur=True, ink=INK):
    """Tél tenu par la main, l'écran tourné vers le perso : on voit la coque et le bloc photo.
    L'axe long du tél suit l'axe local y ; la main l'enserre au milieu-bas."""
    lw = _lw(size)
    pw, ph = 36, 76

    def phone(c):
        c.translate(58, -10)
        if lueur:
            c.save(); c.set_operator(cairo.OPERATOR_ADD)
            g = cairo.RadialGradient(0, -ph * 0.45, 0, 0, -ph * 0.45, ph)
            g.add_color_stop_rgba(0, 0.5, 0.65, 1, 0.22); g.add_color_stop_rgba(1, 0.5, 0.65, 1, 0)
            c.set_source(g); c.arc(0, -ph * 0.45, ph, 0, 2 * math.pi); c.fill(); c.restore()
        r = 6
        c.new_sub_path(); x, y, w, h = -pw / 2, -ph / 2 - 8, pw, ph
        c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
        c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
        c.set_source_rgb(*coque); c.fill_preserve(); c.set_source_rgb(*ink); c.set_line_width(lw * 0.9); c.stroke()
        # bloc photo + reflet
        c.new_sub_path(); c.arc(-pw / 2 + 9, y + 9, 5.2, 0, 2 * math.pi); c.set_source_rgb(0.05, 0.05, 0.08); c.fill()
        c.new_sub_path(); c.arc(-pw / 2 + 9, y + 20, 5.2, 0, 2 * math.pi); c.set_source_rgb(0.05, 0.05, 0.08); c.fill()
        c.move_to(pw / 2 - 5, y + 6); c.line_to(pw / 2 - 5, y + h - 14)
        c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(lw * 0.8); c.stroke()
        c.move_to(-pw / 2 + 3, y - 0.5); c.line_to(pw / 2 - 3, y - 0.5)       # lumière de l'écran sur la tranche
        c.set_source_rgba(0.6, 0.75, 1, 0.8); c.set_line_width(lw * 0.9); c.stroke()

    main_poing(c, wrist, ang, size, skin, mirror, objet=phone, ow=pw, ink=ink)


# ---------------------------------------------------------------- clope entre index et majeur (vue de profil)
def main_clope(c, wrist, ang, size, skin, mirror=False, t=0.0, ink=INK, longueur=58, pente=-0.18):
    """Main vue côté pouce, doigts vers +x, dos de la main vers -y.
    La clope est coincée entre index (devant) et majeur (derrière), près du filtre,
    et dépasse du DOS de la main (vers -y). Renvoie la position de la braise (repère monde)."""
    lw = _lw(size)
    _frame(c, wrist, ang, size, mirror)
    shade = lit(skin, 0.8)
    # annulaire + auriculaire repliés dans la paume (on voit leurs phalanges en dessous)
    _capsule(c, [(42, 9), (56, 12), (52, 19)], 10, shade, ink, lw * 0.8)
    _capsule(c, [(40, 3), (58, 6), (55, 13)], 10.5, lit(skin, 0.86), ink, lw * 0.8)
    # majeur (derrière), légèrement plus long
    mid = [(44, -2), (70, -3), (88, 1)]
    _capsule(c, mid, 11, lit(skin, 0.88), ink, lw * 0.8)
    # paume vue de profil
    def palm():
        _smooth(c, [(0, -13), (26, -15), (46, -13), (50, 0), (46, 12), (24, 14), (0, 12)])
    palm(); c.set_source_rgb(*ink); c.set_line_width(2 * lw); c.stroke_preserve(); c.set_source_rgb(*skin); c.fill()
    c.save(); palm(); c.clip(); g = cairo.LinearGradient(0, -14, 0, 14)
    g.add_color_stop_rgba(0, *lit(skin, 1.1), 0.5); g.add_color_stop_rgba(1, *shade, 0.8); c.set_source(g); c.paint(); c.restore()
    # clope : entre les deux doigts, filtre côté paume, le reste dépasse du dos de la main
    cx0, cy0 = 70, 7
    ca, sa = math.sin(pente), -math.cos(pente)          # direction vers -y, un peu penchée vers l'avant
    p0 = (cx0, cy0); p1 = (cx0 + ca * longueur, cy0 + sa * longueur)
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    _poly(c, [p0, p1]); c.set_source_rgb(*ink); c.set_line_width(7.5 + 2 * lw * 0.7); c.stroke()
    _poly(c, [p0, p1]); c.set_source_rgb(1.0, 0.99, 0.96); c.set_line_width(7.5); c.stroke()
    pf = (cx0 + ca * 14, cy0 + sa * 14)                 # filtre orangé (court, côté paume)
    _poly(c, [p0, pf]); c.set_source_rgb(0.9, 0.64, 0.36); c.set_line_width(7.5); c.stroke()
    pa = (cx0 + ca * (longueur - 5), cy0 + sa * (longueur - 5))
    _poly(c, [pa, p1]); c.set_source_rgb(0.42, 0.4, 0.4); c.set_line_width(7.5); c.stroke()
    pb = (cx0 + ca * (longueur - 2.5), cy0 + sa * (longueur - 2.5))
    _poly(c, [pb, p1]); c.set_source_rgb(1, 0.5, 0.12); c.set_line_width(7.5); c.stroke()
    # index (devant) : passe par-dessus la clope
    idx = [(44, -9), (70, -10), (86, -6)]
    _capsule(c, idx, 11, skin, ink, lw * 0.8)
    c.move_to(66, -15); c.line_to(68, -5); c.set_source_rgba(*lit(skin, 0.6), 0.6); c.set_line_width(lw * 0.55); c.stroke()
    # pouce, côté près de nous, posé le long de l'index
    thumb = [(8, -8), (30, -16), (48, -15)]
    _capsule(c, thumb, 12.5, lit(skin, 0.97), ink, lw * 0.8)
    if size >= 90:
        _nail(c, (86, -6), (0.97, 0.24), 11, skin)
        _nail(c, (48, -15), (0.99, 0.05), 12.5, skin)
    c.restore()
    return _to_world(wrist, ang, size, mirror, p1)


# ---------------------------------------------------------------- gros plan : tél face à nous (POV)
def main_tel_pov(c, cx, cy, w, h, skin, gauche=True, rot=0.0, ecran=None, coque=(0.07, 0.07, 0.09), ink=INK, lw=3.4, r=None):
    """Tél tenu dans UNE main, écran face à nous.
    Main gauche (gauche=True) : pouce qui entre par le bord gauche et se pose sur l'écran,
    bouts de l'index/majeur/annulaire qui dépassent du bord droit, auriculaire sous le coin bas droit,
    talon de la main et poignet sous le tél. ecran(c, x, y, w, h) dessine l'écran (repère du tél)."""
    r = r if r is not None else w * 0.11
    sg = -1 if gauche else 1          # côté du pouce : -1 = gauche
    x, y = -w / 2, -h / 2
    shade = lit(skin, 0.8)
    c.save(); c.translate(cx, cy); c.rotate(rot)

    def rr(x, y, w, h, r):
        c.new_sub_path()
        c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
        c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()

    # 1. derrière le tél : poignet + talon de la main sous le tél, éminence du pouce qui déborde côté pouce,
    #    masse des doigts qui déborde côté doigts (les doigts passent DERRIÈRE le tél)
    E = w / 2
    def heel():
        _smooth(c, [(-sg * E * 0.36, h * 0.8), (-sg * E * 0.44, h * 0.5), (-sg * E * 0.12, h * 0.43),
                    (sg * E * 0.55, h * 0.44), (sg * (E + w * 0.09), h * 0.34), (sg * (E + w * 0.11), h * 0.17),
                    (sg * (E + w * 0.02), h * 0.07), (sg * E * 0.42, h * 0.5), (sg * E * 0.38, h * 0.8)])
    def fmass():
        _smooth(c, [(-sg * E * 0.8, -h * 0.06), (-sg * (E + w * 0.07), -h * 0.07), (-sg * (E + w * 0.1), h * 0.12),
                    (-sg * (E + w * 0.06), h * 0.36), (-sg * E * 0.8, h * 0.4)])
    for f in (fmass, heel):
        f(); c.set_source_rgb(*ink); c.set_line_width(lw * 2); c.stroke_preserve(); c.set_source_rgb(*skin); c.fill()
        c.save(); f(); c.clip(); g = cairo.LinearGradient(0, -h * 0.1, 0, h * 0.8)
        g.add_color_stop_rgba(0, *shade, 0.75); g.add_color_stop_rgba(1, *shade, 0.05); c.set_source(g); c.paint(); c.restore()
    # séparations des doigts sur la masse (côté doigts)
    for fy in (0.06, 0.2):
        c.move_to(-sg * (E + w * 0.1), fy * h + w * 0.02); c.curve_to(-sg * (E + w * 0.05), fy * h + w * 0.03, -sg * E, fy * h + w * 0.02, -sg * E, fy * h + w * 0.02)
        c.set_source_rgb(*ink); c.set_line_width(lw * 0.8); c.stroke()
    # auriculaire qui soutient le coin bas, côté doigts
    pk = -sg
    _capsule(c, [(pk * w * 0.1, h / 2 + w * 0.02), (pk * w * 0.3, h / 2 + w * 0.045), (pk * w * 0.4, h / 2 + w * 0.01)], w * 0.1, lit(skin, 0.9), ink, lw)
    # 2. le tél
    rr(x - 3, y - 3, w + 6, h + 6, r + 2); c.set_source_rgb(*ink); c.fill()
    rr(x, y, w, h, r); c.set_source_rgb(*coque); c.fill()
    m = w * 0.045
    c.save(); rr(x + m, y + m, w - 2 * m, h - 2 * m, r * 0.75); c.clip()
    if ecran is not None:
        ecran(c, x + m, y + m, w - 2 * m, h - 2 * m)
    c.restore()
    # 3. devant : les bouts des doigts s'enroulent sur la tranche (on ne voit que la pulpe, à cheval sur le bord)
    fw = w * 0.13
    for k, fy in enumerate((-0.02, 0.12, 0.26)):
        cyk = fy * h + w * 0.05
        cxk = -sg * (E - fw * 0.18)
        c.save(); c.translate(cxk, cyk); c.scale(fw * 0.62, fw * 0.78)
        c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*lit(skin, 1.0 - 0.04 * k)); c.fill_preserve(); c.set_source_rgb(*ink); c.set_line_width(lw * 0.85); c.stroke()
        _nail(c, (cxk + sg * fw * 0.5, cyk), (sg, 0.0), fw * 0.9, skin, 0.55)
    # pouce : sort de l'éminence côté pouce et se pose en diagonale sur le bas de l'écran
    tw = w * 0.18
    base = (sg * (E + w * 0.04), h * 0.27)
    mid_ = (sg * (E - w * 0.14), h * 0.19)
    tip = (sg * (E - w * 0.33), h * 0.1)
    _capsule(c, [base, mid_, tip], tw, skin, ink, lw * 0.95)
    _nail(c, tip, (-sg * 0.9, -0.45), tw, skin, 0.6)
    c.move_to(mid_[0] + sg * tw * 0.1, mid_[1] - tw * 0.35); c.line_to(mid_[0] - sg * tw * 0.05, mid_[1] + tw * 0.35)
    c.set_source_rgba(*lit(skin, 0.6), 0.55); c.set_line_width(lw * 0.6); c.stroke()
    c.restore()
