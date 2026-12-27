"""Actual Ginkgo tagged long shoot annual renewal on true source tip.
Repair biological needle-tip deficit without editing any original leaf host.
Three separate new annual extensions, each grows only in its own flush
then remains physically present, with unique new annual leaf stations.
Original crown and true existing short spurs untouched. Pure source."""
import argparse,json,math,sys,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent.parent/'paired-native-reconstructed-seasonal-landing-source-v1'
sys.path.insert(0,str(P));sys.path.insert(0,str(P.parent/'paired-native-source-reconstruction-basal-roots-v1'))
from extract_reconstructed_saved_clock_and_donors import sha,need
from actual_saved_clock_first_autumn_landing import prepare_geometry,keypos,layout,evaluate,wind
from audit_exact_local_root_lifecycle import segtri
CACHE='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a'
CLOCK='d28b73e9433c24d4320598a25c06edc3d90e9f1762b56f8b9a7d77822f83aa05'
COHORT='bc7cbeb1a354c1cd2cb91a22e0ae6ebf1f5db94d6dc58c6abd6b1f6a2be6fdaa'
TAG=3542
def digest(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def unit(v):return v/max(float(np.linalg.norm(v)),1e-12)
def sm(a,b,x):q=float(np.clip((x-a)/(b-a),0,1));return q*q*(3-2*q)
def tip_repair(q,age):
 q=q.astype(float).copy();C=q.mean(1);rel=q[-1]-C[-1];prev=float(np.linalg.norm(q[-2]-C[-2],axis=1).max());r=float(np.linalg.norm(rel,axis=1).max())
 # Real terminal bud socket, not long bare needle. Repair only existing
 # terminal ring (five host-free points), preserve prior ring and old cap.
 target=max(r,prev*.58*sm(.35,.54,age))
 if r>1e-11:q[-1]=C[-1]+rel*(target/r)
 return q
def extension(q,year,season):
 old=q[-1];C=q.mean(1);base=C[-1];t=unit(C[-1]-C[-2]);u=unit(old[0]-base);u=unit(u-t*np.dot(u,t));v=unit(np.cross(t,u))
 grow=sm(year+.145,year+.455,season);L=(.139,.103,.082)[year-1]*grow
 rad=float(np.linalg.norm(old-base,axis=1).max());ratio=(.63,.67,.70)[year-1]
 rings=[old.copy()];centers=[base.copy()]
 for k in range(1,9):
  x=k/8.;bend=(.10,.15,.12)[year-1];twist=(.055,-.075,.065)[year-1]
  c=base+L*(t*x+u*bend*x*x+v*twist*x*x)
  T=unit(t+2*x*(u*bend+v*twist));U=unit(u-T*np.dot(u,T));V=unit(np.cross(T,U))
  # Preserve actual ring angular correspondence, changing only along
  # local living shoot. Local radial source varies gently.
  r=rad*(1-(1-ratio)*x)*max(.02,sm(year+.14,year+.27,season))
  a=np.arange(len(old))*math.tau/len(old)
  R=c+r*(np.cos(a)[:,None]*U+np.sin(a)[:,None]*V)
  if grow==0:R[:]=base
  rings.append(R);centers.append(c)
 return np.asarray(rings),np.asarray(centers),grow
def faces(n=5,rings=9):
 return np.asarray([(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)for i in range(rings-1)for j in range(n)],np.int32)
def tri(faces,d):return np.asarray([t for a,b,c,d0 in faces for t in ((a,b,d0),(b,c,d0))]if d else [t for a,b,c,d0 in faces for t in ((a,b,c),(a,c,d0))],np.int32)
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','stage','clock','annual-cohort-proof','out-plan','out-proof'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out_plan.exists()and not a.out_proof.exists()and sha(a.clock)==CLOCK and sha(a.annual_cohort_proof)==COHORT,'exact actual annual cohort source')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE,'exact actual raw original source');j=json.loads(cm.read_text());meta=json.loads((a.cache/'Source-Geometry-Metadata.json').read_text());rows,_=json.loads((a.cache/'Original-Organ-Rows.json').read_text());A=meta['axes'];old=A[TAG];need(old['order']==6 and old['rings']==7 and old['sides']==5,'actual source tagged long shoot')
 dense=np.fromfile(a.cache/'Dense-Vertex-Map.i32le',dtype='<i4');rings=dense[meta['offset'][TAG]:meta['offset'][TAG]+35].reshape(7,5);hostset={r['host']for r in rows};need(not hostset.intersection(rings[-1]),'actual terminal repair five original vertices host-free')
 off=np.fromfile(a.cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(a.cache/'Face-Indices.i32le',dtype='<i4');capids=[]
 for i in range(len(off)-1):
  ids=flat[off[i]:off[i+1]]
  if set(ids)==set(rings[-1]):capids.append(i)
 need(len(capids)==1,'actual original tagged terminal cap identity')
 sys.path.insert(0,str(a.stage));from botanical_presets import SPEC
 spec=SPEC['ginkgo'];ages,keys,_=prepare_geometry(a.cache,j);clock=json.loads(a.clock.read_text())['actual_native_growth_season_fcurves'];ag=layout(clock['["Growth age"]']['actual_native_key_rows']);yr=layout(clock['["Season clock"]']['actual_native_key_rows']);frames=np.arange(1,641);ga=evaluate(ag,frames,0);ys=evaluate(yr,frames,0)
 result=[];leafrows=[];bounds=[];tipkeys=[]
 for age,V in zip(ages,keys):
  orig=np.asarray(V[rings],np.float32);rep=tip_repair(orig,age).astype(np.float32);tipkeys.append({'age':age,'original_tip_sha256':digest(orig[-1]),'new_tip_sha256':digest(rep[-1]),'new_actual_terminal_ring_xyz':rep[-1].tolist(),'new_tip_radius_m':float(np.linalg.norm(rep[-1]-rep[-1].mean(0),axis=1).max())})
 for f,g,y in zip(frames,ga,ys):
  q=keypos(keys,ages,np.full(35,g),rings.ravel()).reshape(7,5,3);q=tip_repair(q,g).astype(np.float32);root=q[-1].copy();seg=[]
  for annual in (1,2,3):
   R,C,gr=extension(q,annual,y)
   if gr==0:break
   need(np.array_equal(R[0].astype(np.float32),root),'exact welded cross section, no detached new shoot')
   raw=R.astype(np.float32);W=wind(raw.reshape(-1,3),g,f/24,spec['height']).reshape(raw.shape);need(np.isfinite(W).all(),'actual finite source wind geometry')
   if annual==1:need(np.array_equal(W[0],wind(root,g,f/24,spec['height'])),'actual welded source wind exact')
   else:need(np.array_equal(W[0],seg[-1]['end_wind']),'actual previous annual extension exact common ring after same source wind')
   rad=np.linalg.norm(raw-raw.mean(1)[:,None,:],axis=2).max(1);need(np.all(np.diff(rad)<=.000002),'actual biological diameter taper')
   length=float(np.linalg.norm(np.diff(C,axis=0),axis=1).sum())
   seg.append({'annual_year':annual,'growth_fraction':gr,'actual_new_shoot_length_m':length,'geometry':raw,'end_wind':W[-1],'wind_hash':digest(W),'leaf_host_xyz':[W[k,j]for k,j in ((2,0),(4,2),(6,4))]})
   root=raw[-1].copy();q=raw;bounds.append(raw.reshape(-1,3))
  result.append({'frame':int(f),'actual_growth_age':float(g),'actual_season_clock':float(y),'actual_repaired_parent_tip':q if False else tip_repair(keypos(keys,ages,np.full(35,g),rings.ravel()).reshape(7,5,3),g)[-1].astype(np.float32),'segments':seg})
 for annual in (1,2,3):
  for k,(ring,j)in enumerate(((2,0),(4,2),(6,4))):
   leafrows.append({'stable_new_leaf_id':9100000+annual*10+k,'annual_extension_year':annual,'actual_new_ring':ring,'actual_new_side':j,'original_parent_axis':TAG,'local_leaf_phase':(.16,.45,.79)[k],'actual_leaf_flush_after_extension_fraction':(.18,.36,.53)[k],'scope':'New own renewal leaf, not original recycled long-shoot row; actual attached host shown in frame proof.'})
 # Source chronological evidence includes all actual paused winter extension
 # length values in rest coordinates. Live extension geometry derives from
 # original parent tip/old source age and actual season, not rotating proxy.
 samples=[];counts=[]
 for r in result:
  out=[];active=[]
  for seg in r['segments']:
   y=seg['annual_year'];out.append({'year':y,'growth_fraction':seg['growth_fraction'],'actual_new_shoot_length_m':seg['actual_new_shoot_length_m'],'actual_world_new_shoot_geometry_sha256':seg['wind_hash'],'actual_attached_new_leaf_host_xyz':[x.tolist()for x in seg['leaf_host_xyz']]})
   for leaf in leafrows:
    if leaf['annual_extension_year']!=y:continue
    f0=r['actual_season_clock'];phase=leaf['local_leaf_phase'];fall=spec['fall_base']+phase*spec['fall_spread'];enable=sm(leaf['actual_leaf_flush_after_extension_fraction'],leaf['actual_leaf_flush_after_extension_fraction']+.14,seg['growth_fraction'])
    if int(math.floor(f0))==y and f0-y<fall and enable>.018:active.append(leaf['stable_new_leaf_id'])
  counts.append({'frame':r['frame'],'actual_season_clock':r['actual_season_clock'],'new_annual_sections':out,'actual_attached_new_leaf_ids':active})
  if r['frame']in (175,196,210,226,250,264,304,352,375,390,414,438,467,506,585,615,640):samples.append(counts[-1])
 plan={'schema':'anuxeve.ginkgo.tagged-actual-terminal-annual-renewal-v3-source-plan','actual_original_cache_sha256':CACHE,'actual_original_clock_sha256':CLOCK,'source_annual_cohort_proof_sha256':COHORT,'actual_tagged_long_shoot_axis':TAG,'exact_original_terminal_ring_ids':rings[-1].tolist(),'exact_original_terminal_cap_face_id':capids[0],'actual_original_terminal_ring_host_free':True,'actual_original_20_tip_keys':tipkeys,'new_annual_extension_side_count':5,'new_annual_extension_ring_count':9,'new_annual_extension_local_faces':faces().tolist(),'actual_new_unique_leaf_rows':leafrows,'actual_640_frame_renewal_source':counts,'scope':'Physical source terminal bud seat and new annual extension chain with exact shared ring attachment. Original terminal cap replaced only when first actual extension active; later terminal caps switch at subsequent extension. Whole-source collision/actual native geometry windows separate; no visual acceptance.'}
 a.out_plan.write_text(json.dumps(plan,sort_keys=True,separators=(',',':'))+'\n')
 proof={'schema':'anuxeve.ginkgo.tagged-actual-terminal-renewal-v3-source-proof','actual_plan_sha256':sha(a.out_plan),'actual_host_free_original_tip_vertices':rings[-1].tolist(),'actual_original_cap_face_id':capids[0],'actual_new_annual_leaf_ids':[x['stable_new_leaf_id']for x in leafrows],'actual_source_renewal_witnesses':samples,'actual_all_640_saved_clock_frames':True,'actual_new_source_bounds_m':[np.concatenate(bounds).min(0).tolist(),np.concatenate(bounds).max(0).tolist()],'scope':'Exact original terminal shape repair and source shared-ring annual extension chronology. Whole existing crown source strict collision and native author/stock/optical review pending.'}
 a.out_proof.write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n');print(sha(a.out_plan),sha(a.out_proof))
if __name__=='__main__':main()
