"""Reconstruct exact previously source-proved mature contact field values
as meaningful readable per-original-actor metre arrays (not opaque native
binary or transport split). Independent reconstruction verifies every f32
field, stable source order and all original unchanged XY except actual wood
deflection. No native Blender launch or existing source change."""
import sys,json
from pathlib import Path
import numpy as np
from r6_actual_mature_donor_ground_contact_source_v2 import P,B,fields,read_inputs,R3,extract_keys,source_arrays,local_face_triangles,oldground,digest,sha
def run(k):
 assert np.__version__=="2.2.4"
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);from botanical_geometry import lamina
 n=json.loads((B/"paired-r6-side-root-mantle-matched-optical-source"/"Paired-R6-Actual-Native-Local-Neutral-Proof.json").read_bytes())[k]["actual_master"];stem="Autumn-Gold-Ginkgo-Living-Crests-and-Fissures-v5.2r6"if k=="ginkgo"else"American-Sweetgum-Living-Crests-and-Fissures-v4.1r6";base="autumn-gold-ginkgo-v52r6-living-crests-and-fissures"if k=="ginkgo"else"american-sweetgum-v41r6-living-crests-and-fissures";a=B/(base+"-native-author-first")/(stem+".blend");r=B/(base+"-native-reopen-first")/"Native-Lifecycle-Readback.json";keys,p=extract_keys(a,r,n,[19]);adult=keys[19];roots,rids,trunk,_=source_arrays(meta,dense,off,flat);tri,_=local_face_triangles(len(adult),off,flat,rids,trunk[:10][trunk[:10]>=0]);cache=B/R3[k]["cache"]/"Original-Organ-Rows.json";rows=[q for q in json.loads(cache.read_bytes())[0]if q["spur"]!=-1]
 prev=P/f"{k}-Actual-R6-Mature-Physical-Ground-Contact-Source-v2-Proof.json";old=json.loads(prev.read_bytes());records=[]
 for i in range(4):
  v,f,m=lamina(k,i);q=[r for r in rows if r["variant"]==i];land,en,w=fields(k,q,adult,np.asarray(v,np.float32),f,tri);w["variant"]=i;expected=old["actual_four_original_donor_variant_contact_witnesses"][i]
  assert w==expected,"exact prior actual V2 physical source contact, no approximation"
  stable=np.asarray([x["index"]for x in q],np.int32);orig=oldground(q,adult);changed=np.flatnonzero(np.any(orig[:,:2]!=land[:,:2],axis=1));xy=[[int(stable[j]),float(land[j,0]),float(land[j,1])]for j in changed]
  rec={"schema":"anuxeve.rare-tree.readable-mature-donor-contact-per-original-native-actor.v1","species":k,"original_native_actor":f"Leaf and falling cohort {i}","variant":i,"actual_prior_exact_source_contact_proof_sha256":sha(prev),"row_count":len(stable),"original_stable_id_order_sha256":digest(stable),"original_exact_adult_ground_field_sha256":digest(orig),"exact_new_ground_field_sha256":digest(land),"exact_actual_mature_release_enable_field_sha256":digest(en),"ground_height_m_original_row_order":[float(x)for x in land[:,2]],"actual_wood_deflected_nearby_landing_xy_m":xy,"actual_distinct_source_wood_deflection_records":w["actual_physical_wood_deflection_records"],"scope":"Readable metres by exact existing native actor stable row order; XY unchanged except actual physically clear old root deflection, Z true exact full donor physical floor-contact source. No opaque binary."}
  reconstructed=orig.copy();reconstructed[:,2]=np.asarray(rec["ground_height_m_original_row_order"],np.float32);idx={int(x):j for j,x in enumerate(stable)}
  for sid,x,y in rec["actual_wood_deflected_nearby_landing_xy_m"]:reconstructed[idx[sid],:2]=[x,y]
  assert np.array_equal(reconstructed,land) and digest(reconstructed)==w["actual_exact_mature_new_ground_field_sha256"]
  z=P/f"{k}-Actual-R6-Mature-Ground-Contact-Actor{i}-Readable-Field.json"
  with z.open("x")as w0:json.dump(rec,w0,sort_keys=True,separators=(",",":"));w0.write("\n")
  records.append({"file":z.name,"sha256":sha(z),"bytes":z.stat().st_size,"rows":len(stable)})
  print(k,i,len(stable),z.stat().st_size,sha(z),flush=True)
 f=P/f"{k}-Actual-R6-Mature-Readable-Contact-Field-Manifest.json"
 with f.open("x")as w:json.dump({"species":k,"actual_exact_source_geometry_proof_sha256":sha(prev),"actual_current_R6_master_sha256":n["encoded_sha"],"actual_current_R6_stock_sha256":n["readback_sha"],"actual_original_actor_tables":records,"scope":"Exact four natural actor-source readable metric contact tables, per-native source actor stable row order, independently rebuilt whole f32 fields. Preserve earlier native and source; native author separate."},w,sort_keys=True,indent=2);w.write("\n")
 print(k,"manifest",sha(f),flush=True)
if __name__=="__main__":run(sys.argv[1])
