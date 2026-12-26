"""Reuse exact earlier native full-lifecycle biological stock verifier.
Only topology declaration counts are explicitly extended for two proved new
welded lateral roots: original note/counts remain unchanged and independently
checked. New connected whole native mesh, directed edges, stable original
hosts and actual seven original root seats all remain checked. During the
same two evaluated existing adult dates, measure new physical lateral root
sections against original native floor without redundant native evaluation.
"""
import json,hashlib
import numpy as np
from r6_living_side_root_body_v2 import soil_floor_bounds
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def run(oldscript,scriptsha,scene,species,oldnv,oldfaces,oldedges,newnv,newfaces,newedges,params):
 body=oldscript.read_bytes();need(hashlib.sha256(body).hexdigest()==scriptsha,"exact existing independent native lifecycle source")
 t=body.decode()
 def rep(a,b):
  nonlocal t
  need(t.count(a)==1,"exact original stock native source anatomy count/host anchor");t=t.replace(a,b)
 rep('g["total_wood_vertices"]==nv and g["faces"]==F and len(m.vertices)==nv','g["total_wood_vertices"]==ORIGINAL_NV and g["faces"]==ORIGINAL_F and nv==NEW_NV and F==NEW_F and len(m.vertices)==NEW_NV')
 rep('"native_welded_parent_sockets":g["welded_parent_sockets"]','"native_welded_parent_sockets":g["welded_parent_sockets"]+2,"native_original_welded_parent_sockets":g["welded_parent_sockets"],"native_new_direct_lateral_root_welds":2')
 rep(f'micro["native_closed_edges"]=={oldedges}', 'micro["native_closed_edges"]==NEW_E and micro["native_surface_faces"]==NEW_F and micro["native_surface_vertices"]==NEW_NV')
 rep('micro["native_root_burial_f"+str(f)]=rw','micro["native_root_burial_f"+str(f)]=rw;micro["native_new_direct_lateral_root_burial_f"+str(f)]=lateral_sections(vs)')
 def lateral_sections(vs):
  out=[]
  for p in params:
   ids=np.asarray(p["new_ring_ids"],np.int32);q=vs[ids];lo,hi=soil_floor_bounds(q[:,:,0],q[:,:,1]);tops=(q[:,:,2]-hi).max(1);bottom=(q[:,:,2]-lo).min(1)
   need(tops[0]>.003 and tops[1]>.001 and np.all(bottom<-.002)and tops[-1]<-.008 and tops[-2]<-.005,"actual new real native lateral root visible near parent and thick gradually buried physical tip")
   out.append({"original_parent_axis":p["axis"],"actual_native_true_floor_crest_mm":(tops*1000.).tolist(),"actual_native_true_floor_bottom_mm":(bottom*1000.).tolist(),"actual_native_new_root_vertices":[int(x)for x in ids.reshape(-1)]})
  return out
 env={"__name__":"exact_extended_native_original_biology_stock","__file__":str(oldscript),"ORIGINAL_NV":oldnv,"ORIGINAL_F":oldfaces,"NEW_NV":newnv,"NEW_F":newfaces,"NEW_E":newedges,"lateral_sections":lateral_sections}
 exec(compile(t,oldscript.name,"exec"),env);return env["check"](scene,species,newnv)
