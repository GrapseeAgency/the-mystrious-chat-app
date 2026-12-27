"""Independent actual native V1751 shaft topology and physical source
coordinate stock. All old raw source face IDs except actual 16 refined,
true welded physical neck and 128 new faces, source first leaf node exact."""
import json,hashlib,collections
from pathlib import Path
import numpy as np
from maple_v1751_exact_curve_parameters_native_v17521 import parameters
from maple_v173_actual_first_opposite_node_attachment import seat,fraction
def H(b):return hashlib.sha256(b).hexdigest()
def source(p):
 r=(p/'source-proof.json').read_bytes();q=json.loads(r);b=(p/'actual-curved-internode-native-source.json').read_bytes();assert q['actual_candidate_ready']and H(b)==q['actual_curved_internode_source_sha256'];return r,json.loads(b)
def attr(m,n,t='i4'):
 a=m.attributes[n];v=np.empty(len(a.data),t);a.data.foreach_get('value',v);return v
def xyz(m):
 a=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',a);return a.reshape(-1,3)
def static(S,D,source_dir,F):
 r,p=source(source_dir);assert S['actual_v1751_curved_internode_source_receipt_sha256']==H(r);o=D.objects['V175 literal first internode physical subdivision source'];m=o.data;A=p['actual_source_old_lower_ring3_ids'];B=p['actual_source_old_upper_ring4_ids'];N=p['actual_source_new_original_vertex_offset'];ids=[A]+[[N+j*16+k for k in range(16)]for j in range(7)]+[B];flat=[i for row in ids for i in row];map0={i:j for j,i in enumerate(flat)};faces=[tuple(map0[i]for i in x)for x in p['actual_source_new_faces']]
 assert len(m.vertices)==144 and len(m.polygons)==128 and np.array_equal(attr(m,'source_vertex_id'),flat) and np.array_equal(attr(m,'source_face_id'),np.arange(len(F),len(F)+128));assert all(tuple(f.vertices)==x for f,x in zip(m.polygons,faces));assert np.array_equal(attr(m,'V175 lower living ring vertex'),A*9) and np.array_equal(attr(m,'V175 upper living ring vertex'),B*9) and np.array_equal(attr(m,'V175 internode axial row','f4'),np.repeat(np.arange(9,dtype='f4'),16));assert o.hide_render
 g=D.objects['Visible continuous wood with actual event caps'].modifiers[0].node_group;merge=[n for n in g.nodes if n.bl_idname=='GeometryNodeMergeByDistance'];assert len(merge)==1 and abs(merge[0].inputs['Distance'].default_value-1e-7)<1e-10 and merge[0].mode=='ALL';assert merge[0].inputs['Selection'].links and len([n for n in g.nodes if n.bl_idname=='GeometryNodeJoinGeometry'])==1
 return dict(actual_v1751_literal_curve_donor_face_vertex_ids_exact=True,actual_v1751_original_shared_endpoint_merge_graph_verified=True,actual_v1751_raw_donor_vertex_count=144,actual_v1751_raw_physical_face_count=128)
def date(bpy,S,D,source_dir,Q,F,V,age):
 _,p=source(source_dir);old_expected={i for i,x in enumerate(F)if x['start']<age<=x['end']};a=p['actual_actual_first_source_node'];on=a['actual_original_birth_age']<age<2.6;newF=p['actual_source_new_faces'];N=p['actual_source_new_original_vertex_offset'];newIds=set(range(len(F),len(F)+len(newF)))if on else set();remove=set(p['actual_source_replaced_face_schedule_ids'])if on else set();expected=(old_expected-remove)|newIds;dg=bpy.context.evaluated_depsgraph_get();w=D.objects['Visible continuous wood with actual event caps'].evaluated_get(dg).data;ids=attr(w,'source_face_id');vid=attr(w,'source_vertex_id');assert set(ids)==expected and len(ids)==len(expected);target=V
 if on:
  ts,bend,amp,span=parameters(Q,V,age,a);A=p['actual_source_old_lower_ring3_ids'];B=p['actual_source_old_upper_ring4_ids'];lo=V[A];hi=V[B];node=ts[2];new=[]
  for t in ts[1:-1]:
   gain=0. if t<=node else np.sin(np.pi*(t-node)/(1-node))**2;new.extend((lo*(1-t)+hi*t+bend*amp*gain).tolist())
  target=np.vstack((V,np.asarray(new)));assert len(target)==N+112
 else:amp=0.
 for i,f in zip(ids,w.polygons):
  actual=tuple(vid[np.asarray(f.vertices)]);wanted=tuple(F[i]['face'])if i<len(F)else tuple(newF[i-len(F)]);assert actual==wanted or any(actual==wanted[j:]+wanted[:j]for j in range(len(wanted))),(i,actual,wanted)
 # Actual merged welded visible geometry, not merely coincident surfaces.
 assert len(vid)==len(set(vid));edges=collections.Counter(tuple(sorted((a,b)))for f in w.polygons for a,b in zip(list(f.vertices),list(f.vertices)[1:]+list(f.vertices)[:1]));assert all(v==2 for v in edges.values())
 err=float(np.max(np.linalg.norm(xyz(w)-target[vid],axis=1)));assert err<.00057
 return dict(actual_v1751_visible_replaced_old_face_count=len(remove),actual_v1751_visible_new_curved_face_count=len(newIds),actual_v1751_true_actual_welded_visible_edge_pairing=True,actual_v1751_actual_source_curve_amplitude_m=amp,actual_wood_face_id_set_exact=True,actual_wood_max_source_vertex_error_m=err,actual_visible_wood_faces=len(ids))
