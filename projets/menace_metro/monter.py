"""Menace (PNL) sur la scène métro seule (17 déc. 2026).
Même extrait que la vidéo publiée (110,63 s -> 169,31 s, début calé TikTok), tout l'extrait sur moteur/metro.py.
Rendu avec 1 s d'avance (le bandeau « PNL – Menace » est déjà affiché à la 1re image), coupé au montage.
Bandeau un peu plus sombre (metro_menace.py) pour rester lisible sur le panneau voyageurs. Aucun fichier du moteur modifié.

  python monter.py <dossier_travail> <son.mp3> [--sd]      --sd : sortie 480p (test)
"""
import os, sys, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MOTEUR = os.path.normpath(os.path.join(HERE, "..", "..", "moteur"))
WORK, MP3 = os.path.abspath(sys.argv[1]), sys.argv[2]
DEBUT, FIN = 110.63, 169.31
FPS, LEAD = 30, 1.0


def sh(cmd, **kw):
    subprocess.run(cmd, check=True, **kw)


def drive_complet():
    """env (voix), bass, beats sur tout le morceau, à 30 images/s (même recette que pipeline.lipsync, sans séparation demucs)."""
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


if __name__ == "__main__":
    os.makedirs(WORK, exist_ok=True)
    env, bass, beats = drive_complet()
    L = FIN - DEBUT
    s0, dur = DEBUT - LEAD, L + LEAD
    f0, n = int(round(s0 * FPS)), int(round(dur * FPS)) + 2
    np.savez(f"{WORK}/drive.npz", env=env[f0:f0 + n], bass=bass[f0:f0 + n], beats=np.array([x - s0 for x in beats if s0 <= x < s0 + dur]))
    sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{s0}", "-t", f"{dur}", "-i", f"{WORK}/full.wav", f"{WORK}/extract.wav"])
    e = dict(os.environ, ARTISTE="PNL", MORCEAU="Menace", HEURE="02:14", VILLE="paris")
    extra = sys.argv[sys.argv.index("--still"):sys.argv.index("--still") + 2] if "--still" in sys.argv else []
    with open(f"{WORK}/log.txt", "w") as lg:
        sh([sys.executable, os.path.join(HERE, "metro_menace.py"), "seg.mp4", f"{dur:.3f}", *extra], cwd=WORK, env=e, stdout=lg, stderr=subprocess.STDOUT)
    if extra:
        sys.exit()
    sd = "--sd" in sys.argv
    out = f"{WORK}/menace_metro{'_480p' if sd else ''}.mp4"
    sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{LEAD}", "-i", f"{WORK}/seg.mp4", "-ss", f"{DEBUT}", "-t", f"{L}", "-i", f"{WORK}/full.wav",
        "-map", "0:v", "-map", "1:a", "-vf", ("scale=480:854," if sd else "") + "fps=30",
        "-af", f"afade=t=out:st={L - 0.5}:d=0.5", "-c:v", "libx264", "-preset", "medium", "-crf", "24" if sd else "18",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{L}", out])
    print(out)
