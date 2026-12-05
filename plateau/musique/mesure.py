import subprocess, numpy as np, sys, os, json
SR=22050
def load(p):
    raw=subprocess.run(['ffmpeg','-v','quiet','-i',p,'-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.int16).astype(np.float32)/32768
def analyse(p):
    x=load(p); dur=len(x)/SR
    hop=int(SR*0.05); n=len(x)//hop
    rms=np.sqrt((x[:n*hop].reshape(n,hop)**2).mean(1)+1e-12); db=20*np.log10(rms)
    ref=np.percentile(db,90)
    # silence de début
    s0=next((i for i,v in enumerate(db) if v>ref-30),0)*0.05
    # attaques : saut d'énergie entre 1 s avant et 2 s après
    cand=[]
    for i in range(20,n-40):
        avant=max(db[i-20:i].mean(),ref-20); apres=db[i:i+40].mean(); pic=db[i:i+4].max()-max(db[i-4:i].mean(),ref-20)
        score=(apres-avant)*0.6+pic*0.4+(apres-ref)*0.5
        cand.append((score,i*0.05,apres-ref,apres-avant))
    cand.sort(reverse=True); top=[]
    for c in cand:
        if all(abs(c[1]-t[1])>8 for t in top): top.append(c)
        if len(top)==3: break
    # début brut (seconde 0 à 2 si on prend le son depuis le début)
    d02=db[int(s0/0.05):int(s0/0.05)+40].mean()-ref
    return dict(son=os.path.basename(p)[:-4],duree=round(float(dur)),silence_debut=round(float(s0),2),
        energie_debut_0_2s=round(float(d02),1),
        accroches=[dict(seconde=round(float(t[1]),1),energie=round(float(t[2]),1),saut=round(float(t[3]),1),score=round(float(t[0]),1)) for t in top])
out=[analyse(p) for p in sys.argv[1:]]
print(json.dumps(out,ensure_ascii=False,indent=1))
