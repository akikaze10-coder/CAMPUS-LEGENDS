import numpy as np,json,csv,pathlib
C=json.load(open('material/charts1447.json'));old=json.load(open('analysis/全34曲_構造解析と編集結果.json'));rows=[]
for id,x in C.items():
 p=x['plan'];v=x['vocal'] or {};f=pathlib.Path('analysis/features')/f"{id.replace(':','_')}.npz"
 if not f.exists(): print('missing',f);continue
 a=np.load(f);step=float(a['step']); rms=a['rms'];valid=rms>.018
 b=np.diff(v.get('beats') or p['beats']);b=b[(b>.20)&(b<1.4)]
 band_edges=np.geomspace(35,10000,17);band_centers=np.sqrt(band_edges[:-1]*band_edges[1:]);e=a['env'][valid];shape=[round(float(np.median(e[:,m].mean(axis=1))),4) for m in [band_centers<180,(band_centers>=180)&(band_centers<3500),band_centers>=3500]];orig=next((q for q in old if q['id']==id),{});secs=p['sections']; section=' / '.join(dict.fromkeys(str(z[2]) for z in secs)); 
 # Measurable source feature proxies, not isolated instrumental levels.
 row=dict(id=id,title=p['title'],game_seconds=round(p['duration'],2),BPM_est=round(60/float(np.median(b)),1) if len(b) else None,
  rms_median_db=round(20*np.log10(np.median(rms[valid])+1e-9),2),rms_p90_db=round(20*np.log10(np.percentile(rms[valid],90)+1e-9),2),
  quiet_loud_range_db=round(20*np.log10((np.percentile(rms[valid],90)+1e-9)/(np.percentile(rms[valid],10)+1e-9)),2),
  low_proxy=round(float(np.median(a['low'][valid]/np.maximum(rms[valid],.018))),2),relative_low_shape=shape[0],relative_mid_shape=shape[1],relative_high_shape=shape[2],
  centroid_hz=round(float(np.median(a['centroid'][valid])),1),flux_p90=round(float(np.percentile(a['flux'][valid],90)),4),
  vocal_proxy=round(float(np.median(a['vocal_proxy'][valid])),3),vocal_stem_verified=bool(v.get('vocal_separated')),lyric_alignment_available=bool(orig.get('align_available')),genre_verified='未確認（スペクトル・テンポによる比較のみ）',
  game_normal_nps=round(len(x['charts']['game'][1])/p['duration'],2),game_master_nps=round(len(x['charts']['game'][4])/p['duration'],2),sections=section)
 rows.append(row)
def rank(r,k):return sum(q[k]<=r[k] for q in rows)/len(rows)
for r in rows:
 low=rank(r,'low_proxy');density=rank(r,'game_master_nps');quiet=rank(r,'rms_median_db');bright=rank(r,'centroid_hz');trans=rank(r,'flux_p90')
 r['A_KICK']='注意:低域競合' if low>.65 else '候補' if low<.40 else '比較'
 r['B_TOM']='候補' if low>.55 or density>.65 or quiet<.35 else '候補・比較'
 r['C_BASS']='要試聴:音程の一致と低域競合'
 r['D_SNARE']='注意:既存ドラムと競合' if trans>.65 else '比較'
 r['E_KICK_TOM']='注意:低域/連打' if low>.65 or density>.75 else '候補' if quiet>.35 else '比較'
 r['F_TOM_GUITAR']='候補' if low>.50 or bright<.55 else '比較:高域の浮き'
 r['recommendation']='B TOM / F TOM＋GUITAR' if low>.55 or density>.70 else 'B TOM / E KICK＋TOM' if quiet>.35 else 'B TOM / F TOM＋GUITAR'
 r['basis']='低域比・RMS・正規化対数バンド形状（絶対エネルギーではない）・スペクトル重心・onset flux・譜面密度の34曲内相対順位。genre/楽器個別強度は分離未実施の曲では未確認。試聴前の暫定候補。'
with open('out/all34_recommendations.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
pathlib.Path('out/all34_recommendations.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2,default=float))
print('rows',len(rows))
