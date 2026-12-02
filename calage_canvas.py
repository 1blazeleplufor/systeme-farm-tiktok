import sys, numpy as np, librosa
s=open(sys.argv[2]).read().replace('\n','').replace(' - ','').replace(' ','')
a=np.array([ord(c)-65 for c in s],float); W=len(a)
dur=float(sys.argv[3]) if len(sys.argv)>3 else 60.0; ts=(np.arange(W)+0.5)/W*dur
y,sr=librosa.load(f"projets/{sys.argv[1]}/chanson.mp3",sr=11025)
hop=110; n=len(y)//hop
pk=np.array([np.abs(y[max(0,i*hop-220):i*hop+220]).max() for i in range(n)]); tr=np.arange(n)*hop/sr
ok=np.arange(W)>20; p=(a[ok]-a[ok].mean())/a[ok].std(); res=[]
for off in np.arange(0,len(y)/sr-dur/3,0.01):
  r=np.interp(ts[ok]+off,tr,pk); r=(r-r.mean())/(r.std()+1e-9); res.append((float(np.mean(p*r)),round(off,2)))
res.sort(reverse=True); print(W, res[0], [x for x in res if abs(x[1]-res[0][1])>3][:1])
