"""La ville : rue commerçante de Rotterdam, quai, pont Érasme, eau et skyline. Tout est en vraie 3D."""
import math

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


def sol_mouille():
    """Bitume mouillé : flaques lisses et grain plus rugueux, selon un bruit."""
    m = matiere("bitume", (0.018, 0.018, 0.022), 0.2)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    co = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 0.42; n1.inputs["Detail"].default_value = 4
    rp = nt.nodes.new("ShaderNodeMapRange")
    for k, v in zip((1, 2, 3, 4), (0.42, 0.60, 0.05, 0.27)):
        rp.inputs[k].default_value = v
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 26; n2.inputs["Detail"].default_value = 2
    b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.16; b.inputs["Distance"].default_value = 0.02
    for a, c in ((co.outputs["Object"], n1.inputs["Vector"]), (co.outputs["Object"], n2.inputs["Vector"]), (n1.outputs[0], rp.inputs[0]),
                 (rp.outputs[0], p.inputs["Roughness"]), (n2.outputs[0], b.inputs["Height"]), (b.outputs[0], p.inputs["Normal"])):
        nt.links.new(a, c)
    p.inputs["Specular IOR Level"].default_value = 0.8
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
    L.fin("chaussee")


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


def pont_erasme(M):
    """Le vrai dessin du « Cygne » : un seul mât coudé, une harpe de haubans d'un côté, deux
    gros câbles de retenue de l'autre. Repère local : le tablier suit Y, le mât est en 0."""
    rac = objet("pont_erasme", None)
    ZT = 15.0                                            # hauteur du tablier
    clair = matiere("mat_clair", (.8, .8, .85), .45, emis=(.60, .66, 1.0), force=.95)
    ombre = matiere("mat_ombre", (.6, .6, .7), .45, emis=(.34, .34, .85), force=.42)
    cable = matiere("hauban", (.6, .6, .7), .4, emis=(.60, .64, 1.0), force=.62)

    def poutre(nom, a, b, ea, eb):
        v = []
        for p, e in ((a, ea), (b, eb)):
            v += [(p[0] + sx * e[0], p[1] + sy * e[1], p[2]) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        o = objet(nom, maille(nom, v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], False), None, rac)
        o.data.materials.append(clair)
        o.data.materials.append(ombre)
        o.data.polygons.foreach_set("material_index", [1, 0, 1, 0, 0])

    # deux jambes inclinées vers l'arrière, qui se rejoignent au coude, puis la flèche redressée
    for c in (-1, 1):
        poutre(f"mat_jambe{c}", (c * 15.0, -5, -13), (c * 2.6, 17, 66), (1.6, 3.4), (2.6, 4.2))
    poutre("mat_coude", (0, 17, 65), (0, 16, 84), (4.4, 4.2), (2.4, 3.6))
    poutre("mat_fleche", (0, 16, 84), (0, 7, 139), (2.4, 3.6), (1.3, 1.9))
    objet("balise", maille("balise", [(-1, 6, 140), (1, 6, 140), (1, 8, 140), (-1, 8, 140), (0, 7, 142)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], False),
          matiere("feu_avion", (0, 0, 0), emis=(1, .02, .02), force=40), rac)
    for c in (-1, 1):
        for i in range(16):
            t = i / 15
            tube("hauban", [(c * 1.2, 14.5 - 7.0 * t, 88 + 48 * t), (c * 14.5, -42 - 238 * t, ZT + 1)], .16, cable, rac)
        for d in (0, 5):
            tube("retenue", [(c * 1.2, 8 + d * .3, 134 - d), (c * 14.5, 92 + d, ZT + 1)], .34, cable, rac)
    # tablier, liseré, piles
    L = Lot()
    L.boite((-16, -330, ZT - 2.6), (16, 330, ZT), M["beton"])
    led = matiere("led_tablier", (0, 0, 0), emis=(.50, .55, 1.0), force=2.2)
    lampe = matiere("lampe_pont")
    for c in (-1, 1):
        a, b = sorted((c * 16, c * 16.3))
        L.boite((a, -330, ZT - .5), (b, 330, ZT - .1), led)
        for y in np.arange(-320, 330, 22):
            L.boite((c * 15 - .06, y - .06, ZT), (c * 15 + .06, y + .06, ZT + 8), M["cadre_noir"])
            L.boite((c * 14 - .5, y - .2, ZT + 8), (c * 14 + .5, y + .2, ZT + 8.3), lampe)
    for y in (-300, 105, 165, 225, 285):
        L.boite((-13, y - 2.5, -13), (13, y + 2.5, ZT - 2.6), M["beton"])
    L.boite((-18, -11, -13), (18, 6, -6), M["beton"])
    # circulation sur le pont
    for y in np.arange(-310, 320, 27):
        L.boite((-15.6, y, ZT + .5), (-15.4, y + 1.6, ZT + .9), feux_auto()[0])
    L.fin("tablier").parent = rac
    rac.location = (*PYLONE, 0)
    rac.rotation_euler = (0, 0, math.radians(-90 + 9))   # travée principale vers la gauche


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
    rouge = matiere("feu_avion")
    L = Lot()

    def tour(x, y, lx, ly, h, z=-10, t=None):
        t = t or T[al.integers(0, 3)]
        x0, x1, y0, y1 = x - lx / 2, x + lx / 2, y - ly / 2, y + ly / 2
        for (a, b), l in ((((x0, y0), (x1, y0)), lx), (((x1, y0), (x1, y1)), ly), (((x1, y1), (x0, y1)), lx), (((x0, y1), (x0, y0)), ly)):
            u0, v0 = al.integers(0, 22) / 22, al.integers(0, 64) / 64
            U, V_ = max(1, round(l / 3.4)) / 22, max(1, round(h / 3.4)) / 64
            L.quad([(*a, z), (*b, z), (*b, z + h), (*a, z + h)], t, ((u0, v0), (u0 + U, v0), (u0 + U, v0 + V_), (u0, v0 + V_)))
        L.quad([(x0, y0, z + h), (x1, y0, z + h), (x1, y1, z + h), (x0, y1, z + h)], M["beton"])
        if h > 75:
            for q in ((x0, y0), (x1, y0)):
                L.boite((q[0] - .5, q[1] - .5, z + h), (q[0] + .5, q[1] + .5, z + h + 1), rouge)

    # rive opposée, face à nous
    for x in np.arange(-420, 421, 30):
        if abs(x) > 22:
            tour(x + al.uniform(-6, 6), 950 + al.uniform(-10, 60), al.uniform(17, 27), 22, al.uniform(28, 135) * (1.1 if x > 0 else .85))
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
        beton=matiere("beton", (.085, .082, .09), .7), trottoir=matiere("trottoir", (.045, .044, .05), .22, relief=(6, .15)),
        cadre_noir=matiere("cadre_noir", (.012, .012, .014), .35), cadre_clair=matiere("cadre_clair", (.36, .35, .36), .5),
        fenetres=matiere_image("fenetres", f"{dossier}/fenetres.png", 2.1), vitrines=matiere_image("vitrines", f"{dossier}/vitrines.png", 3.2),
        stores=[matiere("store_r", (.32, .02, .03), .7), matiere("store_v", (.02, .13, .08), .7), matiere("store_b", (.03, .05, .22), .7)],
        bitume=sol_mouille(), peinture_sol=matiere("peinture_sol", (.55, .55, .55), .25))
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
