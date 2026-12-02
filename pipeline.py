"""Fabrique de clips « découverte musique » — papier découpé, voiture de nuit.

  python pipeline.py nouveau <nom> --musique chanson.mp3 --artiste "Bouss" --morceau "Pas de rôle" --ambiance chill --ville rotterdam
  python pipeline.py tout <nom>          (enchaîne toutes les étapes, reprend là où ça s'est arrêté)
  python pipeline.py <etape> <nom>       (refait une seule étape : analyse, decoupe, lipsync, plan, apercu, rendu, controle)
  python pipeline.py tiktok <nom> <s>    (recale tout sur l'extrait du son TikTok qui commence à <s> secondes du morceau)

Chaque étape vérifie son propre travail. Au premier contrôle raté, tout s'arrête avec un message clair.
Tout ce qui concerne une vidéo vit dans projets/<nom>/ : rien ne se mélange entre deux vidéos.
"""
import json, os, shutil, subprocess, sys, time
from pathlib import Path

RACINE = Path(__file__).resolve().parent
MOTEUR = RACINE / "moteur"
PROJETS = RACINE / "projets"
ETAPES = ["analyse", "decoupe", "lipsync", "plan", "apercu", "rendu", "controle"]
DMIN, DMAX = 50.0, 65.0
FPS = 30


class Echec(Exception):
    pass


# ----------------------------------------------------------------- outils
def dossier(nom):
    d = PROJETS / nom
    if not (d / "projet.json").exists():
        raise Echec(f"Projet « {nom} » introuvable. Crée-le d'abord avec : pipeline.py nouveau {nom} --musique ...")
    return d


def lire(d):
    return json.loads((d / "projet.json").read_text(encoding="utf-8"))


def ecrire(d, cfg):
    (d / "projet.json").write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")


def rapport(d, etape, ok, details):
    r = d / "rapport.json"
    data = json.loads(r.read_text(encoding="utf-8")) if r.exists() else {}
    data[etape] = {"ok": ok, "quand": time.strftime("%Y-%m-%d %H:%M:%S"), "details": details}
    r.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    etat = "OK " if ok else "ERREUR"
    print(f"  [{etat}] {etape} : " + " | ".join(f"{k}={v}" for k, v in details.items()), flush=True)


def verifier(d, etape, conditions, details):
    """conditions : liste de (vrai/faux, message si faux)."""
    rates = [msg for cond, msg in conditions if not cond]
    rapport(d, etape, not rates, details if not rates else {**details, "problemes": rates})
    if rates:
        raise Echec(f"Étape {etape} : " + " ; ".join(rates))


def run(cmd, cwd=None, env=None):
    p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)
    if p.returncode != 0:
        raise Echec(f"commande en échec : {' '.join(map(str, cmd))}\n{p.stderr[-1500:]}")
    return p.stdout + p.stderr


def env_rendu(cfg):
    e = dict(os.environ)
    e.update(PYTHONPATH=str(MOTEUR), LOOK_SEED=str(cfg.get("look_seed", cfg["nom"])), AMBIANCE=cfg["ambiance"], VILLE=cfg["ville"], ARTISTE=cfg["artiste"],
             MORCEAU=cfg["morceau"], HEURE=cfg.get("heure", "02:14"), PYTHONUTF8="1")
    if cfg.get("look"):  # look imposé dans projet.json (clés non données = look classique)
        e["LOOK"] = json.dumps(cfg["look"])
    return e


def fmt(x):
    return f"{int(x // 60)}:{x % 60:05.2f}"


# ----------------------------------------------------------------- étapes
def nouveau(nom, args):
    d = PROJETS / nom
    d.mkdir(parents=True, exist_ok=True)
    opts = dict(zip(args[::2], args[1::2]))
    musique = Path(opts.get("--musique", ""))
    if not musique.exists():
        raise Echec("Il faut --musique <fichier audio> (mp3, wav, m4a…)")
    ville = opts.get("--ville", "rotterdam").lower()
    scenario = opts.get("--scenario", "voiture").lower()
    if scenario != "voiture" and not (MOTEUR / f"{scenario}.py").exists():
        raise Echec(f"Le scénario « {scenario} » n'existe pas (moteur/{scenario}.py).")
    if scenario == "voiture" and not (MOTEUR / f"{ville}.py").exists():
        raise Echec(f"La ville « {ville} » n'a pas encore de décors (moteur/{ville}.py). Demande à Claude de la créer.")
    ambiance = opts.get("--ambiance", "chill").lower()
    if ambiance not in ("chill", "hype"):
        raise Echec("--ambiance doit être chill ou hype")
    shutil.copy(musique, d / ("chanson" + musique.suffix))
    cfg = dict(nom=nom, musique="chanson" + musique.suffix, artiste=opts.get("--artiste", "Artiste"),
               morceau=opts.get("--morceau", "Titre"), ambiance=ambiance, ville=ville, scenario=scenario, heure=opts.get("--heure", "02:14"),
               fait=[])
    ecrire(d, cfg)
    print(f"Projet créé : {d}")


def analyse(d, cfg):
    sep = d / "sep" / "htdemucs" / "chanson"
    wav = d / "chanson_full.wav"
    run(["ffmpeg", "-v", "error", "-y", "-i", str(d / cfg["musique"]), "-ac", "2", "-ar", "44100", str(wav)])
    if not (sep / "vocals.wav").exists():
        shutil.copy(wav, d / "chanson.wav")
        run([sys.executable, "-m", "demucs", "--two-stems=vocals", "-n", "htdemucs", "-o", str(d / "sep"), str(d / "chanson.wav")])
    import soundfile as sf
    dv = sf.info(str(sep / "vocals.wav")).duration
    dm = sf.info(str(wav)).duration
    verifier(d, "analyse", [(abs(dv - dm) < 0.5, "voix séparée de durée différente de la chanson"),
                            (dm > DMIN + 5, f"chanson trop courte ({dm:.0f}s) pour un extrait de {DMIN:.0f}s")],
             {"duree_chanson": fmt(dm)})


def trouver_refrains(v, sr, bt, dur):
    """Repère les passages répétés de la voix (≥ ~10 s) : le refrain, avec ses occurrences [(début, fin), ...] en secondes."""
    import numpy as np, librosa
    from scipy.ndimage import uniform_filter1d
    ch = librosa.feature.chroma_cqt(y=v, sr=sr)
    mf = librosa.feature.mfcc(y=v, sr=sr, n_mfcc=13)
    F = np.vstack([librosa.util.sync(ch, bt), 0.5 * librosa.util.sync(mf[1:], bt)])
    F = F - F.mean(1, keepdims=True)
    F = uniform_filter1d(F, size=8, axis=1)
    F /= (np.linalg.norm(F, axis=0, keepdims=True) + 1e-9)
    S = F.T @ F
    n = S.shape[0]
    if n < 90:
        return []
    bts = librosa.frames_to_time(bt, sr=sr)
    tb = lambda i: float(bts[min(max(i, 0), len(bts) - 1)])
    thr = np.percentile(S[np.triu_indices(n, 32)], 93)
    runs = []
    for L in range(32, n - 24):
        d = uniform_filter1d(np.diag(S, L), 16)
        m = d > thr
        i = 0
        while i < len(m):
            if m[i]:
                j = i
                while j < len(m) and m[j]:
                    j += 1
                if j - i >= 28:
                    runs.append((i, j, L, float(d[i:j].mean())))
                i = j
            else:
                i += 1
    if not runs:
        return []
    runs.sort(key=lambda r: -(r[1] - r[0]) * r[3])
    i0, j0, L0, _ = runs[0]
    occ = [(tb(i0), tb(j0)), (tb(i0 + L0), tb(j0 + L0))]
    for i, j, L, _ in runs[1:]:  # d'autres répétitions du même passage
        for a, b in ((tb(i), tb(j)), (tb(i + L), tb(j + L))):
            if any(min(b, y) - max(a, x) > 0.6 * (y - x) for x, y in occ):
                continue
            if any(min(b, y) - max(a, x) > 0.6 * (b - a) for x, y in occ):
                continue
            if abs((b - a) - (occ[0][1] - occ[0][0])) < 4 and any(abs(tb(i) - x) < 1 or abs(tb(i + L) - x) < 1 for x, _ in occ):
                occ.append((a, b))
    occ = sorted(set((round(a, 2), round(b, 2)) for a, b in occ))
    return [(a, b) for a, b in occ if b - a < DMAX - 6]


def decoupe(d, cfg):
    import numpy as np, librosa
    y, sr = librosa.load(str(d / "chanson_full.wav"), sr=22050)
    dur = len(y) / sr
    tempo, bt = librosa.beat.beat_track(y=y, sr=sr)
    beats = librosa.frames_to_time(bt, sr=sr)
    oe = librosa.onset.onset_strength(y=y, sr=sr)
    oe_b = oe[np.clip(bt, 0, len(oe) - 1)]
    phase = int(np.argmax([oe_b[p::4].mean() for p in range(4)]))
    bars = beats[phase::4]
    feat = np.vstack([librosa.util.sync(librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13), bt),
                      librosa.util.sync(librosa.feature.chroma_cqt(y=y, sr=sr), bt)])
    sect = np.array(sorted(set(librosa.frames_to_time(bt[np.clip(librosa.segment.agglomerative(feat, 12), 0, len(bt) - 1)], sr=sr))))
    v, _ = librosa.load(str(d / "sep/htdemucs/chanson/vocals.wav"), sr=22050)
    chor = trouver_refrains(v, sr, bt, dur)
    hop = 256
    db = librosa.amplitude_to_db(librosa.feature.rms(y=v, hop_length=hop)[0], ref=np.max)
    for seuil in (22, 18, 15, 12):  # chant très continu (autotune/réverb) : on assouplit le seuil de pause
        act = db > np.percentile(db, 95) - seuil
        t = librosa.frames_to_time(np.arange(len(act)), sr=sr, hop_length=hop)
        gaps, i = [], 0
        while i < len(act):
            if not act[i]:
                j = i
                while j < len(act) and not act[j]:
                    j += 1
                if t[min(j, len(t) - 1)] - t[i] >= 0.3:
                    gaps.append((t[i], t[min(j, len(t) - 1)]))
                i = j
            else:
                i += 1
        near = lambda x: float(np.min(np.abs(sect - x))) if len(sect) else 99

        def debut_de_phrase(b):  # silence juste avant, voix qui démarre dans les 2 s
            avant = (t >= b - 0.6) & (t < b - 0.05)
            apres = (t >= b - 0.3) & (t <= b + 2.0)
            return act[apres].any() and not act[avant].any()

        cands = []
        tk = cfg.get("tiktok_debut")
        tkd = float(cfg.get("tiktok_duree", 60.0))  # durée du son TikTok (souvent 60 s, parfois moins)
        dmin = min(DMIN, tkd - 3)
        if tk is not None:  # le son TikTok impose son début : on commence pile dessus, on finit sur une pause dans sa fenêtre d'1 min
            for g0, g1 in gaps:
                e = g0 + 0.4
                L = e - tk
                if dmin <= L <= min(DMAX, tkd):
                    cands.append((float(1.5 * min(1, (g1 - g0) / 1.0) - abs(L - (tkd - 3)) / 15), float(tk), float(e)))
            bars = np.append(bars, tk)
        for s in ([] if tk is not None else bars):
            if s < 1 or s > dur - DMIN or not debut_de_phrase(s):
                continue
            for g0, g1 in gaps:
                e = g0 + 0.4
                L = e - s
                if DMIN <= L <= DMAX:
                    score = 3 * np.exp(-near(s) / 0.8) + 2 * np.exp(-near(e) / 1.5) + 1.5 * min(1, (g1 - g0) / 1.0) - abs(L - 57) / 15
                    cands.append((float(score), float(s), float(e)))
        if cands:
            break
    def couvre(s_, e_):
        return any(s_ <= a_ + 0.6 and e_ >= b_ - 0.6 for a_, b_ in chor)

    if chor and tk is None:  # le refrain doit tenir en entier dans l'extrait
        pleins = [x for x in cands if couvre(x[1], x[2])]
        if pleins:
            cands = pleins
        else:
            fins = [g0 + 0.4 for g0, g1 in gaps]
            extra = []
            for a_, b_ in chor:
                for s_ in bars:
                    if not (a_ - 40 <= s_ <= a_ + 0.3) or s_ < 1 or s_ > dur - DMIN:
                        continue
                    for e_ in sorted(set(fins + [float(x) for x in bars if b_ - 0.2 <= x <= b_ + 30])):
                        L_ = e_ - s_
                        if e_ >= b_ - 0.5 and DMIN <= L_ <= DMAX:
                            sc_ = (2 * np.exp(-near(s_) / 0.8) + (2 if debut_de_phrase(s_) else 0)
                                   + (1.5 if any(abs(e_ - f_) < 0.05 for f_ in fins) else 0) - abs(L_ - 57) / 15)
                            extra.append((float(sc_), float(s_), float(e_)))
            if extra:
                cands = extra
    if not cands and tk is not None:  # chant continu : on finit sur le creux de voix le plus net de la fenêtre TikTok
        zone = (t >= tk + dmin) & (t <= tk + tkd - 0.4)
        if zone.any():
            sm = np.convolve(db, np.ones(20) / 20, mode="same")
            k = np.where(zone)[0][np.argmin(sm[zone])]
            cands = [(0.0, float(tk), float(t[k]) + 0.15)]
    cands.sort(reverse=True)
    if not cands:
        verifier(d, "decoupe", [(False, "aucun extrait de 50–65 s qui commence sur un début de phrase et finit sur une pause")], {})
    _, s, e = cands[0]
    cfg["extrait"] = {"debut": s, "fin": e, "duree": e - s, "tempo": float(np.atleast_1d(tempo)[0]), "seuil_pause_db": seuil,
                      "refrains": [[fmt(a_), fmt(b_)] for a_, b_ in chor], "refrain_entier": bool(chor) and bool(couvre(s, e)),
                      "alternatives": [{"debut": fmt(a), "fin": fmt(b)} for _, a, b in cands[1:4]]}
    verifier(d, "decoupe", [(min(DMIN, float(cfg.get("tiktok_duree", 60)) - 3) <= e - s <= DMAX, "durée hors 50–65 s (ou trop courte pour le son TikTok)"),
                            (any(abs(b - s) < 0.05 for b in bars), "le début ne tombe pas sur une mesure")],
             {"debut": fmt(s), "fin": fmt(e), "duree": f"{e - s:.1f}s", "tempo": f"{cfg['extrait']['tempo']:.0f}bpm",
              "refrain": ("entier dans l'extrait" if cfg["extrait"]["refrain_entier"] else ("COUPÉ ou absent" if chor else "non détecté")) + (" | " + ", ".join(f"{fmt(a_)}-{fmt(b_)}" for a_, b_ in chor) if chor else "")})


def lipsync(d, cfg):
    import numpy as np, librosa
    x = cfg["extrait"]
    s, L = x["debut"], x["duree"]
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s}", "-t", f"{L}", "-i", str(d / "chanson_full.wav"),
         "-af", f"afade=t=out:st={L - 0.5}:d=0.5", str(d / "extract.wav")])
    for f in ("vocals", "no_vocals"):
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s}", "-t", f"{L}", "-i", str(d / f"sep/htdemucs/chanson/{f}.wav"), str(d / f"_{f}.wav")])
    sr = 22050
    hop = sr // FPS
    v, _ = librosa.load(str(d / "_vocals.wav"), sr=sr)
    S = np.abs(librosa.stft(v, n_fft=1024, hop_length=hop)); f = librosa.fft_frequencies(sr=sr, n_fft=1024)
    e = np.log1p(S[(f > 250) & (f < 3500)].sum(0))
    o = np.clip((e - np.percentile(e, 20)) / (np.percentile(e, 97) - np.percentile(e, 20)), 0, 1)
    slow = np.convolve(o, np.ones(9) / 9, "same")
    o = np.clip(o * 0.75 + (o - slow) * 1.2, 0, 1); o[o < 0.12] = 0
    sm = np.zeros_like(o)
    for i in range(len(o)):
        sm[i] = o[i] if o[i] > (sm[i - 1] if i else 0) else (sm[i - 1] if i else 0) * 0.45 + o[i] * 0.55
    m, _ = librosa.load(str(d / "_no_vocals.wav"), sr=sr)
    Sm = np.abs(librosa.stft(m, n_fft=2048, hop_length=hop)); fm = librosa.fft_frequencies(sr=sr, n_fft=2048)
    b = np.log1p(Sm[fm < 150].sum(0)); b = np.clip((b - np.percentile(b, 10)) / (np.percentile(b, 98) - np.percentile(b, 10)), 0, 1)
    bd = np.clip(np.diff(b, prepend=b[0]) * 4, 0, 1)
    bass = np.zeros_like(bd)
    for i in range(len(bd)):
        bass[i] = max(bd[i], bass[i - 1] * 0.8 if i else 0)
    full, _ = librosa.load(str(d / "extract.wav"), sr=sr)
    _, bt = librosa.beat.beat_track(y=full, sr=sr)
    beats = librosa.frames_to_time(bt, sr=sr)
    np.savez(d / "drive.npz", env=sm, bass=bass, beats=beats)
    (d / "duree.txt").write_text(f"{L:.2f}")
    ouvert = float((sm > 0.1).mean())
    attendu = L * x["tempo"] / 60
    verifier(d, "lipsync", [(0.2 <= ouvert <= 0.92, f"bouches ouvertes {ouvert:.0%} du temps (anormal)"),
                            (abs(len(beats) - attendu) < 0.35 * attendu, f"{len(beats)} temps détectés au lieu d'environ {attendu:.0f}")],
             {"bouches_ouvertes": f"{ouvert:.0%}", "temps": len(beats)})


def scen(cfg):
    return cfg.get("scenario", "voiture")


def plan_scenario(d, cfg):
    L = (d / "duree.txt").read_text().strip()
    run([sys.executable, str(MOTEUR / f"{scen(cfg)}.py"), "x.mp4", L, "--plan"], cwd=d, env=env_rendu(cfg))
    p = json.loads((d / "plan.json").read_text())
    seq = p["seq"]
    verifier(d, "plan", [(len(set(seq)) >= 3, "pas assez de plans différents"), (all(seq[i] != seq[i + 1] for i in range(len(seq) - 1)), "deux plans identiques d'affilée")],
             {"scenario": scen(cfg), "plans": " ".join(seq)})


def apercu_scenario(d, cfg):
    L = float((d / "duree.txt").read_text())
    ts = [round(x, 1) for x in __import__("numpy").linspace(1.5, L - 1.5, 8)]
    for f in d.glob("still_*.png"):
        f.unlink()
    run([sys.executable, str(MOTEUR / f"{scen(cfg)}.py"), "x.mp4", str(L), "--still", ",".join(map(str, ts))], cwd=d, env=env_rendu(cfg))
    import cairo, numpy as np
    sheet = cairo.ImageSurface(cairo.FORMAT_ARGB32, 4 * 270, 2 * 480); sc = cairo.Context(sheet); lum = []
    for i, f in enumerate(sorted(d.glob("still_*.png"))):
        im = cairo.ImageSurface.create_from_png(str(f))
        a = np.frombuffer(im.get_data(), np.uint8).reshape(im.get_height(), im.get_stride() // 4, 4)[:, :, :3]
        lum.append(float(a.mean()))
        sc.save(); sc.translate((i % 4) * 270, (i // 4) * 480); sc.scale(0.25, 0.25); sc.set_source_surface(im, 0, 0); sc.paint(); sc.restore()
        f.unlink()
    sheet.write_to_png(str(d / "planche.png"))
    verifier(d, "apercu", [(len(lum) == 8, "images manquantes"), (min(lum) > 12, "une image est presque noire"), (max(lum) < 200, "une image est presque blanche")],
             {"planche": "planche.png", "luminosite": f"{min(lum):.0f}-{max(lum):.0f}"})


def plan(d, cfg):
    if scen(cfg) != "voiture":
        return plan_scenario(d, cfg)
    run([sys.executable, "-c", "import sys; sys.argv=['cut.py','x.mp4','%s']; import cut" % (d / "duree.txt").read_text()],
        cwd=d, env=env_rendu(cfg))
    p = json.loads((d / "plan.json").read_text())
    seq = p["seq"]
    deux_pareils = any(seq[i][0] in "SL" and seq[i + 1][0] in "SL" for i in range(len(seq) - 1))
    decors = p["decors"]
    court = float((d / "duree.txt").read_text()) < 45  # son TikTok court : exigences réduites
    mini = 1 if court else 2
    verifier(d, "plan", [(seq.count("I") >= mini, "pas assez de plans intérieur"),
                         ("M" in seq, "aucun plan rétro"),
                         (not deux_pareils, "deux plans de vitre d'affilée"),
                         (all(decors[i] != decors[i + 1] for i in range(len(decors) - 1)), "même décor deux fois d'affilée"),
                         (len(p["vapes"]) >= mini, f"moins de {mini} moments cigarette électronique")],
             {"plans": " ".join(seq), "decors": ", ".join(decors), "danse": f"{p.get('danse', '?')} ({p.get('bpm', '?')} bpm)", "look": " / ".join(f"{a}={b}" for a, b in p.get("look", {}).items())})


def apercu(d, cfg):
    if scen(cfg) != "voiture":
        return apercu_scenario(d, cfg)
    code = r'''
import sys, cairo, numpy as np
L = float(open("duree.txt").read()); sys.argv = ["cut.py", "x.mp4", str(L)]
import cut as C, pov as P, scene as S
ts = np.linspace(1.5, L - 1.5, 8)
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S.W, S.H)
sheet = cairo.ImageSurface(cairo.FORMAT_ARGB32, 4 * 270, 2 * 480)
sc = cairo.Context(sheet)
lum = []
for i, t in enumerate(ts):
    k = sum(1 for x in P.cuts if t >= x)
    c = cairo.Context(surf); c.set_source_rgb(0, 0, 0); c.paint()
    P.SHOTS[P.SEQ[k]](c, t); S.caption(cairo.Context(surf), t); surf.flush()
    a = np.frombuffer(surf.get_data(), np.uint8).reshape(S.H, S.W, 4)[:, :, :3]
    lum.append(float(a.mean()))
    sc.save(); sc.translate((i % 4) * 270, (i // 4) * 480); sc.scale(0.25, 0.25); sc.set_source_surface(surf, 0, 0); sc.paint(); sc.restore()
sheet.write_to_png("planche.png")
print("LUM", ",".join(f"{x:.1f}" for x in lum))
'''
    out = run([sys.executable, "-c", code], cwd=d, env=env_rendu(cfg))
    lum = [float(x) for x in out.split("LUM ")[1].split()[0].split(",")]
    verifier(d, "apercu", [(min(lum) > 12, "une image est presque noire"),
                           (max(lum) < 200, "une image est presque blanche"),
                           (len(set(round(x) for x in lum)) > 3, "les images se ressemblent trop (animation figée ?)")],
             {"planche": "planche.png", "luminosite": f"{min(lum):.0f}-{max(lum):.0f}"})


def rendu(d, cfg):
    L = (d / "duree.txt").read_text().strip()
    moteur = "cut.py" if scen(cfg) == "voiture" else f"{scen(cfg)}.py"
    p = subprocess.run([sys.executable, str(MOTEUR / moteur), "video.mp4", L], cwd=d, env=env_rendu(cfg))
    if p.returncode != 0:
        raise Echec("le rendu a planté (voir les messages au-dessus)")
    rapport(d, "rendu", True, {"fichier": "video.mp4"})


def controle(d, cfg):
    v = d / "video.mp4"
    if not v.exists():
        raise Echec("video.mp4 absente : lance l'étape rendu")
    info = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration",
                           "-of", "json", str(v)]))
    vs = [s for s in info["streams"] if s["codec_type"] == "video"]
    au = [s for s in info["streams"] if s["codec_type"] == "audio"]
    dur = float(info["format"]["duration"])
    L = float((d / "duree.txt").read_text())
    vol = run(["ffmpeg", "-v", "info", "-i", str(v), "-af", "volumedetect", "-vn", "-f", "null", "-"])
    mean_db = float(vol.split("mean_volume:")[1].split("dB")[0]) if "mean_volume:" in vol else -99
    bl = run(["ffmpeg", "-v", "info", "-i", str(v), "-vf", "blackdetect=d=0.2:pix_th=0.06", "-an", "-f", "null", "-"])
    noirs = [float(x.split("black_start:")[1].split()[0]) for x in bl.splitlines() if "black_start:" in x]
    noirs_milieu = [x for x in noirs if x < L - 1.0]
    w, h = (vs[0]["width"], vs[0]["height"]) if vs else (0, 0)
    fps = eval(vs[0]["r_frame_rate"]) if vs else 0
    verifier(d, "controle", [(w == 1080 and h == 1920, f"format {w}x{h} au lieu de 1080x1920"),
                             (abs(fps - FPS) < 0.01, f"{fps} images/s au lieu de {FPS}"),
                             (abs(dur - L) < 0.2, f"durée vidéo {dur:.2f}s ≠ extrait {L:.2f}s"),
                             (bool(au), "pas de son"),
                             (mean_db > -35, f"son trop faible ({mean_db:.0f} dB)"),
                             (not noirs_milieu, f"écran noir au milieu de la vidéo à {noirs_milieu}")],
             {"format": f"{w}x{h}@{fps:.0f}", "duree": f"{dur:.1f}s", "son": f"{mean_db:.0f}dB"})
    final = d / f"{cfg['nom']}.mp4"
    shutil.copy(v, final)
    run(["ffmpeg", "-v", "error", "-y", "-i", str(v), "-an", "-c:v", "copy", str(d / f"{cfg['nom']}_sans_son.mp4")])
    # version < 3,7 Mo pour la publication automatique dans Chrome (l'outil d'import est limité à 3,8 Mo)
    ss = d / f"{cfg['nom']}_sans_son.mp4"
    du = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(ss)], capture_output=True, text=True).stdout)
    kb = int(3.5 * 8 * 1024 * 1024 / du / 1000)
    for pas in (1, 2):
        run(["ffmpeg", "-v", "error", "-y", "-i", str(ss), "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264", "-preset", "slow", "-tune", "animation",
             "-b:v", f"{kb}k", "-pass", str(pas), "-passlogfile", str(d / "x264pass"), "-an"]
            + (["-f", "mp4", "/dev/null"] if pas == 1 else ["-movflags", "+faststart", str(d / f"{cfg['nom']}_tiktok.mp4")]), cwd=d)
    print(f"\n  Vidéo prête : {final}  (+ version sans son pour mettre le son officiel sur TikTok)")


FONCTIONS = dict(analyse=analyse, decoupe=decoupe, lipsync=lipsync, plan=plan, apercu=apercu, rendu=rendu, controle=controle)


def lancer(nom, etapes, forcer):
    d = dossier(nom)
    cfg = lire(d)
    print(f"== {nom} : {cfg['artiste']} – {cfg['morceau']} | {cfg['ville']} | {cfg['ambiance']} ==")
    for e in etapes:
        if e in cfg["fait"] and not forcer:
            print(f"  [deja] {e}")
            continue
        t0 = time.time()
        FONCTIONS[e](d, cfg)
        if e not in cfg["fait"]:
            cfg["fait"].append(e)
        # une étape refaite invalide toutes celles d'après
        i = ETAPES.index(e)
        cfg["fait"] = [x for x in cfg["fait"] if ETAPES.index(x) <= i]
        ecrire(d, cfg)
        print(f"         ({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    try:
        if len(sys.argv) < 3:
            print(__doc__); sys.exit(1)
        cmd, nom = sys.argv[1], sys.argv[2]
        if cmd == "nouveau":
            nouveau(nom, sys.argv[3:])
        elif cmd == "tout":
            lancer(nom, ETAPES, False)
        elif cmd == "tiktok":  # pipeline.py tiktok <nom> <debut_en_secondes> : cale la vidéo sur l'extrait TikTok
            d = dossier(nom); cfg = lire(d)
            cfg["tiktok_debut"] = float(sys.argv[3])
            cfg["tiktok_duree"] = float(sys.argv[4]) if len(sys.argv) > 4 else 60.0
            cfg["fait"] = [x for x in cfg["fait"] if x == "analyse"]
            ecrire(d, cfg)
            lancer(nom, ETAPES, False)
        elif cmd in FONCTIONS:
            lancer(nom, [cmd], True)
        else:
            print(__doc__); sys.exit(1)
    except Echec as ex:
        print(f"\n  STOP : {ex}\n", file=sys.stderr)
        sys.exit(2)
