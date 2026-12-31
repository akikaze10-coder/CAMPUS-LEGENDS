from playwright.sync_api import sync_playwright
import http.server,threading,functools,pathlib,json,time,base64,sys
P=pathlib.Path('.').resolve();dir=P/'work/game'
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
 def handle(self):
  try: super().handle()
  except (ConnectionError,BrokenPipeError):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(dir)));threading.Thread(target=server.serve_forever,daemon=True).start();url='http://127.0.0.1:'+str(server.server_port)+'/'
sources={'story:between643':'Between the Lines.mp3','battle:17degrees':'17.2℃.mp3','story:room1402':'The Room Exhales.mp3','battle:beautiful-ending':'きれいな結末を探して.mp3'}
styles=['shimmer','kick','tom','bass','snare','layer','body']
def create(b,width=844,height=390):
 c=b.new_context(viewport={'width':width,'height':height},device_scale_factor=1,has_touch=True,is_mobile=True,service_workers='block')
 pg=c.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));fm={}
 def route(r):
  f=r.request.url.split('?')[0].removeprefix(url)
  if f in fm:r.fulfill(path=str(P/'input'/fm[f]),content_type='audio/mpeg')
  elif f.startswith('bgm/'):r.abort()
  elif r.request.url.startswith(url):r.continue_()
  else:r.abort()
 pg.route('**/*',route)
 pg.add_init_script("""localStorage.setItem('campus-legends-live-v1',JSON.stringify({orientation:'auto',sizeMode:'game',volume:78,se:90,records:{preserved:{score:500000,plays:2}},soundStyle:'shimmer'}));
 // Passive tee of actual LIVE mixer output (post compressor/output gain).
 window.__audioTaps=[];const con=AudioNode.prototype.connect;
 AudioNode.prototype.connect=function(dest,...args){const ret=con.call(this,dest,...args);
  if(dest===this.context.destination&&this instanceof GainNode&&Math.abs(this.gain.value-.78)<1e-4){
   const stream=this.context.createMediaStreamDestination();con.call(this,stream);window.__audioTaps.push({ctx:this.context,stream});
  }return ret;};
 """)
 pg.goto(url+'index.html?liveLab=1',wait_until='domcontentloaded',timeout=90000);pg.wait_for_function('window.cl1104LiveLab && window.cl52BootReady',timeout=90000)
 if pg.locator('#cl52-update-action:visible').count():
  try:pg.locator('#cl52-update-action:visible').click(force=True,timeout=700)
  except:pass
 if pg.locator('.cl766-welcome[open] button[aria-label="チュートリアルを閉じる"]').count():pg.locator('.cl766-welcome[open] button[aria-label="チュートリアルを閉じる"]').click()
 tracks=pg.evaluate('cl1104LiveAudit.tracks()')
 print('tracks',len(tracks),flush=True)
 fm.update({x['file']:sources[x['id']] for x in tracks if x['id'] in sources})
 print('source map',fm,flush=True)
 return c,pg,errors
def configure(pg,id,d,start=0):
 pg.evaluate('(p)=>cl1104LiveLab.configure(p)',dict(trackId=id,sizeMode='game',start=start,end=start+24,difficulty=d,auto=True))
 pg.locator('[data-live=se-studio]').first.click()
 pg.wait_for_function("cl1104LiveAudit.state().view==='se-studio'")
 print('studio',pg.evaluate('cl1104LiveAudit.soundStudio()'),flush=True)
def record_begin(pg,video=False):
 pg.wait_for_function("window.__audioTaps.length>0"+(" && document.querySelector('#cl1104-live canvas')" if video else ""))
 pg.evaluate("""(video)=>{const a=__audioTaps.at(-1),tracks=a.stream.stream.getAudioTracks();if(video)tracks.push(...document.querySelector('#cl1104-live canvas').captureStream(30).getVideoTracks());const stream=new MediaStream(tracks);
 const rec=new MediaRecorder(stream,{mimeType:video?'video/webm;codecs=vp8,opus':'audio/webm;codecs=opus',audioBitsPerSecond:128000,videoBitsPerSecond:1300000});window.__rec={rec,parts:[],done:false};rec.ondataavailable=e=>__rec.parts.push(e.data);rec.onstop=()=>__rec.done=true;rec.start(250);}""",video)
def record_end(pg,path):
 data=pg.evaluate("""async()=>{const r=__rec;r.rec.stop();while(!r.done)await new Promise(q=>setTimeout(q,20));const b=new Blob(r.parts);return await new Promise(q=>{const fr=new FileReader();fr.onload=()=>q(fr.result.split(',')[1]);fr.readAsDataURL(b);});}""")
 pathlib.Path(path).write_bytes(base64.b64decode(data))
def main():
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=str(P/'browser/usr/lib/chromium/chromium-headless-shell'),args=['--no-sandbox','--disable-dev-shm-usage','--autoplay-policy=no-user-gesture-required','--mute-audio'])
  c,pg,errors=create(b)
  configure(pg,'story:between643',1,30)
  pg.screenshot(path='out/studio-landscape.png')
  # Check actual tap and rapid buttons and all six choices.
  pg.locator('[data-style=tom]').click();pg.locator('[data-live=se-single]').click();pg.wait_for_timeout(200)
  print('single',pg.evaluate('cl1104LiveAudit.state()')['feedbackVoices'],flush=True)
  pg.locator('[data-live=se-rapid]').click();pg.wait_for_timeout(300)
  pg.locator('[data-live=se-revert]').click();assert pg.evaluate('cl1104LiveAudit.state().soundStyle')=='shimmer'
  results=[]
  for style in styles:
   pg.locator('[data-style='+style+']').click()
   pg.locator('[data-live=se-auto]').click()
   try:pg.wait_for_function("cl1104LiveAudit.state().view==='play'",timeout=40000)
   except Exception:
    print('FAIL',pg.locator('#cl1104-live').inner_text()[-1500:],errors,flush=True);raise
   record_begin(pg,style in ['tom','layer','body'])
   pg.wait_for_function("cl1104LiveAudit.state().clock>cl1104LiveAudit.soundStudio().end-.3",timeout=25000)
   st=pg.evaluate('cl1104LiveAudit.state()');ev=pg.evaluate('cl1104LiveAudit.soundStudio()')['events']
   record_end(pg,'out/Between_'+style+'.webm')
   results.append(dict(style=style,state=st,events=ev,errors=errors[:]))
   print(style,st['counts'],len(ev),errors,flush=True)
   pg.wait_for_function("cl1104LiveAudit.state().view==='se-studio'",timeout=5000)
   pathlib.Path('out/actual_results.json').write_text(json.dumps(results,ensure_ascii=False))
  # actual pause: start normal lab, then pause, change style trial, return, resume same state
  pg.locator('[data-live=se-done]').click();pg.locator('[data-live=start]').click();pg.wait_for_function("cl1104LiveAudit.state().view==='play'",timeout=40000)
  pg.wait_for_timeout(3500);pg.locator('[data-live=pause]').click()
  before=pg.evaluate('cl1104LiveAudit.state()');pg.locator('[data-live=se-studio]').click();pg.locator('[data-style=layer]').click();pg.locator('[data-live=se-auto]').click()
  pg.wait_for_function("cl1104LiveAudit.state().view==='play'",timeout=40000);pg.wait_for_timeout(1300);pg.locator('[data-live=pause]').click();pg.wait_for_function("cl1104LiveAudit.state().view==='se-studio'")
  pg.locator('[data-live=se-done]').click();after=pg.evaluate('cl1104LiveAudit.state()')
  print('pause before/after',before['clock'],after['clock'],before['counts'],after['counts'],flush=True)
  assert before['clock']==after['clock'] and before['counts']==after['counts'] and before['score']==after['score']
  pg.locator('[data-live=resume]').click();pg.wait_for_function("cl1104LiveAudit.state().view==='play'");pg.wait_for_timeout(2500)
  print('resumed',pg.evaluate('cl1104LiveAudit.state()')['clock'],flush=True)
  pg.evaluate('cl1104LiveAudit.close()');c.close()
  c,pg,errors=create(b,390,844);configure(pg,'story:between643',1,30);pg.screenshot(path='out/studio-portrait.png');pg.locator('[data-style=body]').click();pg.locator('[data-live=se-done]').click()
  print('portrait',pg.evaluate('cl1104LiveAudit.state().soundStyle'),errors,flush=True)
  assert pg.evaluate('cl1104LiveAudit.state().soundStyle')=='body';c.close();b.close()
if __name__=='__main__':main()
