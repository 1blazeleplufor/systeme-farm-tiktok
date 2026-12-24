"""La ville : rue commerçante de Rotterdam, quai, pont Érasme, eau et skyline. Tout est en vraie 3D."""
import math

import bmesh
import bpy
import numpy as np

import textures
from vehicules import feux_auto, maille, matiere, objet, tube

RUE = (-60.0, 262.0)          # début et fin de la rue bâtie (axe Y)
PONT = (300.0, 900.0)         # boulevard au bord de l'eau (l'eau est à gauche)
PYLONE = (-36.0, 690.0)       # pied du mât du pont Érasme, qui enjambe le boulevard
FACADE = 11.8                 # distance axe -> façades


def matiere_image(nom, chemin, force, vernis=0.6):
    m = matiere(nom, (0.01, 0.01, 0.015), 0.12, vernis=vernis)
    nt = m.node_tree
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(chemin)
    p = nt.nodes["Principled BSDF"]
    nt.links.new(t.outputs[0], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = force
    return m


class Lot:
    """Accumule des quadrilatères puis fabrique un seul maillage multi-matières."""
    def __init__(self):
        self.v, self.uv, self.m, self.mats = [], [], [], []

    def quad(self, pts, mat, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
        if mat not in self.mats:
            self.mats.append(mat)
        self.v += pts
        self.uv += uv
        self.m.append(self.mats.index(mat))

    def boite(self, a, b, mat):
        (x0, y0, z0), (x1, y1, z1) = a, b
        for q in (((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), ((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)),
                  ((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)), ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)),
                  ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), ((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0))):
            self.quad(list(q), mat)

    def fin(self, nom):
        n = len(self.m)
        me = bpy.data.meshes.new(nom)
        me.from_pydata(self.v, [], np.arange(4 * n).reshape(n, 4).tolist())
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", np.array(self.m, np.int32))
        me.uv_layers.new(name="uv").data.foreach_set("uv", np.array(self.uv, np.float32).ravel())
        return objet(nom, me)


def tuile(i, col, lig):
    c, l = i % col, lig - 1 - i // col
    e = 0.004
    return ((c / col + e, l / lig + e), ((c + 1) / col - e, l / lig + e), ((c + 1) / col - e, (l + 1) / lig - e), (c / col + e, (l + 1) / lig - e))


def sol_mouille(nom="bitume", couleur=(.030, .030, .034), caniveau=5.9, seuil=.60, paves=False, voie=0):
    """Bitume mouillé d'après photo de nuit : granulats en relief, film d'eau qui étire les reflets,
    et de vraies flaques lisses seulement par endroits, surtout le long du caniveau."""
    m = matiere(nom, couleur, .36)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]

    def bruit(echelle, detail):
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = echelle, detail
        nt.links.new(co.outputs["Object"], n.inputs["Vector"])
        return n.outputs[0]

    def calcul(genre, *entrees, op=None):
        n = nt.nodes.new(genre)
        if op:
            n.operation = op
        for i, e in enumerate(entrees):
            if hasattr(e, "links"):
                nt.links.new(e, n.inputs[i])
            elif e is not None:
                n.inputs[i].default_value = e
        return n.outputs[0]

    plage = lambda v, a, b, c, d: calcul("ShaderNodeMapRange", v, a, b, c, d)
    fois = lambda a, b: calcul("ShaderNodeMath", a, b, op="MULTIPLY")
    co = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(co.outputs["Object"], sep.inputs[0])
    bord = plage(calcul("ShaderNodeMath", sep.outputs[0], op="ABSOLUTE"), caniveau, caniveau + 1.0, -voie, .17)   # voie : presque pas de flaque au milieu
    flaque = plage(calcul("ShaderNodeMath", bruit(.30, 2.5), bord, op="ADD"), seuil, seuil + .10, 0, 1)
    sec = calcul("ShaderNodeMath", 1.0, flaque, op="SUBTRACT")
    usure = bruit(1.7, 4)
    grain = bruit(150, 2)
    # rugosité : film d'eau irrégulier partout, miroir seulement dans les flaques
    rug = plage(usure, .3, .7, .19, .34)
    nt.links.new(calcul("ShaderNodeMath", fois(rug, sec), fois(flaque, .05), op="ADD"), p.inputs["Roughness"])
    # teinte : granulats clairs et foncés, plaques d'usure
    clair = fois(plage(grain, .32, .68, .45, 1.65), plage(usure, .3, .7, .75, 1.25))
    teinte = nt.nodes.new("ShaderNodeVectorMath")
    teinte.operation = "SCALE"
    teinte.inputs[0].default_value = couleur
    nt.links.new(fois(clair, plage(flaque, 0, 1, 1, .45)), teinte.inputs["Scale"])
    nt.links.new(teinte.outputs[0], p.inputs["Base Color"])
    haut = grain
    if paves:                                            # dalles 30 x 30, joints creusés
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.inputs["Scale"].default_value = 1.0
        br.inputs["Mortar Size"].default_value = .012
        br.inputs["Brick Width"].default_value, br.inputs["Row Height"].default_value = .45, .30
        br.inputs["Color1"].default_value = br.inputs["Color2"].default_value = (1, 1, 1, 1)
        br.inputs["Mortar"].default_value = (0, 0, 0, 1)
        nt.links.new(co.outputs["Object"], br.inputs["Vector"])
        haut = calcul("ShaderNodeMath", fois(grain, .25), br.outputs[0], op="ADD")
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Distance"].default_value = .006
    nt.links.new(fois(sec, .55), b.inputs["Strength"])
    nt.links.new(haut, b.inputs["Height"])
    nt.links.new(b.outputs[0], p.inputs["Normal"])
    return m


def lumiere(nom, genre, pos, coul, force, rot=(0, 0, 0), taille=0.3, parent=None, angle=2.2):
    l = bpy.data.lights.new(nom, genre)
    l.energy, l.color = force, coul
    if genre == "SPOT":
        l.spot_size, l.spot_blend, l.shadow_soft_size = angle, 0.7, taille
    elif genre == "AREA":
        l.size = taille
    o = objet(nom, l, None, parent, pos, rot)
    o.visible_camera = False
    if genre == "AREA":
        o.visible_glossy = False              # sinon on voit un carré blanc dans les reflets
    return o


def neon(texte, pos, taille, coul, cote, vertical=False, force=9):
    """Enseigne lumineuse perpendiculaire (vertical) ou à plat sur la façade."""
    c = bpy.data.curves.new("neon", "FONT")
    c.body = "\n".join(texte) if vertical else texte
    c.size, c.extrude, c.bevel_depth, c.space_line = taille, 0.02, 0.006, 0.82
    c.align_x, c.align_y = "CENTER", "CENTER"
    m = matiere("neon_%d_%d_%d" % tuple(int(v * 99) for v in coul), (0, 0, 0), emis=coul, force=force)
    c.materials.append(m)
    # le texte se lit en venant de derrière (perpendiculaire) ou depuis la rue (à plat)
    rot = (math.pi / 2, 0, 0) if vertical else (math.pi / 2, 0, -cote * math.pi / 2)
    if vertical:                              # double face : caisson noir, texte lisible dans les deux sens
        x, y, z = pos
        h, l = len(texte) * taille * .82 / 2 + .18, taille * .52
        caisson = Lot()
        caisson.boite((x - l, y - .07, z - h), (x + l, y + .07, z + h), matiere("caisson_neon", (.012, .012, .015), .35))
        caisson.fin("caisson")
        objet("neon", c, None, None, (x, y + .1, z), (math.pi / 2, 0, math.pi))
        pos = (x, y - .1, z)
    return objet("neon", c, None, None, pos, rot)


def immeuble(L, al, cote, y0, larg, M):
    """Un immeuble : rez-de-chaussée commerçant, étages avec fenêtres en creux, corniche, toit."""
    mur = M["murs"][al.integers(0, len(M["murs"]))]
    cadre = M["cadre_clair"] if al.random() < 0.5 else M["cadre_noir"]
    P = lambda u, z, d=0.0: (cote * (FACADE + d), y0 + u, z)
    rdc, he, ne = 4.1, al.uniform(3.0, 3.4), int(al.integers(4, 8))
    nb = max(2, int(round(larg / al.uniform(2.4, 3.3))))
    pas = larg / nb
    lf, hf = pas * al.uniform(0.50, 0.68), he * al.uniform(0.56, 0.70)
    top = rdc + ne * he
    balcon = al.random() < 0.4

    def rect(u0, u1, z0, z1, m, d=0.0, uv=None):
        L.quad([P(u0, z0, d), P(u1, z0, d), P(u1, z1, d), P(u0, z1, d)], m, uv or ((0, 0), (1, 0), (1, 1), (0, 1)))

    def bloc(u0, u1, z0, z1, d0, d1, m):
        a, b = P(u0, z0, d0), P(u1, z1, d1)
        L.boite((min(a[0], b[0]), a[1], a[2]), (max(a[0], b[0]), b[1], b[2]), m)

    for k in range(ne):
        z = rdc + k * he
        b0, b1 = z + (he - hf) * 0.45, z + (he - hf) * 0.45 + hf
        rect(0, larg, z, b0, mur)
        rect(0, larg, b1, z + he, mur)
        for i in range(nb):
            u = i * pas
            f0, f1 = u + (pas - lf) / 2, u + (pas + lf) / 2
            rect(u, f0, b0, b1, mur)
            rect(f1, u + pas, b0, b1, mur)
            e = 0.22
            L.quad([P(f0, b0), P(f0, b0, e), P(f0, b1, e), P(f0, b1)], mur)
            L.quad([P(f1, b0, e), P(f1, b0), P(f1, b1), P(f1, b1, e)], mur)
            L.quad([P(f0, b1, e), P(f1, b1, e), P(f1, b1), P(f0, b1)], mur)
            rect(f0, f1, b0, b1, M["fenetres"], e, tuile(int(al.integers(0, 32)), 8, 4))
            bloc((f0 + f1) / 2 - 0.03, (f0 + f1) / 2 + 0.03, b0, b1, e - 0.06, e, cadre)
            for a, b in ((f0, f0 + 0.05), (f1 - 0.05, f1)):
                bloc(a, b, b0, b1, e - 0.06, e, cadre)
            bloc(f0 - 0.08, f1 + 0.08, b0 - 0.09, b0, -0.10, e, cadre)
            if balcon and i % 2 == 0 and k:
                bloc(f0 - 0.25, f1 + 0.25, z + 0.02, z + 0.14, -0.95, 0, M["beton"])
                bloc(f0 - 0.25, f1 + 0.25, z + 1.02, z + 1.07, -0.95, -0.90, M["cadre_noir"])
                for q in np.arange(f0 - 0.25, f1 + 0.26, 0.14):
                    bloc(q, q + 0.025, z + 0.14, z + 1.02, -0.94, -0.915, M["cadre_noir"])
    # corniche, bandeau, toit, murs de côté
    bloc(-0.05, larg + 0.05, top - 0.1, top + 0.35, -0.35, 0.3, M["beton"])
    bloc(0, larg, rdc - 0.18, rdc + 0.10, -0.16, 0, M["beton"])
    for u in (0, larg):
        L.quad([P(u, 0), P(u, 0, 12), P(u, top, 12), P(u, top)], mur)
    L.quad([P(0, top), P(larg, top), P(larg, top, 12), P(0, top, 12)], M["beton"])
    if al.random() < 0.55:                               # pignons à redents, typiques des Pays-Bas
        np_ = max(2, int(round(larg / 5.8)))
        lp = larg / np_
        for i in range(np_):
            for k, (l, h0, h1) in enumerate(((.92, 0, 1.0), (.66, 1.0, 1.95), (.40, 1.95, 2.8), (.18, 2.8, 3.5))):
                m0 = (i + .5) * lp
                bloc(m0 - l * lp / 2, m0 + l * lp / 2, top + .35 + h0, top + .35 + h1, -.10, .35, mur)
                bloc(m0 - l * lp / 2 - .06, m0 + l * lp / 2 + .06, top + .35 + h1 - .02, top + .35 + h1 + .12, -.18, .42, M["cadre_clair"])
            rect(m0 - .42, m0 + .42, top + .75, top + 1.85, M["fenetres"], -.12, tuile(int(al.integers(0, 17)), 8, 4))
    for _ in range(3):
        u, d = al.uniform(1, larg - 2), al.uniform(1, 6)
        bloc(u, u + al.uniform(.6, 1.4), top, top + al.uniform(.7, 1.9), d, d + 1, M["beton"])
    # commerces
    nbout = max(1, int(round(larg / 6.5)))
    lb = larg / nbout
    for i in range(nbout):
        u = i * lb
        v0, v1 = u + 0.45, u + lb - 1.75
        rect(u, u + lb, 3.35, rdc, M["cadre_noir"], -0.02)
        rect(u, v0, 0, 3.35, M["beton"])
        rect(v1, v1 + 0.25, 0, 3.35, M["beton"])
        rect(u + lb - 0.35, u + lb, 0, 3.35, M["beton"])
        rect(v0, v1, 0, 0.45, M["cadre_noir"])
        num = int(al.integers(0, 8))
        t = tuile(num, 4, 2)
        rect(v0, v1, 0.45, 3.35, M["vitrines"], 0.25, t)
        L.quad([P(v0, 0.45), P(v1, 0.45), P(v1, 0.45, 0.25), P(v0, 0.45, 0.25)], M["beton"])
        rect(v1 + 0.25, u + lb - 0.35, 0, 3.35, M["fenetres"], 0.45, tuile(int(al.integers(0, 32)), 8, 4))
        coul = COULEURS[al.integers(0, len(COULEURS))]
        s = al.random()
        if s < 0.5:                                      # store en toile, avec lambrequin
            toile = M["stores"][al.integers(0, len(M["stores"]))]
            L.quad([P(v0 - .1, 3.35), P(v1 + .1, 3.35), P(v1 + .1, 2.75, -1.25), P(v0 - .1, 2.75, -1.25)], toile)
            rect(v0 - .1, v1 + .1, 2.52, 2.75, toile, -1.25)
        else:                                            # tube néon qui souligne la vitrine
            m = matiere("neon_%d_%d_%d" % tuple(int(q * 99) for q in coul), (0, 0, 0), emis=coul, force=9)
            bloc(v0, v1, 3.38, 3.43, -0.08, -0.03, m)
        if al.random() < 0.75:
            mot = MOTS[al.integers(0, len(MOTS))]
            neon(mot, P((v0 + v1) / 2, 3.74, -0.10), 0.52, coul, cote)
        if al.random() < 0.65:
            lumiere("vitrine", "AREA", P((v0 + v1) / 2, 2.6, -0.6), coul if s >= .5 else (1, .66, .36), 85,
                    (0, -cote * 0.9, 0), 2.2)
    return top


COULEURS = [(1.0, 0.05, 0.38), (0.05, 0.55, 1.0), (1.0, 0.33, 0.05), (0.55, 0.08, 1.0), (0.05, 1.0, 0.55), (1.0, 0.72, 0.30)]
MOTS = ["CAFÉ", "SNACKBAR", "PIZZA", "BIOSCOOP", "SUSHI", "KAPPER", "NACHT BAR", "BLOEMEN", "TOKO", "WASSALON"]


def arbre_maille():
    """Un arbre d'automne : tronc, branches, feuilles et petites guirlandes."""
    if "arbre" in bpy.data.meshes:
        return bpy.data.meshes["arbre"]
    al = np.random.default_rng(12)
    ec, fe, gu = matiere("ecorce", (0.03, 0.022, 0.018), 0.8), matiere("feuilles", (0.30, 0.13, 0.018), 0.55), \
        guirlande()
    v, f, m = [], [], []

    def branche(a, b, r0, r1):
        a, b = np.array(a), np.array(b)
        d = (b - a) / np.linalg.norm(b - a)
        u = np.cross(d, [0.3, 1, 0.1]); u /= np.linalg.norm(u); w = np.cross(d, u)
        n = len(v)
        for p, r in ((a, r0), (b, r1)):
            v.extend(tuple(p + r * (math.cos(t) * u + math.sin(t) * w)) for t in np.linspace(0, 2 * math.pi, 7)[:-1])
        for i in range(6):
            f.append((n + i, n + (i + 1) % 6, n + 6 + (i + 1) % 6, n + 6 + i)); m.append(0)

    branche((0, 0, 0), (0.05, 0, 2.7), 0.13, 0.10)
    bouts = []
    for _ in range(17):
        a, e = al.uniform(0, 6.28), al.uniform(0.2, 1.2)
        l = al.uniform(1.5, 2.5)
        b = np.array([math.cos(a) * math.cos(e) * l * .8, math.sin(a) * math.cos(e) * l * .8, 2.6 + math.sin(e) * l * 1.3])
        branche((0.05, 0, al.uniform(2.2, 2.8)), b, 0.05, 0.015)
        bouts.append(b)
    for b in bouts:
        for _ in range(190):
            p = b * np.array([.88, .88, .97]) + al.normal(size=3) * np.array([.42, .42, .36])
            a, w = al.normal(size=3), al.normal(size=3)
            a /= np.linalg.norm(a); w = np.cross(a, w); w /= np.linalg.norm(w)
            s = al.uniform(.045, .085); n = len(v)
            v.extend(tuple(p + s * q) for q in (a, w * .6, -a, -w * .6)); f.append((n, n + 1, n + 2, n + 3)); m.append(1)
        for _ in range(9):
            p = b * .9 + al.normal(size=3) * .42; s = .018; n = len(v)
            v.extend(tuple(p + s * np.array(q)) for q in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))
            for i in range(4):
                for k in (4, 5):
                    f.append((n + i, n + (i + 1) % 4, n + k)); m.append(2)
    me = maille("arbre", v, f, False)
    for q in (ec, fe, gu):
        me.materials.append(q)
    me.polygons.foreach_set("material_index", np.array(m, np.int32))
    return me


def guirlande():
    return matiere("guirlande", (0, 0, 0), emis=(1.0, 0.60, 0.22), force=22)


def rue(M, al):
    L = Lot()
    for cote in (-1, 1):
        y = RUE[0]
        while y < RUE[1]:
            l = al.uniform(11, 19)
            immeuble(L, al, cote, y, min(l, RUE[1] - y + 4), M)
            y += l
        # trottoir et bordure
        a, b = sorted((cote * 7.2, cote * FACADE))
        L.boite((a, RUE[0], -0.2), (b, PONT[0], 0.14), M["trottoir"])
        a, b = sorted((cote * 7.0, cote * 7.2))
        L.boite((a, RUE[0], -0.2), (b, PONT[0], 0.16), M["beton"])
    L.fin("rue")


def chaussee(M):
    L = Lot()
    L.quad([(-7.05, RUE[0] - 60, 0), (7.05, RUE[0] - 60, 0), (7.05, PONT[1], 0), (-7.05, PONT[1], 0)], M["bitume"])
    z = 0.004
    for y in np.arange(RUE[0], PONT[1], 9.0):
        for x in (-3.5, 3.5):
            L.quad([(x - .07, y, z), (x + .07, y, z), (x + .07, y + 3, z), (x - .07, y + 3, z)], M["peinture_sol"])
    for x0, x1 in ((-.18, -.06), (.06, .18), (-6.75, -6.62), (6.62, 6.75)):
        L.quad([(x0, RUE[0], z), (x1, RUE[0], z), (x1, PONT[1], z), (x0, PONT[1], z)], M["peinture_sol"])
    for y in (64, 168):                                  # passages piétons
        for x in np.arange(-6.4, 6.4, 1.0):
            L.quad([(x, y, z + .002), (x + .5, y, z + .002), (x + .5, y + 3.2, z + .002), (x, y + 3.2, z + .002)], M["peinture_sol"])
    # rustines de goudron, joints et plaques d'égout
    al = np.random.default_rng(31)
    rustine, fonte = matiere("rustine", (.014, .014, .016), .30, relief=(110, .4)), matiere("fonte", (.05, .048, .045), .34, .8, relief=(60, .5))
    for y in np.arange(RUE[0], PONT[1], 19.0):
        x, l, q = al.uniform(-6.2, 4.6), al.uniform(.6, 1.7), al.uniform(1.2, 5)
        L.quad([(x, y, .002), (x + l, y, .002), (x + l, y + q, .002), (x, y + q, .002)], rustine)
    for x in (-3.42, 3.42, .0):                          # joint longitudinal entre deux bandes d'enrobé
        L.quad([(x - .018, RUE[0], .0025), (x + .018, RUE[0], .0025), (x + .018, PONT[1], .0025), (x - .018, PONT[1], .0025)], rustine)
    L.fin("chaussee")
    for k, y in enumerate(np.arange(RUE[0] + 7, PONT[1], 23.0)):
        x = (-1.9, 4.9, 1.7, -5.1)[k % 4]
        v, f = [(x, y, .005)], []
        for r_, z in ((.24, .005), (.25, .001), (.27, .001), (.28, .006), (.34, .006)):
            v += [(x + r_ * math.cos(a), y + r_ * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 28, False)]
        f += [(0, 1 + i, 1 + (i + 1) % 28) for i in range(28)]
        f += [(1 + c * 28 + i, 29 + c * 28 + i, 29 + c * 28 + (i + 1) % 28, 1 + c * 28 + (i + 1) % 28) for c in range(4) for i in range(28)]
        objet("plaque_egout", maille(f"egout{k}", v, f, False), fonte)


def lampadaires(M):
    tete = matiere("lampe", (1, 1, 1), emis=(1.0, 0.56, 0.22), force=70)
    for i, y in enumerate(np.arange(RUE[0] + 10, 290, 26.0)):
        c = -1 if i % 2 else 1
        x = c * 7.7
        tube("mat", [(x, y, 0.1), (x, y, 6.6), (x - c * .35, y, 7.3), (x - c * 1.9, y, 7.55)], [.075, .055, .05, .04], M["cadre_noir"])
        L = Lot(); L.boite((min(x - c * 1.5, x - c * 2.4), y - .13, 7.46), (max(x - c * 1.5, x - c * 2.4), y + .13, 7.52), tete); L.fin("tete")
        lumiere("lampadaire", "SPOT", (x - c * 2.0, y, 7.4), (1.0, 0.52, 0.22), 1500, taille=.18, angle=2.5)
        # guirlande de rue, une sur deux
        if i % 2 == 0 and y < RUE[1]:
            pts = [(q, y + 9, 9.2 - 2.2 * (1 - (q / FACADE) ** 2)) for q in np.linspace(-FACADE, FACADE, 41)]
            tube("fil", pts, .008, M["cadre_noir"])
            L = Lot()
            for q in pts[1:-1]:
                L.boite((q[0] - .045, q[1] - .045, q[2] - .13), (q[0] + .045, q[1] + .045, q[2] - .03), guirlande())
            L.fin("ampoules")


def boulevard(M):
    """Le quai : garde-corps, liseré lumineux, lampadaires."""
    L = Lot()
    y0, y1 = PONT
    led = matiere("led_pont", (0, 0, 0), emis=(0.45, 0.10, 1.0), force=5)
    for c in (-1, 1):
        a, b = sorted((c * 7.0, c * 10.6))
        L.boite((a, y0, -.9), (b, y1, .16), M["trottoir"])
        a, b = sorted((c * 7.02, c * 7.22))
        L.boite((a, y0, .16), (b, y1, .30), M["beton"])
        a, b = sorted((c * 10.45, c * 10.53))
        for z in (.45, .75, 1.05):
            L.boite((a, y0, z), (b, y1, z + .04), M["cadre_noir"])
        L.boite((a, y0, 1.12), (b, y1, 1.16), led)
        for y in np.arange(y0, y1, 2.5):
            L.boite((a, y, .16), (b, y + .06, 1.12), M["cadre_noir"])
    L.boite((-10.9, y0, -14), (-10.5, y1, .1), M["beton"])
    # à droite, la terre ferme
    L.boite((10.6, y0 - 4, -14), (900, y1, -.02), M["trottoir"])
    L.fin("boulevard")
    lampe = matiere("lampe_pont", (1, 1, 1), emis=(1.0, 0.62, 0.32), force=60)
    for i, y in enumerate(np.arange(y0 + 8, 660, 24.0)):
        for c in (-1, 1):
            tube("mat", [(c * 10.2, y, .1), (c * 10.2, y, 6.4), (c * 9.6, y, 7.0), (c * 7.2, y, 7.3)], [.07, .05, .04, .035], M["cadre_noir"])
            L = Lot(); a, b = sorted((c * 6.4, c * 7.3)); L.boite((a, y - .12, 7.22), (b, y + .12, 7.28), lampe); L.fin("tete")
        lumiere("lampadaire", "SPOT", ((-1) ** i * 6.6, y, 7.2), (1.0, 0.58, 0.30), 1500, taille=.15, angle=2.5)


def projete(nom, couleur, force, bas=-13.0, haut=140.0, joints=0.0):
    """Acier blanc éclairé par des projecteurs : la lumière dépend de l'orientation de chaque face et
    de la hauteur, avec des joints de soudure. Calculé dans la matière, donc sans grain."""
    m = matiere(nom, tuple(.8 * c for c in couleur), .4, emis=couleur, force=force)
    nt = m.node_tree

    def noeud(genre, op=None, **val):
        n = nt.nodes.new(genre)
        if op:
            n.operation = op
        for k, v in val.items():
            n.inputs[int(k[1:])].default_value = v
        return n

    geo, sep = noeud("ShaderNodeNewGeometry"), noeud("ShaderNodeSeparateXYZ")
    dot = noeud("ShaderNodeVectorMath", "DOT_PRODUCT", _1=(-.80, -.58, .12))
    face = noeud("ShaderNodeMapRange", _1=-.75, _2=.95, _3=.10, _4=1.0)
    haut_ = noeud("ShaderNodeMapRange", _1=bas, _2=haut, _3=1.15, _4=.72)
    prod = noeud("ShaderNodeMath", "MULTIPLY")
    total = noeud("ShaderNodeMath", "MULTIPLY", _1=force)
    liens = [(geo.outputs["Normal"], dot.inputs[0]), (dot.outputs["Value"], face.inputs[0]), (geo.outputs["Position"], sep.inputs[0]),
             (sep.outputs[2], haut_.inputs[0]), (face.outputs[0], prod.inputs[0]), (haut_.outputs[0], prod.inputs[1]), (prod.outputs[0], total.inputs[0])]
    fin = total
    if joints:
        mod = noeud("ShaderNodeMath", "PINGPONG", _1=joints / 2)
        trait = noeud("ShaderNodeMapRange", _1=.05, _2=.16, _3=.62, _4=1.0)
        fin = noeud("ShaderNodeMath", "MULTIPLY")
        liens += [(sep.outputs[2], mod.inputs[0]), (mod.outputs[0], trait.inputs[0]), (trait.outputs[0], fin.inputs[1]), (total.outputs[0], fin.inputs[0])]
    for x, y in liens:
        nt.links.new(x, y)
    nt.links.new(fin.outputs[0], nt.nodes["Principled BSDF"].inputs["Emission Strength"])
    return m


def effile(nom, stations, mat, parent, coupe=((-1, .30), (-.52, 1), (.52, 1), (1, .30), (.50, -1), (-.50, -1))):
    """Volume à facettes tendu entre des sections (centre x, y, z, demi-largeur x, demi-largeur y)."""
    n = len(coupe)
    v = [(x + u * ex, y + w * ey, z) for x, y, z, ex, ey in stations for u, w in coupe]
    f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(stations) - 1) for i in range(n)]
    f += [tuple(range((len(stations) - 1) * n, len(stations) * n)), tuple(range(n))[::-1]]
    me = maille(nom, v, f, False)
    me.validate()
    o = objet(nom, me, mat, parent)
    # normales vers l'extérieur, indispensables à l'éclairage par facette
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    return o


def pont_erasme(M):
    """Le « Cygne » d'après photo : deux jambes inclinées qui se rejoignent à mi-hauteur, un mât qui se
    redresse et s'effile jusqu'à une pointe arrondie, une harpe de haubans d'un côté, deux paires de
    câbles de retenue de l'autre. Repère local : le tablier suit Y, le mât est en 0."""
    rac = objet("pont_erasme", None)
    ZT = 15.0                                            # hauteur du tablier
    acier = projete("mat_acier", (.70, .80, 1.0), 1.05, joints=9.0)
    cable = matiere("hauban", (.6, .6, .7), .4, emis=(.62, .72, 1.0), force=.46)
    ancre = matiere("ancrage", (.35, .38, .48), .4, emis=(.30, .38, .70), force=.30)

    axe = lambda z: float(np.interp(z, [-13, 66, 74, 139.5], [-7, 16.0, 17.0, 8.0]))
    for c in (-1, 1):
        # pied élargi, jambe, puis les deux moitiés filent côte à côte dans le mât
        effile(f"mat_jambe{c}", [(c * 16.4, axe(-13), -13, 3.4, 5.4), (c * 15.3, axe(-6), -6, 2.5, 4.3), (c * 11.6, axe(16), 16, 2.0, 3.5),
                                 (c * 6.4, axe(44), 44, 1.9, 3.5), (c * 2.7, axe(66), 66, 1.9, 3.8), (c * 1.65, axe(74), 74, 1.6, 3.8),
                                 (c * 1.30, axe(92), 92, 1.25, 3.2), (c * 1.05, axe(108), 108, .9, 2.5)], acier, rac)
    effile("mat_fleche", [(0, axe(70), 70, 1.5, 3.1), (0, axe(92), 92, 1.7, 2.9), (0, axe(112), 112, 1.75, 2.5), (0, axe(128), 128, 1.40, 1.95),
                          (0, axe(135), 135, 1.15, 1.55), (0, axe(137.6), 137.6, .92, 1.20), (0, axe(138.9), 138.9, .55, .72), (0, axe(139.5), 139.5, .16, .2)], acier, rac)
    # entretoise basse entre les jambes, sous le tablier
    L = Lot()
    L.boite((-16, axe(6) - 2.2, 7), (16, axe(6) + 2.2, 11), M["beton"])
    L.boite((-21, -16, -13.5), (21, 6, -9), M["beton"])
    # balises discrètes : pointe et coude
    feu = matiere("balise_mat", (0, 0, 0), emis=(1, .03, .02), force=16)
    for x, y, z, q in ((0, axe(139.5), 139.6, .34), (-3.6, axe(72) - 2, 72, .26), (3.6, axe(72) - 2, 72, .26)):
        L.boite((x - q, y - q, z), (x + q, y + q, z + 2 * q), feu)
    tube("paratonnerre", [(0, axe(139.5), 140.2), (0, axe(139.5), 143.6)], .07, ancre, rac)
    # harpe : seize paires régulières, chacune avec son ancrage sur le mât et sur le tablier
    for c in (-1, 1):
        for i in range(16):
            t = i / 15
            z = 80 + 53 * t
            hx = float(np.interp(z, [74, 108, 134], [2.2, 1.4, .8]))
            h = np.array([c * hx, axe(z) - float(np.interp(z, [74, 112, 134], [3.4, 2.4, 1.6])), z])
            b = np.array([c * 14.6, -40 - 240 * t, ZT + .6])
            d = (b - h) / np.linalg.norm(b - h)
            tube("hauban", [tuple(h), tuple(b)], .17, cable, rac)
            tube("ancre_h", [tuple(h - d * .3), tuple(h + d * 2.6)], [.42, .24], ancre, rac)
            tube("ancre_b", [tuple(b - d * 5.0), tuple(b)], [.24, .40], ancre, rac)
        for z, y in ((131, 104), (127, 98)):
            h, b = np.array([c * .8, axe(z) + 1.4, z]), np.array([c * 14.6, y, ZT + .4])
            d = (b - h) / np.linalg.norm(b - h)
            tube("retenue", [tuple(h), tuple(b)], .27, cable, rac)
            tube("ancre_r", [tuple(b - d * 9.0), tuple(b)], [.36, .60], ancre, rac)
    # tablier fin en caisson, rives inclinées
    prof = [(-17, ZT - .5), (-17, ZT), (17, ZT), (17, ZT - .5), (9, ZT - 2.7), (-9, ZT - 2.7)]
    for i in range(6):
        (x0, z0), (x1, z1) = prof[i], prof[(i + 1) % 6]
        L.quad([(x0, -330, z0), (x1, -330, z1), (x1, 330, z1), (x0, 330, z0)], M["beton"])
    led = matiere("led_tablier", (0, 0, 0), emis=(.42, .58, 1.0), force=1.5)
    lampe = matiere("lampe_pont")
    for c in (-1, 1):
        a, b = sorted((c * 17.0, c * 17.15))
        L.boite((a, -330, ZT - .42), (b, 330, ZT - .12), led)
        a, b = sorted((c * 16.7, c * 16.8))
        L.boite((a, -330, ZT + 1.05), (b, 330, ZT + 1.15), M["cadre_noir"])
        for y in np.arange(-330, 330, 5):
            L.boite((a, y, ZT), (b, y + .12, ZT + 1.1), M["cadre_noir"])
        for y in np.arange(-318, 330, 24):
            L.boite((c * 15.6 - .07, y - .07, ZT), (c * 15.6 + .07, y + .07, ZT + 8), M["cadre_noir"])
            L.boite((c * 14.7 - .9, y - .06, ZT + 7.9), (c * 14.7 + .9, y + .06, ZT + 8.0), M["cadre_noir"])
            L.boite((c * 13.9 - .4, y - .15, ZT + 7.75), (c * 13.9 + .4, y + .15, ZT + 7.9), lampe)
    for y in (-300, 112, 172, 232, 292):
        L.boite((-10, y - 1.6, -13), (-6, y + 1.6, ZT - 2.6), M["beton"])
        L.boite((6, y - 1.6, -13), (10, y + 1.6, ZT - 2.6), M["beton"])
    # circulation sur le pont : petits feux rouges et blancs
    for k, y in enumerate(np.arange(-310, 320, 23)):
        L.boite((-12, y, ZT + .6), (-10.6, y + .1, ZT + .8), feux_auto()[k % 2])
    L.fin("tablier").parent = rac
    rac.location = (*PYLONE, 0)
    rac.rotation_euler = (0, 0, math.radians(-90 + 27))  # vu de trois quarts : on distingue les deux jambes


def eau():
    m = matiere("eau", (0.004, 0.006, 0.016), 0.10)
    nt = m.node_tree
    co = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, .45, 1)
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = .55; n.inputs["Detail"].default_value = 4
    b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .35; b.inputs["Distance"].default_value = .35
    for a, c in ((co.outputs["Object"], mp.inputs[0]), (mp.outputs[0], n.inputs["Vector"]), (n.outputs[0], b.inputs["Height"]),
                 (b.outputs[0], nt.nodes["Principled BSDF"].inputs["Normal"])):
        nt.links.new(a, c)
    objet("eau", maille("eau", [(-900, 296, -12), (20, 296, -12), (20, 1100, -12), (-900, 1100, -12)], [(0, 1, 2, 3)], False), m)


def skyline(dossier, M):
    al = np.random.default_rng(5)
    T = [matiere_image(f"tour{i}", f"{dossier}/tour{i}.png", 2.6, 0.0) for i in range(3)]
    rouge = matiere("feu_avion", (0, 0, 0), emis=(1, .02, .02), force=22)
    couronnes = [matiere("couronne_%d" % i, (0, 0, 0), emis=c, force=f) for i, (c, f) in
                 enumerate((((.35, .55, 1.0), 1.6), ((1.0, .62, .30), 1.3), ((.75, .20, 1.0), 1.5)))]
    L = Lot()

    def tour(x, y, lx, ly, h, z=-10, t=None):
        t = t or T[al.integers(0, 3)]
        x0, x1, y0, y1 = x - lx / 2, x + lx / 2, y - ly / 2, y + ly / 2
        for (a, b), l in ((((x0, y0), (x1, y0)), lx), (((x1, y0), (x1, y1)), ly), (((x1, y1), (x0, y1)), lx), (((x0, y1), (x0, y0)), ly)):
            u0, v0 = al.integers(0, 22) / 22, al.integers(0, 64) / 64
            U, V_ = max(1, round(l / 3.4)) / 22, max(1, round(h / 3.4)) / 64
            L.quad([(*a, z), (*b, z), (*b, z + h), (*a, z + h)], t, ((u0, v0), (u0 + U, v0), (u0 + U, v0 + V_), (u0, v0 + V_)))
        L.quad([(x0, y0, z + h), (x1, y0, z + h), (x1, y1, z + h), (x0, y1, z + h)], M["beton"])
        if h > 55 and z < 0:                             # retrait, local technique, antenne, couronne lumineuse
            k = int(al.integers(0, 4))
            if k == 0:
                L.boite((x0 + lx * .22, y0 + ly * .22, z + h), (x1 - lx * .22, y1 - ly * .22, z + h + 7), M["beton"])
                L.boite((x - .25, y - .25, z + h + 7), (x + .25, y + .25, z + h + 21), M["cadre_noir"])
            elif k == 1:
                L.boite((x0 - .2, y0 - .2, z + h - 1.6), (x1 + .2, y1 + .2, z + h - .8), couronnes[al.integers(0, 3)])
            elif k == 2:
                for a, b in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
                    L.boite((a - .3, b - .3, z + 4), (a + .3, b + .3, z + h), couronnes[al.integers(0, 3)])
        if h > 75:
            for q in ((x0, y0), (x1, y0)):
                L.boite((q[0] - .5, q[1] - .5, z + h), (q[0] + .5, q[1] + .5, z + h + 1), rouge)

    # rive opposée, face à nous
    for x in np.arange(-420, 421, 30):
        if abs(x) > 22:
            tour(x + al.uniform(-6, 6), 950 + al.uniform(-10, 60), al.uniform(17, 27), 22, al.uniform(28, 135) * (1.1 if x > 0 else .85))
    # front bas continu le long de l'eau, pour qu'il n'y ait pas de trou à l'horizon
    for x in np.arange(-430, 431, 15):
        tour(x, 925 + al.uniform(-4, 4), 15.2, 14, al.uniform(20, 36))
    # De Rotterdam : trois tours décalées sur un socle
    for i, x in enumerate((70, 98, 126)):
        tour(x, 930, 24, 26, 78, t=T[0]); tour(x + (5 if i % 2 else -5), 927, 24, 26, 72, 68, T[2])
    # rives latérales
    for y in np.arange(330, 930, 34):
        tour(-330 - al.uniform(0, 60), y, 26, al.uniform(18, 28), al.uniform(24, 120))
        if abs(y - PYLONE[1]) > 45:
            tour(75 + al.uniform(0, 50), y, 26, al.uniform(18, 26), al.uniform(30, 105))
    for y in np.arange(300, 930, 26):
        tour(-300 + al.uniform(-5, 5), y, 20, 22, al.uniform(14, 34))
    # derrière la rue, pour fermer l'horizon
    for x in np.arange(-190, 191, 26):
        if abs(x) > 30:
            tour(x, 215 + al.uniform(-20, 20), 22, 24, al.uniform(45, 110))
            tour(x, -120, 22, 24, al.uniform(45, 100))
    tour(0, -150, 44, 20, 58)
    L.fin("skyline")
    # quais
    L = Lot()
    for a, b in ((-900, -FACADE), (FACADE, 900)):
        L.boite((a, -300, -14), (b, 296, -.05), M["trottoir"])
    L.boite((-900, 900, -14), (900, 1300, -.3), M["beton"])
    L.fin("quais")


def croix_pharmacie():
    """Croix verte avec l'heure de la chaîne : 2:14."""
    vert = (0.05, 1.0, 0.35)
    m = matiere("neon_4_99_34", (0, 0, 0), emis=vert, force=9)
    x, y, z = 10.6, 47.0, 4.9
    for h, l in ((.72, .24), (.24, .72)):
        pts = [(x + a * l, y, z + b * h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
        tube("croix", pts, .022, m)
    neon("2:14", (x, y - .03, z), .40, vert, 1, True).data.body = "2:14"


def ciel():
    w = bpy.data.worlds.new("ciel")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    N = nt.nodes.new
    co, sep = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ")
    r = N("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position, r.color_ramp.elements[0].color = 0.0, (.17, .055, .30, 1)
    r.color_ramp.elements[1].position, r.color_ramp.elements[1].color = .75, (.006, .006, .035, 1)
    e = r.color_ramp.elements.new(.22); e.color = (.045, .022, .16, 1)
    mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 3.2)
    n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 2.6; n.inputs["Detail"].default_value = 7
    c = N("ShaderNodeMapRange")
    for k, v in zip((1, 2, 3, 4), (.50, .74, 0, 1)):
        c.inputs[k].default_value = v
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[7].default_value = (.13, .065, .27, 1)
    bg = nt.nodes["Background"]
    for a, b in ((co.outputs["Generated"], sep.inputs[0]), (sep.outputs[2], r.inputs[0]), (co.outputs["Generated"], mp.inputs[0]), (mp.outputs[0], n.inputs["Vector"]),
                 (n.outputs[0], c.inputs[0]), (c.outputs[0], mx.inputs[0]), (r.outputs[0], mx.inputs[6]), (mx.outputs[2], bg.inputs[0])):
        nt.links.new(a, b)
    bg.inputs[1].default_value = .95
    w.cycles.sampling_method = "NONE"


def construis(dossier):
    textures.tout(dossier)
    al = np.random.default_rng(2)
    M = dict(
        murs=[matiere("brique", (.105, .038, .028), .8, relief=(9, .3)), matiere("brique_brune", (.060, .036, .030), .8, relief=(9, .3)),
              matiere("ardoise", (.035, .037, .055), .6), matiere("creme", (.20, .17, .14), .7), matiere("gris", (.10, .10, .12), .7)],
        beton=matiere("beton", (.085, .082, .09), .7), trottoir=sol_mouille("trottoir", (.052, .050, .054), 99, .66, True),
        cadre_noir=matiere("cadre_noir", (.012, .012, .014), .35), cadre_clair=matiere("cadre_clair", (.36, .35, .36), .5),
        fenetres=matiere_image("fenetres", f"{dossier}/fenetres.png", 2.1), vitrines=matiere_image("vitrines", f"{dossier}/vitrines.png", 3.2),
        stores=[matiere("store_r", (.32, .02, .03), .7), matiere("store_v", (.02, .13, .08), .7), matiere("store_b", (.03, .05, .22), .7)],
        bitume=sol_mouille(voie=.18), peinture_sol=matiere("peinture_sol", (.42, .42, .41), .42, relief=(120, .35)))
    chaussee(M); rue(M, al); lampadaires(M); boulevard(M); pont_erasme(M); eau(); skyline(dossier, M); croix_pharmacie(); ciel()
    for y in np.arange(312, 640, 17.0):                  # alignement d'arbres côté ville
        objet("arbre", arbre_maille(), None, None, (13.6, y, 0), (0, 0, al.uniform(0, 6.3))).scale = (1.25,) * 3
    for i, y in enumerate(np.arange(RUE[0] + 3, 285, 13.0)):
        for c in (-1, 1):
            if (i + c) % 3:
                o = objet("arbre", arbre_maille(), None, None,
                          (c * 8.6, y + 2 * c, .1), (0, 0, al.uniform(0, 6.3)))
                o.scale = (al.uniform(.85, 1.15),) * 3
    for y, mot, c, k in ((22, "HOTEL", 1, 0), (88, "BAR", -1, 1), (128, "CINEMA", 1, 3), (176, "HOTEL", -1, 2), (222, "KEBAB", 1, 0)):
        neon(mot, (c * 10.9, y, 9.5), 1.05, COULEURS[k], c, True)
        lumiere("neon_l", "AREA", (c * 10.2, y - .6, 9), COULEURS[k], 260, (0, -c * 1.0, 0), 2.5)
    return M


def tram(M):
    rac = objet("tram", None)
    L = Lot()
    caisse = matiere("tram_c", (.55, .55, .58), .25, vernis=1.0)
    vert = matiere("tram_v", (.01, .22, .10), .3, vernis=1.0)
    for k in range(3):
        a, b = k * 10.2 - 15, k * 10.2 - 15 + 9.7
        L.boite((-1.2, a, .35), (1.2, b, 1.25), vert); L.boite((-1.2, a, 2.65), (1.2, b, 3.35), caisse)
        L.boite((-1.13, a + .05, 1.25), (1.13, b - .05, 2.65), M["cadre_noir"])
        for i in range(6):
            u0 = a + .25 + i * 1.55
            for x in (-1.14, 1.14):
                L.quad([(x, u0, 1.35), (x, u0 + 1.4, 1.35), (x, u0 + 1.4, 2.6), (x, u0, 2.6)], M["vitrines"], tuile((i + k) % 2 * 3, 4, 2))
        if k < 2:
            L.boite((-1.0, b, .5), (1.0, b + .5, 3.1), M["cadre_noir"])
    y = 15.1
    L.quad([(-1.0, y, 1.3), (1.0, y, 1.3), (1.0, y, 2.7), (-1.0, y, 2.7)], matiere("vitre_auto"))
    L.quad([(-.5, y + .02, 2.8), (.5, y + .02, 2.8), (.5, y + .02, 3.1), (-.5, y + .02, 3.1)], matiere("lampe"))
    for x in (-.8, .8):
        L.boite((x - .14, y, .8), (x + .14, y + .05, .95), matiere("phare_auto"))
    o = L.fin("tram_m"); o.parent = rac
    return rac
