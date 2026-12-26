from pathlib import Path
import sys,json,hashlib,itertools
import numpy as np
from root_r4_actual_section_read import B,P,read_actual,metrics
k=sys.argv[1];keys,old,roots,rids,trunk,hosts,meta,dense,off,flat,x,y=read_actual(k)
from grounded_root_relief import grade
from exact_local_crossing import local_face_triangles,screen
import rounded_buttress_geometry_retained_lower as geom
src=keys[19];older=old[19]
tri,fs=local_face_triangles(len(src),off,flat,rids,trunk[:9][trunk[:9]>=0])
print('actual old',k,screen(src,tri,fs),flush=True)
for w in (0.,.18,.32,.43,.56,.70):
 out,ww=geom.reshape(src,older,roots,meta,1.,k,first_blend=w)
 ch=np.flatnonzero(np.any(out!=src,axis=1));assert not np.any(np.isin(ch,hosts))
 d=screen(out,tri,fs)
 print(json.dumps({"blend":w,"changed":len(ch),"cross":d["strict_nonadjacent_cross_pairs"],"above":d["strict_above_grade_cross_pairs"],"face_ids":d["above_grade_face_ids"][:20]}),flush=True)
 if d["strict_nonadjacent_cross_pairs"]==0:
  evidence=[]
  for rr in roots:
   a=np.asarray(rr["rings"],np.int32);evidence.append({"axis":rr["axis"],"root_before":metrics(src[a]),"root_rounded_candidate":metrics(out[a])})
  dest=P/f"{k}-adult-rounded-buttress-retained-lower-trial.json";j={"species":k,"first_blend":w,"actual_parent_master_sha256":x["source_compressed_sha256"],"actual_parent_key_sha256":hashlib.sha256(src.tobytes()).hexdigest(),"candidate_key_sha256":hashlib.sha256(out.tobytes()).hexdigest(),"changed":len(ch),"strict_gate":d,"roots":evidence}
  with dest.open("x") as f:json.dump(j,f,indent=2,sort_keys=True)
  print("candidate",dest.name,hashlib.sha256(dest.read_bytes()).hexdigest(),flush=True)
  break
