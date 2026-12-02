"""Base commune des scénarios « solo » (un gars, ses écouteurs, un lieu la nuit).
Chaque scénario fournit : SHOTS {nom: fonction(c, t, u)}, PATTERN, DURB.  Puis solo.run(...).
"""
import cairo, hashlib, json, math, random, subprocess, sys
import numpy as np
import parking as K
from parking import W, H, FPS, DUR, OUT, INK, BEATS, ENV, BASS, fv, beat_phase, ease, caption, lit, glow

R0 = random.Random(int(hashlib.md5(K.SEED.encode()).hexdigest()[:8], 16) + 11)


def hero(**kw):
    """Le personnage principal (écouteurs filaires). Apparence tirée selon le projet, surchargeable."""
    p = dict(role="listener", x=0, y=0, s=1.0, turn=0.0, seed=2.3,
             skin=K.SKINS[K.LOOK.get("skin", R0.choice(["mate", "metisse", "foncee", "claire", "doree"]))],
             hair=K.LOOK.get("hair", R0.choice(["taper", "buzz", "boucles", "hood", "taper"])),
             hc=K.HAIRCOLS[K.LOOK.get("haircol", R0.choice(["noir", "brun"]))],
             fit=K.FITS[K.LOOK.get("fit", R0.choice(["noir", "creme", "gris", "marine", "vert", "bordeaux"]))],
             pants=K.PANTS[R0.choice(["noir", "gris", "jean", "kaki"])], shoes=R0.choice([(0.95, 0.95, 0.96), (0.13, 0.13, 0.16)]),
             beard=R0.choice([None, "rase", "courte"]))
    p.update(kw)
    return p


def camera(c, cx, cy, z, t, sway=1.0):
    ph, idx = beat_phase(t)
    nod = math.exp(-ph * 5) * (1 if idx % 2 == 0 else 0.5)
    c.translate(W / 2, H / 2); c.rotate(sway * (0.006 * math.sin(t * 1.1) + 0.003 * nod)); c.scale(z, z)
    c.translate(-cx + sway * 6 * math.sin(t * 0.7), -cy + sway * (4 * math.sin(t * 1.3) + 4 * nod))


def zoom_shot(world, cx, cy, z0, z1, pan=0.0):
    """Plan = le même décor (world) vu avec une autre focale, travelling lent."""
    def f(c, t, u):
        c.save(); camera(c, cx + pan * (u - 0.5), cy, z0 + (z1 - z0) * u, t); world(c, t); c.restore()
    return f


def cuts_for(pattern, durb):
    cuts, b = [], 0
    for i in range(400):
        b += 14 if i == 0 else durb[pattern[i % len(pattern)]]
        if b >= len(BEATS) - 6:
            break
        cuts.append(float(BEATS[b]))
    return cuts, [pattern[i % len(pattern)] for i in range(len(cuts) + 1)]


def run(name, SHOTS, PATTERN, DURB, tint=(0.6, 0.3, 1)):
    CUTS, SEQ = cuts_for(PATTERN, DURB)

    def frame(surf, t):
        c = cairo.Context(surf)
        c.set_source_rgb(0.04, 0.035, 0.07); c.paint()
        k = sum(1 for x in CUTS if t >= x)
        st = ([0.0] + CUTS)[k]; en = (CUTS + [DUR])[k]
        u = ease((t - st) / max(0.5, en - st))
        c.save(); SHOTS[SEQ[k]](c, t, u); c.restore()
        c.save(); c.set_operator(cairo.OPERATOR_ADD)
        glow(c, W * 0.5, H * 0.55, 700, tint, 0.03 + 0.07 * fv(BASS, t)); c.restore()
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

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    plan = {"seq": SEQ, "cuts": CUTS, "decors": [name], "vapes": [], "look": {}, "danse": name, "bpm": 0}
    if "--plan" in sys.argv:
        json.dump(plan, open("plan.json", "w")); return
    if "--still" in sys.argv:
        for t in [float(x) for x in sys.argv[sys.argv.index("--still") + 1].split(",")]:
            frame(surf, t); surf.write_to_png(f"still_{t:05.1f}.png")
        return
    if "--shots" in sys.argv:                     # une image par type de plan (pour les planches de validation)
        done = []
        for i, sh in enumerate(SEQ):
            if sh in done:
                continue
            done.append(sh)
            st = ([0.0] + CUTS)[i]; en = (CUTS + [DUR])[i]
            t = st + 0.55 * (en - st)
            frame(surf, t); surf.write_to_png(f"still_{len(done):02d}_{sh}.png")
        return
    json.dump(plan, open("plan.json", "w"))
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


# ---------------------------------------------------------------- petits décors réutilisables
def night_sky(c, w=W, h=1100, seed=1, moon=None):
    g = cairo.LinearGradient(0, 0, 0, h)
    g.add_color_stop_rgb(0, 0.03, 0.03, 0.1); g.add_color_stop_rgb(0.55, 0.1, 0.07, 0.24); g.add_color_stop_rgb(1, 0.42, 0.2, 0.36)
    c.set_source(g); c.rectangle(-200, -200, w + 400, h + 200); c.fill()
    r = random.Random(seed)
    for _ in range(90):
        c.set_source_rgba(1, 1, 1, r.uniform(0.1, 0.6)); K.circle(c, r.uniform(-200, w + 200), r.uniform(-200, h * 0.6), r.uniform(1, 2.4)); c.fill()
    if moon:
        glow(c, moon[0], moon[1], 260, (0.95, 0.9, 1), 0.25)
        K.piece(c, lambda: K.circle(c, moon[0], moon[1], 58), (0.97, 0.95, 0.88), lw=3, shadow=False)


def twinkle(t, i, rate=0.35):
    """Fenêtre ou lumière qui s'allume / s'éteint de temps en temps."""
    n = math.floor(t * rate + i * 0.137)
    return random.Random(i * 7919 + n).random()
