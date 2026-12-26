#!/usr/bin/env python3
"""Pure actual native R8L to exact original R7 living-petiole proof.
All 39 true source ages, original leaf hosts exactly retained, two new
actual root bodies and Ginkgo's separate young-root corrections spatially
excluded from complete attached native donor/wind bounds. No native run."""
from pathlib import Path
import json,sys,hashlib
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;R=B/'paired-native-r7-live-petiole-current-lineage-source-study';F=B/'paired-petiole-living-seats-variable-source-study';W=B/'paired-native-r7-direct-original-root-fork-source-study';Y=B/'paired-native-young-root-birth-physical-source-study';sys.path[:0]=[str(P),str(Y),str(F),str(B/'paired-r5-rounded-buttress-source-study'),str(B/'paired-native-r7-curved-true-root-surface-source-study')]
from actual_petiole_lifetime_frame_source import R3,AGES,read_inputs
from read_actual_r7_broad_foot_native_keys import actual as old_actual
from read_actual_r8L_direct_root_native_keys import actual as new_actual
from actual_r7_root_strip_source_pilot import source_arrays,sha,digest
def sm(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3.-2.*t)
def run(k):
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);from botanical_geometry import lamina
 old,oldinfo=old_actual(k,list(range(20)));new,newinfo=new_actual(k,list(range(20)));roots,rids,trunk,_=source_arrays(meta,dense,off,flat);src=R/f'{k}-Actual-R7-Live-Petiole-Current-Root-Disjoint-Source-Rebind.json';prior=json.loads(src.read_bytes());assert not prior['held']and len(prior['all_39_actual_saved_and_midpoint_source_rows'])==39 and prior['actual_current_R7_native_source']['actual_R7_native_master_sha256']==oldinfo['actual_R7_native_master_sha256'] and prior['actual_current_R7_native_source']['actual_R7_native_readback_sha256']==oldinfo['actual_R7_native_readback_sha256']
 geomfile=W/f'{k}-Actual-Current-R7-Direct-Physical-Visible-Lateral-Root-Full-Source-Pilot.json';geom=json.loads(geomfile.read_bytes());p=geom['actual_new_lateral_root_socket_params'];nv=len(old[0]);assert len(new[0])==nv+96 and len(p)==2;newids=np.asarray([n for q in p for rr in q['new_ring_ids']for n in rr],np.int32);boundary=np.asarray([n for q in p for n in q['boundary']],np.int32);assert np.array_equal(np.sort(newids),np.arange(nv,nv+96))and np.all(np.isin(boundary,rids));removed=geom['actual_original_removed_face_ids'];assert len(removed)==4 and not geom['failures'];saved=[q for q in geom['actual_all_source_gate_rows']if q['kind']=='saved'];assert [q['actual_new_lateral_root_candidate_sha256']for q in saved]==newinfo['actual_exact_R8L_key_sha256']
 cache=B/R3[k]['cache']/'Original-Organ-Rows.json';rows=[q for q in json.loads(cache.read_bytes())[0]if q['spur']!=-1];by={int(q['index']):q for q in rows};accepted=[];maxr={};allfiles=[]
 for i in range(4):
  f=F/f'{k}-Final-Native-Cohort-{i}-Living-Seated-Rest-Angles.json';records=json.loads(f.read_bytes());allfiles.append({'actor':i,'rows':len(records),'sha256':sha(f)});verts=lamina(k,i)[0];maxr[i]=float(np.max(np.linalg.norm(np.asarray(verts,np.float32).astype(float),axis=1)))
  for rec in records:
   q=by[int(rec[0])];assert q['variant']==i;accepted.append((int(rec[0]),int(q['host']),float(np.float32(q['age'])),float(np.float32(q['scale'])),maxr[i]))
 assert len(accepted)==prior['actual_source_selected_stable_live_rows']and allfiles==prior['actual_final_original_actor_rest_angle_records'] and sha(cache)==prior['actual_original_row_cache_sha256'];idx=np.asarray([q[0]for q in accepted]);h=np.asarray([q[1]for q in accepted],np.int32);born=np.asarray([q[2]for q in accepted]);sc=np.asarray([q[3]for q in accepted]);rad=np.asarray([q[4]for q in accepted]);out=[];held=[];oldoff=np.asarray(off)
 def check(x,y,age,kind):
  assert np.array_equal(x[h],y[h]) and not np.any(h>=nv),'actual all original accepted physical leaf host source vertices exactly unchanged'
  ch=np.flatnonzero(np.any(x!=y[:nv],axis=1));assert np.all(np.isin(ch,np.r_[rids,trunk[trunk>=0]]));mask=np.zeros(nv,bool);mask[ch]=True;faces=np.flatnonzero(np.add.reduceat(mask[flat].astype(np.int8),oldoff[:-1])>0);foreign=np.unique(np.concatenate([boundary]+[flat[oldoff[i]:oldoff[i+1]]for i in set(faces.tolist())|set(removed)]));v=np.concatenate((x[foreign],y[foreign],y[newids])).astype(float);lo=v.min(0);hi=v.max(0);z=x[h,2].astype(float);en=sm(born,born+.071,age)*sm(.055,.175,z);size=sc*en;active=size>.018;H=spec['height']
  def windmax(z):return 1.09*(.28*np.clip(z/H,0.,1.)**1.72+.046*sm(.08,1.65,z)*(1.-sm(.23,.53,age)))
  fw=float(np.max(windmax(v[:,2])));lo[:2]-=fw;hi[:2]+=fw;own=x[h].astype(float);ow=windmax(z);r=size*rad;d0=own.copy();d1=own.copy();d0[:,:2]-=ow[:,None];d1[:,:2]+=ow[:,None];d0-=r[:,None];d1+=r[:,None];dist=np.maximum(lo-d1,d0-hi).max(1);ok=dist[active]>.00025
  row={'age':age,'kind':kind,'actual_old_R7_shape_sha256':digest(x),'actual_current_R8L_shape_sha256':digest(y),'actual_original_root_only_changed_prefix_vertices':len(ch),'actual_new_lateral_native_vertices':len(newids),'actual_possible_foreign_root_source_vertices':len(v),'actual_all_selected_active_live_rows':int(active.sum()),'actual_affected_native_root_live_wind_box_m':np.column_stack((lo,hi)).tolist(),'all_live_current_donors_foreign_root_disjoint':bool(np.all(ok))}
  if np.any(active):row['actual_minimum_conservative_live_donor_root_axis_gap_m']=float(np.min(dist[active]))
  if not np.all(ok):held.append({'age':age,'kind':kind,'possible_original_active_ids':idx[active][~ok].tolist()})
  out.append(row)
 for i,a in enumerate(AGES):
  if i:check(((old[i-1].astype(float)+old[i].astype(float))*.5).astype(np.float32),((new[i-1].astype(float)+new[i].astype(float))*.5).astype(np.float32),(AGES[i-1]+a)*.5,'midpoint')
  check(old[i],new[i],a,'saved')
 d={'schema':'anuxeve.rare-tree.r8L-current-living-original-petiole-disjoint-native-source-rebind.v1','species':k,'actual_old_R7_native_source':oldinfo,'actual_current_R8L_native_source':newinfo,'actual_earlier_R7_original_petiole_full_disjoint_source_proof_sha256':sha(src),'actual_R8L_direct_topology_and_root_motion_source_proof_sha256':sha(geomfile),'actual_original_row_cache_sha256':sha(cache),'actual_exact_original_accepted_leaf_pose_source_records':allfiles,'actual_original_accepted_live_rows':len(accepted),'all_39_actual_saved_and_midpoint_source_rows':out,'held':held,'scope':'Both exact native key banks independently read from real stock-reopened R7/R8L. Prior whole-crown source seat proof remains applicable: every original live donor host unchanged and all changed original roots plus new native lateral faces conservatively disjoint from all actual corrected live donor wind/radius envelopes at all 39 source ages. Not native live-petiole output, blanket falling/visual proof or merged source claim.'}
 q=P/f'{k}-Actual-R8L-Live-Petiole-Current-Lateral-Root-Disjoint-Rebind.json';q.open('x').write(json.dumps(d,sort_keys=True,indent=2)+'\n');print(k,len(held),min(z['actual_minimum_conservative_live_donor_root_axis_gap_m']for z in out if z['actual_all_selected_active_live_rows']),q.stat().st_size,sha(q),flush=True)
if __name__=='__main__':run(sys.argv[1])
