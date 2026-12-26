"""Exact R4 parent, actual original pre-burial root-body restoration.
Source-only stock NumPy replay, actual all saved source keys and their
linear midpoints. Same original terrain and root IDs. No native launch.
"""
import sys,json,hashlib
from pathlib import Path
import numpy as np
from root_r4_actual_section_read import P,B,R4,read_actual,metrics,AGES
k=sys.argv[1];indices=list(range(11,20))
keys,old,roots,rids,trunk,hosts,meta,dense,off,flat,x,y=read_actual(k,indices)
from actual_original_root_body import read_original
from exact_local_crossing import local_face_triangles,screen
from paired_primary_collar_full_foreign_gate import fan_triangles,screen_with_prepared
import r5_rounded_original_root_body as geom
original,origproof=read_original(k,indices);tri,fs=local_face_triangles(R4[k]["vertices"],off,flat,rids,trunk[:9][trunk[:9]>=0]);alltri,allface=fan_triangles(off,flat)
readback=json.loads((B/R4[k]["readback_dir"]/"Native-Lifecycle-Readback.json").read_bytes())
def digest(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
rows=[];pairs=[];prev=None;rootset=np.asarray(rids,dtype=np.int32)
for i in range(11):
 h=readback["native_key_positions"][i]["sha256"];rows.append({"kind":"saved_key","age":AGES[i],"index":i,"old_sha256":h,"candidate_sha256":h,"changed":0,"strict_gate":None,"scope":"Exact earlier source saved native key unchanged by age predicate."})
 if i>0:rows.append({"kind":"midpoint","age":.5*(AGES[i-1]+AGES[i]),"changed":0,"strict_gate":None,"scope":"Both earlier native endpoints byte-exact; no new geometry."})
for i in indices:
 oldx=keys[i];z,_=geom.reshape(oldx,original[i],roots,meta,AGES[i],k);ch=np.flatnonzero(np.any(oldx!=z,axis=1));assert np.all(np.isin(ch,rootset)) and np.array_equal(oldx[hosts],z[hosts])
 def check(a,b,c,age,kind):
  assert np.array_equal(a[hosts],b[hosts]) and np.all(np.isin(c,rootset));loc=screen(b,tri,fs) if len(c) else None
  # Exact all original foreign faces at real changed source stations.
  whole=screen_with_prepared(b,alltri,allface,c) if len(c) else None
  return {"kind":kind,"age":age,"old_sha256":digest(a),"candidate_sha256":digest(b),"changed":len(c),"strict_gate":loc,"whole_actual_changed_face_gate":whole}
 if prev is not None:
  a,b=prev;om=((a.astype(np.float64)+oldx.astype(np.float64))*.5).astype(np.float32);nm=((b.astype(np.float64)+z.astype(np.float64))*.5).astype(np.float32);c=np.flatnonzero(np.any(om!=nm,axis=1));row=check(om,nm,c,.5*(AGES[i-1]+AGES[i]),"midpoint");rows.append(row)
  print(k,'mid',row["age"],row["strict_gate"]["strict_nonadjacent_cross_pairs"] if row["strict_gate"] else 0,row["whole_actual_changed_face_gate"]["strict_cross_pairs"] if row["whole_actual_changed_face_gate"] else 0,flush=True)
 elif i==11:rows.append({"kind":"midpoint","age":.5*(AGES[i-1]+AGES[i]),"changed":0,"strict_gate":None,"scope":"Exact age predicate unchanged at both source endpoints."})
 row=check(oldx,z,ch,AGES[i],"saved_key");row["index"]=i;rows.append(row)
 print(k,'key',AGES[i],row["strict_gate"]["strict_nonadjacent_cross_pairs"] if row["strict_gate"] else 0,row["whole_actual_changed_face_gate"]["strict_cross_pairs"] if row["whole_actual_changed_face_gate"] else 0,flush=True)
 prev=(oldx,z)
 if i==19:adult_old=oldx;adult=z
rows.sort(key=lambda x:x["age"]);assert len(rows)==39
fail=[r for r in rows if r.get("strict_gate") and (r["strict_gate"]["strict_nonadjacent_cross_pairs"] or r["whole_actual_changed_face_gate"]["strict_cross_pairs"])]
data={"schema":"anuxeve.rare-tree.r5-rounded-original-root-body-stock-source-proof.v1","species":k,"actual_r4_parent_master_sha256":R4[k]["encoded_sha"],"actual_r4_parent_stock_readback_sha256":R4[k]["readback_sha"],"actual_round_original_body_source":origproof,"actual_current_key_source":x,"numpy":np.__version__,"root_source_unchanged_all_nonroot_and_original_organ_hosts":len(hosts),"all_age_witnesses":rows,"actual_adult_root_sections":[{"axis":r["axis"],"old":metrics(adult_old[np.asarray(r["rings"],np.int32)]),"new":metrics(adult[np.asarray(r["rings"],np.int32)])} for r in roots],"failures":fail,"scope":"Actual original true round native root body transported along buried R4 root path; original root first collars and exact deepest ends preserved. Whole original native affected triangles and local strict crossing at all changed saved and linear midpoint age stations. No native launch or shaded art claim."}
dest=P/f"{k}-r5-rounded-original-root-body-all-age-stock-proof.json"
with dest.open("x") as f:json.dump(data,f,sort_keys=True,separators=(',',':'))
print('proof',dest.name,hashlib.sha256(dest.read_bytes()).hexdigest(),'failures',len(fail),flush=True)
