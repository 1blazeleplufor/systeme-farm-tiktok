"""Menace (PNL) refaite avec tous les décors faits depuis (16 déc. 2026).
Même extrait que la vidéo publiée (110,63 s -> 169,31 s, calé TikTok), un décor par tranche de 16 temps.
Chaque tranche est rendue à part par le script de sa scène (aucun fichier existant modifié), avec 1 s de marge
avant/après (le bandeau titre est déjà affiché, le fondu de fin est coupé), puis tout est recollé sur le son.

  python monter.py <dossier_travail> <son.mp3> [--seul NOM] [--sd]
     --sd : rendu final en 480p (test)
"""
import os, sys, json, subprocess, shutil
from concurrent.futures import ThreadPoolExecutor
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MOTEUR = os.path.normpath(os.path.join(HERE, "..", "..", "moteur"))
WORK, MP3 = os.path.abspath(sys.argv[1]), sys.argv[2]
DEBUT, FIN = 110.63, 169.31
FPS, LEAD, TAIL = 30, 1.0, 1.0
SPRITE = os.environ.get("SPRITE", "/tmp/cut/fg_fix.png")      # scooter détouré (rembg) de chatgpt_dos.png

# (nom, commande, variables d'environnement) : ordre de passage dans la vidéo
SCENES = [
    ("scooter", ["scooter_gta.py", SPRITE, "extract.wav", "seg.mp4", "{dur}", "8", "1.0"], dict(VILLE="rotterdam", MODE="montage")),
    ("voiture", ["voiture_hd.py", "seg.mp4", "{dur}"], dict(VILLE="rotterdam")),
    ("bus", ["bus_video.py", "seg.mp4", "{dur}"], dict(VILLE="paris", BUS_SEQ="M,C,W", BUS_BEATS="8", BUS_FIRST="6")),
    ("metro", ["metro.py", "seg.mp4", "{dur}"], dict(VILLE="paris")),
    ("parking", ["parking_nuit.py", "seg.mp4", "{dur}"], dict(VILLE="paris")),
    ("laverie", ["laverie.py", "seg.mp4", "{dur}"], dict(VILLE="paris")),
    ("snack", ["snack.py", "seg.mp4", "{dur}"], dict(VILLE="paris")),
    ("balcon", ["balcon.py", "seg.mp4", "{dur}"], dict(VILLE="paris")),
    ("toit", ["toit.py", "seg.mp4", "{dur}"], dict(VILLE="paris")),
]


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


def tranches(beats):
    """Coupes toutes les 16 temps à partir du premier temps de l'extrait ; la dernière tranche va jusqu'à la fin."""
    b = [x - DEBUT for x in beats if DEBUT - 0.1 <= x <= FIN]
    cuts = [0.0] + [b[i] for i in range(16, len(b), 16)][:len(SCENES) - 1] + [FIN - DEBUT]
    return [(cuts[i], cuts[i + 1]) for i in range(len(cuts) - 1)]


def rendre(i, nom, cmd, env_x, a, z, env, bass, beats):
    d = f"{WORK}/{i}_{nom}"
    os.makedirs(d, exist_ok=True)
    s0 = DEBUT + a - LEAD; dur = (z - a) + LEAD + TAIL
    f0 = int(round(s0 * FPS)); n = int(round(dur * FPS)) + 2
    np.savez(f"{d}/drive.npz", env=env[f0:f0 + n], bass=bass[f0:f0 + n], beats=np.array([x - s0 for x in beats if s0 <= x < s0 + dur]))
    sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{s0}", "-t", f"{dur}", "-i", f"{WORK}/full.wav", f"{d}/extract.wav"])
    e = dict(os.environ, ARTISTE="PNL", MORCEAU="Menace", HEURE="02:14", **env_x)
    args = [a_.format(dur=f"{dur:.3f}") for a_ in cmd]
    args[0] = os.path.join(MOTEUR, args[0])
    with open(f"{d}/log.txt", "w") as lg:
        sh([sys.executable, *args], cwd=d, env=e, stdout=lg, stderr=subprocess.STDOUT)
    # garde [LEAD, LEAD + longueur], image seule (le son est remis en entier au montage)
    sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{LEAD}", "-i", f"{d}/seg.mp4", "-t", f"{z - a:.4f}", "-an",
        "-vf", "scale=1080:1920,fps=30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", f"{d}/coupe.mp4"])
    print("ok", nom, flush=True)
    return f"{d}/coupe.mp4"


if __name__ == "__main__":
    os.makedirs(WORK, exist_ok=True)
    env, bass, beats = drive_complet()
    T = tranches(beats)
    json.dump([{"scene": s[0], "debut": round(a, 3), "fin": round(z, 3)} for s, (a, z) in zip(SCENES, T)],
              open(f"{WORK}/tranches.json", "w"), indent=1)
    seul = sys.argv[sys.argv.index("--seul") + 1].split(",") if "--seul" in sys.argv else None
    jobs = [(i, *SCENES[i], *T[i]) for i in range(len(SCENES)) if not seul or SCENES[i][0] in seul]
    with ThreadPoolExecutor(int(os.environ.get("JOBS", "4"))) as ex:
        list(ex.map(lambda j: rendre(*j, env, bass, beats), jobs))
    if seul:
        sys.exit()
    with open(f"{WORK}/liste.txt", "w") as f:
        for i, s in enumerate(SCENES):
            f.write(f"file '{WORK}/{i}_{s[0]}/coupe.mp4'\n")
    sd = "--sd" in sys.argv
    out = f"{WORK}/menace_tous_decors{'_480p' if sd else ''}.mp4"
    L = FIN - DEBUT
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{WORK}/liste.txt", "-ss", f"{DEBUT}", "-t", f"{L}", "-i", f"{WORK}/full.wav",
        "-map", "0:v", "-map", "1:a", "-vf", ("scale=480:854," if sd else "") + f"fade=t=out:st={L - 0.6}:d=0.6",
        "-af", f"afade=t=out:st={L - 0.5}:d=0.5", "-c:v", "libx264", "-preset", "medium", "-crf", "20" if not sd else "24",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{L}", out])
    print(out)
