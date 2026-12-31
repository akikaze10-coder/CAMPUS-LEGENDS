import wave, numpy as np, scipy.signal as ss, json, base64, pathlib, hashlib
p=pathlib.Path('material/delivery'); o=pathlib.Path('out/assets');o.mkdir(parents=True,exist_ok=True)
sr=32000
def read(fn):
 with wave.open(str(fn)) as w:
  a=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,w.getnchannels()).astype(float)/32768
  return ss.resample_poly(a.mean(axis=1),320,441)
def sample(id):return read(p/'instrument_library/processed'/f'{id}.wav')
def filt(x,lo=42,hi=3200):
 return ss.sosfiltfilt(ss.butter(2,[lo,hi],fs=sr,btype='bandpass',output='sos'),x)
def layer(a,b,scale):
 n=max(len(a),len(b)); z=np.zeros(n);z[:len(a)]+=a;z[:len(b)]+=b*scale;return z
names={'kick':['room_kick_14','room_kick_11','room_kick_16'],'tom':['between_floor_tom_05','between_floor_tom_02','between_floor_tom_03'],'bass':['room_muted_bass_29','room_muted_bass_32','room_muted_bass_36'],'snare':['between_snare_body_11','between_snare_body_13']}
base={x:[sample(i) for i in v] for x,v in names.items()}
# Preserve first previously auditioned candidate precisely, variants from the screened bank.
files=dict(kick='A_KICK',tom='B_TOM',bass='C_BASS',snare='D_SNARE',layer='E_LAYER',body='F_BODY_AIR')
base['layer']=[layer(base['kick'][i]*.8,base['tom'][i],.55) for i in range(3)]
guit=sample('room_muted_guitar_01')
base['body']=[layer(t,guit,.16) for t in base['tom']]
meta={};bank={}
for k,rows in base.items():
 rows[0]=read(p/'candidate_sounds'/f'{files[k]}.wav')
 bank[k]={};meta[k]={}
 for typ in ['tap','release','cue','flick']:
  bank[k][typ]=[];meta[k][typ]=[]
  for i,row in enumerate(rows):
   # gentle HP to avoid subsonic saturation, keep body/attack, no oscillator or pitch shifting
   z=filt(row,40 if k in ['kick','layer','bass'] else 65,3900 if typ=='flick' else 3000 if typ=='tap' else 1900)
   if typ in ['release','cue']:
    n=round(sr*(.10 if typ=='release' else .065)); z=z[:n]
   elif k=='bass':z=z[:round(sr*.195)]
   elif len(z)>round(sr*.24):z=z[:round(sr*.24)]
   # fade to zero, slight fade-in prevents click but preserves transient.
   z=z.copy();fade=min(len(z)//3,round(sr*(.028 if typ=='tap' else .021)))
   z[:48]*=np.sin(np.linspace(0,np.pi/2,48))**2
   z[-fade:]*=np.cos(np.linspace(0,np.pi/2,fade))**2
   rms=np.sqrt(np.mean(z[:2080]**2)); z*=min(.76/max(np.max(np.abs(z)),1e-6),.23/max(rms,1e-6))
   pcm=np.clip(np.round(z*32767),-32767,32767).astype('<i2')
   fn=o/f'{k}_{typ}_{i+1}.wav'
   with wave.open(str(fn),'wb') as w:w.setparams((1,2,sr,len(z),'NONE','not compressed'));w.writeframes(pcm.tobytes())
   bank[k][typ].append(base64.b64encode(pcm.tobytes()).decode())
   meta[k][typ].append(dict(file=fn.name,source=(files[k] if i==0 else (names.get(k,['kick+tom','kick+tom','kick+tom'] if k=='layer' else ['tom+guitar']*3)[i])),length_ms=round(len(z)/sr*1000,2),peak=round(float(np.max(abs(z))),5),rms65=round(float(np.sqrt(np.mean(z[:2080]**2))),5),sha256=hashlib.sha256(fn.read_bytes()).hexdigest()))
pathlib.Path('out/bank.json').write_text(json.dumps(bank,separators=(',',':')))
pathlib.Path('out/bank-metadata.json').write_text(json.dumps(meta,indent=2))
