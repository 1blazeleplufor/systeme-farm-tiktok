"""Mesure le "claquant" des 0-2 s d'un son TikTok.
Usage : python analyse_debut.py chanson.mp3 <debut_tiktok_s> [duree_extrait=59]
Sorties (dB relatifs au niveau fort de l'extrait, p95) :
  E0 (0-0.5 s), E1 (0.5-1 s), E2 (1-2 s) ; premier onset (s) ; force d'attaque 0-2 s (rel. p90 de l'extrait) ;
  silence avant (dB sur 0.3 s juste avant le départ) ; montee (max 0-2 s moins niveau 0-0.1 s).
"""
import sys, numpy as np, librosa
f, s = sys.argv[1], float(sys.argv[2]); D = float(sys.argv[3]) if len(sys.argv) > 3 else 59
sr = 22050; hop = 256
y, _ = librosa.load(f, sr=sr, offset=max(0, s - 0.5), duration=D + 0.5)
pre = min(0.5, s)
rms = librosa.feature.rms(y=y, hop_length=hop, frame_length=1024)[0]
db = 20 * np.log10(rms + 1e-6)
t = np.arange(len(db)) * hop / sr - pre
ref = np.percentile(db[t >= 0], 95)
rel = db - ref
m = lambda a, b: float(np.mean(rel[(t >= a) & (t < b)]))
on = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
to = np.arange(len(on)) * hop / sr - pre
p90 = np.percentile(on[to >= 0], 90)
w = (to >= 0) & (to < 2)
peak = float(on[w].max() / p90)
thr = 0.5 * p90
idx = np.where(w & (on > thr))[0]
first = float(to[idx[0]]) if len(idx) else None
pre_db = m(-0.3, 0) if pre >= 0.3 else float('nan')
rise = float(rel[(t >= 0) & (t < 2)].max() - m(0, 0.1))
print(f"{f.split('/')[-1]} @ {s}s | E0={m(0,.5):+.1f} E1={m(.5,1):+.1f} E2={m(1,2):+.1f} dB | premier_onset={first if first is None else round(first,2)} s | attaque_0-2s={peak:.2f}x p90 | avant={pre_db:+.1f} dB | montee={rise:.1f} dB")

