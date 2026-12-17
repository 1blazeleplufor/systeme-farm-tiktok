"""Menace (PNL) sur la scène scooter seule (17 déc. 2026).
Même extrait que la vidéo publiée et que menace_decors (110,63 s -> 169,31 s), tout sur le scooter T-Max
(moteur/scooter_gta.py v9, montage dos/visière, ville au choix ;
APPROCHE_CYCLE=4 : la tour Eiffel ne grossit plus sans fin sur 59 s) + bandeau « PNL – Menace » fixe sur toute la vidéo.
Aucun fichier existant modifié : le bandeau est posé par-dessus au montage.

  python monter.py <dossier_travail> <son.mp3> [--ville paris] [--sd]
     --sd : sortie 480p seulement (test) ; sinon HD 1080x1920 + 480p
"""
import os, sys, subprocess, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "menace_decors")))
MOTEUR = os.path.normpath(os.path.join(HERE, "..", "..", "moteur"))
WORK, MP3 = os.path.abspath(sys.argv[1]), sys.argv[2]
VILLE = sys.argv[sys.argv.index("--ville") + 1] if "--ville" in sys.argv else "paris"
DEBUT, FIN = 110.63, 169.31
FPS, LEAD, TAIL = 30, 1.0, 1.0
SPRITE = os.environ.get("SPRITE", "/tmp/cut/fg_fix.png")      # scooter détouré (rembg) de chatgpt_dos.png


def sh(cmd, **kw):
    subprocess.run(cmd, check=True, **kw)


def drive_complet():
    """Même recette que menace_decors/monter.py (env voix, basse, temps à 30 i/s)."""
    import librosa
    sh(["ffmpeg", "-v", "error", "-y", "-i", MP3, "-ac", "2", "-ar", "44100", f"{WORK}/full.wav"])
    sr = 22050; hop = sr // FPS
    y, _ = librosa.load(f"{WORK}/full.wav", sr=sr)
    harm, perc = librosa.effects.hpss(y)
    S = np.abs(librosa.stft(harm, n_fft=1024, hop_length=hop)); f = librosa.fft_frequencies(sr=sr, n_fft=1024)
    e = np.log1p(S[(f > 250) & (f < 3500)].sum(0))
    o = np.clip((e - np.percentile(e, 20)) / (np.percentile(e, 97) - np.percentile(e, 20)), 0, 1)
    slow = np.convolve(o, np.ones(9) / 9, "same")
    o = np.clip(o * 0.75 + (o - slow) * 1.2, 0, 1); o[o < 0.12] = 0
    env = np.zeros_like(o)
    for i in range(len(o)):
        p = env[i - 1] if i else 0
        env[i] = o[i] if o[i] > p else p * 0.45 + o[i] * 0.55
    Sm = np.abs(librosa.stft(y, n_fft=2048, hop_length=hop)); fm = librosa.fft_frequencies(sr=sr, n_fft=2048)
    b = np.log1p(Sm[fm < 150].sum(0)); b = np.clip((b - np.percentile(b, 10)) / (np.percentile(b, 98) - np.percentile(b, 10)), 0, 1)
    bd = np.clip(np.diff(b, prepend=b[0]) * 4, 0, 1)
    bass = np.zeros_like(bd)
    for i in range(len(bd)):
        bass[i] = max(bd[i], bass[i - 1] * 0.8 if i else 0)
    _, bt = librosa.beat.beat_track(y=y, sr=sr)
    return env, bass, librosa.frames_to_time(bt, sr=sr)


def bandeau(path):
    """Bandeau fixe : même style que le métro (pastille sombre + note + « PNL – Menace »), même place/taille tout du long."""
    import cairo
    W, H = 1080, 1920
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(44)
    line = "PNL – Menace"
    e = c.text_extents(line); note_w = 58; tw = e.x_advance + note_w
    x, y = (W - tw) / 2, 230

    def rr(x0, y0, w, h, r):
        c.new_sub_path(); c.arc(x0 + w - r, y0 + r, r, -math.pi / 2, 0); c.arc(x0 + w - r, y0 + h - r, r, 0, math.pi / 2)
        c.arc(x0 + r, y0 + h - r, r, math.pi / 2, math.pi); c.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi); c.close_path()
    c.set_source_rgba(0.03, 0.02, 0.08, 0.55); rr(x - 28, y - 56, tw + 56, 78, 24); c.fill()
    ny = y - 24
    c.set_source_rgba(0.85, 0.75, 1.0, 0.9)
    c.save(); c.translate(x + 18, ny + 12); c.scale(1.2, 0.9); c.arc(0, 0, 13, 0, 2 * math.pi); c.restore(); c.fill()
    c.rectangle(x + 30, ny - 40, 7, 52); c.fill()
    c.move_to(x + 37, ny - 40); c.curve_to(x + 55, ny - 30, x + 60, ny - 20, x + 52, ny - 8); c.set_line_width(6); c.stroke()
    c.move_to(x + note_w, y); c.set_source_rgba(1, 1, 1, 0.95); c.show_text(line)
    s.write_to_png(path)


if __name__ == "__main__":
    os.makedirs(WORK, exist_ok=True)
    env, bass, beats = drive_complet()
    s0 = DEBUT - LEAD; dur = (FIN - DEBUT) + LEAD + TAIL; L = FIN - DEBUT
    f0 = int(round(s0 * FPS)); n = int(round(dur * FPS)) + 2
    np.savez(f"{WORK}/drive.npz", env=env[f0:f0 + n], bass=bass[f0:f0 + n], beats=np.array([x - s0 for x in beats if s0 <= x < s0 + dur]))
    sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{s0}", "-t", f"{dur}", "-i", f"{WORK}/full.wav", f"{WORK}/extract.wav"])
    e = dict(os.environ, ARTISTE="PNL", MORCEAU="Menace", HEURE="02:14", VILLE=VILLE, MODE="montage", APPROCHE_CYCLE="4")
    if not os.path.exists(f"{WORK}/seg.mp4") or "--rerendre" in sys.argv:
        with open(f"{WORK}/log.txt", "w") as lg:
            sh([sys.executable, os.path.join(MOTEUR, "scooter_gta.py"), SPRITE, "extract.wav", "seg.mp4", f"{dur:.3f}", "9", "1.0"],
               cwd=WORK, env=e, stdout=lg, stderr=subprocess.STDOUT)
    bandeau(f"{WORK}/bandeau.png")
    base = f"{WORK}/menace_scooter_{VILLE}"
    vf = (f"[0:v]trim=start={LEAD}:duration={L:.4f},setpts=PTS-STARTPTS,scale=1080:1920,fps=30[v];"
          f"[1:v]format=rgba,fade=t=in:st=0:d=0.4:alpha=1[b];[v][b]overlay=0:0:shortest=1,fade=t=out:st={L - 0.6}:d=0.6")
    outs = [("_480p", ",scale=480:854", "24")] if "--sd" in sys.argv else [("_hd", "", "18"), ("_480p", ",scale=480:854", "24")]
    for suf, sc, crf in outs:
        sh(["ffmpeg", "-v", "error", "-y", "-i", f"{WORK}/seg.mp4", "-loop", "1", "-framerate", "30", "-i", f"{WORK}/bandeau.png",
            "-ss", f"{DEBUT}", "-t", f"{L}", "-i", f"{WORK}/full.wav",
            "-filter_complex", vf + sc + "[o]", "-map", "[o]", "-map", "2:a", "-af", f"afade=t=out:st={L - 0.5}:d=0.5",
            "-c:v", "libx264", "-preset", "medium", "-crf", crf, "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{L}", base + suf + ".mp4"])
        print(base + suf + ".mp4")
