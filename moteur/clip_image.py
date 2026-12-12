"""Clip à partir d une image fixe (ex. faite par ChatGPT) : zoom lent, secousse et feux sur la basse, reflets, pluie.
Usage : python3 moteur/clip_image.py image.png chanson.wav debut_s duree_s sortie.mp4 (12 déc. 2026, scooter T-Max)"""
import sys, math, subprocess, numpy as np, librosa, cairo
from PIL import Image
IMG, WAV, S0, DUR, OUT = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
W, H, FPS = 1080, 1920, 30
y, sr = librosa.load(WAV, sr=22050, offset=S0, duration=DUR)
hop = sr // FPS
S = np.abs(librosa.stft(y, n_fft=2048, hop_length=hop)); f = librosa.fft_frequencies(sr=sr, n_fft=2048)
b = np.log1p(S[f < 150].sum(0)); b = np.clip((b - np.percentile(b, 10)) / (np.percentile(b, 98) - np.percentile(b, 10) + 1e-9), 0, 1)
bd = np.clip(np.diff(b, prepend=b[0]) * 4, 0, 1); bass = np.zeros_like(bd)
for i in range(len(bd)): bass[i] = max(bd[i], bass[i-1] * 0.82 if i else 0)
_, bt = librosa.beat.beat_track(y=y, sr=sr); beats = librosa.frames_to_time(bt, sr=sr)
subprocess.run(["ffmpeg","-v","error","-y","-ss",str(S0),"-t",str(DUR),"-i",WAV,"-af",f"afade=t=in:d=0.3,afade=t=out:st={DUR-0.6}:d=0.6","a.wav"],check=True)
im = Image.open(IMG).convert("RGB").resize((W, H), Image.LANCZOS)
arr = np.array(im.convert("RGBA"))[:, :, [2, 1, 0, 3]].copy()
base = cairo.ImageSurface.create_for_data(arr, cairo.FORMAT_ARGB32, W, H)
# points lumineux (repérés sur l'image, en coordonnées 1080x1920)
TAIL = (540, 1210); LAMPS = [(90, 640), (1045, 795), (175, 845), (245, 900)]
def glow(c, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2*math.pi); c.fill()
rng = np.random.default_rng(3)
drops = rng.uniform(0, 1, (140, 3))
ff = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","a.wav",
                       "-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest",OUT], stdin=subprocess.PIPE)
out = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
N = int(DUR * FPS)
for fi in range(N):
    t = fi / FPS; bv = float(bass[min(fi, len(bass)-1)])
    u = t / DUR; u = u*u*(3-2*u)
    sc = 1.04 + 0.06 * u + 0.012 * bv
    c = cairo.Context(out); c.set_source_rgb(0, 0, 0); c.paint()
    c.save(); c.translate(W/2, H*0.6); c.scale(sc, sc)
    c.translate(-W/2 + 3*math.sin(t*1.3) + 4*bv*math.sin(t*40), -H*0.6 + 2*math.sin(t*1.7) + 6*bv)
    c.set_source_surface(base, 0, 0); c.paint()
    c.set_operator(cairo.OPERATOR_ADD)
    glow(c, *TAIL, 170, (1, 0.1, 0.15), 0.18 + 0.4 * bv)
    glow(c, TAIL[0], 1750, 260, (1, 0.1, 0.2), 0.08 + 0.15 * bv)
    for i, (lx, ly) in enumerate(LAMPS):
        glow(c, lx, ly, 60, (1, 0.8, 0.5), 0.15 + 0.08 * math.sin(t * 3 + i))
    # reflets mouillés qui défilent vers le bas (le scooter avance)
    for k in range(16):
        x = 60 + (k * 67) % 960
        yy = 1380 + ((k * 97 + t * 260) % 540)
        c.rectangle(x, yy, 6, 40 + (k % 4) * 20); c.set_source_rgba(*[(1,.4,.8),(0.5,.5,1),(1,.8,.5)][k % 3], 0.10); c.fill()
    c.restore()
    # pluie fine
    c.set_operator(cairo.OPERATOR_ADD)
    for dx, dy, sp in drops:
        x = (dx * W + t * 120) % W; yy = (dy * H + t * (900 + 600 * sp)) % H
        c.move_to(x, yy); c.line_to(x - 6, yy + 34); c.set_source_rgba(0.8, 0.8, 1, 0.22); c.set_line_width(1.5); c.stroke()
    c.set_operator(cairo.OPERATOR_OVER)
    # vignette + fondu
    g = cairo.RadialGradient(W/2, H/2, 600, W/2, H/2, 1200); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    c.set_source(g); c.paint()
    if t < 0.3: c.set_source_rgba(0, 0, 0, 1 - t/0.3); c.paint()
    if t > DUR - 0.6: c.set_source_rgba(0, 0, 0, (t - DUR + 0.6)/0.6); c.paint()
    out.flush(); ff.stdin.write(bytes(out.get_data()))
    if fi in (60, 150): out.write_to_png(f"f{fi}.png")
ff.stdin.close(); ff.wait()
print("ok", N, "frames")
