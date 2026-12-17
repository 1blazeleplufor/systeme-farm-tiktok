import numpy as np, librosa, subprocess, sys
from PIL import Image
FPS=30
src, d = sys.argv[1], sys.argv[2]
subprocess.run(["ffmpeg","-v","error","-y","-t","29","-i",src,"-af","afade=t=out:st=28.4:d=0.6","-ar","44100",d+"/extract.wav"],check=True)
sr=22050; hop=sr//FPS
y,_=librosa.load(d+"/extract.wav",sr=sr)
S=np.abs(librosa.stft(y,n_fft=2048,hop_length=hop)); f=librosa.fft_frequencies(sr=sr,n_fft=2048)
e=np.log1p(S[(f>250)&(f<3500)].sum(0)); env=np.clip((e-np.percentile(e,20))/(np.percentile(e,97)-np.percentile(e,20)),0,1)
b=np.log1p(S[f<150].sum(0)); b=np.clip((b-np.percentile(b,10))/(np.percentile(b,98)-np.percentile(b,10)),0,1)
bd=np.clip(np.diff(b,prepend=b[0])*4,0,1); bass=np.zeros_like(bd)
for i in range(len(bd)): bass[i]=max(bd[i],bass[i-1]*0.8 if i else 0)
tempo,bt=librosa.beat.beat_track(y=y,sr=sr); beats=librosa.frames_to_time(bt,sr=sr)
np.savez(d+"/drive.npz",env=env,bass=bass,beats=beats); print("tempo",tempo,"beats",len(beats))
