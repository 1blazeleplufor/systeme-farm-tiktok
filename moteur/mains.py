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
               qui dépassent de l'autre bord, talon de la main sous le tél ; poignet resserré,
               avant-bras en biais, manche avec bord-côte en option (10 déc.)
  main_posee   (10 déc.) main vue de profil couchée sur un rebord / une main courante, bouts des doigts
               qui retombent par-dessus l'arête, pouce contre la face avant
  main_pince   (10 déc.) petit objet (tige d'écouteur…) pincé entre le bout du pouce et le bout de l'index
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



# ---------------------------------------------------------------- 10 déc. : UNE silhouette par main (charte de Noë)
# Noë : « doigts en pilules », « effet peigne », « poing posé sur la cuisse » = INTERDIT.
# Cause : chaque doigt avait son propre contour noir. Désormais : 1) contour noir commun de toute la main,
# 2) remplissage peau de toutes les parties, 3) plis courts et doux (couleur peau foncée, jamais du noir).
FINGERS = (  # (base y, longueur, largeur, éventail)
    (-14.5, 38, 11.6, -0.07),   # index
    (-4.6, 43, 12.2, -0.01),    # majeur
    (5.2, 40, 11.6, 0.05),      # annulaire
    (14.0, 32, 10.2, 0.12),     # auriculaire
)


def _palm_path(c, w0=15.5, w1=21.5, x1=50):
    _smooth(c, [(0, -w0), (x1 * 0.55, -w1 - 1), (x1, -w1 + 2), (x1 + 3, 0), (x1, w1 - 1), (x1 * 0.55, w1 + 1), (0, w0)])


def _crease(c, pts, skin, lw, a=0.7, f=0.62):
    c.set_line_cap(cairo.LINE_CAP_ROUND); _poly(c, pts)
    c.set_source_rgba(*lit(skin, f), a); c.set_line_width(lw * 0.55); c.stroke()


def _hand(c, parts, skin, ink, lw):
    """parts : ('cap', pts, largeur, couleur) ou ('path', fonction_qui_trace, couleur). Silhouette commune."""
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for p in parts:
        if p[0] == 'cap':
            _poly(c, p[1]); c.set_source_rgb(*ink); c.set_line_width(p[2] + 2 * lw); c.stroke()
        else:
            p[1](); c.set_source_rgb(*ink); c.set_line_width(2 * lw); c.stroke()
    for p in parts:
        if p[0] == 'cap':
            _poly(c, p[1]); c.set_source_rgb(*p[3]); c.set_line_width(p[2]); c.stroke()
        else:
            p[1](); c.set_source_rgb(*p[2]); c.fill()


# ---------------------------------------------------------------- main détendue (vue de dos)
def main_relax(c, wrist, ang, size, skin, mirror=False, curl=0.25, ink=INK):
    """Main OUVERTE détendue vue de dos (posée sur genou/cuisse, bras qui pend). Doigts serrés, d'un seul bloc,
    qui retombent ; séparés seulement par 3 plis courts vers le bout ; pouce à part. Jamais un poing."""
    lw = _lw(size)
    _frame(c, wrist, ang, size, mirror)
    shade = lit(skin, 0.86)
    curl = min(curl, 0.6)
    fingers = []
    for (by, L, w, fan) in FINGERS:
        by *= 0.86
        a1 = fan * 0.5 + 0.12 * curl
        k = (42 + L * 0.5 * math.cos(a1), by + L * 0.5 * math.sin(a1))
        a2 = a1 + 0.7 * curl
        tip = (k[0] + L * 0.42 * math.cos(a2), k[1] + L * 0.42 * math.sin(a2))
        fingers.append(([(38, by), k, tip], w + 1.0, (math.cos(a2), math.sin(a2))))
    thumb = [(12, -13), (26, -24), (38, -27)]
    parts = [('cap', pts, w, skin) for pts, w, _ in fingers] + [('path', lambda: _palm_path(c), skin)]
    _hand(c, parts, skin, ink, lw)
    c.save(); _palm_path(c); c.clip()
    g = cairo.LinearGradient(0, -22, 0, 22); g.add_color_stop_rgba(0, *shade, 0); g.add_color_stop_rgba(1, *shade, 0.7)
    c.set_source(g); c.paint(); c.restore()
    # plis entre les doigts : du bout vers la base, sur ~45 % de la longueur seulement
    for a, b in zip(fingers[:-1], fingers[1:]):
        (p0, p1, p2), (q0, q1, q2) = a[0], b[0]
        m2 = ((p2[0] + q2[0]) / 2, (p2[1] + q2[1]) / 2); m1 = ((p1[0] + q1[0]) / 2, (p1[1] + q1[1]) / 2)
        _crease(c, [m1, m2], skin, lw, 0.75, 0.6)
    # pouce : seule partie avec son propre contour (il se détache de la main)
    _capsule(c, thumb, 13.5, lit(skin, 0.97), ink, lw * 0.85)
    c.restore()


# ---------------------------------------------------------------- poing autour d'un objet vertical
def main_poing(c, wrist, ang, size, skin, mirror=False, objet=None, ow=28, ink=INK, thumb_tip=True, pouce=True):
    """(10 déc.) pouce=False : pouce caché derrière l'objet (tél vu de dos : le pouce est côté écran ; ourlet d'une serviette).
    Main qui serre un objet dont l'axe est l'axe local y. objet(c) dessine l'objet en coordonnées locales,
    centré sur (58, 0) ; le poing passe DEVANT l'objet (on voit l'objet dépasser au-dessus et au-dessous).
    Le poing est UNE forme pleine ; les doigts ne se lisent que par 3 petits plis au bout ; le pouce passe par-dessus."""
    lw = _lw(size)
    _frame(c, wrist, ang, size, mirror)
    shade = lit(skin, 0.84)
    right = 58 + ow / 2
    if objet is not None:
        c.save(); objet(c); c.restore()
    xe = max(right + 2, 66)
    # 10 déc. soir (Jade : poings « moufle » au tél / à la canette ; décision de Noë : retoucher ici, pour tous les décors).
    # Toujours UNE silhouette ; le bout du poing (doigts repliés) a 4 jointures à peine bombées (pas de pilules) ;
    # les doigts repliés se lisent par 3 plis qui vont jusqu'aux BOUTS des doigts, rentrés contre la paume (petits arcs
    # d'ongle), et la bande des doigts est un peu plus claire que la paume.
    kx = xe - 20                                  # là où les bouts des doigts rentrent contre la paume
    def fist():
        c.move_to(0, -15); c.curve_to(8, -18, 16, -19, 22, -19); c.line_to(xe - 10, -21)
        c.curve_to(xe - 2, -21, xe + 2, -18, xe + 2, -14.5)
        for y0, y1 in ((-14.5, -4.5), (-4.5, 5.5), (5.5, 15.5)):                   # jointures : bombé très léger
            c.curve_to(xe + 4.6, y0 + 2, xe + 4.6, y1 - 2, xe + 2.4, y1)
        c.curve_to(xe + 1, 19, xe - 4, 21, xe - 10, 21); c.line_to(22, 19); c.curve_to(14, 19, 6, 17, 0, 15); c.close_path()
    _hand(c, [('path', fist, skin)], skin, ink, lw)
    c.save(); fist(); c.clip(); g = cairo.LinearGradient(0, -21, 0, 21)
    g.add_color_stop_rgba(0, *lit(skin, 1.1), 0.45); g.add_color_stop_rgba(1, *shade, 0.85); c.set_source(g); c.paint()
    g = cairo.LinearGradient(kx - 4, 0, xe + 4, 0); g.add_color_stop_rgba(0, *lit(skin, 1.12), 0); g.add_color_stop_rgba(0.3, *lit(skin, 1.12), 0.28)
    g.add_color_stop_rgba(1, *lit(skin, 1.12), 0.1); c.set_source(g); c.paint(); c.restore()
    # plis entre les doigts repliés : de la jointure jusqu'au bout du doigt
    for y in (-4.5, 5.5):
        _crease(c, [(xe + 2.4, y), (xe - 6, y + 0.5), (kx + 3, y + 1)], skin, lw, 0.8, 0.58)
    _crease(c, [(xe + 2.2, 15.5), (xe - 5, 15.8)], skin, lw, 0.7, 0.6)            # auriculaire : pli court (il est plus petit)
    # bouts des doigts rentrés contre la paume : petits arcs (ongle vu de bout), pas de contour fermé
    for y0, y1 in ((-14.5, -4.5), (-4.5, 5.5), (5.5, 15.5)):
        ym = (y0 + y1) / 2
        c.move_to(kx + 1, y0 + 2); c.curve_to(kx - 3.5, ym - 2, kx - 3.5, ym + 2, kx + 1, y1 - 1.5)
        c.set_source_rgba(*lit(skin, 0.55), 0.75); c.set_line_width(lw * 0.6); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    # pli de la paume, doux, derrière les bouts des doigts
    _crease(c, [(kx - 6, -15), (kx - 8, 0), (kx - 6, 15)], skin, lw, 0.3, 0.7)
    # pouce : par-dessus le haut du poing, bout vers les doigts
    if pouce:
        thumb = [(14, -15), (32, -22), (xe - 12, -19)]
        _capsule(c, thumb, 12.5, lit(skin, 1.03), ink, lw * 0.85)
    c.restore()

# ---------------------------------------------------------------- téléphone vu de dos dans la main
def main_tel_dos(c, wrist, ang, size, skin, mirror=False, coque=(0.15, 0.15, 0.19), lueur=True, ink=INK):
    """Tél tenu par la main, l'écran tourné vers le perso : on voit la coque et le bloc photo.
    L'axe long du tél suit l'axe local y ; la main l'enserre au milieu-bas."""
    lw = _lw(size)
    pw, ph = 36, 76

    def phone(c):
        c.translate(58, -24)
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
    # annulaire + auriculaire repliés, majeur et paume : UNE silhouette (charte : pas de doigts en pilules)
    mid = [(44, -2), (70, -3), (88, 1)]
    def palm():
        _smooth(c, [(0, -13), (26, -15), (46, -13), (58, 2), (54, 15), (24, 14), (0, 12)])
    _hand(c, [('cap', mid, 11, lit(skin, 0.9)), ('path', palm, skin)], skin, ink, lw)
    c.save(); palm(); c.clip(); g = cairo.LinearGradient(0, -14, 0, 14)
    g.add_color_stop_rgba(0, *lit(skin, 1.1), 0.5); g.add_color_stop_rgba(1, *shade, 0.8); c.set_source(g); c.paint(); c.restore()
    _crease(c, [(56, 6), (46, 7)], skin, lw, 0.8, 0.58); _crease(c, [(53, 11.5), (44, 12)], skin, lw, 0.7, 0.6)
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
def main_tel_pov(c, cx, cy, w, h, skin, gauche=True, rot=0.0, ecran=None, coque=(0.07, 0.07, 0.09), ink=INK, lw=3.4, r=None,
                 manche=None, bras=0.12, manche_y=0.7):
    """Tél tenu dans UNE main, écran face à nous.
    Main gauche (gauche=True) : pouce qui entre par le bord gauche et se pose sur l'écran,
    bouts de l'index/majeur/annulaire qui dépassent du bord droit, auriculaire sous le coin bas droit,
    talon de la main et poignet sous le tél. ecran(c, x, y, w, h) dessine l'écran (repère du tél).
    10 déc. (Noë, « pagaie » sous le tél) : le talon de la main se resserre en un vrai poignet (~60 % de la paume),
    puis l'avant-bras s'élargit un peu et part en biais vers l'extérieur (bras, en radians, côté pouce).
    manche = couleur de la manche : si donnée, la manche (avec son bord-côte) commence juste sous le poignet,
    à manche_y * h du centre du tél ; le poignet nu reste court sous le tél."""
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
    tb = math.tan(bras)

    def dx(y):                        # l'avant-bras part en biais vers l'extérieur (côté pouce) sous le talon de la main
        return sg * max(0.0, y - h * 0.55) * tb

    def heel():
        _smooth(c, [(-sg * E * 0.34 + dx(h * 1.05), h * 1.05), (-sg * E * 0.33 + dx(h * 0.66), h * 0.66),
                    (-sg * E * 0.42, h * 0.53), (-sg * E * 0.12, h * 0.43),
                    (sg * E * 0.55, h * 0.44), (sg * (E + w * 0.09), h * 0.34), (sg * (E + w * 0.11), h * 0.17),
                    (sg * (E + w * 0.02), h * 0.07), (sg * E * 0.6, h * 0.5), (sg * E * 0.4 + dx(h * 0.66), h * 0.66),
                    (sg * E * 0.4 + dx(h * 1.05), h * 1.05)])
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
        c.set_source_rgba(*lit(skin, 0.6), 0.8); c.set_line_width(lw * 0.6); c.stroke()
    # manche : le bord-côte serre l'avant-bras juste sous le poignet, la manche s'élargit en descendant (hors champ)
    if manche is not None:
        y0, y1 = h * manche_y, h * 1.6
        def sleeve():
            xl0, xr0 = sg * E * 0.5 + dx(y0), -sg * E * 0.44 + dx(y0)
            xl1, xr1 = sg * E * 0.82 + dx(y1), -sg * E * 0.7 + dx(y1)
            c.move_to(xl0, y0); c.curve_to(sg * E * 0.1 + dx(y0), y0 - h * 0.035, xr0, y0 - h * 0.02, xr0, y0)
            c.line_to(xr1, y1); c.line_to(xl1, y1); c.close_path()
        sleeve(); c.set_source_rgb(*ink); c.set_line_width(lw * 2); c.stroke_preserve(); c.set_source_rgb(*manche); c.fill()
        c.save(); sleeve(); c.clip()
        rib = lit(manche, 1.35, 0.02)                               # bord-côte (élastique), un peu plus clair
        c.rectangle(-w * 2, y0 - h * 0.05, w * 4, h * 0.11); c.set_source_rgb(*rib); c.fill()
        c.set_line_width(lw * 0.5); c.set_source_rgba(0, 0, 0, 0.35)
        for k in range(-6, 7):
            xk = k * w * 0.045 + dx(y0)
            c.move_to(xk, y0 - h * 0.04); c.line_to(xk + dx(y0 + h * 0.06) - dx(y0), y0 + h * 0.06); c.stroke()
        c.move_to(-w * 2, y0 + h * 0.06); c.line_to(w * 2, y0 + h * 0.06); c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(lw * 0.8); c.stroke()
        c.restore()
        c.move_to(sg * E * 0.5 + dx(y0), y0); c.curve_to(sg * E * 0.1 + dx(y0), y0 - h * 0.035, -sg * E * 0.44 + dx(y0), y0 - h * 0.02, -sg * E * 0.44 + dx(y0), y0)
        c.set_source_rgba(1, 0.86, 0.7, 0.18); c.set_line_width(lw * 1.1); c.stroke()      # lumière de l'écran sur le bord de la manche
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
    # 3. devant : 10 déc. (charte de Noë) — plus de bouts de doigts en pastilles posés sur la tranche :
    #    on ne voit que la masse des doigts qui dépasse derrière le tél (étape 1), avec ses plis doux.
    # pouce : sort de l'éminence côté pouce et se pose en diagonale sur le bas de l'écran
    # 10 déc. (Nora/Jade : « boudin détaché de la paume ») : pouce effilé (large à la base, fin au bout), plus court,
    # et sa base se FOND dans l'éminence (pas de contour entre les deux, hors du tél)
    tw = w * 0.16
    bw = w * 0.23
    base = (sg * (E + w * 0.05), h * 0.29)
    tip = (sg * (E - w * 0.27), h * 0.135)
    mid_ = ((base[0] * 0.55 + tip[0] * 0.45), (base[1] * 0.55 + tip[1] * 0.45) + h * 0.012)
    dxn, dyn = tip[0] - base[0], tip[1] - base[1]; Ln = math.hypot(dxn, dyn); ux_, uy_ = dxn / Ln, dyn / Ln; nx_, ny_ = -uy_, ux_
    def thumb():
        _smooth(c, [(base[0] + nx_ * bw / 2, base[1] + ny_ * bw / 2), (mid_[0] + nx_ * bw * 0.4, mid_[1] + ny_ * bw * 0.4),
                    (tip[0] + nx_ * tw / 2, tip[1] + ny_ * tw / 2), (tip[0] + ux_ * tw * 0.5, tip[1] + uy_ * tw * 0.5),
                    (tip[0] - nx_ * tw / 2, tip[1] - ny_ * tw / 2), (mid_[0] - nx_ * bw * 0.36, mid_[1] - ny_ * bw * 0.36),
                    (base[0] - nx_ * bw / 2, base[1] - ny_ * bw / 2), (base[0] - ux_ * bw * 0.3, base[1] - uy_ * bw * 0.3)])
    thumb(); c.set_source_rgb(*ink); c.set_line_width(lw * 1.9); c.stroke_preserve(); c.set_source_rgb(*skin); c.fill()
    c.save()                                                   # base fondue dans l'éminence (hors du tél)
    if sg < 0:
        c.rectangle(-w * 10, -h, w * 10 - E - 4, h * 3)
    else:
        c.rectangle(E + 4, -h, w * 10, h * 3)
    c.clip(); heel(); c.clip()
    heel(); c.set_source_rgb(*skin); c.fill()
    g = cairo.LinearGradient(0, -h * 0.1, 0, h * 0.8); g.add_color_stop_rgba(0, *shade, 0.75); g.add_color_stop_rgba(1, *shade, 0.05)
    heel(); c.set_source(g); c.fill()
    c.restore()
    c.save()                                                   # contour extérieur de l'éminence, repassé par-dessus
    if sg < 0:
        c.rectangle(-w * 10, -h, w * 10 - E - 4, h * 3)
    else:
        c.rectangle(E + 4, -h, w * 10, h * 3)
    c.clip(); heel(); c.set_source_rgb(*ink); c.set_line_width(lw * 2); c.stroke(); c.restore()
    _nail(c, tip, (ux_, uy_), tw, skin, 0.6)
    c.move_to(mid_[0] + nx_ * bw * 0.3, mid_[1] + ny_ * bw * 0.3); c.line_to(mid_[0] - nx_ * bw * 0.25, mid_[1] - ny_ * bw * 0.25)
    c.set_source_rgba(*lit(skin, 0.6), 0.45); c.set_line_width(lw * 0.6); c.stroke()
    c.restore()


# ---------------------------------------------------------------- main posée sur une barre / un rebord (vue de profil)
def main_posee(c, wrist, ang, size, skin, mirror=False, ink=INK, chute=1.0):
    """10 déc. (balcon : main sur la rambarde). Main vue côté pouce, couchée à plat sur un rebord horizontal
    (main courante, table, rebord de fenêtre) : le dessous de la main est à y local = +12 (la surface).
    Le dos de la main (-y) est vers le haut ; les doigts s'allongent sur le rebord puis leurs bouts retombent
    par-dessus l'arête (chute 0..1) ; le pouce, détendu, s'appuie contre la face avant du rebord, côté nous."""
    lw = _lw(size)
    _frame(c, wrist, ang, size, mirror)
    shade = lit(skin, 0.8)
    d = 14 * chute
    # auriculaire, annulaire, majeur + paume : UNE silhouette, doigts couchés dont les bouts retombent
    parts = []
    for k, (dy, L, wd) in enumerate(((-1.5, 74, 9.5), (-3.5, 80, 10.5), (-5.5, 84, 11))):
        x0 = 44 + 2 * k
        parts.append(('cap', [(x0, dy + 2), (x0 + L * 0.42, dy + 1), (x0 + L * 0.55, dy + 3 + d * 0.5), (x0 + L * 0.6, dy + 8 + d)],
                      wd, lit(skin, 0.84 + 0.04 * k)))
    def palm():
        _smooth(c, [(0, -12), (24, -15), (46, -12), (54, -3), (52, 10), (26, 12), (0, 11)])
    parts.append(('path', palm, skin))
    _hand(c, parts, skin, ink, lw)
    c.save(); palm(); c.clip(); g = cairo.LinearGradient(0, -14, 0, 14)
    g.add_color_stop_rgba(0, *lit(skin, 1.12), 0.55); g.add_color_stop_rgba(1, *shade, 0.85); c.set_source(g); c.paint(); c.restore()
    # index (devant), le plus visible, avec ses articulations
    idx = [(42, -8), (64, -9), (80, -6 + d * 0.4), (86, 2 + d)]
    _capsule(c, idx, 11.5, skin, ink, lw * 0.8)
    for (px, py) in ((62, -9), (79, -6 + d * 0.4)):
        c.move_to(px - 1, py - 5); c.line_to(px + 1, py + 4)
        c.set_source_rgba(*lit(skin, 0.6), 0.6); c.set_line_width(lw * 0.55); c.stroke()
    # pouce : part de la base de la paume, descend contre la face avant du rebord (sous la ligne de surface)
    thumb = [(10, 2), (28, 10), (44, 17)]
    _capsule(c, thumb, 12.5, lit(skin, 0.97), ink, lw * 0.8)
    if size >= 90:
        _nail(c, (86, 2 + d), (0.35, 0.94), 11.5, skin)
        _nail(c, (44, 17), (0.94, 0.33), 12.5, skin)
    c.restore()


# ---------------------------------------------------------------- pince : petit objet tenu entre pouce et index
def main_pince(c, wrist, ang, size, skin, mirror=False, objet=None, ink=INK):
    """10 déc., tour 2 (Nora : « doigts enchevêtrés, l'écouteur traverse la main »). Silhouette simple, vue côté pouce,
    doigts vers +x : un poing (majeur, annulaire, auriculaire repliés en trois bosses nettes sous la paume), l'index
    tendu au-dessus (+y) et le pouce (-y) dont les DEUX BOUTS se rejoignent en pince en (90, -1), en avant de la main.
    objet(c) dessine l'objet pincé (repère local) : il doit partir de la pince vers +x (il ne traverse pas la main).
    Renvoie (pince, bout) en repère monde : la pince (90, -1) et le point (108, -1) au-delà (l'objet tenu)."""
    lw = _lw(size)
    _frame(c, wrist, ang, size, mirror)
    shade = lit(skin, 0.8)
    def palm():
        _smooth(c, [(0, -12), (22, -15), (44, -13), (58, -6), (60, 6), (50, 17), (24, 16), (0, 12)])
    palm(); c.set_source_rgb(*ink); c.set_line_width(2 * lw); c.stroke_preserve(); c.set_source_rgb(*skin); c.fill()
    c.save(); palm(); c.clip(); g = cairo.LinearGradient(0, -14, 0, 18)
    g.add_color_stop_rgba(0, *lit(skin, 1.1), 0.5); g.add_color_stop_rgba(1, *shade, 0.85); c.set_source(g); c.paint(); c.restore()
    for (x_, y_) in ((48, 4), (46, 10.5), (43, 16)):            # phalanges repliées : petits traits sur la tranche du poing
        c.move_to(x_, y_); c.line_to(x_ + 11, y_ + 1)
        c.set_source_rgba(*lit(skin, 0.62), 0.6); c.set_line_width(lw * 0.5); c.stroke()
    # index : part du haut du poing, tendu, son bout se pose sous la pince
    _capsule(c, [(46, 2), (70, 5), (90, 4)], 11, skin, ink, lw * 0.85)
    c.move_to(68, 0); c.line_to(69, 10); c.set_source_rgba(*lit(skin, 0.6), 0.6); c.set_line_width(lw * 0.55); c.stroke()
    if objet is not None:
        c.save(); objet(c); c.restore()
    # pouce : longe le dos du poing, son bout rejoint celui de l'index
    _capsule(c, [(10, -10), (38, -16), (66, -12), (90, -6)], 12, lit(skin, 1.03), ink, lw * 0.85)
    if size >= 60:
        _nail(c, (90, -6), (0.97, 0.22), 12, skin, 0.7)
    c.restore()
    return _to_world(wrist, ang, size, mirror, (90, -1)), _to_world(wrist, ang, size, mirror, (108, -1))


# ---------------------------------------------------------------- clope vue de dos (silhouette simple, petite taille)
def main_clope_dos(c, wrist, ang, size, skin, mirror=False, ink=INK, longueur=56):
    """10 déc., tour 2 (Nora : « doigts empilés en colonne, la clope traverse l'amas »). Main levée vue de DOS,
    doigts vers +x : index et majeur tendus en léger V, annulaire et auriculaire repliés, pouce replié contre le côté.
    La clope passe DANS le creux du V, à mi-hauteur des doigts : devant le majeur, derrière l'index ; le filtre dépasse
    à peine côté index (-y), le bout incandescent part vers +y (côté auriculaire).
    Renvoie la position de la braise (repère monde)."""
    lw = _lw(size)
    _frame(c, wrist, ang, size, mirror)
    shade = lit(skin, 0.84)
    def palm():
        _smooth(c, [(0, -15), (26, -21), (48, -20), (52, 0), (49, 19), (26, 21), (0, 15)])
    idx = [(42, -13), (64, -17), (84, -20)]            # index, un peu écarté
    mid = [(44, -3), (68, -1), (90, 1)]                # majeur
    # pouce replié contre le côté de la main (côté -y), bout vers l'index
    th = [(10, -14), (26, -26), (42, -25)]
    # silhouette
    c.set_source_rgb(*ink); c.set_line_width(2 * lw); palm(); c.stroke()
    for pts, wd in ((idx, 12), (mid, 12.5), (th, 13)):
        _capsule(c, pts, wd, skin, ink, lw, ink_only=True)
    # majeur (derrière la clope)
    _capsule(c, mid, 12.5, lit(skin, 0.95), ink, lw, fill_only=True)
    palm(); c.set_source_rgb(*skin); c.fill()
    _crease(c, [(52, 7), (44, 8)], skin, lw, 0.75, 0.6); _crease(c, [(50, 13.5), (43, 14)], skin, lw, 0.7, 0.6)
    c.save(); palm(); c.clip(); g = cairo.LinearGradient(0, -22, 0, 22)
    g.add_color_stop_rgba(0, *shade, 0); g.add_color_stop_rgba(1, *shade, 0.8); c.set_source(g); c.paint(); c.restore()
    for (x_, y_) in ((44, -13), (46, -3)):              # jointures
        c.move_to(x_, y_ - 3); c.line_to(x_ + 2, y_ + 3); c.set_source_rgba(*lit(skin, 0.6), 0.55); c.set_line_width(lw * 0.6); c.stroke()
    # clope : en travers des deux doigts, dans le creux du V
    cx_ = 70
    p0 = (cx_ + 1, -24); p1 = (cx_ - 4, -24 + longueur)
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    _poly(c, [p0, p1]); c.set_source_rgb(*ink); c.set_line_width(8 + 2 * lw * 0.7); c.stroke()
    _poly(c, [p0, p1]); c.set_source_rgb(1.0, 0.99, 0.96); c.set_line_width(8); c.stroke()
    def at(k):
        return (p0[0] + (p1[0] - p0[0]) * k / longueur, p0[1] + (p1[1] - p0[1]) * k / longueur)
    _poly(c, [p0, at(11)]); c.set_source_rgb(0.9, 0.64, 0.36); c.set_line_width(8); c.stroke()      # filtre
    _poly(c, [at(longueur - 5), p1]); c.set_source_rgb(0.42, 0.4, 0.4); c.set_line_width(8); c.stroke()
    _poly(c, [at(longueur - 2.5), p1]); c.set_source_rgb(1, 0.5, 0.12); c.set_line_width(8); c.stroke()
    # index (devant la clope) puis pouce
    _capsule(c, idx, 12, skin, ink, lw * 0.75)
    _capsule(c, th, 13, lit(skin, 0.95), ink, lw * 0.75)
    if size >= 90:
        _nail(c, idx[-1], (0.98, -0.15), 12, skin)
        _nail(c, mid[-1], (1.0, 0.08), 12.5, skin)
    c.restore()
    return _to_world(wrist, ang, size, mirror, p1)
