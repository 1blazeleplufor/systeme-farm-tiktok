"""Clip « comme les vidéos de base » à partir d'une image fixe vue de dos : le scooter (détouré) roule,
la route défile en perspective sous lui, la ville avance doucement, feux et secousses sur la basse, pluie.
v4 (15 déc.) : bitume rapide, pointillés, slalom + inclinaison, roue qui tourne, décor qui glisse, lampadaires.
Usage : python3 clip_route.py image.png chanson.wav debut_s duree_s sortie.mp4"""
import sys, math, subprocess, numpy as np, cv2, librosa, cairo
from PIL import Image
from rembg import remove, new_session
IMG, WAV, S0, DUR, OUT = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
W, H, FPS = 1080, 1920, 30
VPY, ROAD0 = 1060, 1125          # horizon de la route, début de la zone qui défile
VPX = 540
# ---- audio
y, sr = librosa.load(WAV, sr=22050, offset=S0, duration=DUR)
hop = sr // FPS
Sx = np.abs(librosa.stft(y, n_fft=2048, hop_length=hop)); f = librosa.fft_frequencies(sr=sr, n_fft=2048)
b = np.log1p(Sx[f < 150].sum(0)); b = np.clip((b - np.percentile(b, 10)) / (np.percentile(b, 98) - np.percentile(b, 10) + 1e-9), 0, 1)
bd = np.clip(np.diff(b, prepend=b[0]) * 4, 0, 1); bass = np.zeros_like(bd)
for i in range(len(bd)): bass[i] = max(bd[i], bass[i-1] * 0.82 if i else 0)
subprocess.run(["ffmpeg","-v","error","-y","-ss",str(S0),"-t",str(DUR),"-i",WAV,"-af",f"afade=t=in:d=0.3,afade=t=out:st={DUR-0.6}:d=0.6","a.wav"],check=True)
# ---- calques
bg = np.array(Image.open(IMG).convert("RGB").resize((W, H), Image.LANCZOS))
fgimg = remove(Image.fromarray(bg), session=new_session("isnet-general-use"))
a = np.array(fgimg)[:, :, 3].copy()
a[500:690, 740:810] = 0   # bout d'immeuble pris par erreur à côté du casque (propre à l'image de dos)
m = cv2.dilate((a > 10).astype(np.uint8), np.ones((25, 25), np.uint8)) > 0
clean = cv2.cvtColor(cv2.inpaint(cv2.cvtColor(bg, cv2.COLOR_RGB2BGR), m.astype(np.uint8) * 255, 12, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB)
road = clean.copy()
for yy in range(0, H):
    xs = np.where(m[yy])[0]
    if len(xs) == 0: continue
    x0, x1 = xs.min(), xs.max(); mid = (x0 + x1) // 2
    for x in range(x0, x1 + 1):
        sx = x0 - 1 - (x - x0) if x <= mid else x1 + 1 + (x1 - x)
        road[yy, x] = bg[yy, min(max(sx, 0), W - 1)]
fill = road.copy()
road = road.copy()
fg = np.dstack([bg, a])
# ---- route en vue de dessus, en boucle sans couture, puis reprojetée en perspective
# profondeur D = 1/(y - VPY) ; colonne u = (x - VPX) * D
Db = 1.0 / (1900 - VPY); L = 1.0 / (1300 - VPY) - Db; Da = Db + L
NK, NU = 900, 1080; Um = (W / 2) * Db
kk = np.linspace(0, L, NK, endpoint=False, dtype=np.float32)[:, None]
uu = np.linspace(-Um, Um, NU, dtype=np.float32)[None, :]
def top(Dv):
    ysrc = VPY + 1.0 / Dv
    xsrc = VPX + uu / Dv
    return cv2.remap(road, np.broadcast_to(xsrc, (NK, NU)).astype(np.float32), np.broadcast_to(ysrc, (NK, NU)).astype(np.float32),
                     cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
wk = (kk / L)[:, :, None]
TILE = ((1 - wk) * top(Da + kk) + wk * top(Da + kk - L)).astype(np.uint8)
ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
D0 = 1.0 / np.maximum(ys - VPY, 1.0)
U = (xs - VPX) * D0
Uf = np.abs(((U + Um) % (4 * Um)) - 2 * Um) - Um   # repli en miroir sur les côtés lointains
colmap = ((Uf + Um) / (2 * Um) * (NU - 1)).astype(np.float32)
def road_at(s_):
    k = ((D0 + s_ - Da) % L) / L * NK
    return cv2.remap(TILE, colmap, k.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
feather = np.clip((ys[:, :1] - ROAD0) / 30.0, 0, 1)[:, :, None]
def to_surf(rgb, alpha=None):
    h, w = rgb.shape[:2]
    al = np.full((h, w), 255, np.uint8) if alpha is None else alpha
    pm = (rgb.astype(np.float32) * (al[:, :, None] / 255.0)).astype(np.uint8)
    arr = np.ascontiguousarray(np.dstack([pm[:, :, 2], pm[:, :, 1], pm[:, :, 0], al]))
    return cairo.ImageSurface.create_for_data(arr, cairo.FORMAT_ARGB32, w, h), arr
fg_s, _fga = to_surf(fg[:, :, :3], fg[:, :, 3])
TAIL = (540, 1210)
FOC = 330.0
GROUND = 1.3   # hauteur caméra (unités monde) : sol à y = VPY + GROUND*FOC/z
def proj(X, Yw, zz):
    return VPX + X * FOC / zz, VPY + Yw * FOC / zz
def lamp(c, X, zz, t):
    if zz < 0.6: return
    bx, by = proj(X, GROUND, zz); tx, ty = proj(X, -4.4, zz)
    k = FOC / zz
    side = 1 if X > 0 else -1
    hx, hy = proj(X - side * 0.9, -4.2, zz)
    al = min(1, (40 - zz) / 8)
    for blur in range(4):  # flou de vitesse vers l'extérieur
        o = blur * 0.015 * k * side * (6 / zz)
        a2 = al * (1 - blur * 0.22)
        c.move_to(bx + o, by); c.line_to(tx + o, ty); c.set_source_rgba(0.06, 0.05, 0.1, a2); c.set_line_width(max(1.5, 0.22 * k)); c.stroke()
        c.move_to(tx + o, ty); c.curve_to(tx + o, ty - 0.3 * k, hx + o + side * 0.4 * k, hy, hx + o, hy)
        c.set_line_width(max(1, 0.12 * k)); c.stroke()
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, hx, hy + 0.1 * k, 1.6 * k, (1, 0.72, 0.35), 0.55 * al)
    glow(c, hx, hy + 0.1 * k, 0.35 * k, (1, 0.95, 0.8), 0.95 * al)
    glow(c, bx, by + 0.05 * k, 1.4 * k, (1, 0.65, 0.3), 0.18 * al)  # flaque de lumière au sol
    c.restore()
def tree(c, X, zz, t, seed):
    if zz < 0.6: return
    rr = np.random.default_rng(seed)
    bx, by = proj(X, GROUND, zz); tx, ty = proj(X, -2.2, zz)
    k = FOC / zz
    al = min(1, (40 - zz) / 8)
    c.move_to(bx, by); c.line_to(tx, ty); c.set_source_rgba(0.12, 0.08, 0.06, al); c.set_line_width(max(1.5, 0.18 * k)); c.stroke()
    for i in range(14):
        cx_ = tx + rr.uniform(-1.3, 1.3) * k; cy_ = ty - rr.uniform(0.2, 2.8) * k; r_ = rr.uniform(0.45, 0.9) * k
        col = [(0.85, 0.6, 0.18), (0.55, 0.45, 0.15), (0.95, 0.75, 0.3), (0.3, 0.28, 0.12)][i % 4]
        c.arc(cx_, cy_, r_, 0, 2 * math.pi); c.set_source_rgba(*col, 0.85 * al); c.fill_preserve()
        c.set_source_rgba(0.05, 0.03, 0.08, 0.6 * al); c.set_line_width(max(1, 0.03 * k)); c.stroke()
def rail(c, X, t):
    # rambarde continue + poteaux qui défilent
    side = 1 if X > 0 else -1
    pts = [proj(X, GROUND - 0.9, z_) for z_ in (40, 0.7)]
    c.move_to(*pts[0]); c.line_to(*pts[1]); c.set_source_rgba(0.55, 0.55, 0.65, 0.9); c.set_line_width(5); c.stroke()
    off = (t * SPEEDW) % 2.0
    for i in range(20):
        zz = i * 2.0 - off + 0.7
        if zz < 0.7: continue
        a_, b_ = proj(X, GROUND, zz), proj(X, GROUND - 0.9, zz)
        c.move_to(*a_); c.line_to(*b_); c.set_source_rgba(0.35, 0.35, 0.42, 0.9); c.set_line_width(max(1.5, 0.08 * FOC / zz)); c.stroke()
SPEEDW = 22.0   # vitesse du décor (unités monde / s)
def side_props(c, t):
    for X in (-3.4, 3.4):
        rail(c, X, t)
    items = []
    for i in range(12):
        per = 2.2
        zz = (i * per - t * SPEEDW) % (12 * per) + 0.5
        X = -3.6 if i % 2 == 0 else 3.6
        items.append((zz, X, i))
    for zz, X, i in sorted(items, key=lambda v: -v[0]):
        lamp(c, X, zz, t)
def glow(c, x, y, r, col, al):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *col, al); g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
rng = np.random.default_rng(3); drops = rng.uniform(0, 1, (160, 3))
ff = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","a.wav",
                       "-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest",OUT], stdin=subprocess.PIPE)
out = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
SPEED = L / 0.32   # le bitume repasse toutes les 0,32 s (vite)
N = int(DUR * FPS)
citybg = np.where(m[:, :, None], fill, bg)   # derrière les persos : fond bouché par miroir (visible seulement sur les bords quand ça glisse)
def lanes(c, t, shear):
    """Pointillés blancs au sol, en perspective, qui défilent (même vitesse que le bitume)."""
    off = (t * SPEEDW) % 4.0
    for X in (-1.9, 1.9):
        for i in range(14):
            z1 = i * 4.0 - off + 0.45
            z2 = z1 + 1.8
            if z2 < 0.45: continue
            z1 = max(z1, 0.45)
            pts = [proj(X - 0.07, GROUND, z2), proj(X + 0.07, GROUND, z2), proj(X + 0.07, GROUND, z1), proj(X - 0.07, GROUND, z1)]
            pts = [(x_ + shear * (y_ - VPY), y_) for x_, y_ in pts]
            c.move_to(*pts[0]); [c.line_to(*q) for q in pts[1:]]; c.close_path()
            c.set_source_rgba(0.95, 0.93, 1, 0.55); c.fill()
TIRE = (468, 1495, 612, 1835)
for fi in range(N):
    t = fi / FPS; bv = float(bass[min(fi, len(bass) - 1)])
    # trajectoire : le scooter slalome doucement d'une voie à l'autre et penche dans les virages
    wv = math.sin(2 * math.pi * t / 4.2)
    xo = 95 * wv
    lean = -0.07 * math.cos(2 * math.pi * t / 4.2)
    shear = -xo / (H - VPY) * 1.6
    r = road_at(-SPEED * t)
    Ms = np.float32([[1, shear, -shear * VPY], [0, 1, 0]])
    r = cv2.warpAffine(r, Ms, (W, H), borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    Mc = np.float32([[1, 0, -0.10 * xo], [0, 1, 0]])
    city = cv2.warpAffine(citybg, Mc, (W, H), borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    frame = (city * (1 - feather) + r * feather).astype(np.uint8)
    bg_s, _bga = to_surf(frame)
    c = cairo.Context(out); c.set_source_rgb(0, 0, 0); c.paint()
    c.set_source_surface(bg_s, 0, 0); c.paint()
    lanes(c, t, shear)
    c.save(); c.translate(-0.4 * xo, 0); side_props(c, t); c.restore()
    # scooter : se déplace avec le slalom, penche, rebondit sur la basse
    c.save()
    c.translate(540 + 0.22 * xo, 1840); c.rotate(lean + 0.01 * math.sin(t * 9)); c.translate(-540, -1840)
    c.translate(0, -8 * bv + 2 * math.sin(t * 17))
    c.set_source_surface(fg_s, 0, 0); c.paint()
    # roue arrière qui tourne : sculptures du pneu qui défilent vers le bas
    x0, y0, x1, y1 = TIRE
    c.save(); c.translate((x0 + x1) / 2, (y0 + y1) / 2); c.scale((x1 - x0) / 2, (y1 - y0) / 2)
    c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.clip()
    ph = (t * 9.0) % 1.0
    for i in range(-1, 12):
        yy = y0 + (i + ph) * (y1 - y0) / 11
        c.move_to(x0, yy); c.curve_to((x0 + x1) / 2 - 20, yy + 18, (x0 + x1) / 2 + 20, yy + 18, x1, yy)
        c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(7); c.stroke()
        c.move_to(x0 + 20, yy + 10); c.line_to(x1 - 20, yy + 10)
        c.set_source_rgba(0.6, 0.55, 0.8, 0.12); c.set_line_width(3); c.stroke()
    c.reset_clip()
    c.set_operator(cairo.OPERATOR_ADD)
    glow(c, *TAIL, 160, (1, 0.1, 0.15), 0.15 + 0.4 * bv)
    c.restore()
    # traînées de vitesse sur les bords
    c.set_operator(cairo.OPERATOR_ADD)
    for k in range(10):
        side = -1 if k % 2 else 1
        u_ = ((t * 2.2 + k * 0.137) % 1.0)
        ang = -0.9 + 1.8 * ((k * 0.61) % 1.0)
        r0 = 300 + 900 * u_; r1 = r0 + 160 + 300 * u_
        x_a, y_a = VPX + side * r0 * math.cos(ang * 0.5), VPY + r0 * math.sin(ang)
        x_b, y_b = VPX + side * r1 * math.cos(ang * 0.5), VPY + r1 * math.sin(ang)
        c.move_to(x_a, y_a); c.line_to(x_b, y_b); c.set_source_rgba(0.85, 0.8, 1, 0.10 * u_); c.set_line_width(2 + 3 * u_); c.stroke()
    c.set_operator(cairo.OPERATOR_OVER)
    c.set_operator(cairo.OPERATOR_ADD)
    glow(c, TAIL[0], 1760, 260, (1, 0.1, 0.2), 0.06 + 0.12 * bv)
    for dx, dyy, sp in drops:
        x = (dx * W + t * 120) % W; yy = (dyy * H + t * (1000 + 700 * sp)) % H
        c.move_to(x, yy); c.line_to(x - 7, yy + 38); c.set_source_rgba(0.8, 0.8, 1, 0.25); c.set_line_width(1.6); c.stroke()
    c.set_operator(cairo.OPERATOR_OVER)
    g = cairo.RadialGradient(W/2, H/2, 600, W/2, H/2, 1200); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.4)
    c.set_source(g); c.paint()
    if t < 0.3: c.set_source_rgba(0, 0, 0, 1 - t / 0.3); c.paint()
    if t > DUR - 0.6: c.set_source_rgba(0, 0, 0, (t - DUR + 0.6) / 0.6); c.paint()
    out.flush(); ff.stdin.write(bytes(out.get_data()))
    if fi in (60, 75): out.write_to_png(f"f{fi}.png")
ff.stdin.close(); ff.wait(); print("ok")
