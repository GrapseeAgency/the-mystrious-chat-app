"""Actual current R7 original petiole support source rebind, no new native.
The earlier exact source R5 physically corrected original petiole rows
passed local and whole-canopy source contact. Current R7 changes only old
root/basal geometry. Independently prove all corrected attached donor
source host positions are exact and no changed root face can meet the
whole attached donor's conservative actual scale, all 39 age samples.
"""
import json,sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;F=B/"paired-petiole-living-seats-variable-source-study";Y=B/"paired-native-young-root-birth-physical-source-study"
sys.path[:0]=[str(Y),str(F),str(B/"paired-r5-rounded-buttress-source-study"),str(B/"paired-native-r7-curved-true-root-surface-source-study")]
from actual_petiole_lifetime_frame_source import PINS,R3,AGES,read_inputs
from selective_native_key_read import extract_keys
from read_actual_r7_broad_foot_native_keys import actual
from actual_r7_root_strip_source_pilot import source_arrays,sha,digest
def sm(a,b,x):
 z=np.clip((x-a)/(b-a),0.,1.);return z*z*(3.-2.*z)
def run(k):
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);from botanical_geometry import lamina
 c=PINS[k];a=B/(c["d"]+"-native-author-first")/(c["stem"]+".blend");rb=B/(c["d"]+"-native-reopen-exact-scene-id-first")/"Native-Lifecycle-Readback.json";old,pold=extract_keys(a,rb,c,list(range(20)));new,pnew=actual(k,list(range(20)));roots,rids,trunk,_=source_arrays(meta,dense,off,flat);cache=B/R3[k]["cache"]/"Original-Organ-Rows.json";rows=[q for q in json.loads(cache.read_bytes())[0]if q["spur"]!=-1];by={int(r["index"]):r for r in rows}
 proof=F/f"{k}-Final-Actual-Petiole-Whole-Wood-Source-Gate.json";p=json.loads(proof.read_bytes());assert p["remaining_known_strict_candidate_intersection_in_accepted_samples"]==0
 records=[];counts=[];maxr={}
 for i in range(4):
  f=F/f"{k}-Final-Native-Cohort-{i}-Living-Seated-Rest-Angles.json";z=json.loads(f.read_bytes());counts.append({"actor":i,"rows":len(z),"sha256":sha(f)})
  donor=lamina(k,i)[0];r=float(np.max(np.linalg.norm(np.asarray(donor,np.float32).astype(float),axis=1)));maxr[i]=r
  for v in z:
   sid=int(v[0]);x=by[sid];assert x["variant"]==i;records.append((sid,int(x["host"]),float(np.float32(x["age"])),float(np.float32(x["scale"])),i))
 idx=np.asarray([q[0]for q in records]);h=np.asarray([q[1]for q in records],np.int32);born=np.asarray([q[2]for q in records]);scale=np.asarray([q[3]for q in records]);rad=np.asarray([maxr[q[4]]for q in records]);assert len(idx)==len(np.unique(idx))==p["accepted_after_local_and_whole_source_gate"]
 out=[];held=[];ori=np.asarray(off)
 def check(x,y,age,kind):
  assert np.array_equal(x[h],y[h]),"every physically corrected original actual live leaf host unchanged in current R7"
  ch=np.flatnonzero(np.any(x!=y,axis=1));mask=np.zeros(len(x),bool);mask[ch]=True;face=np.flatnonzero(np.add.reduceat(mask[flat].astype(np.int8),ori[:-1])>0)
  need=np.all(np.isin(ch,np.r_[rids,trunk[trunk>=0]]));assert need
  Z=x[h,2].astype(float);en=sm(born,born+.071,age)*sm(.055,.175,Z);size=scale*en;active=size>.018;rows0={"age":age,"kind":kind,"actual_old_R5_source_sha256":digest(x),"actual_current_R7_source_sha256":digest(y),"actual_root_only_changed_vertices":len(ch),"actual_all_selected_active_source_rows":int(active.sum()),"actual_changed_native_source_faces":len(face)}
  if not len(face)or not np.any(active):
   rows0["all_live_corrected_donor_foreign_root_disjoint"]=True;out.append(rows0);return
  ix=np.unique(np.concatenate([flat[ori[f]:ori[f+1]]for f in face]));vertices=np.concatenate((x[ix],y[ix])).astype(float);lo=vertices.min(0);hi=vertices.max(0);H=spec["height"]
  # Native wood wind never changes z; x/y maximum from exact original
  # wind source bound, including actual age-limited tender stem term.
  def windmax(z):
   return 1.09*(.28*np.clip(z/H,0.,1.)**1.72+.046*sm(.08,1.65,z)*(1.-sm(.23,.53,age)))
  foreignwind=float(np.max(windmax(vertices[:,2])));lo[:2]-=foreignwind;hi[:2]+=foreignwind
  donor_radius=size*rad;own=x[h].astype(float);ow=windmax(Z);gap_lo=own.copy();gap_hi=own.copy();gap_lo[:,:2]-=ow[:,None];gap_hi[:,:2]+=ow[:,None];gap_lo-=donor_radius[:,None];gap_hi+=donor_radius[:,None]
  dis=np.maximum(lo-gap_hi,gap_lo-hi).max(1);ok=dis[active]>.00025
  rows0.update(actual_affected_root_wind_conservative_box_m=np.column_stack((lo,hi)).tolist(),actual_active_donor_radius_max_m=float(np.max(donor_radius[active])),actual_old_new_root_vs_actual_whole_live_donor_min_conservative_axis_gap_m=float(np.min(dis[active])),all_live_corrected_donor_foreign_root_disjoint=bool(np.all(ok)))
  if not np.all(ok):held.append({"age":age,"kind":kind,"possible_live_selected_ids":idx[active][~ok].tolist()})
  out.append(rows0);print(k,age,kind,len(ch),active.sum(),"gap",round(float(np.min(dis[active])),5),"held",int(np.sum(~ok)),flush=True)
 for i,a in enumerate(AGES):
  if i:
   x=((old[i-1].astype(float)+old[i].astype(float))*.5).astype(np.float32);y=((new[i-1].astype(float)+new[i].astype(float))*.5).astype(np.float32);check(x,y,(AGES[i-1]+a)*.5,"midpoint")
  check(old[i],new[i],a,"saved")
 d={"schema":"anuxeve.rare-tree.r7-live-petiole-physically-disjoint-root-only-source-rebind.v1","species":k,"actual_original_R5_native_source":pold,"actual_current_R7_native_source":pnew,"actual_previous_whole_wood_petioles_source_sha256":sha(proof),"actual_original_row_cache_sha256":sha(cache),"actual_final_original_actor_rest_angle_records":counts,"actual_source_selected_stable_live_rows":len(idx),"all_39_actual_saved_and_midpoint_source_rows":out,"held":held,"scope":"Actual root-only changed R7 foreign wood swept source/old donor entire radius, original live supported donor host coordinates all exact. Strict earlier local and whole crown native-source petiole contact remains applicable to actual live attached source; no fall/litter/visual/native claim."}
 f=P/f"{k}-Actual-R7-Live-Petiole-Current-Root-Disjoint-Source-Rebind.json"
 with f.open("x")as z:json.dump(d,z,sort_keys=True,indent=2);z.write("\n")
 print(k,sha(f),"held",len(held),flush=True)
if __name__=="__main__":run(sys.argv[1])
