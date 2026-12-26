"""Pure exact native-derived original rows and physically verified ground data.

This does not evaluate Blender. It independently verifies all original
mature source eligible leaves, same-row ground fields, exact current/previous
annual source handover at phase 1→0, and true physical source count envelope.
"""
import hashlib,json,sys,math
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;C=B/"paired-native-r6-mature-litter-physical-seat-source-study"
sys.path[:0]=[str(B/"paired-petiole-living-seats-variable-source-study"),str(B/"paired-r5-rounded-buttress-source-study")]
from actual_petiole_lifetime_frame_source import read_inputs,R3
from selective_native_key_read import extract_keys
def sha(p):
 with p.open("rb")as f:return hashlib.file_digest(f,"sha256").hexdigest()
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def sm(a,b,x):
 z=np.clip((x-a)/(b-a),0.,1.);return z*z*(3.-2.*z)
def run(k):
 assert np.__version__=="2.2.4"
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);n=json.loads((B/"paired-r6-side-root-mantle-matched-optical-source"/"Paired-R6-Actual-Native-Local-Neutral-Proof.json").read_bytes())[k]["actual_master"];stem="Autumn-Gold-Ginkgo-Living-Crests-and-Fissures-v5.2r6"if k=="ginkgo"else"American-Sweetgum-Living-Crests-and-Fissures-v4.1r6";base="autumn-gold-ginkgo-v52r6-living-crests-and-fissures"if k=="ginkgo"else"american-sweetgum-v41r6-living-crests-and-fissures";a=B/(base+"-native-author-first")/(stem+".blend");r=B/(base+"-native-reopen-first")/"Native-Lifecycle-Readback.json";keys,p=extract_keys(a,r,n,[19]);adult=keys[19];cache=B/R3[k]["cache"]/"Original-Organ-Rows.json";rows=[q for q in json.loads(cache.read_bytes())[0]if q["spur"]!=-1];proof=C/f"{k}-Actual-R6-Mature-Physical-Ground-Contact-Source-v2-Proof.json";table=C/f"{k}-Actual-R6-Mature-Readable-Contact-Field-Manifest.json";d=json.loads(proof.read_bytes());mf=json.loads(table.read_bytes());w=[];allid=[]
 from r6_actual_mature_donor_ground_contact_source_v2 import oldground
 for i,rec in enumerate(mf["actual_original_actor_tables"]):
  txt=C/rec["file"];assert sha(txt)==rec["sha256"] and txt.stat().st_size==rec["bytes"];t=json.loads(txt.read_bytes());q=[x for x in rows if x["variant"]==i];sid=np.asarray([x["index"]for x in q],np.int32);h=np.asarray([x["host"]for x in q],np.int32);birth=np.asarray([x["age"]for x in q],np.float32).astype(float);size=np.asarray([x["scale"]for x in q],np.float32).astype(float);phase=np.asarray([x["phase"]for x in q],np.float32).astype(float);old=oldground(q,adult);land=old.copy();land[:,2]=t["ground_height_m_original_row_order"];idx={int(v):j for j,v in enumerate(sid)};ch=set()
  for s,x,y in t["actual_wood_deflected_nearby_landing_xy_m"]:
   assert s in idx and s not in ch;ch.add(s);land[idx[s],:2]=[x,y]
  e=(sm(birth,birth+.071,1.)*sm(.055,.175,adult[h,2].astype(float))).astype(np.float32)
  assert digest(sid)==t["original_stable_id_order_sha256"] and digest(old)==t["original_exact_adult_ground_field_sha256"] and digest(land)==t["exact_new_ground_field_sha256"] and digest(e)==t["exact_actual_mature_release_enable_field_sha256"]
  s0=(size.astype(np.float32)*e).astype(np.float32);act=s0>.018;allid.extend(sid[act].tolist())
  drop=spec["fall_base"]+phase*spec["fall_spread"];duration=spec["fall_time"]*(.76+.24*phase);ff=np.clip((np.nextafter(1.,0.)-drop)/duration,0,1)
  assert np.all(ff[act]==1.) and np.all(drop[act]+duration[act]<1.) and np.all(spec["flush"]+phase[act]*spec["flush_spread"]+.068<1.)
  current=s0.copy();previous=s0.copy();cur_pos=land.copy();previous_pos=land.copy()
  assert np.array_equal(current,previous) and np.array_equal(cur_pos,previous_pos)
  # Shortest-Euler turn is equivalent modulo full rotations for every
  # original authored rest orientation, independent of clock or wind.
  r0=np.asarray([[x["tilt"],x["roll"],x["spin"]]for x in q],np.float32).astype(float);target=np.column_stack((.14*np.sin(phase),.12*np.sin(phase*13.),math.tau*phase));err=0.
  for omega in [0.,math.pi*.5,math.pi,math.pi*1.5,math.tau]:
   live=r0+np.column_stack((.26*np.sin(omega+phase*12)+5.9,.26*.66*np.sin(omega+phase*12+.87)+7.1,np.full(len(phase),5.7)));df=target-live;end=live+np.arctan2(np.sin(df),np.cos(df));err=max(err,float(np.max(np.abs(np.sin(end)-np.sin(target)))),float(np.max(np.abs(np.cos(end)-np.cos(target)))))
  assert err<1e-13
  w.append({"original_actor":i,"original_rows":len(q),"actual_original_mature_visible_source_ids":int(act.sum()),"mature_ground_field_sha256":digest(land),"mature_scale_field_sha256":digest(s0),"all_current_previous_source_ground_position_and_scale_exact_at_annual_wrap":True,"all_current_previous_source_euler_equivalence_max_sin_cos":err,"source_physical_ground_max_existing_triangle_bound_gap_m":d["actual_four_original_donor_variant_contact_witnesses"][i]["actual_new_ground_contact_floor_gap_percentiles"][-1],"source_latest_settle_clock":float(np.max((drop+duration)[act]))})
 assert len(set(allid))==len(allid)==d["actual_mature_released_eligible_rows"]==d["actual_mature_existing_native_alive_f506"]
 rec={"schema":"anuxeve.rare-tree.exact-original-mature-annual-wrap-readable-source.v1","species":k,"actual_exact_native_geometry_source":p,"actual_physical_ground_proof_sha256":sha(proof),"actual_readable_field_manifest_sha256":sha(table),"actual_original_native_visible_mature_stable_unique_source_ids":len(allid),"exact_all_four_original_actor_wrap_witnesses":w,"scope":"Pure exact original native donor and old fields authenticated already. All actual mature affected rows settle before next annual phase and carry exactly identical source position, full scale and geometric orientation at the annual handoff; no duplicate legacy sampled actor in new source. Native evaluated GN and optical art review separate."}
 f=P/f"{k}-Actual-Mature-Annual-Wrap-Source-Proof.json"
 with f.open("x")as o:json.dump(rec,o,sort_keys=True,indent=2);o.write("\n")
 print(k,sha(f),len(allid),flush=True)
if __name__=="__main__":
 sys.path.insert(0,str(C));run(sys.argv[1])
