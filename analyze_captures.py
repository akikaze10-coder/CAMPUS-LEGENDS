import numpy as np, scipy.signal as ss, subprocess, pathlib, json, csv
P=pathlib.Path('out');sr=48000
def dec(path):
 x=subprocess.run(['ffmpeg','-v','error','-i',str(path),'-vn','-ac','2','-ar',str(sr),'-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout
 return np.frombuffer(x,'<f4').reshape(-1,2).copy()
def rms(x):return np.sqrt(np.mean(x*x)+1e-12)
def db(x):return float(20*np.log10(max(x,1e-10)))
def align(x,ref):
 # Find matching natural music, use several 1-second windows and robust median. No synthetic audio.
 # ref is actual music-only browser mix or original source clip.
 a=ss.resample_poly(ref.mean(axis=1),1,12);b=ss.resample_poly(x.mean(axis=1),1,12)
 scores=[]
 for at in [2,4,6,8]:
  beg=at*4000;z=a[beg:beg+4000]
  if len(z)!=4000:continue
  cor=ss.correlate(b,z,'valid',method='fft')
  energy=ss.fftconvolve(b*b,np.ones(len(z)),'valid')
  corr=cor/np.sqrt(np.maximum(1e-10,energy*np.sum(z*z)))
  i=int(np.argmax(corr));scores.append((i-beg,float(corr[i])))
 vals=[v for v,q in scores if q>.60];off=int(np.median(vals)) if vals else int(max(scores,key=lambda t:t[1])[0]);lag=off*12
 # refine with 1 sec mid reference
 beg=4*sr;z=ref[beg:beg+sr].mean(axis=1);i=beg+lag;left=max(0,i-40);right=min(len(x),i+sr+40)
 if right-left>=sr:
  c=ss.correlate(x[left:right].mean(axis=1),z,'valid');lag=left+int(np.argmax(c))-beg
 return lag,scores
def metrics(x,ref,lag):
 a=max(0,lag);b=max(0,-lag);n=min(len(x)-a,len(ref)-b)
 if n<2*sr:return {}
 # Compare same central 7 seconds (if available). Use robust linear scale; residual is estimate, not isolated stem.
 start=max(0,2*sr-b);end=min(n,start+7*sr)
 q=x[a+start:a+end];r=ref[b+start:b+end]
 scale=float((q*r).sum()/max(1e-10,(r*r).sum()));res=q-r*scale
 filt=ss.butter(2,[180,3500],fs=sr,btype='bandpass',output='sos')
 qr=ss.sosfilt(filt,q,axis=0);rr=ss.sosfilt(filt,r*scale,axis=0);er=qr-rr
 return dict(corr=float(np.corrcoef(q.reshape(-1),r.reshape(-1))[0,1]),music_gain=scale,peak_db=db(np.max(np.abs(q))),rms_db=db(rms(q)),residual_music_db=db(rms(res)/rms(r*scale)),speaker_residual_music_db=db(rms(er)/rms(rr)),clips=int((abs(q)>.999).sum()))
source=dec('input/Between the Lines.mp3')[30*sr:42*sr]
allrows=[];aligned={}
for f in sorted(P.glob('Between_*.webm')):
 x=dec(f);lag,score=align(x,source);m=metrics(x,source,lag);print(f.name,'offset',round(lag/sr,4),'corr',score,m)
 allrows.append(dict(song='Between',style=f.stem.split('_')[1],lag=lag,align_windows=score,**m))
 # Same absolute song excerpt, 31.8–39.8s.
 st=lag+round(1.8*sr);end=st+8*sr
 if st>=0 and end<=len(x):
  aligned[f.stem.split('_')[1]]=x[st:end]
order=['music','shimmer','kick','tom','bass','snare','layer','body']
if all(k in aligned for k in order[1:]) and "--metrics-only" not in __import__("sys").argv:
 # Music-only must come from actual browser when capture is available. Do not substitute original.
 chosen=[k for k in order if k in aligned];parts=[];timings=[]
 for k in chosen:
  timings.append(dict(style=k,start_sec=len(parts)*8.6));a=aligned[k].copy();n=240
  a[:n]*=np.linspace(0,1,n)[:,None];a[-n:]*=np.linspace(1,0,n)[:,None];parts.append(np.vstack([a,np.zeros((round(.6*sr),2),dtype=np.float32)]))
 seq=np.vstack(parts).astype('<f4')
 subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(sr),'-ac','2','-i','-','-codec:a','libmp3lame','-b:a','192k',str(P/'実ゲーム音声比較_6候補.mp3')],input=seq.tobytes(),check=True)
 (P/'comparison_timing.json').write_text(json.dumps(timings,indent=2))
for name in ['17degrees','Room','Beautiful']:
 f=P/(name+'_music.webm')
 if not f.exists():continue
 ref=dec(f)
 for t in sorted(P.glob(name+'_*.webm')):
  if t==f: continue
  x=dec(t)
  # remove leading silence while retaining same cross-correlation reference
  def trim(w):
   n=len(w)//480;d=np.sqrt(np.mean(w[:n*480].reshape(n,480,2)**2,axis=(1,2)));i=np.flatnonzero(d>.014);return w[max(0,(int(i[0])-10)*480):] if len(i) else w
  q=trim(x);r=trim(ref);lag,score=align(q,r);m=metrics(q,r,lag);allrows.append(dict(song=name,style=t.stem.split('_')[1],lag=lag,align_windows=score,**m));print(name,t.name,score,m)
(P/'actual_mix_metrics.json').write_text(json.dumps(allrows,indent=2))
