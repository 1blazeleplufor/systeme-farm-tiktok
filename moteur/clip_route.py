"""Clip « comme les vidéos de base » à partir d'une image fixe vue de dos : le scooter (détouré) roule,
la route défile en perspective sous lui, la ville avance doucement, feux et secousses sur la basse, pluie.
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
for yy in range(ROAD0 + 25, H):
    xs = np.where(m[yy])[0]
    if len(xs) == 0: continue
    x0, x1 = xs.min(), xs.max(); mid = (x0 + x1) // 2
    for x in range(x0, x1 + 1):
        sx = x0 - 1 - (x - x0) if x <= mid else x1 + 1 + (x1 - x)
        road[yy, x] = bg[yy, min(max(sx, 0), W - 1)]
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
def glow(c, x, y, r, col, al):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *col, al); g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
rng = np.random.default_rng(3); drops = rng.uniform(0, 1, (160, 3))
ff = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","a.wav",
                       "-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest",OUT], stdin=subprocess.PIPE)
out = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
SPEED = L / 0.6   # la texture de route repasse toutes les 0,6 s
N = int(DUR * FPS)
for fi in range(N):
    t = fi / FPS; bv = float(bass[min(fi, len(bass) - 1)])
    r = 0.6 * road_at(-SPEED * t).astype(np.float32) + 0.4 * road.astype(np.float32)  # reflets des lampes fixes + bitume qui défile
    frame = (bg * (1 - feather) + r * feather).astype(np.uint8)
    bg_s, _bga = to_surf(frame)
    c = cairo.Context(out); c.set_source_rgb(0, 0, 0); c.paint()
    u = t / DUR
    sc = 1.0
    c.save(); c.translate(VPX, VPY); c.scale(sc, sc); c.translate(-VPX, -VPY)
    c.set_source_surface(bg_s, 0, 0); c.paint()
    c.restore()
    # scooter : petit roulis + rebond sur la basse
    c.save()
    c.translate(540, 1850); c.rotate(0.012 * math.sin(t * 1.7)); c.translate(-540, -1850)
    c.translate(2 * math.sin(t * 2.3), -7 * bv + 1.5 * math.sin(t * 13))
    c.set_source_surface(fg_s, 0, 0); c.paint()
    c.set_operator(cairo.OPERATOR_ADD)
    glow(c, *TAIL, 160, (1, 0.1, 0.15), 0.15 + 0.4 * bv)
    c.restore()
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
