"""Intérieurs éclairés vus par les fenêtres et vitrines (images fabriquées, aucun fichier externe)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

CHAUD, MIEL, FROID = (255, 176, 92), (255, 205, 130), (150, 185, 255)


def degrade(w, h, c, bas=0.45):
    t = np.linspace(1, bas, h)[:, None, None]
    x = 1 - 0.35 * np.abs(np.linspace(-1, 1, w))[None, :, None] ** 2
    return Image.fromarray((np.array(c)[None, None] * t * x).clip(0, 255).astype(np.uint8))


def personne(d, x, bas, h, c=(12, 9, 14)):
    r = h * 0.075
    d.ellipse((x - r, bas - h, x + r, bas - h + 2.5 * r), fill=c)
    d.rounded_rectangle((x - h * 0.13, bas - h * 0.80, x + h * 0.13, bas), h * 0.07, fill=c)


def fenetre(i, w=128, h=176):
    al = np.random.default_rng(100 + i)
    if i % 32 >= 17:                                     # éteintes : reflet du ciel
        f = al.uniform(0.5, 1.2)
        return degrade(w, h, (9 * f, 9 * f, 22 * f), 0.35)
    c = [CHAUD, MIEL, CHAUD, FROID, (255, 150, 90), (190, 120, 255)][al.integers(0, 6)]
    im = degrade(w, h, np.array(c) * al.uniform(0.45, 0.95))
    d = ImageDraw.Draw(im)
    fonce = tuple(int(v * 0.25) for v in c)
    t = i % 6
    if t in (0, 3):                                      # suspension + plante
        d.line((w * .6, 0, w * .6, h * .22), fill=fonce, width=2)
        d.ellipse((w * .46, h * .2, w * .74, h * .32), fill=(255, 240, 205))
        for _ in range(16):
            a, l = al.uniform(-2.6, -0.5), al.uniform(20, 48)
            d.line((w * .2, h * .92, w * .2 + l * np.cos(a), h * .92 + l * np.sin(a)), fill=(14, 22, 14), width=4)
    elif t == 1:                                         # quelqu'un à la fenêtre
        personne(d, w * .55, h, h * .72)
    elif t == 2:                                         # étagère, cadres
        for y in (.3, .5, .7):
            d.rectangle((w * .1, h * y, w * .55, h * y + 3), fill=fonce)
            for x in np.arange(.12, .52, .05):
                hh = al.uniform(.06, .15)
                d.rectangle((w * x, h * (y - hh), w * (x + .035), h * y), fill=tuple(int(v) for v in al.uniform(20, 120, 3)))
        d.rectangle((w * .66, h * .25, w * .9, h * .48), fill=fonce)
    elif t == 4:                                         # télé
        d.rectangle((0, 0, w, h), fill=(24, 26, 60))
        d.rectangle((w * .2, h * .5, w * .8, h * .75), fill=(120, 170, 255))
        personne(d, w * .3, h * 1.1, h * .5)
    # rideaux
    if al.random() < .75:
        l = al.uniform(.14, .34)
        for a, b in ((0, l), (1 - l * al.uniform(.6, 1.2), 1)):
            for x in range(int(a * w), int(b * w)):
                k = .42 + .22 * np.sin(x * .55)
                d.line((x, 0, x, h), fill=tuple(int(v * k) for v in c))
    return im.filter(ImageFilter.GaussianBlur(.8))


def vitrine(i, w=384, h=256):
    al = np.random.default_rng(i)
    c = [MIEL, (255, 120, 190), (190, 235, 255), CHAUD, (120, 255, 210), MIEL, (255, 90, 70), (200, 170, 255)][i]
    im = degrade(w, h, np.array(c) * 0.9, 0.55)
    d = ImageDraw.Draw(im)
    f = tuple(int(v * 0.22) for v in c)
    if i in (0, 3, 6):                                   # bar / snack : comptoir, bouteilles, clients
        for y in (.30, .46):
            d.rectangle((w * .08, h * y, w * .92, h * y + 4), fill=f)
            for x in np.arange(.1, .9, .03):
                hh = al.uniform(.07, .13)
                q = [(200, 80, 40), (60, 140, 80), (230, 200, 120), (80, 60, 140)][al.integers(0, 4)]
                d.rectangle((w * x, h * (y - hh), w * (x + .017), h * y), fill=q)
        d.rectangle((0, h * .68, w, h), fill=f)
        for x in (.2, .33, .62, .8):
            personne(d, w * x, h * 1.02, h * al.uniform(.55, .66))
        for x in (.15, .4, .65, .88):
            d.line((w * x, 0, w * x, h * .1), fill=f, width=2)
            d.ellipse((w * x - 13, h * .09, w * x + 13, h * .17), fill=(255, 245, 220))
    elif i == 2:                                         # laverie
        for y in (.30, .64):
            for x in np.arange(.06, .95, .15):
                d.rectangle((w * x, h * y, w * (x + .13), h * (y + .31)), fill=(205, 212, 222))
                d.ellipse((w * (x + .02), h * (y + .05), w * (x + .11), h * (y + .26)), fill=(40, 60, 100))
        personne(d, w * .5, h, h * .66)
    elif i in (1, 7):                                    # mode : mannequins
        for x in (.16, .38, .62, .84):
            personne(d, w * x, h * .92, h * .68, (25, 12, 35))
            d.rectangle((w * x - 20, h * .92, w * x + 20, h), fill=(240, 235, 250))
    else:                                                # épicerie de nuit
        for y in (.25, .45, .65, .85):
            d.rectangle((0, h * y, w, h * y + 4), fill=f)
            for x in np.arange(0, 1, .035):
                hh = al.uniform(.08, .14)
                d.rectangle((w * x, h * (y - hh), w * (x + .028), h * y), fill=tuple(int(v) for v in al.uniform(50, 235, 3)))
        personne(d, w * .7, h, h * .7)
    for x in (0, .33, .66, 1):
        d.rectangle((w * x - 3, 0, w * x + 3, h), fill=(12, 10, 14))
    return im.filter(ImageFilter.GaussianBlur(.7))


def atlas(fn, n, col):
    ims = [fn(i) for i in range(n)]
    w, h = ims[0].size
    o = Image.new("RGB", (w * col, h * (n // col)))
    for i, m in enumerate(ims):
        o.paste(m, (i % col * w, i // col * h))
    return o


def tour(graine, w=512, h=1536):
    """Façade de tour lointaine : grille de bureaux, étages entiers allumés ou non."""
    al = np.random.default_rng(graine)
    nx, ny = 22, 64
    a = np.zeros((h, w, 3), np.float32) + np.array([5, 5, 13])
    cx, cy = w / nx, h / ny
    for j in range(ny):
        etage = al.random()
        for i in range(nx):
            if al.random() < (0.75 if etage < .16 else 0.24):
                c = np.array([(255, 205, 140), (255, 180, 105), (180, 205, 255)][al.choice(3, p=[.5, .25, .25])])
                a[int(j * cy) + 8:int((j + 1) * cy) - 5, int(i * cx) + 3:int((i + 1) * cx) - 3] = c * al.uniform(.25, 1)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def tout(dossier):
    atlas(fenetre, 32, 8).save(f"{dossier}/fenetres.png")
    atlas(vitrine, 8, 4).save(f"{dossier}/vitrines.png")
    for i in range(3):
        tour(i).save(f"{dossier}/tour{i}.png")
