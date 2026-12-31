from pathlib import Path
import json,re
p=Path('work/game/index.html');s=Path('work/old.html').read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:90],s.count(a))
 s=s.replace(a,b,1)
# bank and style names before prefs
rep("const KEY='campus-legends-live-v1',", """const live72Styles=Object.freeze([
 ['shimmer','SHIMMER','きらめく鈴・シンバル（従来の標準）'],['crystal','GROOVE','従来の実録ベース'],['arcade','DEEP','低いベースの重心'],['dry','TIGHT','弦のアタックと短い余韻'],
 ['kick','A KICK','キックの深い一打'],['tom','B TOM','丸いタムの胴鳴り'],['bass','C BASS','ミュートベースの弾力（音程あり）'],['snare','D SNARE','スネアの厚い胴鳴り'],['layer','E KICK＋TOM','キックとタムの厚み'],['body','F TOM＋GUITAR','タムに実ギターの輪郭']]);
const live72StyleKeys=live72Styles.map(x=>x[0]),live72Name=(k)=>live72Styles.find(x=>x[0]===k)?.[1]||'SHIMMER',live72Desc=(k)=>live72Styles.find(x=>x[0]===k)?.[2]||'';
const live72Real=k=>live72StyleKeys.indexOf(k)>=4;
const KEY='campus-legends-live-v1',""")
rep('["shimmer","crystal","arcade","dry"].includes(x.soundStyle)','live72StyleKeys.includes(x.soundStyle)')
# actual existing bank path. Separate from legacy; no oscillator.
rep('function feedbackBuffer(kind,variant=0,rapid=false,midi=33){',"""// LIVE72: real stem recordings, cropped and gently filtered offline. No synthesized layers.
const live72Bank="""+Path('out/bank.json').read_text()+""";
const live72Cache=new WeakMap(),live72EnergyCache=new WeakMap();
const live72Kinds=new Set(['tap','wide','accent','great','good','chord','hold','holdEnd','slideStart','slide','flick','sustain','trace']);
const live72Group=k=>k==='sustain'||k==='trace'?'cue':k==='holdEnd'||k==='slide'?'release':k==='flick'?'flick':'tap';
function live72Buffer(kind,variant=0){
 const style=prefs.soundStyle,group=live72Group(kind),rows=live72Bank[style][group],v=variant%rows.length,key=style+':'+group+':'+v;
 let map=live72Cache.get(ctx);if(!map){map=new Map();live72Cache.set(ctx,map);}
 if(map.has(key))return map.get(key);
 const bytes=atob(rows[v]),b=ctx.createBuffer(1,bytes.length/2,32000),z=b.getChannelData(0);
 for(let i=0;i<z.length;i++)z[i]=((bytes.charCodeAt(2*i)|(bytes.charCodeAt(2*i+1)<<8))<<16>>16)/32768;
 map.set(key,b);return b;
}
function live72Energy(b){
 if(live72EnergyCache.has(b))return live72EnergyCache.get(b);
 const z=b.getChannelData(0);let e=0;for(const x of z)e+=x*x;
 const v=Math.sqrt(e/Math.max(1,b.sampleRate*.13));live72EnergyCache.set(b,v);return v;
}
function live72Gain(kind,amount,b,sample,local,band,sampleBand,active,density){
 const cue=kind==='sustain'||kind==='trace',release=kind==='holdEnd'||kind==='slide',
 // Low/mid body first; speaker-band target cannot override an energy ceiling.
 ratio=cue?.115:release?.29:kind==='chord'?.52:kind==='flick'?.47:kind==='hold'||kind==='slideStart'?.46:.43,
 ref=clamp(local,.035,.23),mid=clamp(band,.012,.15),
 attack=clamp(ref*ratio,.008,.092)/Math.max(.025,sample),
 audible=clamp(mid*ratio,.003,.052)/Math.max(.012,sampleBand),
 capEnergy=ref*(cue?.16:release?.34:kind==='chord'?.55:.47)/Math.max(.025,live72Energy(b)),
 cap=cue?.40:.90,level=Math.pow(clamp(prefs.se/100,0,1),.82)*clamp(amount,0,1.25);
 // Density/overlap reduce tails and protect musical attacks, not by random pitch.
 return Math.min(cap,capEnergy,clamp(.72*attack+.28*audible,attack*.65,attack*1.25))*level*density/Math.sqrt(1+.24*Math.max(0,active-.75));
}
function feedbackBuffer(kind,variant=0,rapid=false,midi=33){
 if(live72Real(prefs.soundStyle)&&live72Kinds.has(kind))return live72Buffer(kind,variant);
 if(live72Real(prefs.soundStyle))return live45ShimmerBuffer(kind,variant,false);""")
rep("const foleyVariants=k=>live47IsCue(k)?2:","const foleyVariants=k=>live72Real(prefs.soundStyle)?(live72Kinds.has(k)?live72Bank[prefs.soundStyle][live72Group(k)].length:(live45ShimmerBank[k]?.length||2)):live47IsCue(k)?2:")
rep("if(bank&&prefs.soundStyle!=='shimmer'){","if(bank&&prefs.soundStyle!=='shimmer'&&!live72Real(prefs.soundStyle)){")
rep("if(bank)for(const kind of (prefs.soundStyle==='shimmer'?","if(bank)for(const kind of (prefs.soundStyle==='shimmer'||live72Real(prefs.soundStyle)?")
rep("feedbackVoices.size>=(prefs.soundStyle==='shimmer'?24:10)","feedbackVoices.size>=(prefs.soundStyle==='shimmer'||live72Real(prefs.soundStyle)?24:10)")
rep("g.gain.value=live47IsCue(kind)?","g.gain.value=live72Real(prefs.soundStyle)&&live72Kinds.has(kind)?live72Gain(kind,amount,src.buffer,sample,local,band,sampleBand,active,density):live47IsCue(kind)?")
# New styles share legacy SHIMMER cues/miss etc gain rather than default other bank.
rep("prefs.soundStyle==='shimmer'?live45ShimmerGain(kind,amount,sample,local,active,rapid,musicBright,sampleBright):","(prefs.soundStyle==='shimmer'||live72Real(prefs.soundStyle))?live45ShimmerGain(kind,amount,sample,local,active,rapid,musicBright,sampleBright):")
rep("const musicBright=prefs.soundStyle==='shimmer'||live47IsCue(kind)?","const musicBright=prefs.soundStyle==='shimmer'||live72Real(prefs.soundStyle)||live47IsCue(kind)?")
rep("sampleBright=prefs.soundStyle==='shimmer'||live47IsCue(kind)?","sampleBright=prefs.soundStyle==='shimmer'||live72Real(prefs.soundStyle)||live47IsCue(kind)?")
rep("if(priority>=2&&feedbackVoices.size>=4){\n if(prefs.soundStyle==='shimmer'){","if(priority>=2&&feedbackVoices.size>=4){\n if(prefs.soundStyle==='shimmer'||live72Real(prefs.soundStyle)){")
rep("bass:prefs.soundStyle!=='shimmer'&&live25BassKinds.has(kind)?bassPitch:null","bass:prefs.soundStyle!=='shimmer'&&!live72Real(prefs.soundStyle)&&live25BassKinds.has(kind)?bassPitch:null")
# New style round robin sequence independent of cues. Deterministic reset per compare.
rep("src.buffer=feedbackBuffer(kind,strikeSequence++%foleyVariants(kind),rapid,bassPitch);","src.buffer=feedbackBuffer(kind,(live72Real(prefs.soundStyle)&&live72Kinds.has(kind)?live72Strike++:strikeSequence++)%foleyVariants(kind),rapid,bassPitch);")
rep("let strikeSequence=0;","let strikeSequence=0,live72Strike=0;")
# UI and audition state. Actual normal prepare()/judge()/frame() used; restore paused session exactly.
i=s.index('function soundStyleMarkup()');j=s.index('function live43SkinMarkup()',i)
s=s[:i]+"""function soundStyleMarkup(){return '<small>打鍵音スタイル / 試聴</small><div class="lv72-styles">'+live72Styles.map(([k,l])=>button('se-style',esc(l),'data-style="'+k+'" aria-pressed="'+(prefs.soundStyle===k)+'"')).join('')+'</div><p>'+esc(live72Desc(prefs.soundStyle))+'</p>';}
let live72Studio=null,live72Trial=null,live72RapidTimer=0;
function live72StopRapid(){clearInterval(live72RapidTimer);live72RapidTimer=0;}
function live72OpenStudio(){
 if(!['select','pause','settings'].includes(view)||live72Trial)return;
 const origin=view==='pause'?'pause':view==='settings'?'settings':'select',track=origin==='pause'?run?.id:selected,
 p=gameSizeBank[track],useGame=origin==='pause'?run?.gs:gsWanted(track);
 const duration=origin==='pause'?buffer?.duration:(useGame?p?.duration:vocalDuration(track));
 const sections=useGame?p?.sections:vocalBank[track]?.sections;
 const highlight=sections?.find(x=>['crest','drive','lift','finale','chorus'].includes(x[2])&&x[1]-x[0]>6)?.[0]||Math.min(30,Math.max(0,(duration||120)*.3));
 const start=clamp(origin==='pause'?(run?.pausedAt||0):highlight,0,Math.max(0,(duration||120)-12.3));
 live72Studio={origin,track,start,end:start+12,allowed:origin==='pause'?!run?.lesson:allowed(track),initial:{soundStyle:prefs.soundStyle,volume:prefs.volume,se:prefs.se},status:''};
 live13AutoStop();stopPreview(false);stopFeedback();live72RenderStudio();
}
function live72RenderStudio(){
 if(!root||!live72Studio)return;
 view='se-studio';liveMenuSync();const st=live72Studio,old=root.querySelector('.lv72-scroll')?.scrollTop||0;
 root.innerHTML=`<main class="lv-shell lv-action-shell lv72-shell">${header('SOUND STUDIO')}<section class="lv72-scroll lv-action-scroll" aria-label="効果音比較">
 <div class="lv72-current"><span>現在の打鍵音</span><strong>${esc(live72Name(prefs.soundStyle))}</strong><p>${esc(live72Desc(prefs.soundStyle))}</p></div>
 <div class="lv72-pick" role="group" aria-label="打鍵音を選ぶ">${live72Styles.map(([k,l,d])=>button('se-style',`<b>${esc(l)}</b><small>${esc(d)}</small>`,'data-style="'+k+'" aria-pressed="'+(prefs.soundStyle===k)+'"')).join('')}</div>
 <div class="lv72-volume">${[['volume','楽曲'],['se','打鍵SE']].map(([k,l])=>`<label>${l} <output data-lv-val="${k}">${prefs[k]}</output><input type="range" data-lv-pref="${k}" min="0" max="100" step="5" value="${prefs[k]}"></label>`).join('')}</div>
 <div class="lv72-tests">${button('se-single','単発')}${button('se-rapid','連打')}${button('se-song','曲のみ 12秒',st.allowed?'':'disabled')}${button('se-auto','実譜面 AUTO 12秒',st.allowed?'class="lv-primary"':'disabled')}</div>
 <p class="lv72-info">${esc(byId.get(st.track)?.title||'練習')} · ${levels[st.origin==='pause'?run?.diff??diff:diff]} · ${gsTime(st.start)}〜${gsTime(st.end)}　同じ区間で比較します。AUTO試聴は記録・報酬なし。</p><p class="lv72-info" role="status">${esc(st.status||'')}</p>
 </section><nav class="lv-action-dock lv72-actions">${button('se-revert','変更前に戻す')}${button('se-done',st.origin==='pause'?'保存して中断画面へ':'保存して戻る','class="lv-primary"')}${st.origin==='pause'?button('se-resume','保存して演奏再開','class="lv-primary"'):''}</nav></main>`;
 liveApplyOrientation(false);root.querySelector('.lv72-scroll').scrollTop=old;
}
async function live72Single(rapid=false){
 if(view!=='se-studio'||!root)return;live72StopRapid();stopFeedback();const token=feedbackToken;
 try{const C=window.AudioContext||window.webkitAudioContext;if(!ctx||ctx.state==='closed')ctx=new C();await ctx.resume();
 if(token!==feedbackToken||view!=='se-studio')return;feedbackAudition=true;liveMenuSync();let n=0;playFeedback('tap');
 if(rapid)live72RapidTimer=setInterval(()=>{if(view!=='se-studio'||token!==feedbackToken||++n>=8){live72StopRapid();return;}playFeedback('tap');},125);
 }catch(e){if(live72Studio){live72Studio.status='試聴できませんでした。もう一度お試しください。';live72RenderStudio();}}
}
function live72Done(resuming=false){
 if(!live72Studio)return;const origin=live72Studio.origin;live72Studio=null;live72StopRapid();stopFeedback();store();
 if(origin==='pause'){showPause();if(resuming)resume();}else if(origin==='settings')settings();else showSelect();
}
function live72StartTrial(musicOnly=false){
 if(view!=='se-studio'||!live72Studio?.allowed||live72Trial)return;
 live72StopRapid();stopFeedback();const st=live72Studio;
 // The paused run is retained by reference (including judge, score and held notes).
 live72Trial={start:st.start,end:st.end,musicOnly,backup:{run,buffer,analysis,gsOriginal,chartCache,loadedId,gsLoadedSource,selected,diff,gsLabMode,labRange,labAuto,labRate},volume:prefs.volume,se:prefs.se};
 if(st.origin==='pause'){selected=run.id;diff=run.diff;}
 live72Strike=0;strikeSequence=0;prepare();
}
function live72ReturnStudio(reason='比較が終了しました。'){
 const trial=live72Trial;if(!trial)return;if(live72Studio&&run?.seTrial)live72Studio.lastResult={counts:run.counts.slice(),points:run.points,events:run.live10Events?.slice()||[],style:prefs.soundStyle,musicOnly:trial.musicOnly};halt();const b=trial.backup;
 // When there is no suspended play, reuse this verified decoded original for another A/B test.
 if(live72Studio?.origin!=='pause'&&buffer&&analysis&&chartCache&&loadedId===live72Studio?.track)Object.assign(b,{buffer,analysis,gsOriginal:null,chartCache,loadedId,gsLoadedSource});
 ({run,buffer,analysis,gsOriginal,chartCache,loadedId,gsLoadedSource,selected,diff,gsLabMode,labRange,labAuto,labRate}=b);
 live72Trial=null;if(live72Studio){live72Studio.status=reason;live72RenderStudio();}
}
"""+s[j:]
# selection quick entry uses current style, no new dock row.
rep("<small data-lv-select-audio></small></div>","<small data-lv-select-audio></small>${button('se-studio','SE · '+esc(live72Name(prefs.soundStyle)),'class=\"lv-secondary lv72-short\"')}</div>")
# pause entry in header, always visible; maintain docks.
rep("${header('LIVE PAUSE')}<section","${header('LIVE PAUSE')}<div class=\"lv72-pauseshort\">${button('se-studio','打鍵音 · '+esc(live72Name(prefs.soundStyle)),'class=\"lv-secondary\"')}</div><section")
rep("<p>打鍵音が楽曲に埋もれないように、低域の倍音と音量バランスを調整。3種類から好みで選択。音量0は消音。</p>","<p>10種類から選択。実楽器6候補を追加。音量0は消音。</p>${button('se-studio','実譜面で効果音を比較','class=\"lv-secondary\"')}")
# click switch
rep("case'se-style':if(view==='settings' &&['shimmer','crystal','arcade','dry'].includes(b.dataset.style)){prefs.soundStyle=b.dataset.style;store();const top=root.scrollTop;settings();root.scrollTop=top;root.querySelector('[data-style='+prefs.soundStyle+']')?.focus({preventScroll:true});previewFeedback('tap');}break;", """case'se-studio':live72OpenStudio();break;case'se-single':live72Single();break;case'se-rapid':live72Single(true);break;case'se-auto':live72StartTrial(false);break;case'se-song':live72StartTrial(true);break;case'se-revert':if(live72Studio){Object.assign(prefs,live72Studio.initial);store();live72StopRapid();stopFeedback();live72RenderStudio();}break;case'se-done':live72Done();break;case'se-resume':live72Done(true);break;case'se-style':if(['settings','se-studio'].includes(view)&&live72StyleKeys.includes(b.dataset.style)){prefs.soundStyle=b.dataset.style;store();if(view==='se-studio'){live72StopRapid();stopFeedback();live72RenderStudio();root.querySelector('[data-style='+prefs.soundStyle+']')?.focus({preventScroll:true});}else{const top=root.scrollTop;settings();root.scrollTop=top;root.querySelector('[data-style='+prefs.soundStyle+']')?.focus({preventScroll:true});previewFeedback('tap');}}break;""")
rep("case'back':showSelect();break;","case'back':if(live72Trial)live72ReturnStudio('比較を中止しました。');else showSelect();break;")
rep("if(view==='play')pause();else if(view==='pause')resume();else close();","if(live72Trial)live72ReturnStudio('比較を中止しました。');else if(view==='se-studio')live72Done();else if(view==='play')pause();else if(view==='pause')resume();else close();")
rep("function close(){liveExitOrientation();","function close(){live72StopRapid();live72Studio=null;live72Trial=null;liveExitOrientation();")
rep("function pause(){if(view!=='play'||!run)return;","function pause(){if(live72Trial){live72ReturnStudio('比較を中止しました。');return;}if(view!=='play'||!run)return;")
rep("function finish(completed=false){if(!run||run.done)return;","function finish(completed=false){if(live72Trial){live72ReturnStudio();return;}if(!run||run.done)return;")
rep("function playFeedback(kind,amount=1){if(!ctx","function playFeedback(kind,amount=1){if(live72Trial?.musicOnly)return;if(!ctx")
# Actual autoplay trial and exact range. Existing lab test range is untouched outside trial.
rep("const notes=live2Lab&&labRange?all.filter(n=>n.t>=labRange[0]&&n.t<labRange[1]&&(n.end??n.t)<=labRange[1]):all;if(notes.length<5)","const range=live72Trial?[live72Trial.start,Math.min(live72Trial.end,buffer.duration-.05)]:live2Lab?labRange:null;const notes=range?all.filter(n=>n.t>=range[0]&&n.t<range[1]&&(n.end??n.t)<=range[1]):all;if(notes.length<(live72Trial?1:5))")
rep("duration:buffer.duration,lab:live2Lab,rate:live2Lab?labRate:1,notes,","duration:buffer.duration,lab:live2Lab||!!live72Trial,seTrial:!!live72Trial,rate:live72Trial?1:live2Lab?labRate:1,notes,")
rep("startRun(live2Lab&&labRange?labRange[0]:0,1.8);","startRun(live72Trial?live72Trial.start:live2Lab&&labRange?labRange[0]:0,live72Trial?.65:1.8);")
# clarify ternary syntax .65 (not optional chain)
s=s.replace("live72Trial?.65:1.8","live72Trial ? .65 : 1.8")
rep("lastError=e?.message||'音源を準備できません。';showSelect();","lastError=e?.message||'音源を準備できません。';if(live72Trial)live72ReturnStudio(lastError);else showSelect();")
rep("if(run.lab&&labAuto){if(run.v2)","if(run.seTrial||run.lab&&labAuto){if(run.v2)")
rep("if(run.lab&&labRange&&t>=labRange[1]+.3)","if(run.seTrial&&live72Trial&&t>=Math.min(live72Trial.end,buffer.duration-.05)){live72ReturnStudio();return;}if(!run.seTrial&&run.lab&&labRange&&t>=labRange[1]+.3)")
rep("if(t>buffer.duration+Math.max(.38,prefs.offset/1000+.38)){finish(true);return;}","if(t>buffer.duration+Math.max(.38,prefs.offset/1000+.38)){if(live72Trial)live72ReturnStudio();else finish(true);return;}")
rep("if(document.hidden){view='pause';showPause();return;}startRun(","if(document.hidden){if(live72Trial)live72ReturnStudio('画面を離れたため比較を中止しました。');else{view='pause';showPause();}return;}startRun(")
# display stop label
rep('aria-label="一時停止">Ⅱ</button></div>`','aria-label="${run.seTrial?\'比較を中止\':\'一時停止\'}">${run.seTrial?\'■\':\'Ⅱ\'}</button></div>`')
# do not allow manual input interfering during AUTO playback (pause still works)
for a,b in [("function tap(e){","function tap(e){if(run?.seTrial)return;"),("function move(e){","function move(e){if(run?.seTrial)return;"),("function release(e){","function release(e){if(run?.seTrial)return;")]:
 # unique within live closure only
 pos=s.find(a,s.index("const KEY='campus-legends-live-v1'"))
 if pos>=0:s=s[:pos]+s[pos:].replace(a,b,1)
rep("if(!root||view!=='play')return;const k='sdfjkl'","if(!root||view!=='play'||run?.seTrial)return;const k='sdfjkl'")
# stop background trial even loading; prevent menu BGM while studio
rep("if(document.hidden&&root){if(view==='play')pause();","if(document.hidden&&root){if(live72Trial)live72ReturnStudio('画面を離れたため比較を中止しました。');else if(view==='play')pause();")
# add test state to local dev audit, never change real prefs
rep("window.cl1104LiveAudit={sourceProfiles:","window.cl1104LiveAudit={soundStudio:()=>({active:!!live72Studio,trial:!!live72Trial,events:run?.seTrial?run.live10Events?.slice()||[]:live72Studio?.lastResult?.events||run?.live10Events?.slice()||[],lastResult:live72Studio?.lastResult||null,start:live72Studio?.start,end:live72Studio?.end,paused:run?.pausedAt}),sourceProfiles:")
# version
s=s.replace('0.1447.0','0.1448.0')
s+="""\n<style id="cl1448-live-real-instrument">
#cl1104-live .lv72-shell{min-height:0}
#cl1104-live .lv72-scroll{min-height:0;display:grid;gap:8px;align-content:start;padding:6px 4px 8px}
#cl1104-live .lv72-current{order:0}#cl1104-live .lv72-tests{order:1}#cl1104-live .lv72-pick{order:2}#cl1104-live .lv72-volume{order:3}#cl1104-live .lv72-info{order:4}
#cl1104-live .lv72-current{padding:8px 12px;border-left:3px solid #9ce8de;background:#23354b;display:grid;grid-template-columns:1fr auto;align-items:center;gap:4px 8px}
#cl1104-live .lv72-current span,#cl1104-live .lv72-info{font-size:12px;color:#c3d9eb}
#cl1104-live .lv72-current strong{font-size:19px;color:#d4ffe8}
#cl1104-live .lv72-current p{grid-column:1/-1;font-size:12px;margin:0;color:#d1dfea}
#cl1104-live .lv72-pick{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}
#cl1104-live .lv72-pick button{min-height:44px;text-align:left;padding:6px 9px;background:#202b3e;border:1px solid #50687e;display:flex;flex-direction:column;justify-content:center;gap:2px;color:#e8f3ff}
#cl1104-live .lv72-pick small{font-size:10px;color:#c3d5e5;line-height:1.25}
#cl1104-live .lv72-pick button[aria-pressed=true],#cl1104-live .lv72-styles button[aria-pressed=true]{background:#184457;border-color:#76e8f4;color:#efffff;box-shadow:inset 3px 0 #9ce8de}
#cl1104-live .lv72-volume{display:grid;grid-template-columns:1fr 1fr;gap:10px}
#cl1104-live .lv72-volume label{display:grid;grid-template-columns:1fr auto;font-size:12px;font-weight:700;color:#c7deec}
#cl1104-live .lv72-volume input{grid-column:1/-1;width:100%;min-height:28px;accent-color:#9ce8de}
#cl1104-live .lv72-tests{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}
#cl1104-live .lv72-tests button,#cl1104-live .lv72-actions button{min-height:44px;font-size:12px}
#cl1104-live .lv72-tests button:not(.lv-primary){background:#25364b;border:1px solid #66839c;color:#edf8ff;font-weight:750}
#cl1104-live .lv72-tests button:disabled{opacity:.45}
#cl1104-live .lv72-scroll button:focus-visible,#cl1104-live .lv72-actions button:focus-visible{outline:2px solid #f7dd90;outline-offset:2px}
#cl1104-live .lv72-info{margin:0;line-height:1.35}
#cl1104-live .lv72-actions{display:flex;flex-wrap:wrap;gap:6px}
#cl1104-live .lv72-actions button{flex:1 1 95px}
#cl1104-live .lv72-pauseshort{display:flex;justify-content:flex-end;flex:0 0 auto}
#cl1104-live .lv72-pauseshort button{min-height:32px;padding:4px 10px;font-size:12px}
#cl1104-live .lv72-short{white-space:nowrap;font-size:11px!important;padding:4px 6px!important}
#cl1104-live.lv-horizontal .lv72-pick{grid-template-columns:repeat(5,minmax(0,1fr))}
#cl1104-live.lv-horizontal .lv72-scroll{gap:5px;padding:2px 4px}
#cl1104-live.lv-horizontal .lv72-current{padding:3px 8px}
#cl1104-live.lv-horizontal .lv72-tests{grid-template-columns:repeat(4,minmax(0,1fr))}
#cl1104-live.lv-horizontal .lv72-pick button{min-height:44px;padding:4px 7px}
#cl1104-live.lv-horizontal .lv72-pick small{font-size:10px;line-height:1.15}
#cl1104-live.lv-horizontal .lv72-current p{margin:0;font-size:10px}
#cl1104-live.lv-horizontal .lv72-volume input{min-height:23px}
#cl1104-live.lv-horizontal .lv72-tests button{min-height:39px}
</style>\n"""
if '</body>' in s and s.rfind('<style id="cl1448-live-real-instrument">')>s.rfind('</body>'):
 pos=s.rfind('<style id="cl1448-live-real-instrument">');style=s[pos:];s=s[:pos];s=s.replace('</body>',style+'</body>',1)
p.write_text(s)
sw=Path('work/old-sw.js').read_text().replace('0.1447.0','0.1448.0')
# update manifest only if entry exists (index dynamic separately)
import hashlib
h=hashlib.sha256(p.read_bytes()).hexdigest()
sw,n=re.subn(r'("index\.html":\[)\d+,"[a-f0-9]{64}"\]',lambda m:m[1]+str(p.stat().st_size)+',"'+h+'"]',sw)
print('index manifest entries',n)
Path('work/game/sw.js').write_text(sw)
print('index',p.stat().st_size,h)
