"""Exact stored native R6 young cambial root birth anatomy, not rendered.
Source census of original root body/collar station centers, physical radius,
orientation and actual original local strict crossings across early stored
keys/midpoints. No new Blender or source edit."""
import sys,json
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;sys.path.insert(0,str(B/"paired-native-r7-curved-true-root-surface-source-study"))
from actual_r7_root_strip_source_pilot import read_inputs,AGES,extract_keys,source_arrays,local_face_triangles,screen,sha,digest
from grounded_root_relief import grade
def unit(x):return x/max(float(np.linalg.norm(x)),1e-14)
def run(k):
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);native=json.loads((B/"paired-r6-side-root-mantle-matched-optical-source"/"Paired-R6-Actual-Native-Local-Neutral-Proof.json").read_bytes())[k]["actual_master"];stem="Autumn-Gold-Ginkgo-Living-Crests-and-Fissures-v5.2r6"if k=="ginkgo"else"American-Sweetgum-Living-Crests-and-Fissures-v4.1r6";base="autumn-gold-ginkgo-v52r6-living-crests-and-fissures"if k=="ginkgo"else"american-sweetgum-v41r6-living-crests-and-fissures";a=B/(base+"-native-author-first")/(stem+".blend");r=B/(base+"-native-reopen-first")/"Native-Lifecycle-Readback.json"
 keys,p=extract_keys(a,r,native,list(range(10))+[19]);roots,rids,trunk,_=source_arrays(meta,dense,off,flat);nv=len(keys[19]);tri,fs=local_face_triangles(nv,off,flat,rids,trunk[:16][trunk[:16]>=0]);dirs={};mapping={}
 for rt in roots:
  i=rt["axis"];ring=np.vstack((rt["collars"],rt["rings"]));q=keys[19][ring].astype(float);c=q.mean(1);d=unit(c[5,:2]-c[2,:2]);dirs[i]=d
  for j,s in enumerate(ring):
   for l,v in enumerate(s):mapping[int(v)]=(i,j-2,l)
 rows=[]
 def probe(x,age,kind):
  w=screen(x,tri,fs);data=[]
  for rt in roots:
   ax=rt["axis"];ids=np.vstack((rt["collars"],rt["rings"]));q=x[ids].astype(float);C=q.mean(1);D=dirs[ax];S=np.array([-D[1],D[0]]);rad=C[:,:2]@D;lat=C[:,:2]@S;g=q[:,:,2]-grade(q[:,:,0],q[:,:,1]);extent=np.ptp((q[:,:,:2]-C[:,None,:2])@S,axis=1);length=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
   body=meta["axes"][ax]
   data.append({"axis":ax,"native_birth_age":body["start"],"native_mature_age":body["full"],"actual_adult_direction":D.tolist(),"original_centres_m":C.tolist(),"original_radial_positions_m":rad.tolist(),"original_lateral_positions_m":lat.tolist(),"original_centreline_arclength_m":length.tolist(),"original_cross_section_lateral_width_m":extent.tolist(),"original_top_above_grade_m":g.max(1).tolist(),"original_bottom_below_grade_m":g.min(1).tolist()})
  f=[]
  for j in w["above_grade_face_ids"]:
   ix=flat[off[j]:off[j+1]];f.append({"face":j,"root_axis_station_sectors":[mapping.get(int(v),None)for v in ix]})
  rows.append({"age":age,"kind":kind,"actual_native_source_sha256":digest(x),"actual_strict_raw_old_root_origin":w,"actual_raw_old_cross_face_root_mapping":f,"roots":data});print(k,round(age,6),kind,w["strict_nonadjacent_cross_pairs"],flush=True)
 for i in range(10):
  if i:probe(((keys[i-1].astype(float)+keys[i].astype(float))*.5).astype(np.float32),(AGES[i-1]+AGES[i])*.5,"midpoint")
  probe(keys[i],AGES[i],"saved")
 out=P/f"{k}-Actual-R6-Original-Young-Root-Birth-Source-Census.json"
 with out.open("x")as f:json.dump({"species":k,"actual_current_exact_R6_native":p,"actual_young_root_source_rows":rows,"scope":"Actual exact original native R6 stored/midpoint root anatomy and original raw strict crossing, no new native launch/source changes."},f,sort_keys=True,separators=(",",":"));f.write("\n")
 print(k,sha(out),flush=True)
if __name__=="__main__":run(sys.argv[1])
