"""Génère docs/index.html (page du Plateau) à partir de equipe.json + état réel de projets/_planches/.
Usage : python3 plateau/build.py   (relancé à chaque mise à jour, puis git push)"""
import json, glob, os, re, shutil, html, datetime
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = json.load(open(f"{R}/plateau/equipe.json"))
os.makedirs(f"{R}/docs/planches", exist_ok=True)

def etat(d):
    p = f"{R}/projets/_planches/{d}"
    vs = sorted(glob.glob(f"{p}/v[0-9]*.png"))
    tours = len(glob.glob(f"{p}/controle_*.md"))
    final = os.path.exists(f"{p}/final.png")
    indep = os.path.exists(f"{p}/valide_independant.md")
    if final and indep: s, lab = 100, "Validée"
    elif final: s, lab = 90, "Planche prête · contrôle indépendant en cours"
    elif vs or glob.glob(f"{p}/still_*.png"): s, lab = min(85, 25 + 12 * max(len(vs), 1)), "En tours de relecture"
    elif os.path.exists(f"{p}/brief.md"): s, lab = 15, "Brief écrit"
    else: s, lab = 3, "En attente"
    img = None
    cand = [c for c in glob.glob(f"{p}/v[0-9]*.png") + glob.glob(f"{p}/final.png") if os.path.exists(c)]
    if cand:
        from PIL import Image
        src = max(cand, key=os.path.getmtime)
        im = Image.open(src).convert("RGB"); im.thumbnail((480, 640))
        im.save(f"{R}/docs/planches/{d}.jpg", quality=82); img = f"planches/{d}.jpg"
    # les PNG ne sont pas versionnés : sur un clone neuf, on garde la vignette et le numéro de version connus
    nv = max([len(vs)] + [int(m.group(1)) for f in glob.glob(f"{p}/avis_createur_*.md") if (m := re.search(r"_(\d+)\.md$", f))])
    if not img and os.path.exists(f"{R}/docs/planches/{d}.jpg"): img = f"planches/{d}.jpg"
    if nv and not (final or indep): s, lab = min(85, 25 + 12 * nv), "En tours de relecture"
    return dict(nom=d, s=s, lab=lab, tours=tours, versions=nv, img=img, final=final)

D = [etat(d) for d in E["decors"]]
musique = os.path.exists(f"{R}/projets/_planches/musique_candidats.md")
def membre(m, col):
    badge = "OPUS" if m["modele"] == "opus" else "SONNET"
    return f'''<div class="m" style="--c:{col}"><div class="av">{m["emoji"]}</div><div><b>{html.escape(m["nom"])}</b>
<span class="r">{html.escape(m["role"])}</span><i>« {html.escape(m["devise"])} »</i></div><span class="b {badge.lower()}">{badge}</span></div>'''
eq = "".join(f'''<section class="eq" style="--c:{t["couleur"]}"><h3><span class="dot"></span>{t["id"]} · {html.escape(t["nom"])}</h3>
<p class="mi">{html.escape(t["mission"])}</p><div class="g">{"".join(membre(m, t["couleur"]) for m in t["membres"])}</div></section>''' for t in E["equipes"])
dec = "".join(f'''<div class="d"><div class="im">{('<img src="'+x["img"]+'" loading="lazy">') if x["img"] else '<span>🎨</span>'}</div>
<b>{x["nom"].capitalize()}</b><div class="bar"><div style="width:{x["s"]}%"></div></div>
<small>{x["lab"]} · {x["versions"]} version(s) · {x["tours"]} tour(s) de contrôle</small></div>''' for x in D)
regles = "".join(f"<li>{html.escape(r)}</li>" for r in E["regles"])
now = datetime.datetime.now().strftime("%d/%m/%Y à %Hh%M")
P, C = E["patron"], E["chef"]
page = f'''<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E["nom"]} · 2h14</title><style>
:root{{--bg:#0b0a14;--card:#15132a;--tx:#f4f1ff;--mu:#9b97bd}}*{{box-sizing:border-box}}
body{{margin:0;background:radial-gradient(1200px 600px at 20% -10%,#2a1f5c55,transparent),var(--bg);color:var(--tx);font:16px/1.45 system-ui,sans-serif;padding:24px;max-width:1100px;margin:auto}}
h1{{font-size:44px;margin:.1em 0}}h1 span{{color:#ff5fa2}}.sl{{color:var(--mu);margin:0 0 22px}}
.boss{{display:flex;gap:14px;flex-wrap:wrap;margin-bottom:26px}}.p{{flex:1;min-width:260px;background:var(--card);border:1px solid #2a2750;border-radius:18px;padding:16px;display:flex;gap:14px}}
.p .av{{font-size:34px}}.p i,.m i{{color:var(--mu);display:block;font-size:13px}}
h2{{margin:30px 0 12px;font-size:22px}}.eq{{background:var(--card);border:1px solid #2a2750;border-top:3px solid var(--c);border-radius:18px;padding:16px;margin-bottom:14px}}
.eq h3{{margin:0;color:var(--c)}}.dot{{display:inline-block;width:10px;height:10px;border-radius:50%;background:var(--c);margin-right:8px;box-shadow:0 0 12px var(--c)}}
.mi{{color:var(--mu);margin:4px 0 12px}}.g{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:10px}}
.m{{display:flex;gap:10px;align-items:center;background:#1c1a38;border-radius:14px;padding:10px;position:relative}}
.m .av{{width:44px;height:44px;border-radius:50%;background:var(--c);display:grid;place-items:center;font-size:22px;flex:none}}
.r{{display:block;color:var(--c);font-size:13px}}.b{{position:absolute;top:8px;right:8px;font-size:10px;padding:2px 7px;border-radius:99px;font-weight:700}}
.opus{{background:#ffcf5a;color:#2b1d00}}.sonnet{{background:#2a2750;color:var(--mu)}}
.dg{{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:12px}}.d{{background:var(--card);border-radius:16px;padding:10px;border:1px solid #2a2750}}
.im{{aspect-ratio:9/12;background:#1c1a38;border-radius:10px;overflow:hidden;display:grid;place-items:center;font-size:34px;margin-bottom:8px}}.im img{{width:100%;height:100%;object-fit:cover}}
.bar{{height:6px;background:#2a2750;border-radius:9px;margin:6px 0}}.bar div{{height:100%;background:linear-gradient(90deg,#ff5fa2,#7c5cff);border-radius:9px}}small{{color:var(--mu)}}
ul{{color:var(--mu)}}footer{{color:var(--mu);margin:30px 0;font-size:13px}}</style>
<h1>Le <span>Plateau</span> 🎬</h1><p class="sl">{html.escape(E["slogan"])}</p>
<div class="boss"><div class="p"><div class="av">{P["emoji"]}</div><div><b>{P["nom"]}</b> · {P["role"]}<i>« {html.escape(P["devise"])} »</i></div></div>
<div class="p"><div class="av">{C["emoji"]}</div><div><b>{C["nom"]}</b> · {C["role"]}<i>« {html.escape(C["devise"])} »</i></div></div></div>
<h2>Les équipes</h2>{eq}
<h2>Les décors en cours</h2><div class="dg">{dec}</div>
<h2>Musique</h2><p>{"Liste de sons candidats prête : <code>projets/_planches/musique_candidats.md</code>" if musique else "L'équipe Musique cherche les sons qui claquent dès la seconde 1…"}</p>
<h2>Les règles de la maison</h2><ul>{regles}</ul>
<footer>Mis à jour le {now} · une famille, pas des employés 💜</footer></html>'''
open(f"{R}/docs/dashboard.html", "w").write(page)
ACT = {"Léo":"écrit les briefs de chaque décor","Sami":"dessine et corrige les planches","Nora":"contrôle les planches à la loupe",
 "Jade":"scrolle et note les planches comme une vraie spectatrice","Mehdi":"vérifie que les détails du lieu sonnent juste",
 "Yanis":"cherche les sons qui claquent dès la seconde 1","Sofiane":"mesure les débuts de sons","Lola":"élimine les démarrages mous",
 "Rayane":"écoute les sons candidats en boucle et dit s'il hoche la tête dès la seconde 1","Hakim":"attend que le Patron allume son PC pour préparer les brouillons TikTok","Bilal":"cherche de nouveaux décors pour l'univers 2h14","Nassim":"trie les idées de Bilal, ne garde que celles qui sentent 2h14","Maya":"attend les sons et décors validés pour écrire l'ouverture 0-2 s","Tom":"attend la validation pour caler les coupes sur le beat"}
import copy
eqs = copy.deepcopy(E["equipes"])
for t in eqs:
    for m in t["membres"]:
        m["activite"] = ACT.get(m["nom"], "au travail")
        m["etat"] = "attente" if t["id"] in ("C","E") else "actif"
# --- immeuble : 2e étage (saif.book)
def _e2():
    try: E2 = json.load(open(f"{R}/etage2/equipe.json", encoding="utf-8"))
    except Exception: return None
    A2 = {"Augustin":"orchestre le passage et choisit le travail du jour","Clémence":"écrit les analyses littéraires (très) sérieuses",
     "Hortense":"vérifie chaque figure de style et chaque date","Kenza":"note le rire en 2 secondes chrono","Diane":"veille au ton : on rit de la critique, pas des gens",
     "Gaspard":"prépare le montage, la légende et les hashtags"}
    for m in E2["membres"]: m["activite"] = A2.get(m["nom"], "au travail")
    eps = []
    for d in sorted(glob.glob(f"{R}/etage2/episodes/*/")):
        n = os.path.basename(d.rstrip("/")); f = set(os.listdir(d))
        if "pret.md" in f: lab, sc = "Prêt à montrer", 95
        elif "fiche.md" in f and "script.md" not in f: lab, sc = "Tournée", 100
        elif {"script.md","montage.md","legende.md"} <= f: lab, sc = "Script + montage + légende", 85
        elif "script.md" in f: lab, sc = "Script écrit", 55
        else: lab, sc = "En préparation", 20
        eps.append(dict(nom=n.replace("_", " · "), lab=lab, s=sc, files=sorted(f)))
    ch = []
    try:
        for l in open(f"{R}/etage2/MISSION.md", encoding="utf-8"):
            m = re.match(r"- \[( |x)\] (.+)", l.strip())
            if m: ch.append(dict(ok=m.group(1) == "x", t=re.sub(r" \(.*$", "", m.group(2))))
    except Exception: pass
    try: et = json.load(open(f"{R}/immeuble/etat.json", encoding="utf-8"))
    except Exception: et = {"rdc": "actif", "etage2": "pause"}
    return dict(nom=E2["nom"], slogan=E2["slogan"], membres=E2["membres"], episodes=eps, chantiers=ch, etat=et)
state = {"slogan": E["slogan"], "equipes": eqs, "decors": [dict(nom=x["nom"], s=x["s"], lab=x["lab"], img=x["img"]) for x in D], "todo": json.load(open(f"{R}/plateau/todo.json"))["sections"], "maj": now, "etage2": _e2()}
tpl = open(f"{R}/plateau/openspace.html").read().replace("__STATE__", json.dumps(state, ensure_ascii=False))
open(f"{R}/docs/index.html", "w").write(tpl)
print("OK docs/index.html —", [(x["nom"], x["lab"]) for x in D])
