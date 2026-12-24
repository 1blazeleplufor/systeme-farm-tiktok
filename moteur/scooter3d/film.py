"""Mise en scène : découpe en plans, trajectoires, caméras, rendu Cycles image par image.

python film.py dossier_exr [--plans 0,1] [--une-sur N] [--images 0:12,3:40] [--taille 480] [--ech 20]
Une image déjà rendue n'est jamais refaite : on peut couper et reprendre.
"""
import argparse
import math
import os
import time

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

FPS = 24
# coupes calées sur les temps de Bené, extrait à 22,5 s
COUPES = [0.0, 4.32, 7.24, 10.19, 13.12, 20.06]


def doux(t, a, b):
    t = np.clip((t - a) / (b - a), 0, 1)
    return t * t * t * (t * (6 * t - 15) + 10)


def mixe(a, b, t):
    return np.array(a, float) + (np.array(b, float) - np.array(a, float)) * t


# Chaque plan : départ du scooter, vitesse (m/s), trajectoire latérale x(t), voitures (modèle, voie, avance, vitesse, sens)
PLANS = [
    dict(y=4, v=13.5, x=lambda t: 1.9 + 1.6 * doux(t, .9, 2.4) + .15 * np.sin(2.2 * t),
         autos=[(0, 5.55, 13, 9.5, 1), (1, 1.45, 24, 10, 1), (2, 5.35, 47, 10, 1), (3, 1.6, 52, 10, 1), (4, -1.75, 75, 11, -1), (5, -5.2, 40, 10, -1), (6, -1.75, 125, 11, -1)],
         tram=None),
    dict(y=52, v=14, x=lambda t: 3.5 + 0.25 * np.sin(t * 1.6),
         autos=[(0, 5.45, 15, 8.0, 1), (3, 5.45, -9, 13.5, 1), (1, 5.45, 38, 9, 1), (2, 1.75, 34, 11, 1), (4, 1.6, -22, 12, 1)], tram=None),
    dict(y=92, v=14, x=lambda t: 3.6 + 1.15 * np.sin(2 * np.pi * (t - 0.2) / 2.5),
         autos=[(2, 5.6, -13, 11.5, 1), (1, 1.4, -21, 12, 1), (0, 5.6, 7, 9.2, 1), (3, 1.2, 16, 9.2, 1), (4, -1.75, 45, 11, -1), (5, -5.2, 5, 10, -1), (6, 1.4, -36, 12, 1)], tram=None),
    dict(y=132, v=14.5, x=lambda t: 2.0 + 1.5 * doux(t, .1, 2.7),
         autos=[(0, 5.5, 14, 9, 1), (1, 1.5, 27, 9, 1), (2, 5.45, 38, 10, 1), (3, 1.75, 58, 10, 1), (4, -5.2, 66, 12, -1), (5, -5.2, 30, 10, -1), (6, 5.25, 72, 10, 1)],
         tram=(-1.9, 68, 11)),
    dict(y=392, v=17, x=lambda t: 3.5 + 1.3 * np.sin(2 * np.pi * t / 5.2),
         autos=[(0, 5.5, 44, 12, 1), (1, 1.75, 62, 13, 1), (3, 5.25, 86, 13, 1), (4, -1.75, 150, 13, -1), (5, -5.2, 95, 13, -1), (6, -1.75, 215, 13, -1), (2, -5.2, 260, 13, -1)], tram=None),
]


def tremble(t, k):
    return np.array([math.sin(7.3 * t + k) + .5 * math.sin(17.1 * t + 2 * k), math.sin(6.1 * t + 3 * k), math.sin(8.7 * t + 5 * k) + .4 * math.sin(21 * t)]) * .5


def camera(n, t, x, y, roulis):
    """Position, cible, focale, roulis de la caméra pour le plan n."""
    d = COUPES[n + 1] - COUPES[n]
    if n == 0:      # collé au feu rouge, puis on recule et on découvre la rue
        e = doux(t, 0.15, 3.2)
        p = mixe((x + .42, y - 2.05, .80), (3.45, y - 4.5, 1.75), e)
        c = mixe((x - .02, y - .6, .93), (x * .75 + .9, y + 6, 1.75), e)
        return p, c, 26 - 2 * e, .25 * roulis
    if n == 1:      # profil, les vitrines défilent derrière
        e = t / d
        p = np.array([x - 4.9 + .6 * e, y - 1.5 + 2.6 * e, .80 + .25 * e])
        return p, np.array([x, y + .10 + .15 * e, .96]), 29, 0
    if n == 2:      # devant, au ras du sol, elle slalome vers nous
        e = t / d
        p = np.array([3.4 + .35 * x - 1.2 - .5 * e, y + 4.0 - .7 * e, .70 + .25 * e])
        return p, np.array([x * .8 + .7, y, 1.12]), 27, -.18 * roulis
    if n == 3:      # drone qui plonge
        e = doux(t, -.6, d + .3)
        p = mixe((.6, y - 7.6, 6.8), (3.0, y - 4.9, 2.5), e)
        c = mixe((1.9, y + 8, 0.2), (x * .7 + 1.0, y + 7, 1.8), e)
        return p, c, 23, .1 * roulis
    # quai : on part de l'avant droit (l'eau et la skyline derrière), on passe derrière, et le pont se découvre
    e = doux(t, .1, 5.2)
    a = math.radians(40 + (186 - 40) * e)
    r = 4.4 + .9 * e
    p = np.array([min(x + r * math.sin(a), 8.1), y + r * math.cos(a), .95 + .50 * e + .45 * doux(t, 3.4, 7.6)])
    c = mixe((x, y, 1.05), (x - 4.6, y + 26, 7.2), doux(t, 2.4, 5.8))
    return p, c, 27 - 6 * e, .15 * roulis


class Animation:
    def __init__(self):
        self.k = {}

    def cle(self, o, prop, f, val):
        for i, v in enumerate(np.atleast_1d(np.asarray(val, float))):
            self.k.setdefault((o, prop, i), []).append((f, float(v)))

    def pose(self):
        for (o, prop, i), pts in self.k.items():
            fc = self.courbe(o, prop, i)
            fc.keyframe_points.add(len(pts))
            fc.keyframe_points.foreach_set("co", np.array(pts, np.float32).ravel())
            for q in fc.keyframe_points:
                q.interpolation = "LINEAR"
            fc.update()

    @staticmethod
    def courbe(o, prop, i):
        idb = o.id_data
        chemin = prop if o == idb else o.path_from_id(prop)
        idb.animation_data_create()
        ad = idb.animation_data
        if ad.action is None:
            ad.action = bpy.data.actions.new(idb.name)
        idx = i if prop in ("location", "rotation_euler", "rotation_quaternion") else 0
        return ad.action.fcurve_ensure_for_datablock(idb, chemin, index=idx)


def anime(S, autos, tram, gens, cam):
    A = Animation()
    cam.rotation_mode = "QUATERNION"
    for n, P in enumerate(PLANS):
        T0, T1 = COUPES[n], COUPES[n + 1]
        i0, i1 = round(T0 * FPS), round(T1 * FPS)
        angle0, q0 = n * 1.3, None
        for i in range(i0 - 1, i1 + 2):
            f, t = 1000 * n + (i - i0) + 10, i / FPS - T0
            X = lambda q: float(P["x"](q))
            x, y, h = X(t), P["y"] + P["v"] * t, .06
            vx = (X(t + h) - X(t - h)) / (2 * h)
            ax = (X(t + h) - 2 * X(t) + X(t - h)) / h ** 2
            roulis = float(np.clip(math.atan2(ax * .62, 9.81), -.5, .5))
            cap = -math.atan2(vx, P["v"])
            A.cle(S["racine"], "location", f, (x, y, 0)); A.cle(S["racine"], "rotation_euler", f, (0, 0, cap))
            A.cle(S["roulis"], "rotation_euler", f, (0, roulis, 0))
            b = .006 * math.sin(t * 13 + n) + .004 * math.sin(t * 29) + .003 * math.sin(t * 7)
            A.cle(S["caisse"], "location", f, (0, 0, b)); A.cle(S["caisse"], "rotation_euler", f, (.004 * math.sin(t * 9 + 1), 0, 0))
            for r in S["roues"]:
                A.cle(r, "rotation_euler", f, (-(P["v"] * t) / .285 + angle0, 0, 0))
            # têtes : elles restent droites dans les virages, et elles vivent
            lh = .28 * math.sin(t * 1.1 + n * 2) * (.6 if n != 2 else .3)
            lf = [.35 * doux(t, 1.6, 2.6), .75 * doux(t, .5, 1.3) * (1 - doux(t, 2.1, 2.8)), .3 * math.sin(t), -.3 * doux(t, 1, 2), .85 * doux(t, .9, 1.9) * (1 - doux(t, 4.2, 5.4))][n]
            A.cle(S["tetes"]["h"], "rotation_euler", f, (-.05 + .02 * math.sin(t * 5), -.6 * roulis, lh - .5 * cap))
            A.cle(S["tetes"]["f"], "rotation_euler", f, (-.03 + .02 * math.sin(t * 4 + 2), -.5 * roulis - .05, lf))
            ph = (t * 1.5 * 8 + n * 3) % 8
            for k, c in enumerate(S["cheveux"], 1):
                e = abs(ph - k); e = min(e, 8 - e)
                A.cle(c, "value", f, max(0, 1 - e))
            presents = {a[0]: a for a in P["autos"]}
            for j, au in enumerate(autos):
                if j in presents:
                    _, vx_, av, vit, sens = presents[j]
                    A.cle(au["racine"], "location", f, (vx_, P["y"] + av + sens * vit * t, .012 * math.sin(t * 9 + j)))
                    A.cle(au["racine"], "rotation_euler", f, (0, 0, 0 if sens > 0 else math.pi))
                    for r in au["roues"]:
                        A.cle(r, "rotation_euler", f, (-vit * t / .33, 0, 0))
                else:
                    A.cle(au["racine"], "location", f, (0, -500, -200))
            if P["tram"]:
                A.cle(tram, "location", f, (P["tram"][0], P["y"] + P["tram"][1] - P["tram"][2] * t, 0))
            else:
                A.cle(tram, "location", f, (0, -500, -200))
            for g in gens:
                s, v, ph = g["sens"], g["v"], g["ph"]
                A.cle(g["racine"], "location", f, (g["x"], g["y"] + s * v * (T0 + t), .14 + .02 * abs(math.sin(ph + 5.6 * t))))
                q = .50 * math.sin(ph + 5.6 * t) if v else .04 * math.sin(t * 2 + ph)
                for m, k in zip(g["membres"], (1, -.75, -1, .75)):
                    A.cle(m, "rotation_euler", f, (k * q, 0, 0))
            p, c, foc, rol = camera(n, t, x, y, roulis)
            p = p + tremble(t, n) * (.012 if n != 3 else .03); c = c + tremble(t * .8, n + 7) * .012
            q = (Vector(c) - Vector(p)).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), -rol)
            if q0 is not None and q0.dot(q) < 0:
                q.negate()
            q0 = q.copy()
            A.cle(cam, "location", f, p); A.cle(cam, "rotation_quaternion", f, q); A.cle(cam.data, "lens", f, foc)
    A.pose()


def scene(largeur, ech):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import vehicules as V
    import ville
    dossier = os.environ.get("TEXTURES", "/tmp/w/tex")
    os.makedirs(dossier, exist_ok=True)
    M = ville.construis(dossier)
    S = V.scooter()
    ph = ville.lumiere("phare", "SPOT", (0, 1.02, .86), (.80, .90, 1.0), 120, (math.radians(87), 0, 0), .12, S["caisse"], 1.0)
    ph.data.spot_blend = 1.0                             # faisceau fondu : pas de rond net sur la route
    ville.lumiere("feu", "POINT", (0, -1.35, .80), (1.0, .02, .015), 2.2, taille=.10, parent=S["caisse"])
    # lumières de cinéma réservées au scooter et aux passagers (elles n'éclairent pas la ville)
    pile = [S["racine"]]
    groupe = bpy.data.collections.new("sujets")
    while pile:
        o = pile.pop()
        pile += list(o.children)
        if o.type in ("MESH", "CURVE") and o.name != "bulle":
            groupe.objects.link(o)
    for nom, pos, coul, force, taille in (("contour", (-2.2, .6, 3.0), (.42, .40, 1.0), 95, 1.4), ("contour2", (2.4, -.9, 2.5), (1.0, .50, .30), 60, 1.0),
                                          ("face", (-1.2, 3.4, 2.4), (.65, .60, 1.0), 55, 1.2)):
        d = Vector((0, -.1, 1.1)) - Vector(pos)
        l = ville.lumiere(nom, "AREA", pos, coul, force, d.to_track_quat("-Z", "Y").to_euler(), taille, S["racine"])
        l.visible_glossy = True
        l.light_linking.receiver_collection = groupe
    teintes = [(.32, .015, .02), (.30, .30, .33), (.015, .025, .07), (.03, .03, .035), (.33, .20, .02), (.10, .11, .13), (.02, .02, .025)]
    genres = ["berline", "compacte", "van", "compacte", "berline", "compacte", "berline"]
    autos = [V.voiture(g, c, f"auto{i}") for i, (g, c) in enumerate(zip(genres, teintes))]
    for au in autos:
        ville.lumiere("phares", "SPOT", (0, 2.2, .7), (1.0, .88, .70), 260, (math.radians(80), 0, 0), .15, au["racine"], 1.2)
    al = np.random.default_rng(8)
    gens = []
    for i in range(92):
        g = V.passant(i % 4, f"gens{i}")
        s = 1 if al.random() < .5 else -1
        seul = al.random() < .75
        g.update(sens=s, v=al.uniform(1.1, 1.6) if seul else 0, ph=al.uniform(0, 6), x=(1 if i % 5 < 3 else -1) * al.uniform(9.3, 11.0),
                 y=-15 + i * 3.1 + al.uniform(-2, 2))
        if i >= 84:
            g.update(x=(1 if i % 2 else -1) * 9.2, y=405 + (i - 84) * 24)
        g["racine"].rotation_euler[2] = (0 if s > 0 else math.pi) if seul else al.uniform(0, 6.3)
        if i % 5 in (0, 2) and seul:
            V.parapluie(g["racine"], [(.75, .03, .05), (.85, .42, .03), (.05, .30, .75), (.60, .08, .50)][i % 4])
            g["membres"].pop(3).rotation_euler[0] = 1.2
        gens.append(g)
    tr = ville.tram(M)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc = bpy.context.scene
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.sensor_fit, cam.data.sensor_width = "HORIZONTAL", 20
    cam.data.clip_end, cam.data.clip_start = 3000, .05
    anime(S, autos, tr, gens, cam)

    sc.render.engine = "CYCLES"
    c = sc.cycles
    c.device, c.samples, c.use_adaptive_sampling, c.adaptive_threshold = "CPU", ech, True, .08
    c.adaptive_min_samples = 6
    c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces, c.transmission_bounces = 3, 1, 2, 6, 1
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect, c.sample_clamp_direct = 3, 30
    c.use_light_tree = True
    sc.render.use_motion_blur, sc.render.motion_blur_shutter = True, .32
    sc.render.use_persistent_data = True
    sc.render.resolution_x, sc.render.resolution_y = largeur, round(largeur * 16 / 9 / 2) * 2
    sc.render.fps = FPS
    sc.view_layers[0].use_pass_z = True
    im = sc.render.image_settings
    if hasattr(im, "media_type"):
        im.media_type = "MULTI_LAYER_IMAGE"
    im.file_format, im.color_depth, im.exr_codec = "OPEN_EXR_MULTILAYER", "16", "ZIP"
    return sc


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("sortie")
    a.add_argument("--plans", default="0,1,2,3,4")
    a.add_argument("--une-sur", type=int, default=1)
    a.add_argument("--images", default="")
    a.add_argument("--taille", type=int, default=480)
    a.add_argument("--ech", type=int, default=10)
    a.add_argument("--part", default="0/1", help="k/n : ce processus ne fait qu'une image sur n")
    a.add_argument("--fils", type=int, default=0, help="nombre de cœurs (0 = tous)")
    a = a.parse_args()
    os.makedirs(a.sortie, exist_ok=True)
    t0 = time.time()
    sc = scene(a.taille, a.ech)
    if a.fils:
        sc.render.threads_mode, sc.render.threads = "FIXED", a.fils
    print(f"scène prête en {time.time() - t0:.0f} s", flush=True)
    if a.images:
        liste = [tuple(int(q) for q in s.split(":")) for s in a.images.split(",")]
    else:
        liste = [(n, i) for n in map(int, a.plans.split(",")) for i in range(0, round(COUPES[n + 1] * FPS) - round(COUPES[n] * FPS), a.une_sur)]
    part, parts = map(int, a.part.split("/"))
    for n, i in liste[part::parts]:
        num = round(COUPES[n] * FPS) + i
        sortie = os.path.join(a.sortie, f"{num:04d}.exr")
        if os.path.exists(sortie):
            continue
        t1 = time.time()
        sc.frame_set(1000 * n + i + 10)
        sc.cycles.seed = num
        sc.render.filepath = sortie + ".tmp.exr"
        bpy.ops.render.render(write_still=True)
        os.replace(sortie + ".tmp.exr", sortie)
        print(f"image {num} (plan {n}) {time.time() - t1:.1f} s", flush=True)
