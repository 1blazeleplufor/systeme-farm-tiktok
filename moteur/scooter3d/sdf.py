"""Petite boîte à outils de modélisation par champs de distance (SDF).

On décrit un volume par une fonction de distance, puis on en tire un maillage
lisse (marching cubes). Repère : +Y = avant, +Z = haut, +X = droite, en mètres.
"""
import numpy as np
from skimage.measure import marching_cubes


class Grille:
    def __init__(self, mini, maxi, pas):
        self.o = np.array(mini, np.float32)
        self.h = pas
        n = np.ceil((np.array(maxi) - np.array(mini)) / pas).astype(int) + 1
        ax = [self.o[i] + pas * np.arange(n[i], dtype=np.float32) for i in range(3)]
        self.X, self.Y, self.Z = np.meshgrid(*ax, indexing="ij", sparse=True)
        self.forme = tuple(n)

    def maillage(self, d):
        """Sommets et triangles de la surface d = 0."""
        d = np.broadcast_to(d, self.forme).astype(np.float32).copy()
        for i in range(3):  # bords fermés
            s = [slice(None)] * 3
            for b in (0, -1):
                s[i] = b
                d[tuple(s)] = np.maximum(d[tuple(s)], self.h)
        v, f, _, _ = marching_cubes(d, 0.0, spacing=(self.h,) * 3)
        return v + self.o, f[:, ::-1]


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def union(ds, k):
    r = ds[0]
    for d in ds[1:]:
        r = smin(r, d, k)
    return r


def capsule(g, a, b, ra, rb=None, aplat=(1, 1, 1)):
    """Cône arrondi de a à b ; aplat > 1 écrase la forme sur l'axe voulu."""
    rb = ra if rb is None else rb
    a, b = np.array(a, float), np.array(b, float)
    e = np.array(aplat, float)
    ab = (b - a) * e
    px, py, pz = (g.X - a[0]) * e[0], (g.Y - a[1]) * e[1], (g.Z - a[2]) * e[2]
    t = np.clip((px * ab[0] + py * ab[1] + pz * ab[2]) / (ab @ ab + 1e-9), 0, 1)
    d = np.sqrt((px - t * ab[0]) ** 2 + (py - t * ab[1]) ** 2 + (pz - t * ab[2]) ** 2)
    return d - (ra + (rb - ra) * t)


def ellipsoide(g, c, r):
    x, y, z = (g.X - c[0]) / r[0], (g.Y - c[1]) / r[1], (g.Z - c[2]) / r[2]
    k = np.sqrt(x * x + y * y + z * z)
    return (k - 1) * min(r)


def boite(g, c, demi, r=0.01, rx=0.0):
    """Boîte arrondie, avec rotation optionnelle autour de X (radians)."""
    x, y, z = g.X - c[0], g.Y - c[1], g.Z - c[2]
    if rx:
        y, z = y * np.cos(rx) + z * np.sin(rx), -y * np.sin(rx) + z * np.cos(rx)
    q = [np.abs(x) - demi[0] + r, np.abs(y) - demi[1] + r, np.abs(z) - demi[2] + r]
    ext = np.sqrt(sum(np.maximum(i, 0) ** 2 for i in q))
    return ext + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r


def polygone(u, v, pts):
    """Distance signée à un polygone 2D (négative dedans)."""
    p = np.array(pts, np.float32)
    d = np.full(np.broadcast_shapes(u.shape, v.shape), 1e9, np.float32)
    s = np.ones_like(d)
    n = len(p)
    for i in range(n):
        a, b = p[i], p[i - 1]
        ex, ey = b - a
        wx, wy = u - a[0], v - a[1]
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1)
        d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2)
        c1, c2, c3 = v >= a[1], v < b[1], ex * wy > ey * wx
        s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(d)


def profil(g, pts, largeur, arrondi=0.02, rond=0.015):
    """Profil latéral (y, z) extrudé en X avec une demi-largeur variable."""
    d2 = polygone(g.Y, g.Z, pts) + rond
    return smax(d2, np.abs(g.X) - largeur + rond, arrondi) - rond


def courbe(x, xs, ys):
    """Interpolation douce (cosinus) de ys aux abscisses croissantes xs."""
    x = np.asarray(x)
    i = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)
    xs, ys = np.asarray(xs, np.float32), np.asarray(ys, np.float32)
    t = np.clip((x - xs[i]) / (xs[i + 1] - xs[i]), 0, 1)
    t = t * t * (3 - 2 * t)
    return ys[i] + (ys[i + 1] - ys[i]) * t
