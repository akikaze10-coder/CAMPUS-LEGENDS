from test_studio import *
def go():
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=str(P/'browser/usr/lib/chromium/chromium-headless-shell'),args=['--no-sandbox','--disable-dev-shm-usage','--autoplay-policy=no-user-gesture-required','--mute-audio'])
  c,pg,errors=create(b,390,844)
  pg.goto(url+'index.html',wait_until='domcontentloaded',timeout=90000);pg.wait_for_function('window.cl1104LiveAudit && window.cl52BootReady',timeout=90000)
  if pg.locator('#cl52-update-action:visible').count():
   try:pg.locator('#cl52-update-action:visible').click(force=True,timeout=700)
   except:pass
  if pg.locator('.cl766-welcome[open] button[aria-label="チュートリアルを閉じる"]').count():pg.locator('.cl766-welcome[open] button[aria-label="チュートリアルを閉じる"]').click()
  pg.evaluate("cl756Unlock('story:between643');cl1104LiveAudit.open()") # fixture only; never deploy unlock.
  pg.locator('[data-live=select][data-id="story:between643"]').click()
  pg.locator('[data-live=se-studio]').first.click();pg.locator('[data-style=tom]').click()
  old=pg.evaluate('cl1104LiveAudit.state().records');coins=pg.evaluate('s.coins')
  pg.locator('[data-live=se-auto]').click();pg.wait_for_function("cl1104LiveAudit.state().view==='play'",timeout=40000)
  pg.wait_for_function("cl1104LiveAudit.state().clock>cl1104LiveAudit.soundStudio().end-.3",timeout=25000)
  state=pg.evaluate('cl1104LiveAudit.state()');events=pg.evaluate('cl1104LiveAudit.soundStudio()')['events']
  pg.wait_for_function("cl1104LiveAudit.state().view==='se-studio'",timeout=5000)
  assert pg.evaluate('cl1104LiveAudit.state().records')==old and pg.evaluate('s.coins')==coins
  pg.locator('[data-live=se-done]').click()
  pg.locator('[data-live=start]').click();pg.wait_for_function("cl1104LiveAudit.state().view==='play'",timeout=40000)
  pg.wait_for_timeout(4000);pg.locator('[data-live=pause]').click()
  before=pg.evaluate('cl1104LiveAudit.state()')
  pg.screenshot(path='out/pause-final.png')
  pg.locator('[data-live=se-studio]').click();pg.locator('[data-style=body]').click();pg.locator('[data-live=se-single]').click();pg.locator('[data-live=se-done]').click()
  after=pg.evaluate('cl1104LiveAudit.state()');assert before['clock']==after['clock'] and before['counts']==after['counts']
  pg.locator('[data-live=resume]').click();pg.wait_for_function("cl1104LiveAudit.state().view==='play'")
  pg.wait_for_timeout(2000);post=pg.evaluate('cl1104LiveAudit.state()');assert post['clock']>=before['clock']
  data=dict(actualPublicMode=True,auto=state,events=events,recordUnchanged=True,coinsUnchanged=True,pauseBefore=before,pauseAfter=after,resumed=post,errors=errors)
  print(state['counts'],len(events),before['clock'],after['clock'],post['clock'],errors,flush=True)
  pathlib.Path('out/public-test.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
  pg.evaluate('cl1104LiveAudit.close()');c.close();b.close()
go()
