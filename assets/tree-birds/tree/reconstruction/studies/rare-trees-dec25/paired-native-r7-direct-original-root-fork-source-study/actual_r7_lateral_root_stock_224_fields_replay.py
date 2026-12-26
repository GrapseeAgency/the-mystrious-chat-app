"""Exact original current R7 local native source topology/key/material and
selection census; stock NumPy deterministic 20-key replay of full39 strict
source candidate. New root material attributes are computed from actual
native DATA arrays, not approximate old chart fits. No native launch."""
import sys,json
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;Y=B/"paired-native-young-root-birth-physical-source-study";sys.path[:0]=[str(Y),str(B/"paired-native-r7-curved-true-root-surface-source-study")]
from actual_r7_root_strip_source_pilot import read_inputs,AGES,source_arrays,sha,digest,face_topology
from read_actual_r7_broad_foot_native_keys import actual
from ginkgo_young_root_birth_physical_geometry_v2 import reshape as young
from direct_original_root_fork_geometry_v4 import layout,reshape
from actual_r7_native_wood_mesh_attribute_inventory_v3 import actual_layers
from direct_lateral_root_physical_bark_fields import fields,NAMES
def run(k):
 assert np.__version__=="2.2.4"
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);keys,p=actual(k,list(range(20)));adult=keys[19];roots,rids,trunk,_=source_arrays(meta,dense,off,flat);nv=len(adult);params,O,F,M,aff,v=layout(roots,adult,off,flat,roles)
 proof=P/f"{k}-Actual-Current-R7-Direct-Physical-Visible-Lateral-Root-Full-Source-Pilot.json";d=json.loads(proof.read_bytes());assert not d["failures"]and d["actual_source_topology_sha256"]=={"offset":digest(O),"indices":digest(F),"roles":digest(M)} and d["actual_new_lateral_root_socket_params"]==params
 exp={q["index"]:q for q in d["actual_all_source_gate_rows"]if q["kind"]=="saved"};refs=None
 if k=="ginkgo":refs=json.loads((Y/"ginkgo-Actual-Original-R6-Root-Directional-Reference.json").read_bytes())["original_exact_native_root_direction_reference"]
 rows=[];newadult=None
 for i,a in enumerate(AGES):
  old=keys[i];base=young(old,refs,roots,trunk,hosts,a)[0]if k=="ginkgo"else old;new,detail=reshape(base,params,v,a);q=exp[i]
  assert digest(old)==q["actual_original_R7_native_sha256"]and digest(base)==q["actual_same_original_root_body_after_proven_young_source_sha256"]and digest(new)==q["actual_new_lateral_root_candidate_sha256"]and np.array_equal(new[hosts],old[hosts])
  rows.append({"index":i,"age":a,"actual_current_parent_source_key_sha256":digest(base),"actual_stock_candidate_key_sha256":digest(new)})
  if i==19:newadult=new
 inventory,arrays=actual_layers(k);source=P/f"{k}-Actual-R7-Native-Original-Wood-Mesh-Layer-Inventory-v3.json";assert inventory==json.loads(source.read_bytes());old={}
 for n in NAMES:
  typ,c,data=arrays["POINT"][n];v0=np.frombuffer(data,dtype="<f4");assert c==nv and len(v0)==nv*(3 if typ==48 else 1);old[n]=v0.reshape(nv,3)if typ==48 else v0
 new,w=fields(old,newadult,params)
 def select(dom,n):
  ty,c,b=arrays[dom][n];assert ty==50 and len(b)>=c;z=np.frombuffer(b,dtype=np.uint8,count=c);assert np.all(z<=1);return z.astype(bool)
 edge=np.frombuffer(arrays["EDGE"][".edge_verts"][2],dtype="<i4").reshape(-1,2);edgeid=np.minimum(edge[:,0],edge[:,1]).astype(np.int64)*len(newadult)+np.maximum(edge[:,0],edge[:,1]);nxt=np.arange(len(F),dtype=np.int64)+1;nxt[O[1:]-1]=O[:-1];ids=np.minimum(F,F[nxt]).astype(np.int64)*len(newadult)+np.maximum(F,F[nxt]);unique=np.unique(ids);keep=np.isin(edgeid,unique);app=unique[~np.isin(unique,edgeid)];newedge=np.vstack((edge[keep],np.column_stack((app//len(newadult),app%len(newadult))).astype(np.int32)));assert len(newedge)==len(unique) and np.count_nonzero(~keep)==2
 removed=set(d["actual_original_removed_face_ids"]);facekeep=np.asarray([i for i in range(len(roles))if i not in removed],np.int32);mat=np.frombuffer(arrays["FACE"]["material_index"][2],dtype="<i4");corners=np.frombuffer(arrays["CORNER"][".corner_vert"][2],dtype="<i4");assert np.array_equal(mat,roles)and np.array_equal(corners,flat)
 select_point=select("POINT",".select_vert");select_edge=select("EDGE",".select_edge");select_face=select("FACE",".select_poly");sharp=select("FACE","sharp_face")
 newface_select=np.r_[select_face[facekeep],np.zeros(len(M)-len(facekeep),bool)];newface_sharp=[sharp[facekeep]]
 # New root faces inherit their actual parent's original smooth/flat
 # material tissue, never assign a different shading to hide seams.
 for z in params:
  f0,f1=z["native_old_source_socket_faces"];assert sharp[f0]==sharp[f1];newface_sharp.append(np.full(49,sharp[f0],bool))
 newface_sharp=np.concatenate(newface_sharp);assert len(newface_sharp)==len(M)
 d0={"schema":"anuxeve.rare-tree.r7-direct-lateral-root-stock224-native-mesh-physical-fields.v1","species":k,"numpy":np.__version__,"actual_direct_full_age_source_proof_sha256":sha(proof),"actual_native_wood_layer_inventory_sha256":sha(source),"actual_20_stock_exact_candidate_keys":rows,"actual_old_original_native_field_sha256":{n:digest(old[n])for n in NAMES},"actual_new_complete_candidate_field_sha256":{n:digest(new[n])for n in NAMES},"actual_original_material_fields_prefix_exact":True,"actual_new_root_local_physical_bark_field_witnesses":w,"actual_original_native_edge_count":len(edge),"actual_retained_original_edge_count":int(keep.sum()),"actual_new_complete_edge_count":len(newedge),"actual_new_complete_edge_construct_order_sha256":digest(newedge),"actual_old_retained_edge_indices_sha256":digest(np.flatnonzero(keep).astype(np.int32)),"actual_old_retained_face_count":len(facekeep),"actual_old_retained_face_indices_sha256":digest(facekeep),"actual_original_point_selection_sha256":digest(select_point),"actual_original_edge_selection_sha256":digest(select_edge),"actual_original_face_selection_sha256":digest(select_face),"actual_original_face_sharp_sha256":digest(sharp),"actual_new_point_selection_sha256":digest(np.r_[select_point,np.zeros(len(newadult)-nv,bool)]),"actual_new_edge_selection_construct_order_sha256":digest(np.r_[select_edge[keep],np.zeros(len(app),bool)]),"actual_new_face_selection_sha256":digest(newface_select),"actual_new_face_sharp_sha256":digest(newface_sharp),"actual_old_original_topology_and_material_addresses_exact":True,"scope":"Exact stock source f32 old/new topology and age key replay; five original native material attribute values preserved byte exact, added true physical root charts and old original native selection/face shading retained. Native author/actual visual review still required."}
 out=P/f"{k}-Actual-R7-Direct-Lateral-Root-Stock-224-Physical-Native-Mesh-Field-Proof.json"
 with out.open("x")as f:json.dump(d0,f,sort_keys=True,indent=2);f.write("\n")
 print(k,sha(out),"new mesh",len(newadult),len(M),"old edges removed",int(np.count_nonzero(~keep)),flush=True)
if __name__=="__main__":run(sys.argv[1])
