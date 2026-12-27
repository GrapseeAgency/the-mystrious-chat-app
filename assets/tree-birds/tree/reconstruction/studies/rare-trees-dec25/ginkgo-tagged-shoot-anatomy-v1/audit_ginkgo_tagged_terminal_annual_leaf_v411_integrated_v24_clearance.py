"""Independent exact actual saved-clock V411 source donor-vs-wood and donor-donor
strict triangle checks for the nine new annual Ginkgo terminal leaves.
Full swept actual V24 modified original local mother, actual new annual extensions and live
terminal cap, both quad diagonals. Keep near physical petiole seat contact
only <=2.5mm; explicit far/leaf crossing hold. No native."""
import argparse,json,sys
from pathlib import Path
import numpy as np
from ginkgo_tagged_terminal_annual_renewal_source_v3 import CACHE,CLOCK,TAG,sha,digest,need,prepare_geometry,keypos,layout,evaluate,wind,tip_repair,extension,faces
from ginkgo_tagged_terminal_annual_leaf_pose_v4_source import PLAN,PROOF
D=Path(__file__).resolve().parent.parent/'paired-native-reconstructed-seasonal-landing-source-v1/ginkgo-native-first-autumn-application-v4';sys.path.insert(0,str(D))
from audit_ginkgo_actual_nursery_bole_release_contact_points_v2 import triangles,cross
from derive_ginkgo_v24_exact_branch_target_ids import targets as target_ids,DOMAIN,TARGETS
BRANCH_PROOF='9893c872c1b82f7e00aa56f3765c6b106f5fc58562ff65f9bd384e15a93eb884'
BRANCH_PLAN='ba54c77815c3f005d873c3df059b90c8a007fd191a324b504c3fdd00e83c1b58'
POSE='415dcd63ea6b518fc72963aa6ca4a4a257efa1c394b48f9572a6772b8777992f'
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','stage','clock','plan','proof','pose','branch-proof','branch-plan','domain-proof','out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--pose-sha',required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.clock)==CLOCK and sha(a.plan)==PLAN and sha(a.proof)==PROOF and sha(a.pose)==a.pose_sha==POSE and sha(a.branch_proof)==BRANCH_PROOF and sha(a.branch_plan)==BRANCH_PLAN and sha(a.domain_proof)==DOMAIN,'exact actual renewal source and pose authority')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE,'exact original source');meta=json.loads((a.cache/'Source-Geometry-Metadata.json').read_text());dense=np.fromfile(a.cache/'Dense-Vertex-Map.i32le',dtype='<i4');rings=dense[meta['offset'][TAG]:meta['offset'][TAG]+35].reshape(7,5);src=json.loads(a.plan.read_text());pose=json.loads(a.pose.read_text());need(pose['actual_parent_annual_source_plan_sha256']==PLAN and pose['actual_parent_annual_source_proof_sha256']==PROOF and pose['actual_all_saved_source_frames']==640,'actual exact nine pose source clock')
 for f,h in (('botanical_geometry.py','28a00283b473f557006f3e994c641035f9fd81fb9d8f79e711765611333d0dc4'),('botanical_presets.py','5e93cdef93fb6f8a27ba070d703ded6cf38a36e5465bd84d9999993d8fef4d74')):need(sha(a.stage/f)==h,'exact actual original donor and wind species source')
 sys.path.insert(0,str(a.stage));from botanical_presets import SPEC
 from botanical_geometry import lamina
 spec=SPEC['ginkgo'];ages,keys,_=prepare_geometry(a.cache,json.loads(cm.read_text()));clock=json.loads(a.clock.read_text())['actual_native_growth_season_fcurves'];ag=layout(clock['["Growth age"]']['actual_native_key_rows']);yr=layout(clock['["Season clock"]']['actual_native_key_rows']);frames=np.arange(1,641);ga=evaluate(ag,frames,0);ys=evaluate(yr,frames,0)
 # Exact actual V24 branch source replay before selecting whole swept wood.
 # All source key hashes checked by independent previous V24 proof.
 BDIR=Path(__file__).resolve().parent.parent/'paired-cambial-branch-emergence-v1';sys.path.insert(0,str(BDIR));from apply_ginkgo_v24_combined_branch_emergence_native import source as branch_source
 ba,bi,br=branch_source(a.cache,json.loads(a.branch_proof.read_text()),json.loads(a.branch_plan.read_text()));expect=target_ids(a.cache,a.domain_proof);need(np.array_equal(bi,expect)and np.array_equal(ba,ages)and not np.intersect1d(bi,rings).size,'actual exact V24 modified domain, unchanged tagged terminal source')
 bkeys=[new for old,new in br];bmap=np.full(json.loads(cm.read_text())['expected_source_counts'][0],-1,np.int32);bmap[bi]=np.arange(len(bi))
 donors={}
 for r in pose['actual_new_leaf_actor_rows']:
  v,f,_=lamina('ginkgo',r['actual_species_donor_variant']);V=np.asarray(v,np.float32);need(digest(V)==r['actual_original_donor_vertex_sha256'] and len(f)==r['actual_original_donor_faces'],'actual original fan/petiole geometry');donors[r['stable_new_leaf_id']]=(V.astype(float),[np.asarray([t for q in f for t in triangles(q,d)],np.int32)for d in (0,1)])
 attached=[];bounds=[];total=0
 for frame,r,g,y in zip(frames,pose['actual_all_frame_leaf_poses'],ga,ys):
  need(r['frame']==frame and r['actual_growth_age']==float(g)and r['actual_season_clock']==float(y),'actual exact original saved clock replay')
  leaf=[]
  for x in r['actual_leaf_rows']:
   if not x['active']:continue
   sid=x['stable_id'];v,t=donors[sid];seat=np.asarray(x['actual_world_petiole_seat'],float);M=np.asarray(x['actual_leaf_orientation_matrix'],float);V=((v@M.T)*x['actual_leaf_scale']+seat).astype(np.float32);need(digest(V)==x['actual_donor_world_sha256'],'actual exact posed donor mesh');leaf.append((sid,V.astype(float),t,seat));bounds.append([V.min(0),V.max(0)]);total+=1
  need(sorted(x[0]for x in leaf)==sorted(src['actual_640_frame_renewal_source'][frame-1]['actual_attached_new_leaf_ids']),'actual original annual leaf visibility source')
  if leaf:attached.append((int(frame),float(g),float(y),leaf))
 need(total==pose['actual_attached_annual_leaf_frame_witness_count'],'actual exact attached donor-source witness count')
 B=np.asarray(bounds);L=B[:,0].min(0)-.34;H=B[:,1].max(0)+.34;off=np.fromfile(a.cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(a.cache/'Face-Indices.i32le',dtype='<i4');take=np.zeros(len(off)-1,bool);start=max(0,int(np.searchsorted(ages,attached[0][1],side='right')-1))
 for i in range(start,len(keys)-1):
  X0=np.asarray(keys[i][flat],np.float32);X1=np.asarray(keys[i+1][flat],np.float32);m=bmap[flat]>=0;X0[m]=bkeys[i][bmap[flat[m]]];X1[m]=bkeys[i+1][bmap[flat[m]]];lo=np.minimum.reduceat(np.minimum(X0,X1),off[:-1],axis=0);hi=np.maximum.reduceat(np.maximum(X0,X1),off[:-1],axis=0);take|=np.all((lo<=H)&(hi>=L),axis=1)
 origcap=src['exact_original_terminal_cap_face_id'];take[origcap]=False;sel=np.flatnonzero(take);F=[flat[off[i]:off[i+1]].tolist()for i in sel];T=[np.asarray([t for q in F for t in triangles(q,d)],np.int32)for d in (0,1)];ids=np.unique(np.concatenate([t.ravel()for t in T]));local=[np.searchsorted(ids,t)for t in T];need(np.all(np.isin(rings[-1],ids)),'actual repaired physical parent terminal ring included in swept original crown')
 # Actual V32 active terminal cap excludes older caps as same source
 # shared ring is now attached. Both actual triangles of quad side faces.
 Fnew=faces().tolist();cap=[40+j for j in range(5)];nt=[[np.asarray([t for q in ff for t in triangles(q,d)],np.int32)for d in (0,1)]for ff in (Fnew,Fnew+[cap])]
 res=[];hold=[];maxcontact=0.;allfar=allleaf=0
 for frame,g,y,leaf in attached:
  q=tip_repair(keypos(keys,ages,np.full(35,g),rings.ravel()).reshape(7,5,3),g).astype(np.float32);V=keypos(keys,ages,np.full(len(ids),g),ids);m=bmap[ids]>=0;V[m]=keypos(bkeys,ages,np.full(int(m.sum()),g),bmap[ids[m]]) if m.any()else V[m];V[np.searchsorted(ids,rings[-1])]=q[-1];W=wind(V,g,frame/24,spec['height']).astype(float);Wtri=[W[x]for x in local];sec=[]
  for annual in (1,2,3):
   X,_,gr=extension(q,annual,y)
   if gr==0:break
   q=X.astype(np.float32);R=wind(q.reshape(-1,3),g,frame/24,spec['height']);need(digest(R.reshape(q.shape))==src['actual_640_frame_renewal_source'][frame-1]['new_annual_sections'][annual-1]['actual_world_new_shoot_geometry_sha256'],'actual annual geometric source key');sec.append(R.astype(float))
  for i,S in enumerate(sec):
   for d in (0,1):Wtri[d]=np.concatenate((Wtri[d],S[nt[int(i==len(sec)-1)][d]]),axis=0)
  lbs=[x.min(1)for x in Wtri];ubs=[x.max(1)for x in Wtri];far=leafhits=contacts=0;mx=0.
  for i,(sid,V,Tleaf,seat) in enumerate(leaf):
   low=V.min(0);high=V.max(0)
   for d in (0,1):
    near=np.all((lbs[d]<=high+1e-9)&(ubs[d]>=low-1e-9),axis=1)
    for dt in (0,1):
     pts=cross(V[Tleaf[dt]],Wtri[d][near]);contacts+=len(pts)
     if len(pts):
      ds=np.linalg.norm(pts-seat,axis=1);mx=max(mx,float(ds.max()));h=int((ds>.0025).sum());far+=h
      if h:hold.append({'frame':frame,'stable_id':sid,'actual_far_wood_contact_points':h,'actual_max_contact_distance_m':float(ds.max()),'wood_diag':d,'donor_diag':dt})
   for sid1,V1,T1,_ in leaf[:i]:
    if not np.all((V1.min(0)<=high+1e-9)&(V1.max(0)>=low-1e-9)):continue
    for d0 in (0,1):
     for d1 in (0,1):
      pts=cross(V[Tleaf[d0]],V1[T1[d1]]);h=len(pts);leafhits+=h
      if h:hold.append({'frame':frame,'stable_id':sid,'other_leaf_id':sid1,'actual_strict_leaf_crossing_points':h,'diagonal_a':d0,'diagonal_b':d1})
  maxcontact=max(maxcontact,mx);allfar+=far;allleaf+=leafhits;res.append({'frame':frame,'actual_attached_new_leaves':len(leaf),'actual_wood_contact_points':contacts,'actual_max_contact_from_true_petiole_m':mx,'actual_far_wood_contact_points':far,'actual_strict_leaf_crossing_points':leafhits})
  if frame%25==0:print(frame,far,leafhits,flush=True)
 j={'schema':'anuxeve.ginkgo.tagged-terminal-renewal-v411-actual-v24-integrated-mother-donor-clearance-source','actual_pose_plan_sha256':a.pose_sha,'actual_integrated_branch_source_proof_sha256':BRANCH_PROOF,'actual_integrated_branch_source_target_sha256':TARGETS,'actual_v24_branch_targets_touching_selected_swept_source_vertices':int(np.count_nonzero(bmap[ids]>=0)),'actual_new_leaf_source_frame_witnesses':total,'actual_complete_swept_local_original_wood_faces':len(F),'actual_max_wood_contact_from_physical_leaf_seat_m':maxcontact,'actual_far_wood_contact_points':allfar,'actual_strict_leaf_crossing_points':allleaf,'actual_held_crossing_witnesses':hold,'actual_frame_results':res,'scope':'Actual full fan/petiole triangles vs actual V24 modified swept crown and new active annual wood incl correct terminal cap, both quad diagonals, real saved age/season/wind, all active integer frames. Strict far wood crossings >2.5mm and all strict leaf-leaf crossings fail closed. Native/optical separate.'}
 a.out.write_text(json.dumps(j,sort_keys=True,indent=2)+'\n');print(sha(a.out),allfar,allleaf,flush=True);need(not hold,'actual donor clearance hold')
if __name__=='__main__':main()
