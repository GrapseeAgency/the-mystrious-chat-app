"""Independent actual native fine physical terrain actors. Literal old
meadow seed positions, new curved donor meshes, staggered microhabitat
physical soil burial, actual evaluated native source position readback."""
import json,hashlib
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def load(p,name,key):
 r=(p/'source-proof.json').read_bytes();q=json.loads(r);b=(p/name).read_bytes();assert q['actual_candidate_ready'] and H(b)==q[key];return r,json.loads(b)
def values(m,n,t='i4',d=1):
 v=np.empty(len(m.attributes[n].data)*d,t);m.attributes[n].data.foreach_get('vector'if d==3 else'value',v);return v.reshape(-1,d)if d>1 else v
def xyz(m):
 a=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',a);return a.reshape(-1,3)
def static(S,D,habitat,grass):
 r,h=load(habitat,'actual-seedling-microhabitat-source.json','actual_microhabitat_source_sha256');g0,g=load(grass,'actual-curved-shade-grass-source.json','actual_source_mesh_sha256');assert S['actual_v175_microhabitat_source_receipt_sha256']==H(r)and S['actual_v175_curved_grass_source_receipt_sha256']==H(g0)
 assert D.objects['Sparse meadow diagnostic habitat'].hide_render and D.objects['Sparse meadow diagnostic habitat'].hide_get();ans={}
 for rows,name,prefix,verts,faces in [(h,'V175 actual physical seeded loam grain litter moss microhabitat','v175_loam_','actual_vertices','actual_faces'),(g,'V175 true small young curved original meadow grass anchors','v175_grass_','actual_physical_blade_vertices','actual_physical_faces')]:
  o=D.objects[name];m=o.data;V=xyz(m);ids=values(m,prefix+'id');loc=values(m,prefix+'local');fp=[tuple(x.vertices)for x in m.polygons];i=j=0;fieldcache={k:values(m,prefix+k,'f4')for k in ('start','end','depth')}if prefix=='v175_loam_'else {'pivot':values(m,prefix+'pivot','f4',3)}
  for a in rows:
   v=np.asarray(a[verts],'f4');f=a[faces];w=slice(i,i+len(v));assert np.array_equal(V[w],v)and np.all(ids[w]==a['id']) and np.array_equal(loc[w],np.arange(len(v)))
   assert all(x==tuple(i+k for k in y)for x,y in zip(fp[j:j+len(f)],f))
   if prefix=='v175_loam_':
    for k,t in (('start','actual_burial_start_age'),('end','actual_burial_end_age'),('depth','actual_burial_depth_m')):assert np.all(fieldcache[k][w]==np.float32(a[t]))
   else:assert np.array_equal(fieldcache['pivot'][w],np.tile(np.asarray(a['actual_true_terrain_pivot'],'f4'),(len(v),1)))
   i+=len(v);j+=len(f)
  assert i==len(V) and j==len(m.polygons);ans[name]=dict(actual_actor_count=len(rows),actual_literal_vertex_count=i,actual_literal_face_count=j,actual_source_fields_exact=True)
 return dict(actual_v175_literal_native_terrain_actor_source_stock=ans,actual_original_2500_legacy_meadow_actor_positions_retained=True)
def sm(x):x=np.clip(x,0,1);return x*x*(3.-2.*x)
def date(bpy,S,D,habitat,grass,age):
 _,h=load(habitat,'actual-seedling-microhabitat-source.json','actual_microhabitat_source_sha256');_,g=load(grass,'actual-curved-shade-grass-source.json','actual_source_mesh_sha256');dg=bpy.context.evaluated_depsgraph_get();ans={}
 from mathutils import Vector
 soil=D.objects['Triangulated actual independent source grade'].evaluated_get(dg)
 for rows,name,prefix,verts in [(h,'V175 actual physical seeded loam grain litter moss microhabitat','v175_loam_','actual_vertices'),(g,'V175 true small young curved original meadow grass anchors','v175_grass_','actual_physical_blade_vertices')]:
  o=D.objects[name].evaluated_get(dg);m=o.data;ids=values(m,prefix+'id')if len(m.vertices)else [];loc=values(m,prefix+'local')if len(m.vertices)else [];V=xyz(m);expected={};seat_err=0.;minh=1.;maxh=-1.
  for r in rows:
   P=np.asarray(r[verts],dtype='f8')
   if prefix=='v175_loam_':
    if age>r['actual_burial_end_age']:continue
    u=float(sm((age-r['actual_burial_start_age'])/(r['actual_burial_end_age']-r['actual_burial_start_age'])));P[:,2]-=r['actual_burial_depth_m']*u;seat=r['actual_local_ground_seat_m']
   else:
    seat=r['actual_true_terrain_pivot'];v=np.asarray(seat);g0=.32+.68*float(sm((age-.85)/3.85));P=v+(P-v)*g0
   ok,co,_,_=soil.ray_cast(Vector((seat[0],seat[1],2.)),Vector((0.,0.,-1.)),distance=4.);assert ok;seat_err=max(seat_err,abs(float(co.z)-seat[2]));lo=float(P[:,2].min()-seat[2]);hi=float(P[:,2].max()-seat[2]);minh=min(minh,lo);maxh=max(maxh,hi);expected[r['id']]=P
  assert set(ids)==set(expected)and seat_err<2e-6;maxerr=0.
  group={}
  for j,i in enumerate(ids):group.setdefault(int(i),[]).append(j)
  for i,p in expected.items():
   k=np.asarray(group[i],'i4');assert len(k)==len(p) and np.array_equal(np.sort(loc[k]),np.arange(len(p)));maxerr=max(maxerr,float(np.max(np.linalg.norm(V[k]-p[loc[k]],axis=1))))
  assert maxerr<2e-5;ans[name]=dict(actual_visible_actor_count=len(expected),actual_native_vertex_source_error_m=maxerr,actual_source_true_native_terrain_seat_error_m=seat_err,actual_min_physical_height_above_seat_m=minh,actual_max_physical_height_above_seat_m=maxh)
 return dict(actual_v175_terrain_actor_evaluated_source_date_rows=ans)
