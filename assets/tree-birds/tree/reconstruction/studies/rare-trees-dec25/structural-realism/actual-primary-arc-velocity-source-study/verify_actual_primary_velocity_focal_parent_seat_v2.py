"""Small actual source-only focal seating test for highest owner-scale
lag of each proposed primary (and adjacent half frame). Not the full
neighbour/collision or native optical gate. No shared lane required.
"""
from pathlib import Path
import json,hashlib,sys,ast,math,numpy as np
assert len(sys.argv)==3
base=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
root=base/'structural-realism';d=root/'actual-primary-arc-velocity-source-study'
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def read(p):return json.loads(p.read_text())
p=d/'actual-source-velocity-probe-v2-attempt1'/(slug+'-actual-primary-arc-velocity-source-probe.json')
assert sha(p)=={'jac':'7d5965a93e228790a9f39576d83d7a7615d1469126a5603e027b9cccf377b1c4','silk':'d0a6aecfa4eaf4adf7a0dd9ba3e71f2f8cba20c576b3c525ecc52087cbe0a127'}[slug]
q=read(p)
a=root/'persian-jacaranda-reviewed-v4-v3'/('jacaranda-v3-offline-precompute-attempt1'if slug=='jac'else'persian-v4-offline-precompute-attempt1')/'corrected-native-ring-arrays.npz'
t=root/('jacaranda-v31-supported-emergence/jacaranda-v31-offline-emergence-attempt1/jacaranda-v31-actual-emergence-transform-curves.npz'if slug=='jac'else'persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-transform-curves.npz')
top=root/'native-upper-cambium-source-study'/('jacaranda-v33-actual-all-wood-topology.json'if slug=='jac'else'persian-v42-actual-all-wood-topology.json')
assert sha(a)==q['source_exact_ring_archive_sha256']and sha(t)==q['source_exact_old_owner_transform_archive_sha256']and sha(top)=={'jac':'7114b3ff5f75fc2ac8e777d45c41264d2b7d64fbc5a2a96cc7e29ce9167e53c7','silk':'9eb04381698ae9d77e3b241c13f561ec4a3150abf37616cb672593e6ee857b4b'}[slug]
k=root/'native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py';assert sha(k)=='17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8';K={};exec(compile(k.read_bytes(),k.name,'exec'),K)
faces=K['faces'](13,11);v=read(top)['actual_native_topology_shape_groups']['13x11'];loop=np.asarray([i for f in faces for i in f],dtype='i4');offs=np.r_[np.int32(0),np.cumsum([len(f)for f in faces],dtype='i4')].astype('i4');assert hd(loop)==v['actual_corner_sha256']and hd(offs)==v['actual_offsets_sha256']
audit=root/'persian-v42-bare-union-source-audit/actual_bare_primary_union_shell_audit.py';shellbase=root/'persian-v42-trunk-foot-cap-source-study/conservative_trunk_foot_cap_source_bulk_candidate.py'
assert sha(audit)=='eb8e324f73547cb669d963119d1c4bb13e509a586430da56e9da424192fae658'and sha(shellbase)=='6a5274995c9288e2fbcc82a460bd4947de8e67b1cc8b2b0feff4c1caf8666230'
ns={'np':np,'math':math,'rfaces':faces}
for x,names in [(audit,{'sample'}),(shellbase,{'signed_shell_robust','closed_triangles'})]:
 functions=[f for f in ast.parse(x.read_text()).body if isinstance(f,ast.FunctionDef)and f.name in names];assert {f.name for f in functions}==names;exec(compile(ast.Module(body=functions,type_ignores=[]),x.name,'exec'),ns)
sample=ns['sample'];dist=ns['signed_shell_robust']
def shell(x,r):
 a=dist(x,r,0);b=dist(x,r,1);return np.minimum(a,b),np.maximum(a,b)
rows=[];fail=[]
with np.load(a,allow_pickle=False)as z,np.load(t,allow_pickle=False)as u:
 dd=z['axis_0000_dates'];rr=z['axis_0000_rings']
 for x in q['actual_candidate_existing_native_transform_patches']:
  i=x['axis'];d=z['axis_%04d_dates'%i];r=z['axis_%04d_rings'%i];td=u['axis_%04d_dates'%i];os=u['axis_%04d_uniform_scale'%i];ol=u['axis_%04d_location'%i];assert hd(os)==x['actual_original_scale_payload_sha256']and hd(ol)==x['actual_original_location_payload_sha256']
  ss=os.copy();ll=ol.copy()
  for w in x['actual_changed_native_integer_keys']:
   j=w['source_stored_key_index'];assert td[j]==w['source_frame']and os[j]==w['old_scale_float32']and np.array_equal(ol[j],np.asarray(w['old_location_float32_m'],dtype='f4'))
   ss[j]=w['candidate_scale_float32'];ll[j]=w['candidate_location_float32_m']
  assert hd(ss)==x['actual_candidate_scale_payload_sha256']and hd(ll)==x['actual_candidate_location_payload_sha256']
  j=int(np.argmax(os-ss));f=int(td[j])
  for g in(f,float(f)+.5):
   par=sample(dd,rr,g);local=sample(d,r,g)
   g0=float(np.interp(g,td,os));g1=float(np.interp(g,td,ss))
   b=local*g0+np.array([np.interp(g,td,ol[:,k])for k in range(3)]);n=local*g1+np.array([np.interp(g,td,ll[:,k])for k in range(3)])
   assert g0>0 and g1>0 and g1<=g0
   a0,a1=shell(b.reshape(-1,3),par);v0,v1=shell(n.reshape(-1,3),par);bc=shell(b[0].mean(0)[None,:],par)[1][0];nc=shell(n[0].mean(0)[None,:],par)[1][0]
   err=float(np.linalg.norm(b[0].mean(0)-n[0].mean(0)));oe=(a0>.0001).reshape(13,11);ne=(v0>.0001).reshape(13,11);oc=a1[:11]<-.0001;cc=v1[:11]<-.0001
   ok=err<=.0005 and nc<=max(.0001,bc+.0001)and (nc<=.0001 or cc.any())and (v1[:11].max()-a1[:11].max())<=.0001 and (not oc.any()or cc.any())and(not oe.any()or ne.any())and(not oe[-1].any()or ne[-1].any())
   row=dict(axis=i,actual_source_frame=g,actual_old_candidate_scale=[g0,g1],actual_basal_center_motion_m=err,actual_old_candidate_basal_center_signed_parent_skin_m=[float(bc),float(nc)],actual_old_candidate_exterior_vertices=[int(oe.sum()),int(ne.sum())],actual_old_candidate_exterior_tip_vertices=[int(oe[-1].sum()),int(ne[-1].sum())],actual_old_candidate_supported_cap_vertices=[int(oc.sum()),int(cc.sum())],actual_added_worst_parent_cap_clearance_m=float(v1[:11].max()-a1[:11].max()),actual_focal_parent_and_old_exterior_tip_gate_passed=bool(ok))
   rows.append(row)
   if not ok:fail.append(row)
out=dict(scope='Actual source-only dual native face fan parent cap/exterior shoot seat diagnostic at largest real owner lag per selected early primary and adjacent half frame. Full actual whole-wood/sibling/organ station checks and native visual acceptance pending. This is a measured focal gate, no source author or renderer.',source_master_sha256=q['source_master_sha256'],source_velocity_plan_sha256=sha(p),source_topology_sha256=sha(top),actual_source_focal_pose_count=len(rows),actual_focal_parent_seat_rows=rows,actual_failure_rows=fail,actual_all_focal_parent_seat_gates_passed=not fail)
print(json.dumps(out,ensure_ascii=False,indent=2))
