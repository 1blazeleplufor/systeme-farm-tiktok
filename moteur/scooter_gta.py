"""Scooter T-Max qui roule dans Rotterdam (vue 3e personne, style jeu).
Monde = rue 3D procédurale de pov.py (immeubles, lampadaires, trafic, pont Erasmus) qui défile vraiment ;
scooter + passagers = détourage rembg de l'image ChatGPT, posé par-dessus (slalom, inclinaison, roue, basse).
Usage (dans un dossier qui contient drive.npz) :
  python3 scooter_gta.py sprite_rgba.png extrait.wav sortie.mp4 duree_s [version] [echelle]
"""
import sys, os, math, random, subprocess
SPRITE, WAV, OUT, DUR = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
VER = int(sys.argv[5]) if len(sys.argv) > 5 else 5
SCALE = float(sys.argv[6]) if len(sys.argv) > 6 else 0.5
STILLS = os.environ.get("STILLS", "")
sys.argv = [sys.argv[0], OUT, str(DUR)]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cairo
import numpy as np
import pov as P
import scene as S
from scene import frame_val, glow, W, H, FPS

# ---------- caméra : horizon plus bas (vue derrière le scooter), décalage latéral, virages ----------
CAM = dict(x=0.0, curve=0.0, head=0.0)
P.VPY = 980 if VER >= 6 else 1000


def proj(X, Y, z):
    if VER == 6.5 and z == 0.8:
        z = 0.22
    z = max(0.2 if VER >= 6 else 0.3, z)
    xw = X - CAM["x"] + CAM["curve"] * z * z      # route qui tourne au loin
    return P.VPX + xw * P.F / z - CAM["head"] * P.F, P.VPY + Y * P.F / z


P.proj = proj

# ---------- sprite ----------
from PIL import Image
spr = np.array(Image.open(SPRITE).convert("RGBA")).astype(np.float32)
a = spr[:, :, 3:4] / 255.0
pre = np.concatenate([spr[:, :, 2:3] * a, spr[:, :, 1:2] * a, spr[:, :, 0:1] * a, spr[:, :, 3:4]], 2).astype(np.uint8)
SPR = cairo.ImageSurface.create_for_data(bytearray(pre.tobytes()), cairo.FORMAT_ARGB32, spr.shape[1], spr.shape[0])
TIRE = (468, 1495, 612, 1835)
TAIL = (540, 1210)
SK = 0.78 if VER >= 6 else 0.85          # taille du scooter dans l'image
ANCH = (540, 1840)                         # point de contact de la roue dans le sprite


def sky(c):
    # ciel de scene.py étiré pour couvrir le haut de l'image (évite la bande vide)
    c.save(); c.scale(1, (P.VPY + 150) / 1150.0); c.set_source_surface(S.SKY, 0, 0); c.paint(); c.restore()


def world_v5(c, t):
    g = cairo.LinearGradient(0, 0, 0, P.VPY)
    g.add_color_stop_rgb(0, 0.05, 0.02, 0.14); g.add_color_stop_rgb(1, 0.5, 0.2, 0.45)
    c.set_source(g); c.paint()
    c.save(); c.translate(0, P.VPY - 700); vpy = P.VPY; P.VPY = 700
    P.draw_outside_forward(c, t, yaw=CAM["head"] * 900)
    c.restore(); P.VPY = vpy


def world(c, t):
    """Version 6+ : copie de pov.draw_outside_forward, avec ciel plein écran et route qui suit les virages."""
    if VER < 6:
        return world_v5(c, t)
    VPX, VPY = P.VPX, P.VPY
    sky(c)
    yaw = CAM["head"] * 900
    c.save(); c.translate(VPX - 650 - yaw * 0.2, VPY - 520); c.scale(0.5, 0.5)
    c.set_source_surface(S.NEAR, -900, 0); c.paint(); c.restore()
    k = 0.42 + 0.02 * t
    c.save(); c.translate(VPX - 620 * k - yaw * 0.3, VPY - 990 * k + 2); c.scale(k, k)
    c.set_source_surface(S.BRIDGE, 0, 0); c.paint(); c.restore()
    c.rectangle(0, VPY, W, H); c.set_source_rgb(0.06, 0.04, 0.1); c.fill()
    zs = [60 * (0.2 / 60) ** (i / 40) for i in range(41)]          # route échantillonnée -> elle peut tourner
    pts = [proj(-10.5, 1.3, z) for z in zs] + [proj(5.5, 1.3, z) for z in reversed(zs)]
    c.move_to(*pts[0]); [c.line_to(*q) for q in pts[1:]]; c.close_path()
    c.set_source_rgb(0.11, 0.09, 0.15); c.fill()
    off = (t * P.SPEED) % 8
    for i in range(10):
        z1 = i * 8 - off + 1
        z2 = z1 + 3
        if z2 < 0.25:
            continue
        z1 = max(z1, 0.25)
        for X in (-1.8, 1.8, 5.4, -6.7):
            q = [proj(X - 0.08, 1.3, z2), proj(X + 0.08, 1.3, z2), proj(X + 0.08, 1.3, z1), proj(X - 0.08, 1.3, z1)]
            c.move_to(*q[0]); [c.line_to(*r) for r in q[1:]]; c.close_path()
            c.set_source_rgba(1, 1, 0.9, 0.7); c.fill()
    zc = t * P.SPEED
    vis = []
    for bl in P.BLOCKS:
        z1 = (bl["z"] - zc) % P.BLOCK_LOOP
        if z1 < 90:
            vis.append((z1, bl))
    for z1, bl in sorted(vis, key=lambda v: -v[0]):
        P.draw_block_3d(c, bl, z1, t)
    off = (t * P.SPEED) % 14
    for i in range(7):
        z = i * 14 - off + 2
        if z < 0.5:
            continue
        for side in (-1, 1):
            X = 7.5 * side
            bx, by = proj(X, 1.3, z); tx, ty = proj(X, -5, z)
            c.move_to(bx, by); c.line_to(tx, ty); c.set_source_rgb(0.05, 0.04, 0.08); c.set_line_width(max(2, 40 / z)); c.stroke()
            lx, ly = proj(X - 1.2 * side, -5, z)
            glow(c, lx, ly, 900 / z, (1, 0.8, 0.5), 0.6)
            c.arc(lx, ly, max(2, 50 / z), 0, 2 * math.pi); c.set_source_rgb(1, 0.95, 0.8); c.fill()
    P.draw_traffic(c, t)


def grade(c, t, bv):
    """v6 : étalonnage violet/néon + reflets mouillés."""
    c.save(); c.set_operator(cairo.OPERATOR_SOFT_LIGHT)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, 0.35, 0.1, 0.7, 0.55); g.add_color_stop_rgba(0.5, 0.75, 0.2, 0.7, 0.45); g.add_color_stop_rgba(1, 0.2, 0.15, 0.6, 0.5)
    c.set_source(g); c.paint(); c.restore()


SMALL = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 8, H // 40)


def wet(c, src):
    """Reflets mouillés : l'image retournée, écrasée puis ré-étirée -> traînées verticales floues sur le bitume."""
    cs = cairo.Context(SMALL); cs.set_operator(cairo.OPERATOR_SOURCE)
    cs.scale(1 / 8, 1 / 40); cs.set_source_surface(src, 0, 0); cs.get_source().set_filter(cairo.FILTER_GOOD); cs.paint()
    SMALL.flush()
    c.save()
    c.rectangle(0, P.VPY, W, H - P.VPY); c.clip()
    c.translate(0, 2 * P.VPY); c.scale(1, -1)
    c.scale(8, 40); c.set_source_surface(SMALL, 0, 0); c.get_source().set_filter(cairo.FILTER_BILINEAR)
    c.set_operator(cairo.OPERATOR_ADD); c.paint_with_alpha(0.28)
    c.restore()


def bike(c, t, bv, xs, lean):
    c.save()
    c.translate(xs, 1880); c.rotate(lean); c.scale(SK, SK)
    c.translate(0, -8 * bv + 2 * math.sin(t * 17))
    # ombre au sol
    if VER >= 6:
        g = cairo.RadialGradient(0, -10, 10, 0, -10, 260)
        g.add_color_stop_rgba(0, 0, 0, 0, 0.75); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.save(); c.scale(1.4, 0.35); c.set_source(g); c.arc(0, -10, 260, 0, 2 * math.pi); c.fill(); c.restore()
    c.translate(-ANCH[0], -ANCH[1])
    c.set_source_surface(SPR, 0, 0); c.paint()
    x0, y0, x1, y1 = TIRE
    c.save(); c.translate((x0 + x1) / 2, (y0 + y1) / 2); c.scale((x1 - x0) / 2, (y1 - y0) / 2)
    c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.clip()
    ph = (t * 9.0) % 1.0
    for i in range(-1, 12):
        yy = y0 + (i + ph) * (y1 - y0) / 11
        c.move_to(x0, yy); c.curve_to((x0 + x1) / 2 - 20, yy + 18, (x0 + x1) / 2 + 20, yy + 18, x1, yy)
        c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(7); c.stroke()
    c.reset_clip()
    c.set_operator(cairo.OPERATOR_ADD)
    glow(c, *TAIL, 160, (1, 0.1, 0.15), 0.15 + 0.4 * bv)
    glow(c, TAIL[0], 1800, 300, (1, 0.1, 0.2), 0.10 + 0.15 * bv)   # rouge du feu sur le bitume
    c.restore()


if VER >= 7:                                       # immeubles moins hauts : on voit le ciel et le pont
    for bl_ in P.BLOCKS:
        bl_["h"] = min(bl_["h"], 26)

rnd = random.Random(5)
drops = [(rnd.random(), rnd.random(), rnd.random()) for _ in range(140)]


def fx(c, t, bv, speed):
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    vx, vy = P.VPX, P.VPY - 150
    for k in range(18 if VER >= 7 else 10):
        side = -1 if k % 2 else 1
        u_ = ((t * 2.6 * speed + k * 0.137) % 1.0)
        ang = -0.9 + 1.8 * ((k * 0.61) % 1.0)
        r0 = 300 + 900 * u_; r1 = r0 + 160 + 400 * u_
        c.move_to(vx + side * r0 * math.cos(ang * 0.5), vy + r0 * math.sin(ang))
        c.line_to(vx + side * r1 * math.cos(ang * 0.5), vy + r1 * math.sin(ang))
        c.set_source_rgba(0.85, 0.8, 1, 0.12 * u_); c.set_line_width(2 + 3 * u_); c.stroke()
    for dx, dyy, sp in drops:
        x = (dx * W + t * 120) % W; yy = (dyy * H + t * (1000 + 700 * sp)) % H
        c.move_to(x, yy); c.line_to(x - 7, yy + 38); c.set_source_rgba(0.8, 0.8, 1, 0.22); c.set_line_width(1.6); c.stroke()
    c.restore()
    g = cairo.RadialGradient(W / 2, H / 2, 600, W / 2, H / 2, 1250)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    c.set_source(g); c.paint()


# ---------- trajectoire ----------
def path(t):
    """Retourne position latérale du scooter (m), courbure de route, inclinaison."""
    w = math.sin(2 * math.pi * t / 4.2)
    bx = 0.9 + 0.9 * w                              # entre notre voie (0) et la voie de droite (1.8)
    curve = 0.0
    if VER >= 7:                                    # virages larges : la rue tourne à gauche puis à droite
        curve = 0.0016 * math.sin(2 * math.pi * t / 7.0)
    dbx = 0.9 * 2 * math.pi / 4.2 * math.cos(2 * math.pi * t / 4.2)
    lean = -0.09 * dbx - curve * 60
    return bx, curve, lean


N = int(DUR * FPS)
SW, SH = int(W * SCALE), int(H * SCALE)
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{SW}x{SH}", "-r", str(FPS), "-i", "-",
                       "-i", WAV, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "veryfast",
                       "-c:a", "aac", "-shortest", OUT], stdin=subprocess.PIPE)
full = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
out = cairo.ImageSurface(cairo.FORMAT_ARGB32, SW, SH)
camx = 0.9
stills = [int(s) for s in STILLS.split(",") if s]
for fi in range(N):
    t = fi / FPS
    bv = frame_val(S.BASS, t)
    bx, curve, lean = path(t)
    camx += (bx - camx) * (0.08 if VER >= 7 else 0.2)     # caméra qui suit avec un temps de retard
    if VER >= 6:
        CAM.update(x=camx, curve=curve, head=curve * 25)
    else:
        CAM.update(x=camx * 0.4, curve=curve, head=curve * 25)
    c = cairo.Context(full)
    if VER >= 7:                                   # la caméra roule un peu avec le scooter (effet jeu)
        c.save(); c.translate(540, P.VPY); c.rotate(-0.3 * lean); c.scale(1.08, 1.08); c.translate(-540, -P.VPY)
    world(c, t)
    if VER >= 7:
        c.restore()
    if VER >= 6:
        snap = full.create_similar_image(cairo.FORMAT_ARGB32, W, H)
        cc = cairo.Context(snap); cc.set_source_surface(full, 0, 0); cc.paint()
        wet(c, snap)
        grade(c, t, bv)
    xs = 540 + (bx - CAM["x"]) * (260 if VER >= 6 else 200) - CAM["head"] * 60
    bike(c, t, bv, xs, lean)
    fx(c, t, bv, 1.3 if VER >= 7 else 1.0)
    if t < 0.3:
        c.set_source_rgba(0, 0, 0, 1 - t / 0.3); c.paint()
    if t > DUR - 0.5:
        c.set_source_rgba(0, 0, 0, (t - DUR + 0.5) / 0.5); c.paint()
    full.flush()
    co = cairo.Context(out); co.scale(SCALE, SCALE); co.set_source_surface(full, 0, 0)
    co.get_source().set_filter(cairo.FILTER_GOOD); co.paint(); out.flush()
    ff.stdin.write(bytes(out.get_data()))
    if fi in stills:
        out.write_to_png(f"s{VER}_{fi}.png")
ff.stdin.close(); ff.wait(); print("ok", OUT)
