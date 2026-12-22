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
def carrosserie():
    g = Grille((-0.42, -1.12, 0.2), (0.42, 1.06, 1.14), 0.006)
    ax = np.abs(g.X)
    # face avant : bec, phares, flancs qui descendent vers le marchepied
    w = courbe(g.Y, [0.18, 0.40, 0.66, 0.86, 1.0], [0.29, 0.285, 0.235, 0.15, 0.035])
    w = w * courbe(g.Z, [0.25, 0.5, 0.85, 1.1], [0.72, 0.92, 1.0, 0.80])
    avant = profil(g, [(1.0, 0.80), (0.93, 0.90), (0.72, 1.03), (0.50, 1.10), (0.38, 1.06),
                       (0.36, 0.80), (0.30, 0.42), (0.20, 0.30), (0.42, 0.27), (0.50, 0.42),
                       (0.60, 0.62), (0.78, 0.72)], w, 0.035, 0.018)
    # flanc bas en boomerang
    w = courbe(g.Y, [-0.62, -0.25, 0.15, 0.45], [0.215, 0.27, 0.29, 0.26])
    bas = profil(g, [(0.44, 0.30), (0.36, 0.44), (0.12, 0.40), (-0.16, 0.41), (-0.36, 0.60),
                     (-0.60, 0.70), (-0.56, 0.60), (-0.34, 0.40), (-0.22, 0.25), (0.30, 0.235)],
                 w, 0.03, 0.015)
    # coque arrière : monte vers une queue fine
    w = courbe(g.Y, [-1.08, -0.92, -0.6, -0.2, 0.1], [0.085, 0.155, 0.205, 0.20, 0.14])
    w = w * courbe(g.Z, [0.55, 0.78, 0.95], [0.80, 1.0, 0.90])
    arriere = profil(g, [(0.10, 0.46), (0.06, 0.74), (-0.10, 0.79), (-0.42, 0.82), (-0.50, 0.89),
                         (-0.90, 0.945), (-1.07, 0.95), (-1.05, 0.90), (-0.86, 0.76),
                         (-0.55, 0.66), (-0.30, 0.52), (-0.10, 0.44)], w, 0.03, 0.015)
    d = smin(smin(avant, bas, 0.02), arriere, 0.02)
    # lignes de carrosserie creusées, seulement sur les flancs
    creux = []
    for pts in ([(0.86, 0.80), (0.55, 0.72), (0.40, 0.50), (0.34, 0.30)],
                [(0.02, 0.62), (-0.40, 0.72), (-0.98, 0.90)],
                [(0.30, 0.34), (-0.16, 0.33), (-0.40, 0.52), (-0.56, 0.64)]):
        c = np.full(np.broadcast_shapes(g.Y.shape, g.Z.shape), 9.0, np.float32)
        for a, b in zip(pts, pts[1:]):
            a, b = np.array(a), np.array(b)
            ab = b - a
            t = np.clip(((g.Y - a[0]) * ab[0] + (g.Z - a[1]) * ab[1]) / (ab @ ab), 0, 1)
            c = np.minimum(c, np.hypot(g.Y - a[0] - t * ab[0], g.Z - a[1] - t * ab[1]))
        creux.append(c)
    c = np.minimum.reduce(creux)
    d = d + 0.007 * np.exp(-(c / 0.007) ** 2) * (ax > 0.06)
    # flanc légèrement creusé (deux volumes, pas une planche)
    d = d + 0.012 * np.exp(-((g.Z - (0.60 - 0.12 * g.Y)) / 0.045) ** 2) * (ax > 0.1) * (g.Y > 0.2)
    # passage de la roue avant
    d = smax(d, -(np.hypot(g.Y - AV, g.Z - R) - 0.345), 0.02)
    return g.maillage(d)


def plastique():
    """Tablier, tunnel central, marchepieds, bavette, garde-boue, compteur."""
    g = Grille((-0.42, -1.2, 0.12), (0.42, 1.14, 1.2), 0.007)
    tunnel = profil(g, [(0.42, 0.95), (0.33, 0.93), (0.16, 0.62), (0.02, 0.62), (-0.06, 0.74),
                        (-0.2, 0.6), (-0.1, 0.3), (0.4, 0.3)],
                    courbe(g.Z, [0.3, 0.6, 0.95], [0.16, 0.12, 0.22]), 0.04, 0.02)
    marche = boite(g, (0, 0.10, 0.375), (0.285, 0.30, 0.022), 0.015)
    moteur = profil(g, [(0.1, 0.42), (-0.3, 0.52), (-0.5, 0.50), (-0.42, 0.26), (-0.2, 0.2), (0.1, 0.22)],
                    0.17, 0.03, 0.02)
    # garde-boue avant : coque autour du pneu
    r = np.hypot(g.Y - AV, g.Z - R)
    ang = np.arctan2(g.Z - R, g.Y - AV)
    aile = smax(np.abs(r - 0.315) - 0.006, np.abs(g.X) - 0.075 + 0.6 * np.maximum(r - 0.31, 0), 0.01)
    aile = smax(aile, np.maximum(0.75 - ang, ang - 2.75) * 0.3, 0.01)
    # bavette et support de plaque
    bav = boite(g, (0, -1.045, 0.70), (0.035, 0.012, 0.18), 0.008, 0.25)
    supp = boite(g, (0, -1.095, 0.585), (0.115, 0.008, 0.075), 0.006, 0.2)
    hug = smax(np.abs(np.hypot(g.Y - AR, g.Z - R) - 0.318) - 0.006, np.abs(g.X) - 0.085, 0.01)
    a2 = np.arctan2(g.Z - R, g.Y - AR)
    hug = smax(hug, np.maximum(0.5 - a2, a2 - 2.3) * 0.3, 0.01)
    cadran = boite(g, (0, 0.47, 1.10), (0.12, 0.05, 0.035), 0.02, 0.9)
    # poignées passager
    poi = union([capsule(g, (s * 0.175, -0.62, 0.90), (s * 0.185, -0.88, 0.955), 0.013) for s in (-1, 1)]
                + [capsule(g, (s * 0.185, -0.88, 0.955), (s * 0.12, -1.0, 0.965), 0.013) for s in (-1, 1)], 0.01)
    return g.maillage(np.minimum.reduce(np.broadcast_arrays(
        tunnel, marche, moteur, aile, bav, supp, hug, cadran, poi)))


def selle():
    g = Grille((-0.26, -1.02, 0.7), (0.26, 0.1, 1.05), 0.006)
    w = courbe(g.Y, [-1.0, -0.8, -0.5, -0.25, 0.06], [0.08, 0.15, 0.175, 0.17, 0.09])
    d = profil(g, [(0.07, 0.76), (0.02, 0.815), (-0.12, 0.835), (-0.34, 0.835), (-0.44, 0.89),
                   (-0.50, 0.945), (-0.70, 0.955), (-0.95, 0.975), (-0.99, 0.95), (-0.5, 0.85),
                   (-0.42, 0.79)], w, 0.05, 0.02)
    cout = np.minimum(np.abs(np.abs(g.X) - w * 0.72), np.abs(g.Y + 0.47))
    return g.maillage(d + 0.003 * np.exp(-(cout / 0.005) ** 2))


def mecanique():
    """Fourche, bras oscillant, amortisseurs, guidon, rétros, repose-pieds."""
    g = Grille((-0.52, -0.95, 0.1), (0.52, 1.0, 1.36), 0.007)
    p = []
    for s in (-1, 1):
        p += [capsule(g, (s * 0.095, AV, R), (s * 0.095, 0.62, 0.82), 0.026, 0.022),
              capsule(g, (s * 0.12, AR, R), (s * 0.13, -0.25, 0.36), 0.032, 0.045, (1.5, 1, 1)),
              capsule(g, (s * 0.06, 0.44, 1.05), (s * 0.24, 0.42, 1.085), 0.014),
              capsule(g, (s * 0.24, 0.42, 1.085), (s * 0.40, 0.35, 1.075), 0.017),
              capsule(g, (s * 0.27, 0.455, 1.085), (s * 0.37, 0.43, 1.075), 0.006),
              capsule(g, (s * 0.24, 0.50, 1.08), (s * 0.36, 0.53, 1.24), 0.009),
              capsule(g, (s * 0.20, -0.36, 0.44), (s * 0.32, -0.36, 0.44), 0.014)]
    p += [capsule(g, (-0.13, AR, R), (0.13, AR, R), 0.022), capsule(g, (-0.1, AV, R), (0.1, AV, R), 0.018)]
    return g.maillage(np.minimum.reduce(np.broadcast_arrays(*p)))


def retros():
    g = Grille((-0.56, 0.42, 1.14), (0.56, 0.68, 1.38), 0.005)
    d = [smax(ellipsoide(g, (s * 0.41, 0.55, 1.26), (0.10, 0.06, 0.052)), 0.525 - g.Y, 0.008) for s in (-1, 1)]
    return g.maillage(np.minimum(*d))


def echappement():
    g = Grille((0.08, -1.12, 0.2), (0.36, 0.0, 0.62), 0.005)
    d = capsule(g, (0.215, -0.42, 0.36), (0.235, -0.94, 0.49), 0.058, 0.068, (1.15, 1, 1))
    d = smin(d, capsule(g, (0.16, -0.12, 0.27), (0.21, -0.42, 0.35), 0.026, 0.04), 0.04)
    ax = np.array([0.02, -0.52, 0.13]); ax = ax / np.linalg.norm(ax)
    s = (g.X - 0.235) * ax[0] + (g.Y + 0.94) * ax[1] + (g.Z - 0.49) * ax[2]
    d = smax(d, s - 0.03, 0.01)
    trou = capsule(g, (0.234, -0.90, 0.48), (0.24, -1.1, 0.53), 0.034)
    d = smax(d, -trou, 0.006)
    return g.maillage(d + 0.004 * np.exp(-((s + 0.09) / 0.006) ** 2))


def jante():
    g = Grille((-0.09, -0.24, -0.24), (0.09, 0.24, 0.24), 0.004)
    r, a = np.hypot(g.Y, g.Z), np.arctan2(g.Z, g.Y)
    ax = np.abs(g.X)
    cercle = smax(np.abs(r - 0.196) - 0.012, ax - 0.06, 0.008)
    moyeu = smax(r - 0.045, ax - 0.05, 0.01)
    n = 5
    b = (a + np.pi / n) % (2 * np.pi / n) - np.pi / n
    bras = np.abs(np.abs(r * np.sin(b)) - 0.010 - 0.13 * r) - 0.010
    bras = smax(smax(bras, ax - 0.022, 0.008), np.maximum(r - 0.196, -np.cos(b)), 0.008)
    return g.maillage(smin(smin(cercle, moyeu, 0.01), bras, 0.012))


def pneu(large):
    g = Grille((-0.10, -0.30, -0.30), (0.10, 0.30, 0.30), 0.004)
    r, a = np.hypot(g.Y, g.Z), np.arctan2(g.Z, g.Y)
    q = np.hypot(np.maximum(np.abs(g.X) - large * 0.35, 0), (r - 0.235) * 1.0)
    d = smax(q - 0.05, 0.198 - r, 0.006)
    d = smax(d, np.abs(g.X) - large, 0.01)
    # sculptures en flèche
    ph = (a * 16 / (2 * np.pi) + np.abs(g.X) * 9) % 1 - 0.5
    d = d + 0.004 * np.exp(-(ph / 0.07) ** 2) * (r > 0.255) * (np.abs(g.X) > 0.01)
    return g.maillage(d)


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
    v = g.maillage(veste + plis(g, 3 if k >= 1 else 8, 0.005))
    p = g.maillage(pant + plis(g, 5 if k >= 1 else 9, 0.006))
    return v, p


PILOTE = dict(hanche=(0.085, -0.15, 0.905), genou=(0.215, 0.215, 0.845), cheville=(0.205, 0.105, 0.475),
              epaule=(0.205, -0.035, 1.395), coude=(0.325, 0.125, 1.175), main=(0.335, 0.365, 1.095),
              cou=(0, 0.01, 1.50), k=1.03, muscle=1.0)
PASSAGERE = dict(hanche=(0.085, -0.60, 1.025), genou=(0.265, -0.20, 0.90), cheville=(0.265, -0.355, 0.525),
                 epaule=(0.174, -0.44, 1.46), coude=(0.278, -0.255, 1.215), main=(0.165, 0.02, 1.13),
                 cou=(0, -0.41, 1.555), k=0.90, muscle=0.8)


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


def chaussures():
    g = Grille((-0.36, -0.52, 0.36), (0.36, 0.48, 0.60), 0.005)
    haut, sem = [], []
    for s in (-1, 1):
        for x, y, z in ((0.21, 0.10, 0.402), (0.275, -0.35, 0.462)):
            pied = smin(capsule(g, (s * x, y - 0.045, z + 0.045), (s * x, y - 0.03, z + 0.075), 0.043, 0.043),
                        capsule(g, (s * x, y - 0.03, z + 0.038), (s * (x + 0.012), y + 0.165, z + 0.028), 0.046, 0.036), 0.04)
            haut.append(smax(pied, z + 0.012 - g.Z, 0.008))
            c = capsule(g, (s * x, y - 0.045, z + 0.01), (s * (x + 0.012), y + 0.170, z + 0.01), 0.054, 0.046)
            sem.append(smax(c, np.abs(g.Z - z - 0.012) - 0.015, 0.006))
    return g.maillage(np.minimum.reduce(np.broadcast_arrays(*haut))), g.maillage(np.minimum.reduce(np.broadcast_arrays(*sem)))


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
    g = Grille((-1.02, -2.45, 0.1), (1.02, 2.45, 2.0), 0.02)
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
    "carrosserie": (carrosserie, ()), "plastique": (plastique, ()), "selle": (selle, ()),
    "mecanique": (mecanique, ()), "retros": (retros, ()), "echappement": (echappement, ()),
    "jante": (jante, ()), "pneu_av": (pneu, (0.062,)), "pneu_ar": (pneu, (0.080,)),
    "gants": (gants, ()), "chaussures,semelles": (chaussures, ()), "coque,visiere": (casque, ()),
    "veste_h,pantalon_h": (corps, tuple(PILOTE.values())),
    "veste_f,pantalon_f": (corps, tuple(PASSAGERE.values())),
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
