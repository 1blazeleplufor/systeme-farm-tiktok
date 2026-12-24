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
RECUL = -0.17       # les personnages ont été modélisés 17 cm trop en avant par rapport à la vraie selle


def boulon(parent, pos, axe=(1, 0, 0), r=0.007):
    a = Vector(axe).normalized()
    u = a.orthogonal().normalized()
    w = a.cross(u)
    v = [tuple(Vector(pos) + a * h + q * (math.cos(t) * u + math.sin(t) * w)) for h, q in ((0, r), (.004, r), (.004, r * .55), (.001, r * .5))
         for t in np.linspace(0, 2 * math.pi, 12, False)]
    f = [(k * 12 + i, k * 12 + (i + 1) % 12, (k + 1) * 12 + (i + 1) % 12, (k + 1) * 12 + i) for k in range(3) for i in range(12)] + [tuple(range(36, 48))]
    objet("boulon", maille(f"boulon{len(_mailles)}", v, f, False), matiere("alu"), parent)


def frein(parent, x, r1, r2):
    """Disque percé et ventilé, avec sa couronne noire."""
    disque(f"disque{r2}", r1, r2, .0022, matiere("disque", (.50, .50, .53), .26, 1.0), parent, (x, 0, 0))
    v, f = [], []
    for k in range(60):
        a, r = 2 * math.pi * k / 60, r1 + (r2 - r1) * (.22, .5, .78)[k % 3]
        for s in (-1, 1):
            n = len(v)
            v += [(s * .0026, r * math.cos(a) + .0042 * math.cos(t), r * math.sin(a) + .0042 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 8, False)]
            f.append(tuple(range(n, n + 8)))
    objet("trous", maille(f"trous{r2}", v, f, False), matiere("vide_noir", (.002, .002, .002), .9), parent, (x, 0, 0))
    disque(f"couronne{r2}", .040, r1 + .004, .003, matiere("jante"), parent, (x, 0, 0))


def scooter():
    """Gros scooter sportif type T-Max 560. Renvoie un dictionnaire d'objets animables."""
    peint = matiere("peinture", (0.070, 0.072, 0.092), 0.28, 0.80, 1.0)
    mat_ = matiere("plastique", (0.008, 0.008, 0.009), 0.55, relief=(900, 0.06))
    satin = matiere("satin", (0.014, 0.014, 0.016), 0.34)
    cuir = matiere("cuir", (0.010, 0.010, 0.011), 0.46, relief=(420, 0.14))
    meca = matiere("meca", (0.055, 0.055, 0.060), 0.42, 0.7, relief=(300, 0.08))
    alu = matiere("alu", (0.55, 0.55, 0.58), 0.20, 1.0)
    noir = matiere("jante", (0.018, 0.018, 0.020), 0.28, 0.5, 0.7)
    dore = matiere("dore", (0.85, 0.45, 0.08), 0.24, 1.0, 0.5)
    gomme = matiere("gomme", (0.012, 0.012, 0.012), 0.62)
    rouge = matiere("feu_rouge", (0.2, 0, 0), 0.3, emis=(1.0, 0.018, 0.012), force=20)
    fond_r = matiere("cabochon", (0.16, 0.004, 0.006), 0.08, 0.0, 1.0, emis=(1.0, 0.01, 0.01), force=0.35)
    blanc = matiere("feu_blanc", (0.8, 0.8, 0.8), 0.2, emis=(0.82, 0.90, 1.0), force=24)
    ambre = matiere("clignotant", (0.5, 0.14, 0.01), 0.2, emis=(1.0, 0.30, 0.02), force=0.8)
    miroir = matiere("miroir", (0.8, 0.8, 0.85), 0.03, 1.0)
    optique = matiere("optique", (0.006, 0.007, 0.010), 0.05, 0.0, 1.0)

    rac = vide("scooter")
    pivot = vide("roulis", rac)                 # penche autour du contact des pneus
    caisse = vide("caisse", pivot)              # pompage des suspensions
    for n, m in (("capot", peint), ("coque_ar", peint), ("lame", peint), ("corps_noir", mat_), ("selle", cuir), ("mecanique", meca), ("carters", satin),
                 ("fourche", satin), ("retros", satin), ("pot", satin), ("pot_garde", matiere("garde_pot", (0.020, 0.020, 0.022), 0.25, 0.3, 0.6)),
                 ("bavette", mat_), ("tete_fourche", satin)):
        objet(n, maille(n), m, caisse)
    av, queue = Projecteur("capot"), Projecteur("coque_ar")
    H = lambda x: .752 + .34 * (x - .03)        # axe des yeux, même droite que dans le modèle
    for s in (-1, 1):
        # optiques : verre noir au fond de l'œil, lame de jour en L, deux modules
        xs = np.linspace(.036, .165, 14)
        haut = av([(s * x, 1, H(x) + .006 + .15 * x) for x in xs], (0, -1, 0), .0015)
        bas = av([(s * x, 1, H(x) - .006 - .15 * x) for x in xs], (0, -1, 0), .0015)
        bande(f"optique{s}", haut, bas, optique, caisse)
        jour = av([(s * x, 1, H(x) - .004 - .135 * x) for x in np.linspace(.040, .160, 14)] + [(s * .164, 1, H(.164) + q) for q in np.linspace(-.02, .026, 6)], (0, -1, 0), .004)
        tube(f"jour{s}", jour, .0042, blanc, caisse)
        for x in (.075, .118):
            c = Vector(av([(s * x, 1, H(x) + .004)], (0, -1, 0), .003)[0])
            tube(f"module{s}", [tuple(c), tuple(c + Vector((0, .004, 0)))], .0105, blanc, caisse)
        # feu arrière : cabochon rouge sombre et signature en double T
        xs = np.linspace(.010, .128, 14)
        zq = lambda x: .882 + .10 * x
        haut = queue([(s * x, -1, zq(x) + .022) for x in xs], (0, 1, 0), .002)
        bas = queue([(s * x, -1, zq(x) - .024) for x in xs], (0, 1, 0), .002)
        bande(f"cabochon{s}", haut, bas, fond_r, caisse)
        aile = queue([(s * x, -1, zq(x) + .010) for x in np.linspace(.012, .124, 14)], (0, 1, 0), .005)
        tube(f"feu_aile{s}", aile, np.linspace(.0062, .0036, 14), rouge, caisse)
        tube(f"feu_bas{s}", queue([(s * .012, -1, z) for z in np.linspace(.891, .858, 5)], (0, 1, 0), .005), .0052, rouge, caisse)
        # glaces de rétro, tournées vers l'arrière
        g = [(.330, 1.188), (.352, 1.252), (.470, 1.257), (.492, 1.231), (.434, 1.165), (.355, 1.160)]
        objet(f"glace{s}", maille(f"glace{s}", [(s * x, .5245 + .10 * (x - .4), z) for x, z in g], [tuple(range(6))], False), miroir, caisse)
        # fourche inversée dorée, réflecteur, étrier à deux pistons
        tube(f"tube_fourche{s}", [(s * .098, .620, .700), (s * .098, .728, .430)], .0265, dore, caisse)
        tube(f"bague_f{s}", [(s * .098, .722, .446), (s * .098, .730, .424)], .031, satin, caisse)
        tube(f"refl{s}", [(s * .124, .742, .425), (s * .131, .742, .425)], .024, ambre, caisse)
        tube(f"etrier{s}", [(s * .102, .690, .245), (s * .102, .672, .300), (s * .102, .684, .355)], [.022, .027, .022], satin, caisse)
        for z in (.272, .322):
            tube(f"piston{s}", [(s * .120, .676, z), (s * .131, .676, z)], .0175, dore, caisse)
        # durites et câbles
        tube(f"durite{s}", [(s * .110, .690, .350), (s * .128, .650, .43), (s * .115, .630, .53), (s * .09, .60, .64)], .0042, gomme, caisse)
        tube(f"cable{s}", [(s * .185, .305, 1.105), (s * .15, .36, 1.13), (s * .09, .39, 1.10), (s * .05, .36, 1.02)], .0045, gomme, caisse)
        # poignée striée et embout
        for q in np.linspace(.245, .375, 14):
            tube("strie", [(s * q, .238 - .375 * (q - .245), 1.081), (s * (q + .005), .236 - .375 * (q - .245), 1.081)], .0178, gomme, caisse)
        tube(f"embout{s}", [(s * .385, .186, 1.076), (s * .408, .177, 1.075)], .0175, alu, caisse)
        # anneau métal du carter, clignotant orange, boulonnerie
        disque(f"anneau{s}", .058, .074, .003, alu, caisse, (s * .181, -.25, .345))
        tube(f"clig_ar{s}", [(s * .128, -1.057, .626), (s * .100, -1.053, .622)], .0115, ambre, caisse)
        for q in ((.2075, -.42, .735), (.1735, -.30, .640), (.292, .30, .300), (.292, .42, .200), (.250, .32, .880)):
            boulon(caisse, (s * q[0], *q[1:]), (s, 0, 0))
        for q in ((.083, .770, .545), (.083, .735, .43)):
            boulon(caisse, (s * q[0], *q[1:]), (s, 0, 0))
        # rond de marque sur le capot, sans logo
        c = av([(s, .420, .905)], (-s, 0, 0), .001)[0]
        tube(f"pastille{s}", [c, (c[0] + s * .003, *c[1:])], .021, alu, caisse)
        tube(f"pastille_n{s}", [c, (c[0] + s * .0042, *c[1:])], .016, satin, caisse)
    for y, z in ((-.885, .700), (-.745, .565), (-.640, .462)):
        boulon(caisse, (.259, y, z), r=.009)
    # collecteur, ressort de béquille
    tube("collecteur", [(.10, -.28, .215), (.15, -.42, .235), (.185, -.53, .33), (.195, -.60, .40)], [.020, .021, .024, .030], matiere("inox", (.30, .27, .25), .28, 1.0), caisse)
    tube("ressort", [(-.14 + .012 * math.cos(q * 2.2), -.24 - .0016 * q, .215 + .012 * math.sin(q * 2.2)) for q in range(60)], .0022, alu, caisse)
    # sortie d'échappement
    tube("sortie", [(.195, -.915, .690), (.195, -.955, .722)], .0245, matiere("inox"), caisse)
    tube("sortie_n", [(.195, -.930, .702), (.195, -.9565, .7235)], .0195, matiere("vide_noir", (.002, .002, .002), .9), caisse)

    # grande bulle, avec sa bordure et ses fixations
    n, k = 61, 48
    v, f = [], []
    for j in range(k):
        t = j / (k - 1)
        l = .195 * (1 - .40 * t ** 2.0)
        for i in range(n):
            u = -1 + 2 * i / (n - 1)
            v.append((l * u, .660 - .355 * t ** .92 - .115 * u * u * (1 - .25 * t), .985 + .42 * t - .035 * u * u - .02 * t * u ** 4))
    for j in range(k - 1):
        for i in range(n - 1):
            a = j * n + i
            f.append((a, a + 1, a + n + 1, a + n))
    objet("bulle", maille("bulle", v, f), verre_fume("verre_bulle", (.50, .54, .68), .10), caisse)
    bord = [v[j * n] for j in range(k)] + [v[(k - 1) * n + i] for i in range(n)] + [v[j * n + n - 1] for j in range(k - 1, -1, -1)]
    tube("bord_bulle", bord, .0022, satin, caisse)
    for s in (-1, 1):
        boulon(caisse, (s * .115, .556, 1.050), (0, 1, .6), .008)
    ecran = matiere("ecran", (0, 0, 0), .15, emis=(.12, .26, 1.0), force=3.5)
    v = [(-.078, .345, 1.060), (.078, .345, 1.060), (.078, .372, 1.112), (-.078, .372, 1.112), (-.07, .375, 1.055), (.07, .375, 1.055), (.07, .395, 1.106), (-.07, .395, 1.106)]
    objet("ecran_dos", maille("ecran_dos", v, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], False), satin, caisse)
    v = [(x * .97, y - .001, z) for x, y, z in v[:4]]
    objet("ecran", maille("ecran", v, [(0, 1, 2, 3)], False), ecran, caisse)
    # plaque et son éclairage
    v = [(-.095, -1.118, .480), (.095, -1.118, .480), (.095, -1.098, .590), (-.095, -1.098, .590)]
    objet("plaque", maille("plaque", v, [(0, 1, 2, 3)], False), matiere("plaque", (.75, .52, .05), .4), caisse)
    cadre = [(-.098, -1.119, .477), (.098, -1.119, .477), (.098, -1.098, .593), (-.098, -1.098, .593), (-.098, -1.119, .477)]
    tube("cadre_plaque", cadre, .004, satin, caisse)

    roues = []
    for nom, y in (("av", AV), ("ar", AR)):
        r = vide("roue_" + nom, pivot, (0, y, R))
        objet("jante_" + nom, maille("jante"), noir, r)
        objet("pneu_" + nom, maille("pneu_" + nom), gomme, r)
        for s in (-1, 1):
            disque("levre", .186, .2035, .0025, matiere("levre", (.62, .62, .66), .34, .75), r, (s * .058, 0, 0), 72)   # bord de jante usiné
            if nom == "av" or s > 0:
                frein(r, s * .074, .088 if nom == "av" else .078, .134 if nom == "av" else .122)
        disque("couronne_ar", .06, .10, .006, alu, r, (-.092, 0, 0)) if nom == "ar" else None
        tube("axe", [(-.112, 0, 0), (.112, 0, 0)], .013, alu, r)
        tube("valve", [(.02, 0, .188), (.034, 0, .168)], .004, alu, r)
        roues.append(r)

    # ------- personnages
    assise = vide("assise", caisse, (0, RECUL, 0))
    tissu = matiere("veste_h", (0.007, 0.007, 0.009), 0.36, relief=(70, 0.10))
    tissu2 = matiere("veste_f", (0.007, 0.007, 0.010), 0.30, relief=(60, 0.10))
    jean = matiere("jean", (0.007, 0.007, 0.010), 0.75, relief=(420, 0.18))
    gant = matiere("gant", (0.012, 0.012, 0.012), 0.42, relief=(200, 0.08))
    for n, m in (("veste_h", tissu), ("pantalon_h", jean), ("veste_f", tissu2), ("pantalon_f", jean),
                 ("gants", gant), ("chaussures", matiere("basket", (0.42, 0.42, 0.45), 0.45)),
                 ("semelles", matiere("semelle", (0.8, 0.8, 0.8), 0.5))):
        objet(n, maille(n), m, assise)
    # bande réfléchissante grise sur la poitrine du pilote, posée sur le tissu
    pv = Projecteur("veste_h")
    refl = matiere("reflechissant", (0.55, 0.56, 0.62), 0.35, 0.6)
    for sens in (-1,):
        xs = np.linspace(-0.155, 0.155, 24)
        bande(f"bande_dos{sens}", pv([(x, 0, 1.335 - 0.5 * abs(x) ** 1.5) for x in xs], (0, sens, 0), 0.004),
              pv([(x, 0, 1.312 - 0.5 * abs(x) ** 1.5) for x in xs], (0, sens, 0), 0.004), refl, assise)
    # baskets bicolores : talon, languette et bout noirs, le reste blanc
    me = maille("chaussures")
    me.materials.append(matiere("basket_noir", (.012, .012, .014), .4))
    ce = np.empty(len(me.polygons) * 3, np.float32)
    me.polygons.foreach_get("center", ce)
    ce = ce.reshape(-1, 3)
    pilote = ce[:, 1] > -.12
    dy = np.where(pilote, ce[:, 1] - .10, ce[:, 1] + .35)
    dz = np.where(pilote, ce[:, 2] - .402, ce[:, 2] - .462)
    dx = np.abs(np.abs(ce[:, 0]) - np.where(pilote, .216, .281))
    noir_ = (dz > .088) | ((dy < -.045) & (dz > .03)) | ((dx < .016) & (dy > -.01) & (dy < .10) & (dz > .05)) | ((dy > .145) & (dz < .045)) \
        | ((np.abs(dz - .035 - .25 * (dy - .03)) < .009) & (dy > -.03) & (dy < .09))
    me.polygons.foreach_set("material_index", noir_.astype(np.int32))
    laque = matiere("casque", (0.010, 0.010, 0.013), 0.12, 0.0, 1.0)
    vis = matiere("visiere", (0.10, 0.05, 0.30), 0.05, 1.0, 1.0)
    tetes = {}
    for q, p in (("h", (0, 0.035, 1.622)), ("f", (0.03, -0.385, 1.680))):
        t = vide("tete_" + q, assise, p)
        objet("coque_" + q, maille("coque"), laque, t)
        objet("visiere_" + q, maille("visiere"), vis, t)
        tetes[q] = t
    ch = cheveux(tetes["f"])
    return dict(racine=rac, roulis=pivot, caisse=caisse, roues=roues, tetes=tetes, cheveux=ch)


def cheveux(parent, phases=8):
    """Queue de cheval : 2 600 cheveux fins regroupés en mèches souples autour d'un cœur sombre.
    Toute la queue ondule ensemble ; les clés de forme sont les phases du vent."""
    al = np.random.default_rng(4)
    n, seg, meches, lon = 2600, 17, 34, .47
    t = np.linspace(0, 1, seg)
    # chaque mèche a sa place dans la queue, sa petite boucle et son retard
    ma, mr = al.uniform(0, 2 * np.pi, meches), np.sqrt(al.uniform(.05, 1, meches))
    mph, mam, mbo = al.uniform(-.30, .30, meches), al.uniform(.8, 1.2, meches), al.uniform(0, 6.3, meches)
    m = al.integers(0, meches, n)
    sa, sr = al.uniform(0, 2 * np.pi, n), np.sqrt(al.uniform(0, 1, n))
    libre = (al.random(n) < .035) * al.uniform(.5, 1.6, n)            # quelques cheveux rebelles
    coupe = 1 - np.abs(al.normal(0, .075, n)) - .05 * mr[m]
    ep = al.uniform(.00075, .00115, n)

    def ligne(tt, vent, ph=0., am=1.):
        a = am * tt ** 1.35
        return np.stack([a * .038 * np.sin(vent - 3.3 * tt + ph),
                         -.112 - lon * (.70 * tt - .10 * tt ** 2) + a * .010 * np.cos(vent - 3.6 * tt + ph),
                         -.112 - lon * (.84 * tt + .06 * tt ** 2) + a * .024 * np.sin(vent + 1.1 - 3.8 * tt + ph)], -1)

    env = lambda tt: .0175 + .040 * np.sin(np.pi * tt ** .60) ** .9 * (1 - .38 * tt)

    def points(vent):
        tt = t[None, :] * coupe[:, None]
        p = ligne(tt, vent, mph[m][:, None], mam[m][:, None])
        r = env(tt)
        ox = r * (mr[m] * np.cos(ma[m]))[:, None] * 1.15
        od = r * (mr[m] * np.sin(ma[m]))[:, None] * .80
        rs = (.0105 * (1 - .72 * tt) + .0008 + .020 * libre[:, None] * tt ** 2)
        boucle = .0055 * tt ** 1.2
        ox = ox + rs * (sr * np.cos(sa))[:, None] + boucle * np.sin(9 * tt + mbo[m][:, None])
        od = od + rs * (sr * np.sin(sa))[:, None] + boucle * np.cos(9 * tt + mbo[m][:, None])
        p[..., 0] += ox
        p[..., 1] += od * .90
        p[..., 2] += -od * .45
        return p

    tri = np.array([[math.cos(q), math.sin(q)] for q in (.5, 2.6, 4.7)])
    ta = np.linspace(0, 2 * np.pi, 16, False)

    def sommets(vent):
        p = points(vent)
        d = np.gradient(p, axis=1)
        d /= np.linalg.norm(d, axis=-1, keepdims=True)
        u = np.cross(d, [1.0, 0, 0]); u /= np.linalg.norm(u, axis=-1, keepdims=True)
        w = np.cross(d, u)
        e = (ep[:, None] * (1 - .7 * t[None, :] ** 3))[..., None, None]
        q = (p[:, :, None] + e * (tri[None, None, :, :1] * u[:, :, None] + tri[None, None, :, 1:] * w[:, :, None])).reshape(-1, 3)
        tc = t * .86
        c, r = ligne(tc, vent)[:, None, :], (env(tc) * .80 * (1 - t ** 6))[:, None]
        coeur = c + np.stack([1.15 * r * np.cos(ta), .72 * r * np.sin(ta), -.36 * r * np.sin(ta)], -1)
        return np.concatenate([q, coeur.reshape(-1, 3)])

    f = []
    for i in range(n):
        for j in range(seg - 1):
            b = (i * seg + j) * 3
            for k in range(3):
                l = (k + 1) % 3
                f.append((b + k, b + l, b + 3 + l, b + 3 + k))
    nb, base = len(f), n * seg * 3
    for j in range(seg - 1):
        for k in range(16):
            l = (k + 1) % 16
            f.append((base + j * 16 + k, base + j * 16 + l, base + j * 16 + 16 + l, base + j * 16 + 16 + k))
    o = objet("cheveux", maille("cheveux", sommets(0), f), matiere("cheveux", (.060, .022, .0105), .36), parent)
    for nom, c in (("cheveux_m", (.120, .046, .021)), ("cheveux_c", (.230, .100, .046))):
        o.data.materials.append(matiere(nom, c, .30))
    # la couleur change par mèche et un peu par cheveu
    teinte = np.clip(al.choice(3, meches, p=[.5, .35, .15])[m] + (al.random(n) < .16), 0, 2)
    o.data.polygons.foreach_set("material_index", np.concatenate([np.repeat(teinte, (seg - 1) * 3), np.zeros(len(f) - nb, int)]).astype(np.int32))
    o.shape_key_add(name="base")
    cles = []
    for i in range(1, phases):
        c = o.shape_key_add(name=f"v{i}")
        c.data.foreach_set("co", sommets(2 * np.pi * i / phases).astype(np.float32).ravel())
        cles.append(c)
    # élastique
    disque("elastique", .0165, .0235, .010, matiere("gant"), parent, (0, -.121, -.128)).rotation_euler = (.5, 0, math.pi / 2)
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
