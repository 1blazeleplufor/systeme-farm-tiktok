"""Finition : brume de profondeur, halos, couleurs, grain, puis encodage avec le son.

python etalonne.py dossier_exr sortie.mp4 --son "fichier.mp3" --debut 22.5
"""
import argparse
import glob
import subprocess
from multiprocessing import Pool

import numpy as np
import OpenEXR
from PIL import Image

BRUME = np.array([.060, .028, .125], np.float32)


def lis(chemin):
    with OpenEXR.File(chemin) as f:
        c = f.channels()
        rgb = z = None
        for nom, ch in c.items():
            if "Combined" in nom:
                rgb = ch.pixels[..., :3].astype(np.float32)
            elif "Depth" in nom or nom.endswith(".Z") or nom.endswith(".V"):
                z = ch.pixels.astype(np.float32)
                z = z[..., 0] if z.ndim == 3 else z
        return rgb, z


def reduit(a):
    h, w = a.shape[0] // 2 * 2, a.shape[1] // 2 * 2
    a = a[:h, :w]
    return (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4


def flou(a):
    for ax in (0, 1):
        p = np.pad(a, [(2, 2) if i == ax else (0, 0) for i in range(3)], "edge")
        s = lambda k: np.take(p, np.arange(k, k + a.shape[ax]), ax)
        a = (s(0) + 4 * s(1) + 6 * s(2) + 4 * s(3) + s(4)) / 16
    return a


def agrandit(a, h, w):
    return np.stack([np.asarray(Image.fromarray(a[..., i]).resize((w, h), Image.BICUBIC)) for i in range(3)], -1)


def finition(chemin, num=0):
    a, z = lis(chemin)
    h, w = a.shape[:2]
    if z is not None:
        k = 1 - np.exp(-np.minimum(z, 420) / 330)
        k = np.where(z > 5000, 0, k)[..., None] * .75
        a = a * (1 - k) + BRUME * k
    # halo : plusieurs largeurs, comme un objectif
    clair = np.minimum(np.maximum(a - .85, 0), 14)
    n, halo = clair, 0
    for i, p in enumerate((.10, .085, .07, .055, .04)):
        n = flou(reduit(n))
        halo = halo + p * agrandit(flou(n), h, w)
    a = np.maximum(a + halo * np.array([1.0, .92, 1.05], np.float32), 0) * 1.45
    # courbe filmique puis couleurs
    a = a * (2.51 * a + .03) / (a * (2.43 * a + .59) + .14)
    a = np.clip(a, 0, 1) ** (1 / 2.2)
    l = a.mean(-1, keepdims=True)
    a = l + (a - l) * 1.16
    a = a + (1 - l) ** 3 * np.array([.012, .002, .030])
    y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]
    a = a * (1 - .20 * np.clip(x * x * .5 + y * y * .6, 0, 1.2) ** 1.5)[..., None]
    a = a + np.random.default_rng(num).normal(0, .008, (h, w, 1))
    return (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)


def travail(q):
    i, c = q
    return finition(c, i).tobytes()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("exr"); p.add_argument("sortie")
    p.add_argument("--son"); p.add_argument("--debut", type=float, default=0)
    p.add_argument("--ips", type=float, default=24); p.add_argument("--crf", default="17")
    p.add_argument("--largeur", type=int, default=0, help="agrandit la vidéo finale")
    p = p.parse_args()
    f = sorted(glob.glob(p.exr + "/[0-9][0-9][0-9][0-9].exr"))
    h, w = lis(f[0])[0].shape[:2]
    d = len(f) / p.ips
    c = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(p.ips), "-i", "-"]
    if p.son:
        c += ["-ss", str(p.debut), "-t", str(d), "-i", p.son, "-af", f"afade=t=out:st={d - 0.35:.3f}:d=0.35", "-c:a", "aac", "-b:a", "192k"]
    if p.largeur:
        c += ["-vf", f"scale={p.largeur}:-2:flags=lanczos"]
    c += ["-c:v", "libx264", "-crf", p.crf, "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", p.sortie]
    s = subprocess.Popen(c, stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for b in pool.imap(travail, enumerate(f), chunksize=4):
            s.stdin.write(b)
    s.stdin.close()
    if s.wait():
        raise SystemExit("échec de l'encodage")
