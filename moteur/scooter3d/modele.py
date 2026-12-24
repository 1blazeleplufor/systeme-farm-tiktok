"""Modèles 3D du gros scooter (type T-Max), du pilote, de la passagère, des voitures et des passants.

Usage : python modele.py dossier_sortie
Chaque pièce est écrite dans <dossier>/<piece>.npz (v = sommets, f = triangles).
"""
import os
import sys
from multiprocessing import Pool

import numpy as np

from sdf import (Grille, boite, capsule, courbe, ellipsoide, polygone, profil,
                 smax, smin, union)

AV, AR, R = 0.80, -0.78, 0.285          # axes des roues et rayon


# ------------------------------------------------------------------ scooter
# Profils relevés sur la photo studio de profil du T-Max 560 (en pixels), convertis en mètres.
def P(*pts):
    return [((x - 898) / 350 - 0.78, (493 - z) / 340) for x, z in pts]


def lin(x, xs, ys):
    """Interpolation linéaire : donne des carrosseries à facettes, avec des arêtes nettes."""
    return np.interp(x, xs, ys).astype(np.float32)


def panneau(g, pts, w, x0=0.0, k=0.010, rond=0.006, epais=None):
    """Panneau extrudé ; epais = simple coque de cette épaisseur, ouverte vers l'intérieur."""
    ax = np.abs(g.X) if x0 == 0 else np.abs(g.X - x0)
    d = smax(polygone(g.Y, g.Z, pts) + rond, ax - w + rond, k) - rond
    return d if epais is None else smax(d, (w - epais) - ax, 0.004)


def rainure(g, pts, prof=0.005, larg=0.004):
    c = np.full(np.broadcast_shapes(g.Y.shape, g.Z.shape), 9.0, np.float32)
    for a, b in zip(pts, pts[1:]):
        a, b = np.array(a), np.array(b)
        ab = b - a
        t = np.clip(((g.Y - a[0]) * ab[0] + (g.Z - a[1]) * ab[1]) / (ab @ ab), 0, 1)
        c = np.minimum(c, np.hypot(g.Y - a[0] - t * ab[0], g.Z - a[1] - t * ab[1]))
    return prof * np.exp(-(c / larg) ** 2) * (np.abs(g.X) > 0.05)


def capot():
    """Face avant peinte, large et à facettes, avec le bec et les yeux creusés."""
    g = Grille((-0.28, 0.24, 0.50), (0.28, 0.90, 1.02), 0.0045)
    w = lin(g.Y, [0.26, 0.42, 0.62, 0.76, 0.87], [0.250, 0.240, 0.200, 0.135, 0.050])
    w = w * lin(g.Z, [0.54, 0.70, 0.84, 0.98], [0.74, 0.94, 1.0, 0.84])
    d = panneau(g, P((1281, 168), (1310, 157), (1385, 157), (1425, 186), (1468, 220), (1471, 242), (1447, 268), (1440, 292),
                     (1400, 305), (1345, 264), (1291, 228)), w, k=0.014)
    # yeux : creux inclinés, plus hauts vers l'extérieur
    ax = np.abs(g.X)
    oeil = np.maximum(np.maximum(0.028 - ax, ax - 0.172), np.abs(g.Z - (0.752 + 0.34 * (ax - 0.03))) - 0.010 - 0.16 * ax)
    d = d + 0.016 * (1 / (1 + np.exp(np.clip(oeil / 0.0022, -30, 30)))) * (g.Y > 0.52)
    d = d + rainure(g, P((1300, 172), (1352, 228), (1432, 262)), 0.004) + rainure(g, P((1385, 158), (1372, 196), (1300, 172)), 0.003)
    return g.maillage(d - 0.004 * np.exp(-(g.X / 0.02) ** 2) * (g.Y > 0.6))


def corps_noir():
    """Tunnel central, tablier, planchers, bavolets : plastique noir mat."""
    g = Grille((-0.31, -0.62, 0.13), (0.31, 0.78, 0.98), 0.0055)
    tunnel = panneau(g, P((995, 294), (1070, 262), (1135, 234), (1160, 223), (1195, 226), (1230, 272), (1245, 330), (1210, 396), (1120, 390), (1040, 347)),
                     lin(g.Z, [0.28, 0.50, 0.70, 0.80], [0.165, 0.165, 0.150, 0.085]) + 0.03 * lin(g.Y, [-0.5, -0.25], [1, 0]), k=0.022, rond=0.012)
    tunnel = tunnel + rainure(g, P((1010, 300), (1090, 268), (1165, 246), (1222, 276))) + rainure(g, P((1120, 352), (1165, 330), (1228, 318)), 0.007, 0.006)
    noyau = panneau(g, P((1262, 262), (1290, 246), (1385, 318), (1345, 372), (1337, 440), (1240, 440), (1205, 392), (1240, 330), (1236, 280)), 0.225, k=0.02)
    # jambage en boomerang, qui descend de la face avant jusqu'au plancher
    jambage = panneau(g, P((1262, 256), (1277, 172), (1288, 230), (1345, 268), (1402, 308), (1440, 294), (1412, 330), (1362, 376), (1345, 442), (1316, 443),
                           (1326, 372), (1364, 322), (1290, 262)), lin(g.Z, [0.15, 0.38, 0.60, 0.95], [0.272, 0.288, 0.270, 0.246]), k=0.012)
    plancher = panneau(g, P((1108, 372), (1140, 359), (1215, 359), (1335, 366), (1338, 440), (1240, 443), (1150, 412)), 0.284, k=0.012)
    plancher = np.minimum(plancher, np.minimum.reduce([boite(g, (s * 0.225, 0.02 + 0.045 * i, 0.397), (0.045, 0.012, 0.006), 0.005) for s in (-1, 1) for i in range(5)]))
    sous = panneau(g, P((900, 240), (965, 272), (1050, 276), (1010, 335), (950, 300)), 0.150, k=0.02)
    menton = panneau(g, P((1440, 262), (1464, 246), (1452, 288), (1412, 322), (1395, 312)), 0.115, k=0.012)
    d = np.minimum.reduce(np.broadcast_arrays(tunnel, noyau, jambage, plancher, sous, menton))
    return g.maillage(smax(d, -(np.hypot(g.Y - AV, g.Z - R) - 0.325), 0.012))


def coque_ar():
    """Queue peinte, effilée, et les deux poignées passager."""
    g = Grille((-0.24, -1.06, 0.60), (0.24, -0.26, 1.02), 0.0045)
    w = lin(g.Y, [-1.03, -0.92, -0.72, -0.46, -0.30], [0.108, 0.142, 0.188, 0.205, 0.180]) * lin(g.Z, [0.62, 0.76, 0.93], [0.88, 1.0, 0.86])
    d = panneau(g, P((820, 180), (852, 178), (885, 184), (945, 214), (1064, 260), (1045, 281), (965, 275), (905, 240), (862, 227), (816, 211), (811, 192)), w, k=0.012)
    d = d + rainure(g, P((850, 206), (925, 232), (1040, 270)), 0.004)
    rails = [capsule(g, a, b, 0.0115, aplat=(1, 1, 1.25)) for s in (-1, 1) for a, b in
             (((s * 0.165, -0.60, 0.90), (s * 0.192, -0.72, 0.965)), ((s * 0.192, -0.72, 0.965), (s * 0.165, -0.93, 0.985)), ((s * 0.165, -0.93, 0.985), (s * 0.095, -0.97, 0.945)))]
    return g.maillage(np.minimum(d, union(rails, 0.012)))


def lame():
    """Lame peinte au bas de caisse et aile avant."""
    g = Grille((-0.31, -0.22, 0.13), (0.31, 1.06, 0.68), 0.005)
    bas = panneau(g, P((1111, 380), (1205, 392), (1308, 440), (1238, 446), (1150, 414)), 0.291, k=0.008, rond=0.004)
    r, ang = np.hypot(g.Y - AV, g.Z - R), np.arctan2(g.Z - R, g.Y - AV)
    aile = smax(np.abs(r - 0.313 - 0.022 * np.exp(-((ang - 0.75) / 0.35) ** 2)) - 0.006,
                np.abs(g.X) - lin(ang, [0.60, 1.2, 2.3], [0.022, 0.066, 0.074]), 0.008)
    aile = smax(aile, np.maximum(0.60 - ang, ang - 2.2) * 0.3, 0.006)
    return g.maillage(np.minimum(bas, aile))


def selle():
    """Selle à deux étages, dosseret du pilote, surpiqûres."""
    g = Grille((-0.21, -0.94, 0.66), (0.21, -0.08, 1.0), 0.0045)
    w = lin(g.Y, [-0.92, -0.72, -0.52, -0.32, -0.10], [0.105, 0.165, 0.150, 0.172, 0.105])
    d = panneau(g, P((853, 186), (870, 176), (930, 177), (962, 185), (1000, 214), (1080, 223), (1136, 226), (1131, 240), (1070, 265), (985, 236), (930, 208), (880, 194)), w, k=0.035, rond=0.016)
    dos = panneau(g, P((962, 188), (985, 178), (1003, 188), (1022, 216), (985, 222)), 0.105, k=0.03, rond=0.012)
    d = smin(d, dos, 0.012)
    cout = np.minimum(np.abs(np.abs(g.X) - w * 0.70), np.abs(g.Y + 0.61))
    return g.maillage(d + 0.0035 * np.exp(-(cout / 0.004) ** 2))


def mecanique():
    """Moteur, bras oscillant, guidon, leviers, maîtres-cylindres, béquille, repose-pieds."""
    g = Grille((-0.48, -0.86, 0.10), (0.48, 0.84, 1.16), 0.006)
    p = [panneau(g, P((985, 338), (1130, 372), (1165, 428), (1080, 440), (1010, 428), (980, 385)), 0.135, k=0.02)]
    for s in (-1, 1):
        ep = 0.030 if s > 0 else 0.042                    # carter de courroie plus gros à gauche
        p += [smax(capsule(g, (s * 0.135, -0.30, 0.345), (s * 0.128, AR, R), 0.062, 0.036), np.abs(g.X - s * 0.132) - ep, 0.008),
              capsule(g, (s * 0.10, -0.42, 0.42), (s * 0.115, -0.66, 0.33), 0.024),
              capsule(g, (s * 0.030, 0.30, 1.01), (s * 0.20, 0.255, 1.085), 0.013),
              capsule(g, (s * 0.20, 0.255, 1.085), (s * 0.40, 0.18, 1.075), 0.0125),
              boite(g, (s * 0.225, 0.245, 1.085), (0.034, 0.022, 0.024), 0.008),
              boite(g, (s * 0.175, 0.300, 1.118), (0.032, 0.022, 0.020), 0.006),
              capsule(g, (s * 0.20, 0.300, 1.09), (s * 0.27, 0.318, 1.078), 0.0075, 0.006),
              capsule(g, (s * 0.27, 0.318, 1.078), (s * 0.385, 0.262, 1.070), 0.006, 0.0075),
              capsule(g, (s * 0.15, -0.50, 0.44), (s * 0.31, -0.535, 0.445), 0.013, 0.015),
              capsule(g, (s * 0.10, -0.42, 0.40), (s * 0.17, -0.50, 0.445), 0.016)]
    p += [capsule(g, (-0.13, AR, R), (0.13, AR, R), 0.024), capsule(g, (-0.105, AV, R), (0.105, AV, R), 0.020),
          capsule(g, (-0.13, -0.18, 0.20), (-0.17, -0.36, 0.19), 0.011), capsule(g, (0.10, -0.26, 0.21), (0.10, -0.42, 0.20), 0.014),
          capsule(g, (-0.10, -0.30, 0.17), (0.12, -0.30, 0.17), 0.016)]
    return g.maillage(np.minimum.reduce(np.broadcast_arrays(*p)))


def carters():
    """Carters ronds de part et d'autre du moteur, à trois branches."""
    g = Grille((-0.21, -0.36, 0.23), (0.21, -0.14, 0.46), 0.004)
    y, z = g.Y + 0.25, g.Z - 0.345
    r, a = np.hypot(y, z), np.arctan2(z, y)
    ax = np.abs(g.X)
    b = (a + np.pi / 3) % (2 * np.pi / 3) - np.pi / 3
    fond = smax(r - 0.092, np.abs(ax - 0.15) - 0.030, 0.006)
    bras = smax(smax(np.abs(r * np.sin(b)) - 0.014, np.maximum(r - 0.086, -np.cos(b)), 0.004), np.abs(ax - 0.17) - 0.022, 0.004)
    return g.maillage(np.minimum(np.minimum(fond, bras), smax(r - 0.030, np.abs(ax - 0.17) - 0.026, 0.006)))


def fourche():
    g = Grille((-0.13, 0.58, 0.22), (0.13, 0.86, 0.66), 0.004)
    p = []
    for s in (-1, 1):
        haut, bas = np.array([s * 0.098, 0.655, 0.62]), np.array([s * 0.098, AV - 0.012, R])
        p += [capsule(g, haut + (bas - haut) * 0.55, bas, 0.028, 0.024), capsule(g, bas - [0, 0.0, 0.004], bas + [0, 0.012, 0.0], 0.034)]
    # flasques noirs de l'aile, fixés à la fourche
    flasque = smax(polygone(g.Y, g.Z, [(0.66, 0.58), (0.80, 0.60), (0.79, 0.50), (0.755, 0.37), (0.725, 0.40), (0.70, 0.50)]) + 0.004, np.abs(np.abs(g.X) - 0.076) - 0.005, 0.004)
    return g.maillage(np.minimum.reduce(np.broadcast_arrays(*p, flasque)))


def retros():
    """Rétroviseurs en losange sur bras fins."""
    g = Grille((-0.54, 0.44, 0.93), (0.54, 0.66, 1.30), 0.0045)
    ax = np.abs(g.X)
    tete = polygone(ax, g.Z, [(0.315, 1.185), (0.345, 1.262), (0.475, 1.268), (0.505, 1.232), (0.440, 1.158), (0.350, 1.150)]) + 0.008
    tete = smax(tete, np.abs(g.Y - 0.555 - 0.10 * (ax - 0.4)) - lin(tete, [-0.05, 0.0], [0.030, 0.012]), 0.010) - 0.006
    bras = [capsule(g, a, b, r1, r2) for s in (-1, 1) for a, b, r1, r2 in
            (((s * 0.205, 0.555, 0.955), (s * 0.255, 0.565, 1.02), 0.015, 0.010), ((s * 0.255, 0.565, 1.02), (s * 0.385, 0.570, 1.175), 0.010, 0.010))]
    return g.maillage(np.minimum(tete, union(bras, 0.010)))


def pot():
    """Silencieux anguleux relevé le long de la roue arrière, côté droit."""
    g = Grille((0.09, -1.0, 0.26), (0.29, -0.40, 0.76), 0.004)
    corps_ = panneau(g, P((838, 246), (878, 252), (992, 352), (986, 379), (952, 374), (862, 294), (836, 264)), 0.052, x0=0.195, k=0.024, rond=0.010)
    sortie = capsule(g, tuple([0.195, *P((850, 262))[0]]), tuple([0.195, *P((822, 244))[0]]), 0.026)
    return g.maillage(smax(corps_, -sortie, 0.004))


def pot_garde():
    """Pare-chaleur en deux plaques, vissées sur le silencieux."""
    g = Grille((0.22, -1.0, 0.30), (0.275, -0.42, 0.74), 0.0035)
    a = panneau(g, P((846, 252), (876, 258), (925, 302), (905, 318), (866, 284), (846, 264)), 0.010, x0=0.250, k=0.006, rond=0.004)
    b = panneau(g, P((930, 307), (985, 354), (978, 368), (955, 364), (910, 322)), 0.010, x0=0.250, k=0.006, rond=0.004)
    return g.maillage(np.minimum(a, b))


def bavette():
    """Support de plaque, garde-boue de roue, clignotants."""
    g = Grille((-0.17, -1.16, 0.44), (0.17, -0.44, 0.82), 0.0045)
    bras = panneau(g, P((842, 226), (874, 240), (826, 284), (800, 336), (786, 334), (800, 268)), lin(g.Z, [0.45, 0.62, 0.78], [0.095, 0.040, 0.075]), k=0.010)
    r, a = np.hypot(g.Y - AR, g.Z - R), np.arctan2(g.Z - R, g.Y - AR)
    hug = smax(smax(np.abs(r - 0.312) - 0.005, np.abs(g.X) - 0.082, 0.008), np.maximum(0.65 - a, a - 1.9) * 0.3, 0.008)
    cl = [capsule(g, (s * 0.04, -1.02, 0.615), (s * 0.125, -1.04, 0.625), 0.010, 0.017, (1, 0.8, 1.2)) for s in (-1, 1)]
    return g.maillage(np.minimum.reduce(np.broadcast_arrays(bras, hug, *cl)))


def tete_fourche():
    """Casquette noire sous la bulle et tableau de bord."""
    g = Grille((-0.22, 0.26, 0.92), (0.22, 0.72, 1.13), 0.005)
    w = lin(g.Y, [0.30, 0.45, 0.66], [0.17, 0.185, 0.10]) * lin(g.Z, [0.93, 1.10], [1.0, 0.72])
    return g.maillage(panneau(g, P((1290, 160), (1300, 142), (1330, 128), (1352, 122), (1400, 160), (1388, 168)), w, k=0.02))


def jante():
    """Dix branches fines groupées par deux."""
    g = Grille((-0.075, -0.215, -0.215), (0.075, 0.215, 0.215), 0.0035)
    r, a, ax = np.hypot(g.Y, g.Z), np.arctan2(g.Z, g.Y), np.abs(g.X)
    cercle = smax(np.abs(r - 0.196) - 0.009, ax - 0.058, 0.006)
    moyeu = smax(r - 0.040, ax - 0.052, 0.008)
    n = 5
    b = (a + np.pi / n) % (2 * np.pi / n) - np.pi / n
    bras = np.abs(np.abs(r * np.sin(b)) - 0.012 - 0.17 * r) - 0.0065
    bras = smax(smax(bras, ax - lin(r, [0.03, 0.19], [0.030, 0.016]), 0.005), np.maximum(r - 0.196, -np.cos(b)), 0.005)
    return g.maillage(smin(smin(cercle, moyeu, 0.008), bras, 0.009))


def pneu(large):
    g = Grille((-0.10, -0.30, -0.30), (0.10, 0.30, 0.30), 0.0035)
    r, a = np.hypot(g.Y, g.Z), np.arctan2(g.Z, g.Y)
    ax = np.abs(g.X)
    q = np.hypot(np.maximum(ax - large * 0.42, 0), (r - 0.232))
    d = smax(smax(q - 0.053, 0.200 - r, 0.005), ax - large, 0.01)
    # sculptures sport : longues entailles en biais, décalées d'un côté à l'autre
    ph = (a * 11 / (2 * np.pi) + ax * 7.5 + 0.5 * (g.X > 0)) % 1 - 0.5
    return g.maillage(d + 0.0045 * np.exp(-(ph / 0.045) ** 2) * (r > 0.252) * (ax > 0.010) * (ax < large * 0.86))


# --------------------------------------------------------------- personnages
def plis(g, graine, amp):
    """Plis de tissu : ondes de travers, irrégulières."""
    al = np.random.default_rng(graine)
    s = 0
    for _ in range(7):
        k = al.normal(size=3) * np.array([12, 12, 34])
        k2 = al.normal(size=3) * 11
        p, p2 = al.uniform(0, 6.3, 2)
        o = np.sin(k[0] * g.X + k[1] * g.Y + k[2] * g.Z + p
                   + 1.8 * np.sin(k2[0] * g.X + k2[1] * g.Y + k2[2] * g.Z + p2))
        s = s + (1 - np.abs(o)) ** 2
    return amp * (s / 7 - 0.35)


def miroir(p, s):
    return (s * p[0], p[1], p[2])


def boudins(x, pas):
    """Relief matelassé : bourrelets doux séparés par des coutures nettes."""
    return -0.013 * np.abs(np.sin(np.pi * x / pas)) ** 0.6 + 0.004


def le_long(g, a, b):
    a, b = np.array(a), np.array(b)
    ab = b - a
    n = np.linalg.norm(ab)
    return ((g.X - a[0]) * ab[0] + (g.Y - a[1]) * ab[1] + (g.Z - a[2]) * ab[2]) / n


def corps(hanche, genou, cheville, epaule, coude, main, cou, k, muscle):
    """Veste et pantalon d'une personne assise ; k = carrure, muscle = volume des muscles (0 à 1)."""
    g = Grille((-0.46, min(hanche[1], cheville[1]) - 0.3, 0.33), (0.46, max(genou[1], main[1]) + 0.18, cou[2] + 0.08), 0.007)
    veste = []
    ym = (hanche[1] + epaule[1]) / 2
    dos = ym - 0.035
    veste.append(capsule(g, (-0.055, hanche[1] + 0.01, hanche[2] + 0.13), (0.055, hanche[1] + 0.01, hanche[2] + 0.13),
                         0.112 * k))
    veste.append(capsule(g, (0, hanche[1], hanche[2] + 0.14), (0, dos + 0.04, (hanche[2] + epaule[2]) / 2 + 0.03),
                         0.118 * k, 0.128 * k, (0.80, 1, 1)))
    veste.append(capsule(g, (0, dos + 0.03, (hanche[2] + epaule[2]) / 2), (0, epaule[1] - 0.005, epaule[2] - 0.05),
                         0.142 * k, 0.13 * k, (0.72, 1, 1)))
    veste.append(capsule(g, miroir(epaule, -1), epaule, 0.076 * k))
    veste.append(capsule(g, (0, epaule[1], epaule[2]), cou, 0.092 * k, 0.076 * k))
    # dos en V, trapèzes et pectoraux
    H, E = np.array([0, *hanche[1:]]), np.array([0, *epaule[1:]])
    for s in (-1, 1):
        lat = H + (E - H) * 0.70 + np.array([s * 0.112, -0.012, 0])
        veste.append(ellipsoide(g, lat, (0.045 + 0.040 * muscle, 0.075 + 0.035 * muscle, 0.13)))
        veste.append(capsule(g, (s * 0.045, cou[1] - 0.02, cou[2] - 0.05), (s * epaule[0] * 0.8, epaule[1] - 0.012, epaule[2] + 0.02 * muscle),
                             0.05 + 0.018 * muscle, 0.05 + 0.012 * muscle))
        veste.append(ellipsoide(g, E + np.array([s * 0.075, 0.075, -0.09]), (0.085, 0.04 + 0.03 * muscle, 0.075)))
    torse = union(veste, 0.045)
    bras = []
    for s in (-1, 1):
        e, c, h = miroir(epaule, s), miroir(coude, s), miroir(main, s)
        haut = capsule(g, e, c, 0.071 * k, 0.057 * k)
        av = np.array(h) + (np.array(c) - np.array(h)) * 0.20
        bas = capsule(g, c, av, 0.057 * k, 0.043 * k)
        # deltoïde, biceps-triceps, avant-bras
        ea, ca, va = np.array(e), np.array(c), np.array(av)
        haut = smin(haut, ellipsoide(g, ea + (ca - ea) * 0.14 + np.array([s * 0.010, 0, 0.004]), (0.070 + 0.022 * muscle,) * 3), 0.03)
        haut = smin(haut, capsule(g, ea + (ca - ea) * 0.42, ea + (ca - ea) * 0.62, 0.058 + 0.020 * muscle), 0.03)
        bas = smin(bas, capsule(g, ca + (va - ca) * 0.18, ca + (va - ca) * 0.36, 0.050 + 0.015 * muscle), 0.03)
        if k < 1:                                        # doudoune : manches matelassées
            haut = haut + boudins(le_long(g, e, c), 0.062)
            bas = bas + boudins(le_long(g, c, h), 0.055)
        poignet = capsule(g, np.array(av) + (np.array(c) - av) * 0.10, av, 0.046 * k)
        bras.append(smin(smin(haut, bas, 0.02 if k < 1 else 0.035), poignet, 0.008))
    pente = np.array([0, epaule[1] - hanche[1], epaule[2] - hanche[2]])
    if k < 1:
        torse = torse - 0.008 + boudins(le_long(g, (0, hanche[1], hanche[2] + 0.055), np.array([0, hanche[1], hanche[2] + 0.055]) + pente), 0.068)
    else:                                                # blouson : empiècement et couture dans le dos
        h = le_long(g, (0, *hanche[1:]), np.array([0, *hanche[1:]]) + pente)
        torse = torse - 0.006 * (1 / (1 + np.exp((0.36 - h) / 0.003))) + 0.004 * np.exp(-(g.X / 0.004) ** 2) * (h < 0.36)
    veste = smin(torse, np.minimum(*bras), 0.03)
    # col montant
    col = capsule(g, (0, cou[1] - 0.012, cou[2] - 0.055), (0, cou[1], cou[2] - 0.005), 0.082 * k, 0.078 * k)
    veste = smin(veste, col, 0.012)
    # bas de veste élastiqué
    ourlet = smax(capsule(g, (-0.06, hanche[1] + 0.005, hanche[2] + 0.075), (0.06, hanche[1] + 0.005, hanche[2] + 0.075), 0.137 * k),
                  np.abs(g.Z - hanche[2] - 0.075) - 0.026, 0.012)
    veste = smin(smax(veste, (hanche[2] + 0.075) - g.Z, 0.02), ourlet, 0.008)
    jambes = []
    for s in (-1, 1):
        a, b, c = miroir(hanche, s), miroir(genou, s), miroir(cheville, s)
        cuisse = capsule(g, a, b, 0.098 * k, 0.070 * k)
        aa, ba = np.array(a), np.array(b)
        cuisse = smin(cuisse, capsule(g, aa + (ba - aa) * 0.30 + np.array([0, 0, 0.008]), aa + (ba - aa) * 0.66 + np.array([0, 0, 0.006]),
                                      0.086 * k + 0.018 * muscle, 0.072 * k + 0.018 * muscle), 0.03)
        tibia = capsule(g, b, c, 0.068 * k, 0.050 * k)
        mollet = ellipsoide(g, tuple((np.array(b) * 0.62 + np.array(c) * 0.38) + np.array([0, -0.018, 0])),
                            (0.062 * k, 0.066 * k + 0.012 * muscle, 0.12 * k))
        jambes.append(smin(smin(cuisse, tibia, 0.03), mollet, 0.03))
    bassin = capsule(g, (-0.065, hanche[1] - 0.015, hanche[2] + 0.03), (0.065, hanche[1] - 0.015, hanche[2] + 0.03),
                     0.118 * k)
    pant = smin(smin(jambes[0], jambes[1], 0.02), bassin, 0.05)
    pant = smax(pant, cheville[2] + 0.010 - g.Z, 0.010)    # ourlet au-dessus de la chaussure
    v = g.maillage(veste + plis(g, 3 if k >= 1 else 8, 0.005))
    p = g.maillage(pant + plis(g, 5 if k >= 1 else 9, 0.006))
    return v, p


PILOTE = dict(hanche=(0.085, -0.15, 0.905), genou=(0.215, 0.215, 0.845), cheville=(0.205, 0.105, 0.475),
              epaule=(0.205, -0.035, 1.395), coude=(0.325, 0.125, 1.175), main=(0.335, 0.365, 1.095),
              cou=(0, 0.01, 1.50), k=1.03, muscle=1.0)


def buste(g, zs, ws, ds, ys):
    """Volume à sections elliptiques empilées : demi-largeur, demi-profondeur et avancée selon la hauteur."""
    w, d, y = courbe(g.Z, zs, ws), courbe(g.Z, zs, ds), courbe(g.Z, zs, ys)
    r = np.sqrt((g.X / w) ** 2 + ((g.Y - y) / d) ** 2)
    return smax(smax((r - 1) * np.minimum(w, d) * 0.9, zs[0] - g.Z, 0.014), g.Z - zs[-1], 0.014)


def femme():
    """Passagère : épaules étroites, taille marquée, hanches rondes, jambes fines.
    Dos cambré, bassin en arrière, buste penché vers le pilote."""
    g = Grille((-0.36, -0.82, 0.46), (0.36, 0.12, 1.60), 0.006)
    # doudoune courte et cintrée
    torse = buste(g, [1.075, 1.135, 1.205, 1.27, 1.34, 1.395, 1.435, 1.475, 1.53],
                  [0.155, 0.135, 0.119, 0.125, 0.141, 0.143, 0.112, 0.066, 0.060],
                  [0.134, 0.110, 0.092, 0.098, 0.103, 0.095, 0.080, 0.064, 0.058],
                  [-0.592, -0.565, -0.537, -0.517, -0.492, -0.466, -0.446, -0.428, -0.412])
    poitrine = [ellipsoide(g, (s * 0.058, -0.425, 1.325), (0.064, 0.060, 0.062)) for s in (-1, 1)]
    torse = smin(torse, union(poitrine, 0.02), 0.035)
    h = g.Z + 0.25 * (g.Y + 0.5)                          # coutures qui suivent l'inclinaison du dos
    torse = torse + 0.48 * boudins(h - 1.02, 0.052) * (g.Z < 1.46)
    bras = []
    for s in (-1, 1):
        e, c, m = (s * 0.144, -0.452, 1.400), (s * 0.222, -0.275, 1.222), (s * 0.172, -0.045, 1.142)
        haut = capsule(g, e, c, 0.050, 0.041) + 0.34 * boudins(le_long(g, e, c), 0.048)
        bas = capsule(g, c, m, 0.041, 0.032) + 0.34 * boudins(le_long(g, c, m), 0.046)
        poignet = capsule(g, np.array(m) + (np.array(c) - m) * 0.09, m, 0.034)
        bras.append(smin(smin(haut, bas, 0.018), poignet, 0.006))
    veste = smin(torse, np.minimum(*bras), 0.028)
    ourlet = np.sqrt((g.X / 0.158) ** 2 + ((g.Y + 0.592) / 0.138) ** 2) - 1
    veste = smin(veste, smax(ourlet * 0.13, np.abs(g.Z - 1.078) - 0.015, 0.010), 0.006)
    col = smax(np.hypot(g.X, g.Y + 0.418 - 0.25 * (g.Z - 1.5)) - 0.066, np.abs(g.Z - 1.505) - 0.028, 0.012)
    veste = smin(veste, col, 0.008)
    # pantalon taille haute, moulant
    pant = buste(g, [0.98, 1.03, 1.08, 1.13, 1.17], [0.138, 0.144, 0.136, 0.116, 0.100], [0.105, 0.116, 0.112, 0.094, 0.082],
                 [-0.625, -0.625, -0.608, -0.572, -0.552])
    fesses = union([ellipsoide(g, (s * 0.066, -0.622, 1.022), (0.080, 0.082, 0.080)) for s in (-1, 1)], 0.06)
    pant = smin(pant, fesses, 0.05)
    jambes = []
    for s in (-1, 1):
        a, b, c = np.array([s * 0.095, -0.585, 1.018]), np.array([s * 0.238, -0.205, 0.925]), np.array([s * 0.262, -0.352, 0.530])
        cuisse = smin(capsule(g, a, b, 0.081, 0.052), capsule(g, a + (b - a) * 0.15, a + (b - a) * 0.55, 0.081, 0.070), 0.03)
        tibia = capsule(g, b, c, 0.050, 0.032)
        mollet = ellipsoide(g, b * 0.66 + c * 0.34 + np.array([0, -0.016, 0]), (0.044, 0.050, 0.105))
        jambes.append(smin(smin(cuisse, tibia, 0.025), mollet, 0.03))
    pant = smin(pant, np.minimum(*jambes), 0.03)
    return g.maillage(veste + plis(g, 8, 0.003)), g.maillage(pant + plis(g, 9, 0.0035))


def gants():
    """Mains du pilote fermées autour des poignées, mains de la passagère à plat sur la veste."""
    g = Grille((-0.44, -0.12, 0.98), (0.44, 0.5, 1.22), 0.004)
    t = []
    for s in (-1, 1):
        # dos de la main puis doigts qui s'enroulent, un seul volume
        paume = capsule(g, (s * 0.305, 0.325, 1.108), (s * 0.365, 0.312, 1.105), 0.027, 0.025)
        poignet = capsule(g, (s * 0.318, 0.27, 1.125), (s * 0.33, 0.32, 1.112), 0.030, 0.028)
        doigts = []
        for i in range(4):
            x = 0.298 + 0.022 * i
            y = 0.352 - 0.35 * (x - 0.30)
            doigts.append(smin(capsule(g, (s * x, y - 0.012, 1.118), (s * x, y + 0.030, 1.092), 0.0125),
                               capsule(g, (s * x, y + 0.030, 1.092), (s * x, y + 0.016, 1.055), 0.0118), 0.008))
        pouce = capsule(g, (s * 0.292, 0.315, 1.10), (s * 0.268, 0.365, 1.068), 0.0135)
        t.append(union([paume, poignet, union(doigts, 0.012), pouce], 0.018))
        # main posée, ouverte et détendue
        paume = capsule(g, (s * 0.182, -0.055, 1.142), (s * 0.158, 0.02, 1.125), 0.024, 0.026, (1.3, 1, 1))
        dg = [capsule(g, (s * 0.158, 0.028, 1.148 - 0.017 * i),
                      (s * (0.118 - 0.004 * (i == 1)), 0.092 - 0.006 * abs(i - 1), 1.133 - 0.021 * i), 0.0115, 0.0095)
              for i in range(4)]
        pc = capsule(g, (s * 0.17, -0.02, 1.155), (s * 0.145, 0.03, 1.182), 0.012, 0.010)
        t.append(union([paume, union(dg, 0.010), pc], 0.014))
    return g.maillage(np.minimum.reduce(np.broadcast_arrays(*t)))


def chaussures(lon, x0, y0, z0):
    """Paire de baskets basses : tige, semelle, renforts, lacets. Talon en y0, dessous en z0."""
    e = lon / 0.29
    g = Grille((x0 - 0.075, y0 - 0.02, z0 - 0.01), (x0 + 0.115, y0 + lon + 0.02, z0 + 0.135), 0.0028)
    a = 0.10                                              # pointes légèrement ouvertes
    Y, X = g.Y - y0, g.X - x0
    u, v, h = (Y * np.cos(a) + X * np.sin(a)) / lon, X * np.cos(a) - Y * np.sin(a), (g.Z - z0) / e

    def rond(t1, v1, r1, t2, v2, r2):
        """Contour au sol : cône arrondi en 2D."""
        px, py, ax, ay = (u - t1) * lon, v - v1 * e, (t2 - t1) * lon, (v2 - v1) * e
        t = np.clip((px * ax + py * ay) / (ax * ax + ay * ay), 0, 1)
        return np.hypot(px - t * ax, py - t * ay) - (r1 + (r2 - r1) * t) * e

    pied = smin(rond(.125, 0, .0335, .68, .004, .0455), rond(.68, .004, .0455, .875, -.004, .034), 0.02)
    releve = 0.014 * np.clip((u - 0.74) / 0.26, 0, 1) ** 2  # bout de semelle qui remonte
    dessus = courbe(u, [0, .06, .16, .27, .36, .50, .64, .78, .90, 1.0], [.094, .100, .088, .086, .098, .084, .067, .057, .050, .040])
    haut = smax(pied + 0.004 + 0.20 * np.maximum(h - 0.03, 0), (h - dessus) * e * 0.9, 0.020)
    haut = smax(haut, (0.022 - h) * e, 0.003)
    # col matelassé et ouverture
    col = np.hypot((u - .215) * lon / 1.25, v)
    bord = .096 + .10 * (.215 - u)                        # le col monte un peu vers le tendon
    haut = smin(haut, smax(col - .040 * e, np.maximum(h - bord, .03 - h) * e, 0.010), 0.022)
    haut = smax(haut, -np.maximum(col - .030 * e, (.055 - h) * e), 0.006)
    tige = haut + 0.0016 * np.exp(-((v / 0.0012) ** 2)) * (u < .1)
    # semelle épaisse, rainure et crans
    ep = courbe(u, [0, .35, .7, 1.0], [.034, .031, .026, .024])
    sem = smax(pied - 0.0045, np.maximum(h - ep - releve, releve - h) * e, 0.005)
    sem = sem + 0.0022 * np.exp(-((h - ep * .62 - releve) / 0.0016) ** 2) + 0.0008 * np.sin(u * 260) * (h < 0.008 + releve)
    # renforts posés sur la tige : talon, bout, oeillets, bande latérale
    talon = np.maximum(u - .20 - .9 * (.075 - h), h - .078)
    bout = np.maximum(.735 + 1.1 * (h - .03) - u, h - .052)
    oeillet = np.maximum(np.abs(u - .47) - .135, np.maximum(np.abs(np.abs(v) - .0235 * e) - .0075 * e, .05 - h))
    lateral = np.maximum(np.abs(h - .036 - .10 * (.70 - u)) - .0075, np.abs(u - .47) - .25)
    zone = np.minimum.reduce(np.broadcast_arrays(talon, bout, oeillet, lateral))
    renf = np.maximum(tige - 0.0020, np.clip(zone, -.01, .01))
    lac = [np.maximum(np.hypot((u - .375 - .052 * i) * lon - .10 * v * (-1) ** i, (h - dessus - .0015) * e) - .0040, np.abs(v) - .0235 * e) for i in range(5)]
    lac = np.minimum.reduce(np.broadcast_arrays(*lac))
    sortie = []
    for d in (tige, sem, renf, lac):
        vv, f = g.maillage(d)
        n = len(vv)
        sortie.append((np.concatenate([vv, vv * [-1, 1, 1]]), np.concatenate([f, f[:, ::-1] + n])))
    return sortie


def guidon():
    """Carénage de guidon : potence, capot central et bras larges jusqu'aux commodos, relié au tablier."""
    g = Grille((-0.27, 0.18, 0.90), (0.27, 0.56, 1.15), 0.004)
    p = [boite(g, (0, 0.375, 0.985), (0.075, 0.060, 0.085), 0.025, 0.25),
         capsule(g, (-0.055, 0.345, 1.060), (0.055, 0.345, 1.060), 0.042, None, (1, 0.85, 1.15)),
         boite(g, (0, 0.415, 1.050), (0.105, 0.050, 0.050), 0.018, 0.30)]
    for s in (-1, 1):
        p.append(capsule(g, (s * 0.05, 0.340, 1.060), (s * 0.205, 0.258, 1.083), 0.040, 0.025, (1, 0.8, 1.1)))
    d = union(p, 0.025)
    com = [union([boite(g, (s * 0.222, 0.250, 1.083), (0.022, 0.030, 0.028), 0.009), boite(g, (s * 0.222, 0.222, 1.092), (0.012, 0.010, 0.010), 0.004)], 0.006)
           for s in (-1, 1)]
    return g.maillage(np.minimum(d, np.minimum(*com)))


def casque():
    """Intégral, centré sur l'origine, regard vers +Y. Coque et visière séparées."""
    g = Grille((-0.17, -0.19, -0.19), (0.17, 0.21, 0.17), 0.004)
    d = ellipsoide(g, (0, -0.012, 0.015), (0.128, 0.152, 0.135))
    menton = capsule(g, (-0.03, 0.095, -0.085), (0.03, 0.095, -0.085), 0.052)
    joue = capsule(g, (0, -0.03, -0.07), (0, 0.06, -0.08), 0.105, 0.085, (0.93, 1, 1))
    d = smin(smin(d, menton, 0.07), joue, 0.05)
    d = smax(d, -0.125 - g.Z - 0.12 * g.Y, 0.02)
    a = np.arctan2(np.abs(g.X), g.Y + 0.02)
    # aileron discret à l'arrière et arête sur le dessus
    d = smin(d, boite(g, (0, -0.135, 0.075), (0.055, 0.03, 0.008), 0.007, -0.35), 0.03)
    fen = np.maximum(np.abs(g.Z - 0.018 - 0.03 * np.cos(a)) - 0.047 + 0.012 * a, (a - 1.28) * 0.1)
    coque = smax(d, -(fen + 0.0), 0.004)
    coque = np.maximum(coque, -(d + 0.012) * (fen < 0.004) - 1.0 * (fen >= 0.004))
    vis = smax(np.abs(d + 0.003) - 0.003, fen + 0.0015, 0.003)
    pivot = [smax(np.hypot(g.Y - 0.018, g.Z - 0.02) - 0.022, np.abs(g.X) - 0.137, 0.004)]
    return g.maillage(np.minimum(coque, pivot[0])), g.maillage(vis)


# ------------------------------------------------------------------ voitures
def voiture(genre):
    g = Grille((-1.02, -2.45, 0.1), (1.02, 2.45, 2.0), 0.014)
    ax = np.abs(g.X)
    if genre == "berline":
        car = [(-2.25, 0.42), (-2.3, 0.70), (-2.22, 0.98), (-1.6, 1.04), (0.75, 0.98), (1.7, 0.86), (2.2, 0.70), (2.28, 0.42), (2.1, 0.22), (-2.1, 0.24)]
        toit = [(-1.85, 0.98), (-1.05, 1.40), (-0.35, 1.46), (0.25, 1.40), (1.15, 0.94)]
    elif genre == "compacte":
        car = [(-1.95, 0.40), (-2.0, 0.72), (-1.95, 1.0), (-1.6, 1.06), (0.8, 1.0), (1.6, 0.88), (1.98, 0.70), (2.02, 0.4), (1.9, 0.22), (-1.85, 0.24)]
        toit = [(-1.93, 1.0), (-1.62, 1.44), (-0.6, 1.53), (0.2, 1.47), (1.15, 0.96)]
    else:
        car = [(-2.35, 0.40), (-2.36, 1.1), (-2.3, 1.2), (0.9, 1.2), (1.75, 1.05), (2.2, 0.82), (2.28, 0.4), (2.1, 0.22), (-2.2, 0.24)]
        toit = [(-2.33, 1.1), (-2.26, 1.84), (-1.9, 1.92), (0.5, 1.90), (1.0, 1.75), (1.62, 1.08)]
    w = courbe(g.Y, [-2.35, -1.7, 0, 1.6, 2.3], [0.76, 0.875, 0.90, 0.87, 0.70]) - 0.10 * np.maximum(0.45 - g.Z, 0) - 0.05 * np.maximum(g.Z - 0.7, 0)
    bas = profil(g, car, w, 0.10, 0.05)
    bas = bas + 0.02 * np.exp(-((g.Z - 0.78) / 0.03) ** 2) * (ax > 0.7)
    wt = w - 0.05 - 0.36 * np.maximum(g.Z - 0.95, 0) * (1 if genre != "van" else 0.35)
    haut = profil(g, toit, wt, 0.08, 0.04)
    e = 1.42 if genre != "compacte" else 1.25
    for y in (-e, e):
        bas = smax(bas, -(np.maximum(np.hypot(g.Y - y, g.Z - 0.33) - 0.37, 0.62 - ax)), 0.02)
    # joints de portes, poignées, bas de caisse
    fente = np.minimum(np.abs(g.Y + 0.28 + 0.05 * (g.Z - 0.6)), np.abs(g.Y - 0.78 + 0.10 * (g.Z - 0.6)))
    bas = bas + 0.014 * np.exp(-(fente / 0.012) ** 2) * (ax > 0.70) * (g.Z > 0.40) * (g.Z < 1.0)
    bas = np.minimum(bas, np.minimum.reduce([boite(g, (s * 0.885, y, 0.86), (0.03, 0.09, 0.018), 0.012) for s in (-1, 1) for y in (-0.42, 0.55)]))
    bas = smin(bas, boite(g, (0, 0, 0.27), (0.90, e * 0.72, 0.05), 0.03), 0.03)
    ret = np.minimum.reduce([ellipsoide(g, (s * 0.98, 0.72, 1.02), (0.11, 0.07, 0.07)) for s in (-1, 1)])
    # vitres : bandes creusées dans l'habitacle
    vit = profil(g, toit, 2.0, 0.05, 0.02) + 0.06
    mont = np.minimum(np.abs(g.Y + 0.28) - 0.035, 9)
    cote = np.maximum(np.maximum(vit, -(ax - 0.5)), -mont)
    avar = np.maximum(polygone(g.Y, g.Z, toit) - 0.05, ax - (wt - 0.09))
    corps_ = smin(np.minimum(bas, ret), haut, 0.03)
    zt = max(p[1] for p in toit)
    fen = np.maximum(np.minimum(cote, avar), np.maximum(1.03 - g.Z, g.Z - zt + 0.10) if genre != "van" else np.maximum(1.25 - g.Z, np.maximum(g.Z - zt + 0.14, -(g.Y - 0.2) * 0.3)))
    verre = smax(corps_ - 0.001, fen, 0.01)
    tole = smax(corps_, -np.maximum(fen, -(corps_ + 0.03)), 0.01)
    return g.maillage(tole), g.maillage(verre + 0.006)


def roue_auto():
    g = Grille((-0.13, -0.35, -0.35), (0.13, 0.35, 0.35), 0.01)
    r, a = np.hypot(g.Y, g.Z), np.arctan2(g.Z, g.Y)
    pn = smax(smax(r - 0.33, np.abs(g.X) - 0.11, 0.04), 0.22 - r, 0.02)
    b = (a + np.pi / 5) % (2 * np.pi / 5) - np.pi / 5
    br = smax(smax(np.abs(r * np.sin(b)) - 0.035, np.maximum(r - 0.23, -np.cos(b)), 0.01), np.abs(g.X) - 0.085, 0.01)
    j = np.minimum(np.minimum(br, smax(np.abs(r - 0.225) - 0.012, np.abs(g.X) - 0.095, 0.01)), smax(r - 0.21, np.abs(g.X) - 0.04, 0.01))
    return g.maillage(pn), g.maillage(j)


# ------------------------------------------------------------------ passants
def passant(i):
    """Buste + tête, jambe et bras séparés pour pouvoir marcher. Tout en noir, pas de capuche."""
    k = [1.0, 0.92, 1.05, 0.9][i]
    g = Grille((-0.36, -0.3, 0.7), (0.36, 0.3, 1.86), 0.012)
    long_ = [0.86, 0.62, 0.9, 0.80][i]          # bas du manteau
    t = [capsule(g, (0, 0, 1.0), (0, 0, 1.32), 0.135 * k, 0.15 * k, (0.75, 1.1, 1)),
         capsule(g, (-0.125 * k, 0, 1.385), (0.125 * k, 0, 1.385), 0.068),
         capsule(g, (0, 0, 1.4), (0, 0.012, 1.53), 0.07, 0.052)]
    d = union(t, 0.06)
    d = smin(d, smax(capsule(g, (0, 0, max(long_, 0.75)), (0, 0, 1.1), 0.155 * k, 0.135 * k, (0.8, 1.1, 1)), long_ - g.Z, 0.02), 0.05)
    tete = ellipsoide(g, (0, 0.02, 1.66), (0.075, 0.095, 0.115))
    if i == 0:
        ch = ellipsoide(g, (0, 0.0, 1.71), (0.088, 0.105, 0.09))
    elif i == 1:
        ch = union([ellipsoide(g, (0, -0.015, 1.69), (0.09, 0.105, 0.105)), capsule(g, (0, -0.06, 1.66), (0, -0.09, 1.42), 0.075, 0.045, (0.8, 1, 1))], 0.04)
    elif i == 2:
        ch = smin(ellipsoide(g, (0, 0.0, 1.71), (0.086, 0.105, 0.085)), boite(g, (0, 0.115, 1.70), (0.065, 0.05, 0.008), 0.007), 0.02)
    else:
        ch = smin(ellipsoide(g, (0, 0, 1.70), (0.086, 0.103, 0.098)), ellipsoide(g, (0, -0.06, 1.81), (0.05, 0.05, 0.045)), 0.02)
    buste = g.maillage(smin(d, smin(tete, ch, 0.01), 0.02) + plis(g, 20 + i, 0.008))
    g = Grille((-0.1, -0.16, -0.95), (0.1, 0.26, 0.1), 0.01)
    j = smin(capsule(g, (0, 0, 0), (0, 0.02, -0.43), 0.085, 0.06), capsule(g, (0, 0.02, -0.43), (0, -0.02, -0.84), 0.06, 0.045), 0.03)
    j = smin(j, smax(capsule(g, (0, -0.03, -0.87), (0, 0.15, -0.885), 0.05, 0.04), -0.91 - g.Z, 0.01), 0.02)
    g2 = Grille((-0.09, -0.12, -0.72), (0.09, 0.3, 0.1), 0.01)
    b = smin(capsule(g2, (0, 0, 0), (0, -0.02, -0.29), 0.058, 0.048), capsule(g2, (0, -0.02, -0.29), (0, 0.07, -0.54), 0.048, 0.036), 0.03)
    b = smin(b, capsule(g2, (0, 0.075, -0.56), (0, 0.10, -0.64), 0.034, 0.026, (1.5, 1, 1)), 0.02)
    return buste, g.maillage(j), g2.maillage(b)


PIECES = {
    **{f.__name__: (f, ()) for f in (capot, corps_noir, coque_ar, lame, selle, mecanique, carters, fourche, retros, pot, pot_garde, bavette,
                                     tete_fourche, jante)},
    "pneu_av": (pneu, (0.062,)), "pneu_ar": (pneu, (0.080,)),
    "gants": (gants, ()), "tige_h,semelle_h,renfort_h,lacet_h": (chaussures, (0.285, 0.208, 0.030, 0.400)),
    "tige_f,semelle_f,renfort_f,lacet_f": (chaussures, (0.250, 0.262, -0.408, 0.462)), "guidon": (guidon, ()),
    "coque,visiere": (casque, ()),
    "veste_h,pantalon_h": (corps, tuple(PILOTE.values())),
    "veste_f,pantalon_f": (femme, ()),
    "berline,berline_v": (voiture, ("berline",)), "compacte,compacte_v": (voiture, ("compacte",)),
    "van,van_v": (voiture, ("van",)), "pneu_auto,jante_auto": (roue_auto, ()),
    **{f"buste{i},jambe{i},bras{i}": (passant, (i,)) for i in range(4)},
}


def fabrique(args):
    noms, dossier = args
    fn, a = PIECES[noms]
    r = fn(*a)
    noms = noms.split(",")
    if len(noms) == 1:
        r = [r]
    for n, (v, f) in zip(noms, r):
        np.savez(os.path.join(dossier, n + ".npz"), v=v.astype(np.float32), f=f.astype(np.int32))
    return " ".join(f"{n}:{len(f)}" for n, (v, f) in zip(noms, r))


if __name__ == "__main__":
    dossier = sys.argv[1]
    os.makedirs(dossier, exist_ok=True)
    noms = [n for n in PIECES if len(sys.argv) < 3 or any(m in n for m in sys.argv[2:])]
    with Pool(3) as p:
        for ligne in p.imap_unordered(fabrique, [(n, dossier) for n in noms]):
            print(ligne, flush=True)
