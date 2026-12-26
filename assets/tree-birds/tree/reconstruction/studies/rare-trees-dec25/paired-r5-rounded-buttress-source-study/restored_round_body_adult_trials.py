import sys,json,hashlib,itertools
import numpy as np
from root_r4_actual_section_read import P,read_actual,metrics
k=sys.argv[1];keys,old,roots,rids,trunk,hosts,meta,dense,off,flat,x,y=read_actual(k)
from actual_original_root_body import read_original
from exact_local_crossing import local_face_triangles,screen
import restored_native_round_root_body as geom
orig,source=read_original(k,[19]);src=keys[19];o=orig[19];tri,fs=local_face_triangles(len(src),off,flat,rids,trunk[:9][trunk[:9]>=0])
for first,blend1,body,until in ((0.,.55,.83,8),(0.,.70,.94,8),(0.,.32,.82,8),(0.,.55,.74,8),(0.,.45,.82,6),(0.,.30,.76,6),(.10,.45,.82,7),(0.,.25,.72,8)):
 out,_=geom.reshape(src,o,roots,meta,1.,k,first=first,blend1=blend1,body=body,restore_until=until)
 ch=np.flatnonzero(np.any(out!=src,axis=1));assert not np.any(np.isin(ch,hosts))
 d=screen(out,tri,fs);susp=sum(np.count_nonzero((np.max(out[np.asarray(rt["rings"])][:,:,2],1)>0)) for rt in []) # independent below
 print(json.dumps({"first":first,"blend1":blend1,"body":body,"until":until,"changed":len(ch),"strict":d["strict_nonadjacent_cross_pairs"],"above":d["strict_above_grade_cross_pairs"],"faces":d["above_grade_face_ids"][:12]}),flush=True)
 if d["strict_nonadjacent_cross_pairs"]==0:
  rows=[{"axis":r["axis"],"r4":metrics(src[np.asarray(r["rings"],np.int32)]),"restored":metrics(out[np.asarray(r["rings"],np.int32)]),"true_original":metrics(o[np.asarray(r["rings"],np.int32)])} for r in roots]
  p=P/f"{k}-adult-true-native-round-root-body-candidate.json"
  with p.open("x") as f:json.dump({"species":k,"first":first,"blend1":blend1,"body":body,"until":until,"actual_parent_master_sha256":x["source_compressed_sha256"],"candidate_adult_sha256":hashlib.sha256(out.tobytes()).hexdigest(),"actual_original_source":source,"strict_gate":d,"sections":rows},f,indent=2,sort_keys=True)
  print("candidate",p.name,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True);break
