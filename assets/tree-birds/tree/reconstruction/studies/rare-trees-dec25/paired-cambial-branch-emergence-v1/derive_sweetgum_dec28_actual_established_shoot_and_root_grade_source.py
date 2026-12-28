"""Source-driven static .236 correction after actual native optic rejection.
Earlier exact .180 key limits established nursery internode stretch; original
serial leaf clocks govern local expansion. Actual root positions/grade define
buried recurve of exposed distal crest, not added roots or foliage.
This is a static source candidate, not native or continuous growth acceptance."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
BASE='6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb'
KEY='8c9d2a0bf638e9a118428509cf1aa3ba7d41170c4458652642148d4c04536235'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def smooth(x):
 t=np.clip(x,0,1);return t*t*(3-2*t)
def grade(p):
 x,y=p[...,0],p[...,1];return .008*np.cos(.71*x+.48*y)-.008+.026*np.sin(.14*x)*np.sin(.12*y)-.016*(1-np.exp(-.22*(x*x+y*y)))
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','key','mother-keys','out','out-key'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists() and not a.out_key.exists() and sha(a.key)==KEY,'fresh exact visual-rejected specimen source')
 mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(mf)==BASE,'exact source cache');j=json.loads(mf.read_bytes())
 def read(n,dtype=None):
  p=a.cache/n;need(p.is_file() and not p.is_symlink() and sha(p)==j['members'][n]['sha256'],'exact source member '+n)
  return np.fromfile(p,dtype=dtype) if dtype else json.loads(p.read_bytes())
 m=read('Source-Geometry-Metadata.json');d=read('Dense-Vertex-Map.i32le','<i4');L,_=read('Original-Organ-Rows.json');V=np.fromfile(a.key,dtype='<f4').reshape(-1,3);W=V.copy()
 ref=a.mother_keys/'V27-Wood-Age-0p180.f32le';receipt=json.loads((a.mother_keys/'Sweetgum-Dec28-V27-Actual-Mother-Key-Reproduction-Receipt.json').read_bytes())
 # Pin exact historical mother key via independently published receipt; no inferred coordinate reference.
 need(sha(a.mother_keys/'Sweetgum-Dec28-V27-Actual-Mother-Key-Reproduction-Receipt.json')=='543789327a3d8931307a96ef13b206953a0173de6939171c2518d17349710bb0','exact root materialized prior V27 receipt')
 # Reference key digest from exact earlier V27 plan, not filename alone.
 plan=Path(__file__).resolve().parent/'Sweetgum-Actual-Developmental-Upper-Collar-Path-V27-Source-Proof.json'
 need(sha(plan)=='4f63838bf1c2e75afae6c6dedbb808ec6e89a0ddc8a85da2a3540c95ef3d9aad','exact earlier source plan')
 rec=next(x for x in json.loads(plan.read_bytes())['source_key_rows'] if x['age']==.18);need(sha(ref)==rec['v27_sha256'],'actual earlier key identity')
 R=np.fromfile(ref,dtype='<f4').reshape(-1,3);nur=[x for x in L if x['branch']==0 and x['spur']==-1];need(len(nur)==10 and max(x['age'] for x in nur)<.18,'exact established nursery cohort')
 hosts=[x['host'] for x in nur];z0=float(V[hosts[0],2]);old=np.diff(V[hosts,2].astype(float));target=np.diff(R[hosts,2].astype(float))
 ratio=float(np.median(target/old));need(.4<ratio<.85,'actual over-extension compared with earlier established cohort')
 # Transition over first actual internode, derivative continuous. Strictly
 # monotonic map keeps source topology and all organ/axis material hosts.
 x=np.maximum(V[:,2].astype(float)-z0,0.);w=float(old[0]);t=np.minimum(x/w,1.)
 integral=w*(t**3-.5*t**4)+np.maximum(x-w,0.);dz=-(1.-ratio)*integral;W[:,2]=(V[:,2].astype(float)+dz).astype(np.float32)
 need(np.array_equal(V[V[:,2]<=z0],W[V[:,2]<=z0]) and np.array_equal(V[:,:2],W[:,:2]),'all lower rooted tree and XY exact before root correction')
 crown={'actual_first_established_shoot_seat_m':z0,'earlier_actual_key_sha256':sha(ref),'old_nursery_internodes_m':old.tolist(),'earlier_actual_internodes_m':target.tolist(),'new_nursery_internodes_m':np.diff(W[hosts,2].astype(float)).tolist(),'actual_median_reference_ratio':ratio,'actual_old_apex_m':float(V[:,2].max()),'actual_new_apex_m':float(W[:,2].max()),'actual_old_bare_cap_m':float(V[:,2].max()-V[hosts[-1],2]),'actual_new_bare_cap_m':float(W[:,2].max()-W[hosts[-1],2]),'actual_new_shoot_min_derivative':ratio}
 # Existing original foliage only. Physical node serial spacing gives
 # each local expansion within 2.5 observed node intervals, not the old
 # 10.4-node delay. Existing birth clocks and relative phase/scale fixed.
 expansion=[]
 for aid in (8,9,10,11,12,13,14):
  rows=sorted([q for q in L if q['branch']==aid],key=lambda q:q['age'])
  need(len(rows)==5,'actual source first-order juvenile leaf sequence')
  gap=float(np.median(np.diff([r['age'] for r in rows])));duration=2.5*gap
  for row in rows:
   if row['age']>.236:continue
   z=float(W[row['host'],2]);gate=float(smooth((z-.055)/.12))
   old_weight=row['scale']*float(smooth((.236-row['age'])/.071))*gate
   new_weight=row['scale']*float(smooth((.236-row['age'])/duration))*gate
   expansion.append({'id':row['index'],'host':row['host'],'axis':aid,'birth_age':row['age'],'phase':row['phase'],'original_scale':row['scale'],'actual_serial_node_gap':gap,'candidate_expansion_duration':duration,'old_actual_weight':old_weight,'candidate_actual_weight':new_weight})
 # Grade-based distal crest recession, preserving collar+ring0+final two
 # rings and all XY/radial cross-section. The old root bug is visible
 # surface spokes, not floating: actual shoulder remains, actual tips fixed.
 roots=[];root_delta=np.zeros(len(V),np.float32)
 for q in m['axes'][1:8]:
  i=q['id'];start=m['offset'][i];ri=d[start:start+q['rings']*q['sides']].reshape(q['rings'],q['sides'])
  need(np.all(ri>=0),'actual seven exact roots')
  oldv=W[ri].astype(float);h=oldv[:,:,2]-grade(oldv);crest=h.max(1);minh=h.min(1);visible=(crest>.005)&(minh<=.003)
  # The measured source crossing/crest defines the adjustment. At ring 1
  # smoothly begin; rings 3–5 should recede closer to actual grade, rather
  # than making seven fat exposed blades. Distal actual centre span controls
  # correction amount, not synthetic random geometry.
  for k,ids in enumerate(ri):
   if k==0 or k>=len(ri)-2:continue
   t=k/(len(ri)-1);env=float(smooth(t/.27)*(1.-smooth((t-.48)/.34)))
   shift=max(0.,float(crest[k]-.0015))*.82*env
   W[ids,2]-=np.float32(shift);root_delta[ids]=-shift
  new=W[ri].astype(float);hh=new[:,:,2]-grade(new);nvis=(hh.max(1)>.005)&(hh.min(1)<=.003)
  need(np.array_equal(oldv[0],new[0]) and np.array_equal(oldv[-2:],new[-2:]) and np.array_equal(oldv[:,:,:2],new[:,:,:2]),'actual root collar start, final tips and XY preserved')
  need(not np.any((hh.max(1)>.005)&(hh.min(1)>.003)),'no new floating visible roots at analytic grade')
  roots.append({'axis':i,'birth_age':q['start'],'original_root_crest_mm':(crest*1000).tolist(),'new_root_crest_mm':(hh.max(1)*1000).tolist(),'original_exposed_source_stations':int(visible.sum()),'new_exposed_source_stations':int(nvis.sum()),'actual_max_lowering_mm':float(-root_delta[ri].min()*1000),'distal_tip_exact':True,'root_collar_ring0_exact':True})
 need(np.array_equal(V[:,:2],W[:,:2]),'no synthetic point additions or changed XY')
 proof={'schema':'anuxeve.sweetgum.dec28.actual_static_established_shoot_and_root_grade_source_candidate','old_specimen_source_sha256':KEY,'actual_reference_key_sha256':sha(ref),'actual_crown':crown,'existing_leaf_only_expansion_rows':expansion,'actual_root_grade_candidate_rows':roots,'actual_original_coordinate_rows_changed':int(np.any(V!=W,axis=1).sum()),'actual_new_key_sha256':hashlib.sha256(np.ascontiguousarray(W,dtype='<f4').tobytes()).hexdigest(),'scope':'Static .236 candidate following rejected native optics. No new foliage, no new roots, preserved original seats/clocks and topology; no claim of contact, continuous age, native authoring, or optics.'}
 with a.out.open('x')as f:json.dump(proof,f,indent=2,sort_keys=True);f.write('\n')
 with a.out_key.open('xb')as f:f.write(np.ascontiguousarray(W,dtype='<f4').tobytes())
 print(sha(a.out),proof['actual_new_key_sha256'],flush=True)
if __name__=='__main__':main()
