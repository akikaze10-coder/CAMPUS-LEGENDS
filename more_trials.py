from test_studio import *
from scipy.io import wavfile
def go():
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=str(P/'browser/usr/lib/chromium/chromium-headless-shell'),args=['--no-sandbox','--disable-dev-shm-usage','--autoplay-policy=no-user-gesture-required','--mute-audio'])
  c,pg,errors=create(b,390,844)
  rows=[]
  for name,id,d in [('Between','story:between643',1),('17degrees','battle:17degrees',4),('Room','story:room1402',3)]:
   configure(pg,id,d)
   if name=='Between':pg.screenshot(path='out/studio-portrait-final.png')
   pg.locator('[data-live=se-single]').click();pg.wait_for_timeout(500)
   # actual music-only and 3 shortlisted styles in actual game
   for style in (['music','bass'] if name=='Between' else ['music','tom','layer','body']):
    if style!='music':pg.locator('[data-style='+style+']').click()
    record_begin(pg,False)
    pg.locator('[data-live='+('se-song' if style=='music' else 'se-auto')+']').click()
    try:pg.wait_for_function("cl1104LiveAudit.state().view==='play'",timeout=40000)
    except: print('FAIL',name,style,pg.locator('#cl1104-live').inner_text()[-900:],errors,flush=True);raise
    pg.wait_for_function("cl1104LiveAudit.state().view==='se-studio'",timeout=30000)
    st=pg.evaluate('cl1104LiveAudit.state()');ss=pg.evaluate('cl1104LiveAudit.soundStudio()')
    record_end(pg,'out/'+name+'_'+style+'.webm')
    rows.append(dict(song=name,style=style,state=st,studio=ss,errors=errors[:]))
    pathlib.Path('out/extra_results.json').write_text(json.dumps(rows,ensure_ascii=False))
    print(name,style,ss.get('lastResult',{}).get('counts'),len(ss['events']),errors,flush=True)
    pg.wait_for_function("cl1104LiveAudit.state().view==='se-studio'",timeout=5000)
   pg.locator('[data-live=se-done]').click()
  c.close();b.close()
go()
