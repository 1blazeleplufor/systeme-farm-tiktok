"""Matières Blender et montage du scooter, des voitures et des passants."""
import math
import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from modele import AR, AV, R

PIECES = os.environ.get("PIECES", "/tmp/w/pieces")
_mailles, _mats = {}, {}


# ----------------------------------------------------------------- matières
def matiere(nom, couleur=None, rug=0.5, metal=0.0, vernis=0.0, emis=None, force=0.0,
            relief=None, eclaire=False, transmission=0.0):
    """Matière Principled. relief = (échelle, force) ; eclaire = la surface sert de vraie lumière."""
    if nom in _mats:
        return _mats[nom]
    if couleur is None:
        raise KeyError(f"matière « {nom} » utilisée avant d'être définie")
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*couleur, 1)
    p.inputs["Roughness"].default_value = rug
    p.inputs["Metallic"].default_value = metal
    p.inputs["Coat Weight"].default_value = vernis
    p.inputs["Coat Roughness"].default_value = 0.04
    p.inputs["Transmission Weight"].default_value = transmission
    if emis:
        p.inputs["Emission Color"].default_value = (*emis, 1)
        p.inputs["Emission Strength"].default_value = force
    if relief:
        co = nt.nodes.new("ShaderNodeTexCoord")
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = relief[0]
        n.inputs["Detail"].default_value = 3
        b = nt.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = relief[1]
        b.inputs["Distance"].default_value = 0.01
        nt.links.new(co.outputs["Object"], n.inputs["Vector"])
        nt.links.new(n.outputs[0], b.inputs["Height"])
        nt.links.new(b.outputs[0], p.inputs["Normal"])
    m.cycles.emission_sampling = "AUTO" if eclaire else "NONE"
    _mats[nom] = m
    return m


def verre_fume(nom, teinte=(0.25, 0.3, 0.5), part=0.35):
    """Verre fumé peu coûteux : mélange transparent / reflet."""
    if nom in _mats:
        return _mats[nom]
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    s = nt.nodes.new("ShaderNodeOutputMaterial")
    t = nt.nodes.new("ShaderNodeBsdfTransparent")
    t.inputs[0].default_value = (*teinte, 1)
    r = nt.nodes.new("ShaderNodeBsdfGlossy")
    r.inputs["Roughness"].default_value = 0.03
    fr = nt.nodes.new("ShaderNodeLayerWeight")
    fr.inputs[0].default_value = part
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fr.outputs["Fresnel"], mx.inputs[0])
    nt.links.new(t.outputs[0], mx.inputs[1])
    nt.links.new(r.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], s.inputs[0])
    _mats[nom] = m
    return m


def feux_auto():
    """Feux des voitures : rouge à l'arrière, blanc chaud à l'avant."""
    return (matiere("feu_auto", (0.3, 0, 0), 0.3, emis=(1.0, 0.03, 0.015), force=14),
            matiere("phare_auto", (0.8,) * 3, 0.2, emis=(1.0, 0.90, 0.72), force=36))


# ------------------------------------------------------------------- objets
def maille(nom, v=None, f=None, lisse=True):
    if nom in _mailles:
        return _mailles[nom]
    if v is None:
        d = np.load(os.path.join(PIECES, nom + ".npz"))
        v, f = d["v"], d["f"]
    me = bpy.data.meshes.new(nom)
    me.from_pydata(np.asarray(v).tolist(), [], f.tolist() if isinstance(f, np.ndarray) else f)
    if lisse:
        me.shade_smooth()
    _mailles[nom] = me
    return me


def objet(nom, me, mat=None, parent=None, pos=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler, o.parent = pos, rot, parent
    if mat and me is not None:
        if not me.materials:
            me.materials.append(mat)
        elif me.materials[0] != mat:
            o.material_slots[0].link = "OBJECT"
            o.material_slots[0].material = mat
    return o


def vide(nom, parent=None, pos=(0, 0, 0)):
    return objet(nom, None, None, parent, pos)


def tube(nom, points, rayon, mat, parent=None, aplat=None):
    """Tube lisse le long de points (un seul rayon ou un par point)."""
    c = bpy.data.curves.new(nom, "CURVE")
    c.dimensions = "3D"
    c.bevel_depth = 1.0
    c.bevel_resolution = 4
    c.use_fill_caps = True
    s = c.splines.new("POLY")
    s.points.add(len(points) - 1)
    for i, (q, p) in enumerate(zip(s.points, points)):
        q.co = (*p, 1)
        q.radius = rayon if np.isscalar(rayon) else rayon[i]
    s.use_smooth = True
    o = objet(nom, c, None, parent)
    c.materials.append(mat)
    return o


def bande(nom, haut, bas, mat, parent=None):
    """Ruban entre deux lignes de points de même longueur."""
    n = len(haut)
    v = list(haut) + list(bas)
    f = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
    return objet(nom, maille(nom, v, f), mat, parent)


def disque(nom, r1, r2, ep, mat, parent, pos, n=48):
    v, f = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        for r, x in ((r1, -ep), (r2, -ep), (r2, ep), (r1, ep)):
            v.append((x, r * math.cos(a), r * math.sin(a)))
    for i in range(n):
        j = (i + 1) % n
        for k in range(4):
            l = (k + 1) % 4
            f.append((4 * i + k, 4 * j + k, 4 * j + l, 4 * i + l))
    return objet(nom, maille(nom, v, f, False), mat, parent, pos)


class Projecteur:
    """Pose des points sur une carrosserie, vus depuis une direction."""
    def __init__(self, nom):
        me = maille(nom)
        self.a = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])

    def __call__(self, pts, axe, marge=0.004):
        r = []
        for p in pts:
            o, d = Vector(p), Vector(axe)
            t = self.a.ray_cast(o - d * 4, d)[0]
            r.append(tuple((t if t else o) - d * marge))
        return r


def lisse(pts, n=8):
    """Densifie une ligne brisée."""
    r = []
    for a, b in zip(pts, pts[1:]):
        r += [tuple(np.array(a) + (np.array(b) - np.array(a)) * i / n) for i in range(n)]
    return r + [tuple(pts[-1])]


# ------------------------------------------------------------------ scooter
def scooter():
    """Renvoie un dictionnaire d'objets animables."""
    peint = matiere("peinture", (0.012, 0.011, 0.020), 0.28, 0.35, 1.0)
    mat_ = matiere("plastique", (0.016, 0.016, 0.018), 0.45, relief=(500, 0.05))
    cuir = matiere("cuir", (0.012, 0.012, 0.013), 0.42, relief=(260, 0.12))
    meca = matiere("meca", (0.10, 0.10, 0.11), 0.32, 0.9)
    alu = matiere("alu", (0.45, 0.45, 0.48), 0.22, 1.0)
    noir = matiere("jante", (0.03, 0.03, 0.035), 0.25, 0.8, 0.6)
    gomme = matiere("gomme", (0.013, 0.013, 0.013), 0.6)
    rouge = matiere("feu_rouge", (0.2, 0, 0), 0.3, emis=(1.0, 0.018, 0.012), force=26)
    blanc = matiere("feu_blanc", (0.8, 0.8, 0.8), 0.2, emis=(0.82, 0.90, 1.0), force=24)
    ambre = matiere("clignotant", (0.4, 0.1, 0), 0.3, emis=(1.0, 0.30, 0.02), force=5)
    miroir = matiere("miroir", (0.8, 0.8, 0.85), 0.03, 1.0)

    rac = vide("scooter")
    pivot = vide("roulis", rac)                 # penche autour du contact des pneus
    caisse = vide("caisse", pivot)              # pompage des suspensions
    for n, m in (("carrosserie", peint), ("plastique", mat_), ("selle", cuir), ("mecanique", meca),
                 ("echappement", matiere("pot", (0.035, 0.035, 0.04), 0.25, 0.9)), ("retros", peint)):
        objet(n, maille(n), m, caisse)
    pr = Projecteur("carrosserie")

    # feu arrière en double T, comme sur l'image de référence de Noë
    ar = (0, 1, 0)
    for s in (-1, 1):
        aile = pr(lisse([(s * 0.012, -1, 0.912), (s * 0.075, -1, 0.918), (s * 0.135, -1, 0.900), (s * 0.172, -1, 0.862)]), ar)
        tube(f"feu_aile{s}", aile, np.linspace(0.0085, 0.004, len(aile)), rouge, caisse)
        bas = [(s * 0.012, -1.076, 0.912), (s * 0.013, -1.082, 0.88), (s * 0.010, -1.074, 0.845)]
        tube(f"feu_bas{s}", bas, [0.008, 0.007, 0.004], rouge, caisse)
        # phares fins et feux de jour
        ph = pr(lisse([(s * 0.035, 1, 0.835), (s * 0.095, 1, 0.862), (s * 0.165, 1, 0.905)]), (0, -1, 0))
        tube(f"phare{s}", ph, np.linspace(0.013, 0.006, len(ph)), blanc, caisse)
        jour = pr(lisse([(s * 0.05, 1, 0.80), (s * 0.12, 1, 0.80), (s * 0.19, 1, 0.845)]), (0, -1, 0))
        tube(f"jour{s}", jour, 0.004, blanc, caisse)
        cl = pr(lisse([(s * 0.19, 1, 0.93), (s * 0.215, 1, 0.965)], 4), (0, -1, 0))
        tube(f"cligno{s}", cl, 0.005, ambre, caisse)
        # boomerang alu sur le flanc
        h = pr(lisse([(s, 0.34, 0.405), (s, 0.10, 0.365), (s, -0.18, 0.375), (s, -0.37, 0.545), (s, -0.53, 0.645)]), (-s, 0, 0), 0.003)
        b = pr(lisse([(s, 0.36, 0.375), (s, 0.10, 0.325), (s, -0.20, 0.325), (s, -0.41, 0.515), (s, -0.55, 0.625)]), (-s, 0, 0), 0.003)
        bande(f"boomerang{s}", h, b, alu, caisse)
        # glaces des rétros
        v = [(s * 0.41 + 0.088 * math.cos(a), 0.523, 1.26 + 0.043 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 28, False)]
        objet(f"glace{s}", maille(f"glace{s}", v, [tuple(range(28))], False), miroir, caisse)

    # bulle
    n, k = 15, 12
    v, f = [], []
    for j in range(k):
        t = j / (k - 1)
        l = 0.20 * (1 - 0.42 * t ** 2.2)
        for i in range(n):
            u = -1 + 2 * i / (n - 1)
            v.append((l * u, 0.70 - 0.29 * t ** 0.9 - 0.12 * u * u * (1 - 0.3 * t), 1.03 + 0.36 * t - 0.03 * u * u))
    for j in range(k - 1):
        for i in range(n - 1):
            a = j * n + i
            f.append((a, a + 1, a + n + 1, a + n))
    objet("bulle", maille("bulle", v, f), verre_fume("verre_bulle"), caisse)
    ecran = matiere("ecran", (0, 0, 0), 0.2, emis=(0.10, 0.22, 1.0), force=5)
    v = [(-0.085, 0.455, 1.095), (0.085, 0.455, 1.095), (0.085, 0.482, 1.138), (-0.085, 0.482, 1.138)]
    objet("ecran", maille("ecran", v, [(0, 1, 2, 3)], False), ecran, caisse)
    # plaque sans texte lisible
    v = [(-0.10, -1.107, 0.525), (0.10, -1.107, 0.525), (0.10, -1.085, 0.645), (-0.10, -1.085, 0.645)]
    objet("plaque", maille("plaque", v, [(0, 1, 2, 3)], False), matiere("plaque", (0.75, 0.52, 0.05), 0.4), caisse)

    roues = []
    for nom, y in (("av", AV), ("ar", AR)):
        r = vide("roue_" + nom, pivot, (0, y, R))
        objet("jante_" + nom, maille("jante"), noir, r)
        objet("pneu_" + nom, maille("pneu_" + nom), gomme, r)
        for s in (-1, 1):
            disque(f"disque_{nom}", 0.075, 0.133, 0.002, alu, r, (s * 0.072, 0, 0))
            disque(f"liseret_{nom}", 0.199, 0.203, 0.001, matiere("liseret", (0.5, 0.1, 0.9), 0.3, emis=(0.45, 0.06, 1.0), force=1.2), r, (s * 0.061, 0, 0))
        roues.append(r)

    # ------- personnages
    tissu = matiere("veste_h", (0.007, 0.007, 0.009), 0.36, relief=(70, 0.10))
    tissu2 = matiere("veste_f", (0.007, 0.007, 0.010), 0.30, relief=(60, 0.10))
    jean = matiere("jean", (0.007, 0.007, 0.010), 0.75, relief=(420, 0.18))
    gant = matiere("gant", (0.012, 0.012, 0.012), 0.42, relief=(200, 0.08))
    for n, m in (("veste_h", tissu), ("pantalon_h", jean), ("veste_f", tissu2), ("pantalon_f", jean),
                 ("gants", gant), ("chaussures", matiere("basket", (0.42, 0.42, 0.45), 0.45)),
                 ("semelles", matiere("semelle", (0.8, 0.8, 0.8), 0.5))):
        objet(n, maille(n), m, caisse)
    # bande réfléchissante grise sur les épaules du pilote, posée sur le tissu
    pv = Projecteur("veste_h")
    refl = matiere("reflechissant", (0.55, 0.56, 0.62), 0.35, 0.6)
    for sens in (1, -1):
        xs = np.linspace(-0.155, 0.155, 24)
        bande(f"bande_dos{sens}", pv([(x, 0, 1.335 - 0.5 * abs(x) ** 1.5) for x in xs], (0, sens, 0), 0.004),
              pv([(x, 0, 1.312 - 0.5 * abs(x) ** 1.5) for x in xs], (0, sens, 0), 0.004), refl, caisse)
    laque = matiere("casque", (0.010, 0.010, 0.013), 0.12, 0.0, 1.0)
    vis = matiere("visiere", (0.10, 0.05, 0.30), 0.05, 1.0, 1.0)
    tetes = {}
    for q, p in (("h", (0, 0.035, 1.622)), ("f", (0.03, -0.385, 1.680))):
        t = vide("tete_" + q, caisse, p)
        objet("coque_" + q, maille("coque"), laque, t)
        objet("visiere_" + q, maille("visiere"), vis, t)
        tetes[q] = t
    ch = cheveux(tetes["f"])
    return dict(racine=rac, roulis=pivot, caisse=caisse, roues=roues, tetes=tetes, cheveux=ch)


def cheveux(parent, phases=8):
    """Longue queue de cheval châtain, une mèche = un ruban de tubes ; clés de forme = phases du vent."""
    al = np.random.default_rng(4)
    n, seg = 300, 14
    a, r = al.uniform(0, 2 * np.pi, n), np.sqrt(al.uniform(0, 1, n))
    lon = al.uniform(0.52, 1.0, n) * 0.47
    ph, am = al.uniform(-1.1, 1.1, n), al.uniform(0.3, 1.5, n)
    ep = al.uniform(0.0024, 0.0052, n)

    def points(vent):
        t = np.linspace(0, 1, seg)[None, :]
        ev = 0.018 + 0.030 * np.sin(np.pi * t ** 0.8) + 0.034 * t       # épaisseur de la queue
        x = ev * (r * np.cos(a))[:, None] * 1.25
        z = ev * (r * np.sin(a))[:, None] * 0.9
        y = -0.112 - lon[:, None] * (t * 0.56 + 0.12 * t ** 2)
        z = -0.105 + z - lon[:, None] * (0.98 * t - 0.10 * t ** 2)
        x = x + am[:, None] * 0.040 * t ** 1.5 * np.sin(vent - 4.2 * t + ph[:, None])
        z = z + am[:, None] * 0.032 * t ** 1.5 * np.sin(vent * 2 - 5.0 * t + 1 + ph[:, None])
        return np.stack([x, y, z], -1)

    tri = np.array([[math.cos(q), math.sin(q)] for q in (0.5, 2.6, 4.7)])

    def sommets(vent):
        p = points(vent)
        d = np.gradient(p, axis=1)
        d /= np.linalg.norm(d, axis=-1, keepdims=True)
        u = np.cross(d, [1.0, 0, 0]); u /= np.linalg.norm(u, axis=-1, keepdims=True)
        w = np.cross(d, u)
        e = (ep[:, None] * (1 - 0.75 * np.linspace(0, 1, seg)[None, :] ** 3))[..., None, None]
        return (p[:, :, None] + e * (tri[None, None, :, :1] * u[:, :, None] + tri[None, None, :, 1:] * w[:, :, None])).reshape(-1, 3)

    f = []
    for i in range(n):
        for j in range(seg - 1):
            b = (i * seg + j) * 3
            for k in range(3):
                l = (k + 1) % 3
                f.append((b + k, b + l, b + 3 + l, b + 3 + k))
    o = objet("cheveux", maille("cheveux", sommets(0), f), matiere("cheveux", (0.045, 0.015, 0.008), 0.30), parent)
    # une mèche sur trois plus claire : la queue de cheval se lit en mèches
    o.data.materials.append(matiere("cheveux_clairs", (0.26, 0.095, 0.040), 0.32))
    o.data.polygons.foreach_set("material_index", np.repeat((np.arange(n) % 3 == 0).astype(np.int32), (seg - 1) * 3))
    o.shape_key_add(name="base")
    cles = []
    for i in range(1, phases):
        c = o.shape_key_add(name=f"v{i}")
        c.data.foreach_set("co", sommets(2 * np.pi * i / phases).ravel())
        cles.append(c)
    # élastique
    disque("elastique", 0.018, 0.028, 0.012, matiere("gant"), parent, (0, -0.105, -0.112)).rotation_euler = (0, 0, math.pi / 2)
    return cles


# ------------------------------------------------------------------ trafic
def voiture(genre, teinte, nom, sens=1):
    """Voiture complète ; feux posés sur la caisse."""
    rac = vide(nom)
    m = matiere(f"tole_{teinte}", teinte, 0.3, 0.3, 1.0)
    objet(nom + "_t", maille(genre), m, rac)
    objet(nom + "_v", maille(genre + "_v"), matiere("vitre_auto", (0.01, 0.012, 0.02), 0.04, 0.0, 1.0), rac)
    rouge, blanc = feux_auto()
    if genre not in Pj:
        Pj[genre] = Projecteur(genre)
    pr = Pj[genre]
    z = {"berline": 0.86, "compacte": 0.88, "van": 0.98}[genre]
    for s in (-1, 1):
        if genre == "van":
            p = pr(lisse([(s * 0.76, 0, 0.80), (s * 0.76, 0, 1.12)]), (0, 1, 0), 0.01)
        else:
            p = pr(lisse([(s * 0.40, 0, z), (s * 0.62, 0, z + 0.02), (s * 0.77, 0, z - 0.02)]), (0, 1, 0), 0.01)
        tube(f"{nom}_ar{s}", p, 0.03, rouge, rac)
        p = pr(lisse([(s * 0.42, 0, 0.66), (s * 0.68, 0, 0.71)]), (0, -1, 0), 0.01)
        tube(f"{nom}_av{s}", p, 0.035, blanc, rac)
    if genre != "van":
        p = pr(lisse([(-0.40, 0, z), (0.40, 0, z)]), (0, 1, 0), 0.006)
        tube(f"{nom}_barre", p, 0.010, rouge, rac)
    y = min(q[1] for q in pr([(0, 0, 0.62)], (0, 1, 0), 0.012))
    v = [(-0.26, y, 0.56), (0.26, y, 0.56), (0.26, y, 0.67), (-0.26, y, 0.67)]
    objet(nom + "_pl", maille("plaque_" + genre, v, [(0, 1, 2, 3)], False), matiere("plaque"), rac)
    roues = []
    e = 1.42 if genre != "compacte" else 1.25
    for x in (-0.78, 0.78):
        for y in (-e, e):
            r = vide(f"{nom}_r", rac, (x, y, 0.33))
            objet(nom + "_pn", maille("pneu_auto"), matiere("gomme"), r)
            objet(nom + "_j", maille("jante_auto"), matiere("alu"), r)
            roues.append(r)
    if sens < 0:
        rac.rotation_euler[2] = math.pi
    return dict(racine=rac, roues=roues)


Pj = {}


def parapluie(parent, couleur):
    """Parapluie ouvert à huit pans, tenu par le bras droit levé."""
    v, f = [(0, 0, .24)], []
    for r, z in ((.28, .19), (.56, 0)):
        v += [(r * math.cos(a), r * math.sin(a), z - (.035 if k % 2 and r > .5 else 0)) for k, a in enumerate(np.linspace(0, 2 * math.pi, 16, False))]
    for k in range(16):
        l = (k + 1) % 16
        f += [(0, 1 + k, 1 + l), (1 + k, 17 + k, 17 + l, 1 + l)]
    o = objet("parapluie", maille("parapluie", v, f, False), None, parent, (.08, .26, 1.98), (-.18, 0, 0))
    if not o.data.materials:
        o.data.materials.append(matiere("gant"))
    o.material_slots[0].link = "OBJECT"
    o.material_slots[0].material = matiere("toile_%d_%d_%d" % tuple(int(c * 99) for c in couleur), couleur, .45, emis=couleur, force=.22)
    tube("manche", [(.18, .60, 1.22), (.08, .30, 2.2)], .008, matiere("meca"), parent)


def passant(i, nom):
    rac = vide(nom)
    m = matiere("passant", (0.012, 0.012, 0.015), 0.7)
    objet(nom + "_b", maille(f"buste{i}"), m, rac)
    membres = []
    for s in (-1, 1):
        membres.append(objet(f"{nom}_j{s}", maille(f"jambe{i}"), m, rac, (s * 0.085, 0, 0.92)))
        membres.append(objet(f"{nom}_a{s}", maille(f"bras{i}"), m, rac, (s * 0.18, 0, 1.385)))
    return dict(racine=rac, membres=membres)
