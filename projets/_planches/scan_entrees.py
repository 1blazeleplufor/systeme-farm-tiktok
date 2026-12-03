"""Cherche dans un mp3 entier les meilleurs points d'entree "qui claquent" (attaque forte apres un creux, puis niveau soutenu 2 s).
Usage : python scan_entrees.py chanson.mp3 [n=8]   (mesure locale ; ne dit pas ou est la phrase culte -> a croiser a l'oreille/paroles)
"""
import sys, numpy as np, librosa
f = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 8
sr, hop = 22050, 256
y, _ = librosa.load(f, sr=sr)
rms = librosa.feature.rms(y=y, hop_length=hop, frame_length=1024)[0]
db = 20*np.log10(rms+1e-6); rel = db-np.percentile(db, 95)
on = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop); p90 = np.percentile(on, 90)
fps = sr/hop
pk = librosa.util.peak_pick(on, pre_max=8, post_max=8, pre_avg=20, post_avg=20, delta=0.3*p90, wait=int(fps*0.5))
res = []
for i in pk:
    if i < fps*0.4 or i+int(fps*2) > len(rel): continue
    a = on[i:i+int(fps*0.3)].max()/p90
    pre = rel[i-int(fps*0.3):i-2].mean(); e1 = rel[i:i+int(fps*1)].mean(); e2 = rel[i+int(fps*1):i+int(fps*2)].mean()
    dip = e1-pre
    sc = 2*min(a,3) + 0.25*min(dip,12) + 0.3*(e1+e2+20)/2
    res.append((sc, i/fps, a, dip, e1, e2))
for sc, t, a, dip, e1, e2 in sorted(res, reverse=True)[:n]:
    print(f"t={t:7.2f}s  score={sc:5.2f}  attaque={a:4.2f}x  creux_avant={dip:+5.1f}dB  E0-1s={e1:+5.1f}  E1-2s={e2:+5.1f}")
