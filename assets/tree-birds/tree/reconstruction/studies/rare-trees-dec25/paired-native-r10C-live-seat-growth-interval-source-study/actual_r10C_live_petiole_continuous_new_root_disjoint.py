#!/usr/bin/env python3
"""Exact source of actual current R9B native original source leaf IDs and
separate proved R10C root-cap change, conservative every-growth-interval
physical foreign-root disjointness. Original accepted actual source live
petiole poses and original leaf hosts/shape/wind retained. No Blender."""
from pathlib import Path
import json,sys
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;J=B/'paired-native-r10C-first-cycle-actual-clock-source-study';Q=B/'paired-native-r8L-live-petiole-composed-source-study';F=B/'paired-petiole-living-seats-variable-source-study';sys.path[:0]=[str(J),str(Q)]
from actual_first_cycle_native_clock_donor_ground_continuity import *
from actual_petiole_lifetime_frame_source import R3
P=Path(__file__).resolve().parent;Q=B/'paired-native-r8L-live-petiole-composed-source-study';F=B/'paired-petiole-living-seats-variable-source-study'

def run(k):
 if k=='ginkgo':from root_crest_true_exposed_taper_v2 import reshape
 else:from root_crest_true_exposed_taper import reshape
 _,_,meta,dense,off,flat,roles,hh,spec=read_inputs(B,k);from botanical_geometry import lamina
 keys,raw=actual(k,list(range(20)));adult=keys[19];nv=len(adult)-96;roots,rids,trunk,_=source_arrays(meta,dense,off,flat);params,O0,F0,M0,aff,v=layout(roots,adult[:nv],off,flat,roles);certfile=C/(f'{k}-Actual-R8L-True-Exposed-Crest-Taper-v2-All39-Source-Gate.json'if k=='ginkgo'else f'{k}-Actual-R8L-True-Exposed-Crest-Taper-All39-Source-Gate.json');cert=json.loads(certfile.read_bytes());saved={z['index']:z for z in cert['actual_all39_source_keys']if z['kind']=='saved'};assert not cert['failures']
 key=[keys[i]for i in range(20)];new=[]
 for i,a in enumerate(AGES):
  y,_=reshape(key[i],roots,params,a);assert digest(y)==saved[i]['actual_new_candidate_source_key_or_midpoint_sha256'];new.append(y)
 cfg=json.loads((O/f'{k}-actual-R9B-bark-band-config.json').read_bytes());rb=json.loads((B/cfg['input_files']['stock']['path']).read_bytes());assert rb['original_exact_scene_state']['actual_original_native_keys']==raw['actual_exact_R8L_key_sha256']
 priorf=Q/f'{k}-Actual-R8L-Live-Petiole-Current-Lateral-Root-Disjoint-Rebind.json';prior=json.loads(priorf.read_bytes());assert not prior['held']and prior['actual_current_R8L_native_source']['actual_exact_R8L_key_sha256']==raw['actual_exact_R8L_key_sha256'];cache=B/R3[k]['cache']/'Original-Organ-Rows.json';rows=[x for x in json.loads(cache.read_bytes())[0]if x['spur']!=-1];by={int(x['index']):x for x in rows};assert sha(cache)==prior['actual_original_row_cache_sha256'];selected=[];files=[]
 for i in range(4):
  p=F/f'{k}-Final-Native-Cohort-{i}-Living-Seated-Rest-Angles.json';rec=json.loads(p.read_bytes());rad=float(np.max(np.linalg.norm(np.asarray(lamina(k,i)[0],np.float32).astype(float),axis=1)));files.append({'actor':i,'rows':len(rec),'sha256':sha(p)})
  for a in rec:
   q=by[int(a[0])];assert q['variant']==i;selected.append((int(q['index']),int(q['host']),float(np.float32(q['age'])),float(np.float32(q['scale'])),rad))
 assert len(selected)==prior['actual_original_accepted_live_rows'] and files==prior['actual_exact_original_accepted_leaf_pose_source_records'];sid=np.asarray([q[0]for q in selected],np.int32);host=np.asarray([q[1]for q in selected],np.int32);born=np.asarray([q[2]for q in selected],float);scale=np.asarray([q[3]for q in selected],float);radius=np.asarray([q[4]for q in selected],float);assert len(set(sid))==len(sid)
 def w(z,early):
  return 1.09*(.28*np.clip(z/spec['height'],0.,1.)**1.72+.046*sm(.08,1.65,np.maximum(z,0.))*(1.-sm(.23,.53,early)))
 results=[];held=[]
 for i in range(1,len(AGES)):
  a,b=AGES[i-1],AGES[i];old0,old1,new0,new1=key[i-1],key[i],new[i-1],new[i]
  assert np.array_equal(old0[host],new0[host])and np.array_equal(old1[host],new1[host]);ch=np.flatnonzero(np.any(old0!=new0,axis=1)|np.any(old1!=new1,axis=1));mask=np.zeros(v,bool);mask[ch]=True;faces=np.flatnonzero(np.add.reduceat(mask[F0].astype(np.int8),O0[:-1])>0)
  # All unchanged faces stay exactly the previous known source.
  if len(faces):
   fv=np.unique(np.concatenate([F0[O0[j]:O0[j+1]]for j in faces]));root=np.concatenate([q[fv]for q in (old0,old1,new0,new1)]).astype(float);lo=root.min(0);hi=root.max(0);fw=float(np.max(w(np.asarray([hi[2]]),a)));lo[:2]-=fw;hi[:2]+=fw
  else:lo=np.asarray([1e6]*3);hi=np.asarray([1e6]*3)
  start=old0[host].astype(float);end=old1[host].astype(float);h0=np.minimum(start,end);h1=np.maximum(start,end);z=h1[:,2];en=sm(born,born+.071,b)*sm(.055,.175,z);size=scale*en;active=size>.018;r=size*radius;wind=w(z,a);h0[:,:2]-=wind[:,None];h1[:,:2]+=wind[:,None];h0-=r[:,None];h1+=r[:,None];distance=np.maximum(lo-h1,h0-hi).max(1);ok=(distance[active]>.00025);d={'age_begin':a,'age_end':b,'actual_full_original_and_candidate_source_keys':[digest(q)for q in (old0,old1,new0,new1)],'actual_changed_continuous_root_vertices':len(ch),'actual_affected_root_faces':len(faces),'actual_selected_full_possible_live_rows':int(active.sum()),'actual_all_root_and_leaf_wind_bounds_disjoint':bool(np.all(ok)),'actual_min_conservative_continuous_gap_m':float(np.min(distance[active]))if np.any(active)else None};results.append(d)
  if not np.all(ok):held.append({'age_begin':a,'age_end':b,'actual_original_source_rows':sid[active][~ok].tolist()})
 assert not held,('actual R10C changed root vs complete accepted live source continuous interval witness',held)
 q=P/f'{k}-Actual-R9B-R10C-Live-Petiole-Full-Growth-Interval-Root-Disjoint-Source.json';d={'schema':'anuxeve.rare-tree.actual-R9B-proved-R10C-live-petiole-full-age-interval-foreign-root-source.v1','species':k,'current_actual_R9B_native_master_sha256':rb['master_sha256'],'current_actual_R9B_stock_sha256':cfg['input_files']['stock']['pin']['sha256'],'actual_exact_R8L_prior_living_seated_petiole_rebind_sha256':sha(priorf),'actual_new_R10C_root_cap_source_sha256':sha(certfile),'actual_same_original_row_cache_sha256':sha(cache),'actual_exact_source_selected_native_live_pose_files':files,'actual_original_selected_living_petiole_ids':len(sid),'actual_all_19_full_growth_intervals':results,'held':held,'scope':'New root cap changed only; earlier selected original leaf donor live-pose source proof preserved. This proves every continuous linear source growth interval new and old affected root faces with full wind-envelope and all originally accepted real leaf donor/host sphere disjoint. Earlier whole-crown accepted source seating was sample-based, no blanket continuous canopy/flight or optics claim.'};q.open('x').write(json.dumps(d,sort_keys=True,indent=2)+'\n');print(k,sha(q),len(sid),min(r['actual_min_conservative_continuous_gap_m']for r in results if r['actual_min_conservative_continuous_gap_m'] is not None),flush=True)
if __name__=='__main__':run(sys.argv[1])
