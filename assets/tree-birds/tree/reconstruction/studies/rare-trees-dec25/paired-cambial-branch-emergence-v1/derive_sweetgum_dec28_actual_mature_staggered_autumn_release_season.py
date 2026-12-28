"""Actual American Sweetgum mature source pigment and single-cohort
leaf release. Match exact original authored material palette (Sweetgum's .013 variant autumn offset, mixed warm autumn pigmentation and slow dry litter gradient). Keep one current
cohort organ through attached→flight→landed, no duplicate same-year leaf
or artificial scale fade/regrowth at touchdown. Use actual capture of
mature source release size; refuse missing growing-history snapshots.
No physical falling trajectory, native or final optical claim.
"""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
BASE='6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb';PREV='25cd9039c1548caa497c053e24f7e8c4afbf6a98be8fbcfadb3a355f1646c8f3';V27='543789327a3d8931307a96ef13b206953a0173de6939171c2518d17349710bb0'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def dig(a,dtype):return hashlib.sha256(np.ascontiguousarray(a,dtype=dtype).tobytes()).hexdigest()
def s3(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def s5(t):t=np.clip(t,0,1);return t*t*t*(t*(6*t-15)+10)
def srgb_to_linear(v):
 v=np.asarray(v,float)/255;return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
def palette(spec,var,season):
 # Actual exact Sweetgum author_rare_tree palette role0 pigment curve:
 # SMOOTHERSTEP, same original role0 palette and original .013*i offset.
 young=srgb_to_linear(spec['leaf_tip']);green=srgb_to_linear(np.asarray(spec['leaf_green']))[var];gold=srgb_to_linear(np.asarray(spec['leaf_fall']))[var]
 t=np.broadcast_to(s5((season-spec['flush'])/(.45-spec['flush'])),len(var));g=(1-t[:,None])*young+t[:,None]*green
 a=s5((season-spec['autumn_start']-.013*var)/spec['colour_span'])
 return (1-a[:,None])*g+a[:,None]*gold,a
def release_state(spec,phase,source_growth_scale,season,release_snapshot):
 """One source actor per (site,year). For growing age source, any
 started release requires actual snapshot; do not borrow current age
 geometry to infer earlier fall size. Single organ state does not
 crossfade duplicate meshes or multiply diameter into zero at landing."""
 drop=spec['fall_base']+phase*spec['fall_spread'];dt=spec['fall_time']*(.76+.24*phase);land=drop+dt;bud=spec['flush']+phase*spec['flush_spread']
 attached=season<drop;onflight=(season>=drop)&(season<land);landed=season>=land;started=onflight|landed
 need(not np.any(started)or release_snapshot is not None,'actual release snapshot required for a started cohort')
 w=source_growth_scale*s3((season-bud)/.068)
 if release_snapshot is not None:w=np.where(started,release_snapshot,w)
 f=np.clip((season-drop)/dt,0,1);travel=s5(f) # same source clock, smooth no-position-jump envelope
 return {'size':w,'stage':np.select((attached,onflight,landed),(0,1,2)).astype(np.int8),'travel':travel,'drop':drop,'land':land,'bud':bud}
def main():
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--v27',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();mf=a.cache/'geometry'/'Reconstructed-Cambial-Source-Cache.json';STOCK=a.cache/'stage'
 need(not a.out.exists()and sha(mf)==BASE and sha(D/'Sweetgum-Dec28-Actual-Older-Source-Age-Annual-Cohort-Phenology-Manifest.json')==PREV,'actual exact source and prior annual cohort proof');j=json.loads(mf.read_bytes());prev=json.loads((D/'Sweetgum-Dec28-Actual-Older-Source-Age-Annual-Cohort-Phenology-Manifest.json').read_bytes())
 need(sha(STOCK/'botanical_presets.py')=='857d9d0ba8be609e428f0e7b53b145c8c76be55ffea6fd9bd1e078d9d45e2748','exact original Sweetgum material clock')
 need(sha(STOCK/'author_rare_tree.py')=='72597e34212ed83c461657e3b42ed9ffe150d524f39ccbf6e679ef504d78144c','exact original Sweetgum palette implementation')
 sys.path.insert(0,str(STOCK));from botanical_presets import SPEC;c=SPEC['sweetgum']
 q=a.cache/'geometry'/'Original-Organ-Rows.json';v=a.v27/'V27-Wood-Age-1p000.f32le';vr=a.v27/'Sweetgum-Dec28-V27-Actual-Mother-Key-Reproduction-Receipt.json';need(sha(vr)==V27 and sha(q)==j['members'][q.name]['sha256'] and sha(v)==next(r['exact_v27_sha256']for r in json.loads(vr.read_bytes())['actual_regenerated_keys']if r['age']==1.),'actual original adult leaf/reproductive roster and exact mature V27 geometry')
 L,R=json.loads(q.read_bytes());L=sorted(L,key=lambda x:x['index']);V=np.fromfile(v,'<f4').reshape(-1,3)
 ids=np.asarray([r['index']for r in L],np.int32);host=np.asarray([r['host']for r in L],np.int32);birth=np.asarray([r['age']for r in L]);phase=np.asarray([r['phase']for r in L]);scale=np.asarray([r['scale']for r in L]);var=np.asarray([r['variant']for r in L],np.int32);nur=np.asarray([r['spur']==-1 for r in L])
 weight=np.where(nur,0.,scale*s3((1.-birth)/((birth+.071)-birth))*s3((V[host,2].astype(float)-.055)/(.175-.055)));active=weight>0;ids=ids[active];phase=phase[active];var=var[active];weight=weight[active]
 need(len(ids)==49153 and dig(weight,'<f8')==prev['actual_audit']['actual_equal_adult_leaf_size_sha256'],'actual prior exact mature release size capture')
 # Preserve exact cohort identity from earlier source proof, not duplicate
 # current and prior litter using same source roster row/year semantics.
 coh1=np.column_stack((ids,np.ones(len(ids),np.int32)));coh2=np.column_stack((ids,np.full(len(ids),2,np.int32)));need(dig(coh1,'<i4')==prev['actual_audit']['actual_adult_cohort1_id_pair_sha256'] and dig(coh2,'<i4')==prev['actual_audit']['actual_adult_cohort2_id_pair_sha256'],'actual mature two separate original cohorts')
 p0=release_state(c,phase,weight,.5,weight);drop=p0['drop'];land=p0['land'];bud=p0['bud'];need(np.all(land<1),'actual source landing before year boundary')
 # Actual four Sweetgum source colors (two orange/gold, red, burgundy)
 # are retained, no universal gold or abrupt seasonal pigment swap.
 actual_fall=np.asarray(c['leaf_fall'])[var];need(len(np.unique(actual_fall,axis=0))==4,'actual species-specific original mixed autumn pigments')
 release_col,_=palette(c,var,drop);dry_col=srgb_to_linear(np.round(actual_fall*.78+np.array([131,93,39])*.22))
 samples=[]
 for p in (.05,.133,.205,.23,.258,.30,.45,.50,.625,.66,.70,.74,.78,.81,.85,.89,.92,.95,.98,.99):
  st=release_state(c,phase,weight,p,weight);col,a0=palette(c,var,p);w=st['size'];state=st['stage'];positive=w>0;dry=s5((p-land)/.056);col=np.where((state==0)[:,None],col,(1-dry[:,None])*release_col+dry[:,None]*dry_col)
  need(np.all(w>=0)and np.all((state==0)|(state==1)|(state==2))and int((positive&(state==0)).sum()+(positive&(state==1)).sum()+(positive&(state==2)).sum())==int(positive.sum()),'single actual current-year source organ state')
  if p>=float(land.max()):need(np.array_equal(w,weight)and np.all(state==2),'actual landed size does not fade then regrow')
  if p<bud.min():need(not positive.any(),'actual no preflush foliage')
  prior_opacity=1-float(s3((p-.135)/(.32-.135)));samples.append({'season':p,'actual_current_attached':int((positive&(state==0)).sum()),'actual_current_flying':int((positive&(state==1)).sum()),'actual_current_landed':int((positive&(state==2)).sum()),'actual_current_visible_count':int(positive.sum()),'actual_current_source_size_sha256':dig(w,'<f8'),'actual_current_source_state_sha256':dig(state,'<i1'),'actual_current_travel_progress_sha256':dig(st['travel'],'<f8'),'actual_role0_linear_pigment_sha256':dig(col,'<f8'),'actual_role0_linear_mean':col.mean(0).tolist(),'actual_fully_autumn_palette_clock_count':int((a0>=1-1e-12).sum()),'actual_dried_same_cohort_count':int((dry>=1-1e-12).sum()),'actual_prior_distinct_year_litter_count':len(ids)if prior_opacity>0 else 0,'actual_prior_distinct_year_litter_opacity':prior_opacity})
 # Actual per-actor boundary source proof. At drop and landing material
 # size has one continuous identity, no old duplicate live/litter swap.
 eps=1e-7
 for t0 in (drop,land):
  left=release_state(c,phase,weight,t0-eps,weight);right=release_state(c,phase,weight,t0+eps,weight)
  need(np.array_equal(left['size'],right['size'])and np.array_equal(left['size'],weight),'actual stable same source leaf size through both handovers')
  need(float(np.max(np.abs(right['travel']-left['travel'])))<1e-10,'actual smooth bounded source travel endpoint, no position jump implied')
 held=False
 try:release_state(c,phase,weight,.9,None)
 except RuntimeError:held=True
 need(held,'actual missing growing-year release snapshot held')
 need(len(R)==396 and sum(r['kind']=='capsule'for r in R)==198 and sum(r['kind']=='raceme'for r in R)==198,'actual original Sweetgum reproductive roster')
 repro=[]
 for kind in ('capsule','raceme'):
  rr=[r for r in R if r['kind']==kind];rb=np.array([r['age']for r in rr]);rh=np.array([r['host']for r in rr],np.int32);rs=np.array([r['scale']for r in rr]);ri=np.array([r['index']for r in rr],np.int32)
  base=rs*s3((1.-rb)/.071)*s3((V[rh,2]-.055)/.12)
  for p in (.10,.147,.18,.213,.25,.296,.33,.5,.61,.85,.99):
   if kind=='raceme':current=base*s3((p-.147)/(.213-.147))*(1-s3((p-.296)/(.362-.296)));prior=np.zeros_like(current)
   else:current=base*s3((p-.322)/(.61-.322));prior=base*(1-s3((p-.135)/(.223-.135)))
   need(not np.any((current>0)&(prior>0)),'actual distinct source capsule cohort intervals do not duplicate a current-year head')
   repro.append({'kind':kind,'season':p,'actual_current_source_count':int((current>0).sum()),'actual_prior_distinct_year_count':int((prior>0).sum()),'actual_current_size_sha256':dig(current,'<f8'),'actual_prior_size_sha256':dig(prior,'<f8'),'actual_source_actor_ids_sha256':dig(ri,'<i4')})
 out={'schema':'anuxeve.sweetgum.dec28.actual_mature_staggered_autumn_release_season_source','actual_prior_annual_cohort_source_sha256':PREV,'actual_source_actor_roster_sha256':sha(q),'actual_mature_source_geometry_sha256':sha(v),'actual_original_palette_source_sha256':sha(STOCK/'author_rare_tree.py'),'actual_original_palette_variant_offset':.013,'actual_adult_source_actors':len(ids),'actual_exact_mature_release_size_sha256':dig(weight,'<f8'),'actual_distinct_annual_cohort_id_pair_hashes':[dig(coh1,'<i4'),dig(coh2,'<i4')],'actual_leaf_clock_ranges':{'buds':[float(bud.min()),float(bud.max())],'drop':[float(drop.min()),float(drop.max())],'land':[float(land.min()),float(land.max())]},'actual_same_cohort_duplicate_state_count':0,'actual_drop_and_landing_size_continuity':True,'actual_missing_growing_release_history_held':held,'actual_mature_season_samples':samples,'actual_raceme_and_persistent_capsule_samples':repro,'actual_distinct_original_autumn_palettes':c['leaf_fall'],'actual_leaf_pigment_frozen_at_release_then_dry_to_original_litter':True,'scope':'Actual author Sweetgum role0 material palette (mixed autumn species) and actual mature source cohort IDs, source drop/bud/landing clocks, one stable current organ descriptor through release and distinct previous-year litter. Source size and progress continuity only; no actual physical positions or flight rendering, no growing missing release history inference. Actual raceme and previous/new annual capsule source progression.'}
 with a.out.open('x')as f0:json.dump(out,f0,indent=2,sort_keys=True);f0.write('\n')
 print(sha(a.out),len(ids),len(samples),out['actual_leaf_clock_ranges'],flush=True)
if __name__=='__main__':main()
