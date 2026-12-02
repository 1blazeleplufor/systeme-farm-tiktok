"""Retrouve où commence l'extrait du son TikTok dans le morceau, à partir d'une capture de la forme d'onde.

Dans l'éditeur de TikTok Studio, une fois le son ajouté, capturer (zoom) la piste audio sur toute la longueur de la vidéo.
  python calage_tiktok.py capture_onde.png chanson.mp3 <duree_video_en_s> [largeur_etiquette_px=110]
Affiche le début de l'extrait en secondes et un score de confiance (> 0.6 = fiable).
"""
import sys
import numpy as np
import librosa
from PIL import Image

img, song, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
label = int(sys.argv[4]) if len(sys.argv) > 4 else 110
im = np.asarray(Image.open(img).convert("RGB")).astype(float)
H, W, _ = im.shape
bg = np.median(im.reshape(-1, 3), axis=0)
prof = np.abs(im - bg).sum(2).sum(0)
ok = np.ones(W, bool); ok[:label] = False; ok[-15:] = False
ts = np.arange(W) / W * dur
y, sr = librosa.load(song, sr=11025)
hop = 110
rms = librosa.feature.rms(y=y, hop_length=hop)[0]
tr = np.arange(len(rms)) * hop / sr
p = (prof[ok] - prof[ok].mean()) / prof[ok].std()
best = (-1, 0)
for off in np.arange(0, max(0.1, len(y) / sr - dur), 0.02):
    r = np.interp(ts[ok] + off, tr, rms)
    r = (r - r.mean()) / (r.std() + 1e-9)
    sc = float(np.mean(p * r))
    if sc > best[0]:
        best = (sc, off)
print(f"debut_extrait_tiktok={best[1]:.2f} confiance={best[0]:.2f}")
