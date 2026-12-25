"""Actual upper cambial support and proximal shaft taper focal feasibility.
Two provisional source-derived geometry candidates, not a native author.
Original mature source cap and meristem tip, root-toe support, all branch
centerlines and actual organ ownership retained. Only cross-sectional
radius may change in mature keys, and child bracket rings stay exact.
Support floor is a conservative artistic pipe-area/diameter proxy, not
biomechanical proof or measured real tree allometry.
"""
from pathlib import Path
import hashlib,json,math,ast,sys
import numpy as np
assert len(sys.argv)==3
base=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
root=base/'structural-realism';common=root/'persian-jacaranda-reviewed-v4-v3';src=root/'persian-v42-bare-union-source-audit'
audit=src/'actual_bare_primary_union_shell_audit.py';inter=src/'verify_primary_cap_seating_all_integer_interstage.py'
assert sha(audit)=='eb8e324f73547cb669d963119d1c4bb13e509a586430da56e9da424192fae658'and sha(inter)=='a1bcb8e3fe46d4b68d0173d394e721c84129c621606580acedf65bb67611f4f8'
gatepaths={'jac':('jacaranda-v33-actual-trunk-organ-gate-census.json','c4793862a452ecdad252c52944fb05b4e42fcc30a76c26adfe5a578c34b5f318'),'silk':('persian-v42-actual-trunk-organ-gate-census.json','91088187fb2b2afb6ba9851d1de790dc753c78eca9681314d530711d035c2187')}
gpath=root/'native-upper-cambium-source-study'/gatepaths[slug][0]
# Exact raw source gate census is supplied separately in the durable source closure.
# Worker read-only focal uses the exact note text on stdin if not staged.
if gpath.is_file():gb=gpath.read_bytes()
else:gb=sys.stdin.buffer.read()
assert hashlib.sha256(gb).hexdigest()==gatepaths[slug][1];g=json.loads(gb)
assert g['actual_11_direct_leaf_active_after_425']==0 and g['actual_no_direct_trunk_flowers_or_fruits']
if slug=='jac':
 M='78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369';A='cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f';R='1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849'
 ap=base/'cerrado-jacaranda-study/v33-supported-gradual-decline-efficient-clean-native-source/cerrado-jacaranda-native-v33-supported-gradual-decline-efficient.author.json';arr=common/'jacaranda-v3-offline-precompute-attempt1/corrected-native-ring-arrays.npz';cpath=root/'actual-root-lateral-source-audit/jacaranda-v33-f474-actual-root-lateral-proof.json';C='1523f30c2bc12b329edaa780d7bb59c2169a555031d3fdde0b2c31c0304ec4a6';date=474
else:
 M='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57';A='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8';R='2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a'
 ap=base/'persian-silk-tree/v42-supported-emergence-clean-native-source/persian-silk-tree-native-v42-supported-emergence.author.json';arr=common/'persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz';cpath=root/'actual-root-lateral-source-audit/persian-v42-f738-actual-root-lateral-proof.json';C='aeba7acb0396d8ccadbc38275eeea45b64987fc1cfa4cff1941dd80d5217a73c';date=738
assert sha(ap)==A and sha(arr)==R and sha(cpath)==C and g['source_master_sha256']==M and g['source_author_sha256']==A
a=read(ap);W=a['stable_axis_history'];w=read(cpath)
assert w['source_master_sha256']==M and w['source_author_sha256']==A
prim=[r['axis']for r in w['actual_primary_native_join_rows']];assert len(prim)==(8 if slug=='jac'else 7)
oldq={r['axis']:r for r in w['actual_primary_native_join_rows']}
ns={'np':np,'math':math,'hashlib':hashlib}
for p,names in [(audit,{'sample','triangles','nearest','classify'}),(inter,{'batch_distance'})]:
 parts=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names];assert {n.name for n in parts}==names
 exec(compile(ast.Module(body=parts,type_ignores=[]),p.name,'exec'),ns)
sample=ns['sample'];tri=ns['triangles'];dist=ns['batch_distance']
F=[(j*11+k,j*11+(k+1)%11,(j+1)*11+(k+1)%11,(j+1)*11+k)for j in range(12)for k in range(11)]
F.extend([tuple(range(10,-1,-1)),tuple(12*11+k for k in range(11))])
def metrics(a):
 c=a.astype('f8').mean(1);r=np.sqrt(np.mean(np.sum((a.astype('f8')-c[:,None,:])**2,axis=2),axis=1))
 assert np.all(r>0.);return c,r
def at(x,t):
 v=t*(len(x)-1);j=min(len(x)-2,int(v));return x[j]*(1-v+j)+x[j+1]*(v-j)
def shell(points,parent):
 q=[tri(parent.reshape(-1,3),F,m)[0]for m in(0,1)]
 return np.maximum(dist(points,q[0]),dist(points,q[1]))
def radially(a,target):
 c,r=metrics(a);fac=target/r
 q=a.copy()
 for j in range(len(r)):
  if fac[j]!=1.:q[j]=(c[j]+(a[j].astype('f8')-c[j])*fac[j]).astype('f4')
 return q.astype('f4')
def taper_candidate(trunk,branches,W,prim):
 tc,tr=metrics(trunk);br={i:metrics(branches[i])[1]for i in prim}
 demand={i:float(np.max(br[i][3:8]))for i in prim};stations={i:W[i]['parent_station']for i in prim}
 # Conservative actual visible stem diameter proxy. Approximate area
 # budget, not an absolute hydraulic law. Siblings at virtually same
 # native parent station share the local load. Require parent radius
 # >= each established shaft / .90 and at least 82% RMS area demand.
 need={}
 for i in prim:
  s=stations[i];q=[r for j,r in demand.items()if stations[j]>=s-.02]
  need[i]=max(demand[i]/.90,.82*math.sqrt(sum(r*r for r in q)))
 target=tr.copy()
 for i in sorted(prim,key=lambda i:stations[i],reverse=True):
  u=stations[i]*12.;j=int(u);v=u-j;d=need[i]
  assert 6<=j<=11
  if j==11:target[j]=max(target[j],(d-v*tr[12])/(1.-v))
  else:target[j]=max(target[j],d);target[j+1]=max(target[j+1],d)
 # Never alter root-collar, actual root seats or meristem tip. Preserve
 # monotonically tapering upper trunk and gently resolve isolated necks.
 # Smooth minimum expansion; old ring0,1 and final key tip remain exact.
 for _ in range(12):
  for j in range(11,1,-1):
   # Maintain at least 45% of the actual pre-existing per-station
   # taper rather than creating a cylindrical stem above its collar.
   gap=.002 if j==11 else max(.002,.45*(tr[j]-tr[j+1]))
   target[j]=max(target[j],target[j+1]+gap)
  for j in range(3,11):target[j]=max(target[j],(target[j-1]+target[j+1])*.5-.007)
 assert target[0]==tr[0]and target[1]==tr[1]and target[12]==tr[12]
 assert np.all(np.diff(target)<=1.e-10)and np.max(target-tr)<.115
 assert all(target[j]-target[j+1]>=max(.002,.45*(tr[j]-tr[j+1]))-1.e-10 for j in range(2,11))
 tp=radially(trunk,target);ct,rt=metrics(tp)
 assert np.array_equal(tp[:2],trunk[:2])and np.array_equal(tp[-1],trunk[-1])and float(np.max(np.linalg.norm(ct-tc,axis=1)))<3.e-7
 # Existing primary shafts only. Keep cap and all exact radial/center
 # stations directly supporting any native subordinate child or organ.
 bp={};rows=[]
 for i in prim:
  old=branches[i];c,r=metrics(old);s=stations[i]
  site=[x['parent_station']for x in W if x['parent']==i]
  direct=[x['station']for k in ('leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses')for x in a[k]if x['axis']==i]
  assert site and not direct
  L=int(min(site)*12.);assert 4<=L<=5
  support=float(at(rt,s));assert support>=need[i]-2.e-7
  aim=min(.88*support,1.04*demand[i]);rr=r.copy()
  if r[1]<.90*demand[i]:
   for j in range(1,L):
    v=(j-1)/(L-1);rr[j]=max(r[j],aim*(1-v)+r[L]*v)
  p=radially(old,rr);cc,rp=metrics(p)
  assert np.array_equal(p[0],old[0])and np.array_equal(p[L:],old[L:])and np.max(np.linalg.norm(cc-c,axis=1))<3.e-7
  bp[i]=p;rows.append(dict(axis=i,first_immutable_native_child_bracket_ring=L,old_native_parent_radius_m=float(at(tr,s)),new_native_parent_radius_m=support,actual_existing_distal_shaft_radius_m=demand[i],support_proxy_floor_m=need[i],old_proximal_ring1_radius_m=float(r[1]),candidate_proximal_ring1_radius_m=float(rp[1]),old_proximal_minimum_radius_m=float(np.min(r[1:L])),candidate_proximal_minimum_radius_m=float(np.min(rp[1:L])),actual_new_wood_centroid_delta_m=float(np.max(np.linalg.norm(cc-c,axis=1))),changed_branch_ring_ids=[j for j in range(13)if not np.array_equal(p[j],old[j])]))
 return tp,bp,rows
def area_floor(old,new):
 ratio=[]
 for m in (0,1):
  a=tri(old.reshape(-1,3),F,m)[0];b=tri(new.reshape(-1,3),F,m)[0]
  v=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1);w=np.linalg.norm(np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]),axis=1)
  assert len(v)==len(w)and np.min(v)>0
  ratio.append(float(np.min(w/v)))
 return min(ratio)
with np.load(arr,allow_pickle=False)as z:
 frames=z['axis_0000_dates'];trunk=sample(frames,z['axis_0000_rings'],date).astype('f4')
 branches={i:sample(z['axis_%04d_dates'%i],z['axis_%04d_rings'%i],date).astype('f4')for i in prim}
 target,bp,rows=taper_candidate(trunk,branches,W,prim)
 c,rad=metrics(trunk);c1,rad1=metrics(target);fail=[]
 minarea=area_floor(trunk,target)
 for q in rows:
  i=q['axis'];old=branches[i];p=bp[i]
  o=shell(old[0].astype('f8'),trunk.astype('f8'));n=shell(p[0].astype('f8'),target.astype('f8'))
  assert abs(float(o.max())-oldq[i]['actual_first_cap_max_conservative_parent_skin_distance_m'])<1.e-7
  r0=shell(old[1].astype('f8'),trunk.astype('f8'));r1=shell(p[1].astype('f8'),target.astype('f8'));r2=shell(p[2].astype('f8'),target.astype('f8'))
  q.update(old_cap_max_shell_distance_m=float(o.max()),new_cap_max_shell_distance_m=float(n.max()),old_first_visible_ring_outside_vertex_count=int(np.sum(r0>0.)),new_first_visible_ring_outside_vertex_count=int(np.sum(r1>0.)),new_second_visible_ring_outside_vertex_count=int(np.sum(r2>0.)),new_primary_minimum_triangle_area_ratio=area_floor(old,p))
  minarea=min(minarea,q['new_primary_minimum_triangle_area_ratio'])
  if n.max()>.00015 or r1.size-np.sum(r1>0.)>4 or not np.all(r2>0.):fail.append(dict(axis=i,reason='actual parent shell cap/first emerging shaft geometry guard',cap_distance_m=float(n.max()),first_ring_outside=int(np.sum(r1>0.)),second_ring_outside=int(np.sum(r2>0.))))
 # Focal source direct radius and exact shell witness only. No all-integer
 # collision certification from this limited measurement.
 print(json.dumps(dict(scope='Actual reference-pose pure source upper cambial support and primary taper focal candidate. Source-driven load proxy, not biomechanical science. Original cap, terminal tip, roots, all centerline support, existing organs and prior clock unchanged in candidate. New native author not run. Full all-age interstage and sibling/other wood intersections pending.',source_master_sha256=M,source_author_sha256=A,source_exact_ring_archive_sha256=R,actual_source_join_audit_sha256=C,actual_native_trunk_gate_census_sha256=gatepaths[slug][1],species=a['species'],actual_source_reference_frame=date,original_trunk_ring_radii_mm=(rad*1000).tolist(),candidate_trunk_ring_radii_mm=(rad1*1000).tolist(),actual_trunk_changed_ring_ids=[j for j in range(13)if not np.array_equal(trunk[j],target[j])],actual_trunk_centerline_max_float32_residual_m=float(np.max(np.linalg.norm(c1-c,axis=1))),actual_candidate_max_trunk_vertex_displacement_m=float(np.max(np.linalg.norm(target.astype('f8')-trunk.astype('f8'),axis=2))),actual_minimum_trunk_and_primary_triangle_area_ratio=minarea,actual_source_primary_pose_rows=rows,actual_focal_parent_shell_geometry_failures=fail,actual_focal_parent_shell_geometry_pass=not fail,actual_full_age_and_sibling_collision_proof_pending=True),ensure_ascii=False,separators=(',',':')))
