"""Actual Autumn Gold Ginkgo mature source pigment and single-cohort
leaf release. Match exact original authored material palette (Ginkgo's
.004 variant autumn offset, not Sweetgum's .013). Keep one current
cohort organ through attached→flight→landed, no duplicate same-year leaf
or artificial scale fade/regrowth at touchdown. Use actual capture of
mature source release size; refuse missing growing-history snapshots.
No physical falling trajectory, native or final optical claim.
"""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;STOCK=D.parent/'autumn-gold-ginkgo-v51-cambial-crown'
BASE='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a';PREV='1f7627d8aad6e1a15ed6ef9f525e90261fb6ba42c7d02965b2cd7b8eb6a01479'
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
 # Actual exact Ginkgo author_rare_tree palette role0 pigment curve:
 # SMOOTHERSTEP, same original role0 palette and original .004*i offset.
 young=srgb_to_linear(spec['leaf_tip']);green=srgb_to_linear(np.asarray(spec['leaf_green']))[var];gold=srgb_to_linear(np.asarray(spec['leaf_fall']))[var]
 t=s5((season-spec['flush'])/(.45-spec['flush']));g=(1-t)*young+t*green
 a=s5((season-spec['autumn_start']-.004*var)/spec['colour_span'])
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
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();mf=a.cache/'Reconstructed-Cambial-Source-Cache.json'
 need(not a.out.exists()and sha(mf)==BASE and sha(D/'Ginkgo-Dec28-Actual-Older-Annual-Cohort-Phenology-Manifest.json')==PREV,'actual exact source and prior annual cohort proof');j=json.loads(mf.read_bytes());prev=json.loads((D/'Ginkgo-Dec28-Actual-Older-Annual-Cohort-Phenology-Manifest.json').read_bytes())
 need(sha(STOCK/'botanical_presets.py')=='5e93cdef93fb6f8a27ba070d703ded6cf38a36e5465bd84d9999993d8fef4d74','exact original Ginkgo material clock')
 need(sha(STOCK/'author_rare_tree.py')=='a1919ab9d2f48249529746ce8b5f12adf7529f24d86956ee02a7913756dbc23e','exact original Ginkgo palette implementation')
 sys.path.insert(0,str(STOCK));from botanical_presets import SPEC;c=SPEC['ginkgo']
 q=a.cache/'Original-Organ-Rows.json';v=a.cache/'Wood-Age-1p000.f32le';need(sha(q)==j['members'][q.name]['sha256']and sha(v)==j['members'][v.name]['sha256'],'actual original adult leaf/reproductive roster and exact mature geometry')
 L,R=json.loads(q.read_bytes());L=sorted(L,key=lambda x:x['index']);V=np.fromfile(v,'<f4').reshape(-1,3)
 ids=np.asarray([r['index']for r in L],np.int32);host=np.asarray([r['host']for r in L],np.int32);birth=np.asarray([r['age']for r in L]);phase=np.asarray([r['phase']for r in L]);scale=np.asarray([r['scale']for r in L]);var=np.asarray([r['variant']for r in L],np.int32);nur=np.asarray([r['spur']==-1 for r in L])
 weight=np.where(nur,0.,scale*s3((1.-birth)/((birth+.071)-birth))*s3((V[host,2].astype(float)-.055)/(.175-.055)));active=weight>0;ids=ids[active];phase=phase[active];var=var[active];weight=weight[active]
 need(len(ids)==78566 and dig(weight,'<f8')==prev['actual_audit']['actual_equal_adult_leaf_size_sha256'],'actual prior exact mature release size capture')
 # Preserve exact cohort identity from earlier source proof, not duplicate
 # current and prior litter using same source roster row/year semantics.
 coh1=np.column_stack((ids,np.ones(len(ids),np.int32)));coh2=np.column_stack((ids,np.full(len(ids),2,np.int32)));need(dig(coh1,'<i4')==prev['actual_audit']['actual_adult_cohort1_id_pair_sha256'] and dig(coh2,'<i4')==prev['actual_audit']['actual_adult_cohort2_id_pair_sha256'],'actual mature two separate original cohorts')
 p0=release_state(c,phase,weight,.5,weight);drop=p0['drop'];land=p0['land'];bud=p0['bud'];need(np.all(c['autumn_start']+.004*var+c['colour_span']<drop)and np.all(land<1),'actual uniform golden material before actual source drop')
 # Actual original palette endpoints are all characteristic golden
 # yellow, not red/orange. Distinct source donor variant stays intact.
 gold=np.asarray(c['leaf_fall'])[var];need(np.all(gold[:,0]>=240)and np.all(gold[:,1]>=200)and np.all(gold[:,2]<75),'actual cultivar-specific original golden pigment')
 samples=[]
 for p in (.05,.133,.205,.23,.258,.30,.45,.50,.638,.66,.683,.71,.74,.79,.811,.823,.834,.85,.87,.94,.99):
  st=release_state(c,phase,weight,p,weight);col,a0=palette(c,var,p);w=st['size'];state=st['stage'];positive=w>0
  need(np.all(w>=0)and np.all((state==0)|(state==1)|(state==2))and int((positive&(state==0)).sum()+(positive&(state==1)).sum()+(positive&(state==2)).sum())==int(positive.sum()),'single actual current-year source organ state')
  if p>=float(land.max()):need(np.array_equal(w,weight)and np.all(state==2),'actual landed size does not fade then regrow')
  if p<bud.min():need(not positive.any(),'actual no preflush foliage')
  prior_opacity=1-float(s3((p-.135)/(.32-.135)));samples.append({'season':p,'actual_current_attached':int((positive&(state==0)).sum()),'actual_current_flying':int((positive&(state==1)).sum()),'actual_current_landed':int((positive&(state==2)).sum()),'actual_current_visible_count':int(positive.sum()),'actual_current_source_size_sha256':dig(w,'<f8'),'actual_current_source_state_sha256':dig(state,'<i1'),'actual_current_travel_progress_sha256':dig(st['travel'],'<f8'),'actual_role0_linear_pigment_sha256':dig(col,'<f8'),'actual_role0_linear_mean':col.mean(0).tolist(),'actual_fully_golden_source_count':int((a0>=1-1e-12).sum()),'actual_prior_distinct_year_litter_count':len(ids)if prior_opacity>0 else 0,'actual_prior_distinct_year_litter_opacity':prior_opacity})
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
 need(len(R)==754 and all(r['kind']=='pollen'for r in R),'actual male-only cultivar original organ rows')
 rb=np.array([r['age']for r in R]);rh=np.array([r['host']for r in R],np.int32);repro=[]
 for p in (.10,.147,.18,.213,.25,.296,.33,.362,.5,.85):
  en=s3((1.-rb)/.071)*s3((V[rh,2]-.055)/.12)*s3((p-.147)/(.213-.147))*(1-s3((p-.296)/(.362-.296)))
  repro.append({'season':p,'actual_positive_pollen_rows':int((en>0).sum()),'actual_pollen_source_gate_sha256':dig(en,'<f8'),'female_or_fruit_rows':0})
 out={'schema':'anuxeve.ginkgo.dec28.actual_mature_golden_release_season_source','actual_prior_annual_cohort_source_sha256':PREV,'actual_source_actor_roster_sha256':sha(q),'actual_mature_source_geometry_sha256':sha(v),'actual_original_palette_source_sha256':sha(STOCK/'author_rare_tree.py'),'actual_original_palette_variant_offset':.004,'actual_adult_source_actors':len(ids),'actual_exact_mature_release_size_sha256':dig(weight,'<f8'),'actual_distinct_annual_cohort_id_pair_hashes':[dig(coh1,'<i4'),dig(coh2,'<i4')],'actual_leaf_clock_ranges':{'buds':[float(bud.min()),float(bud.max())],'drop':[float(drop.min()),float(drop.max())],'land':[float(land.min()),float(land.max())]},'actual_same_cohort_duplicate_state_count':0,'actual_drop_and_landing_size_continuity':True,'actual_missing_growing_release_history_held':held,'actual_mature_season_samples':samples,'actual_male_pollen_samples':repro,'scope':'Actual author Ginkgo role0 material palette (golden cultivar) and actual mature source cohort IDs, source drop/bud/landing clocks, one stable current organ descriptor through release and distinct previous-year litter. Source size and progress continuity only; no actual physical positions or flight rendering, no growing missing release history inference. Actual mature male pollen only.'}
 with a.out.open('x')as f0:json.dump(out,f0,indent=2,sort_keys=True);f0.write('\n')
 print(sha(a.out),len(ids),len(samples),out['actual_leaf_clock_ranges'],flush=True)
if __name__=='__main__':main()
