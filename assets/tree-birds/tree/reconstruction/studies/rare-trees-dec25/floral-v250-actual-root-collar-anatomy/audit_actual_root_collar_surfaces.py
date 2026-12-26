"""Bounded actual stored native root/collar and same-grade surface census.
Actual accepted Cam V24731; Rhodo prior accepted V246 shall be separately
labelled until actual current V24731 exists. Real one-level stock limit
subpatches from exact original native float32 body and actual unchanged
soil source, no bpy, native render, path disclose or source geometry edit.
"""
import sys,json,math,hashlib,os,collections,bisect,resource
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
P=ROOT/'floral-v245-young-branch-anatomy-source';E=ROOT/'floral-pair-engine-v2.3-root-ribs';V246=ROOT/'floral-v246-mature-cambial-union-source';L=ROOT/'floral-v244-apical-evaluated-skin-source';APICAL=ROOT/'floral-v2421-apical-runtime-source'
for p in (E,APICAL,L,P,V246):sys.path.insert(0,str(p))
from plant_graph import graph
from sealed_cambial_skin_v246 import SealedSkinV246
from root_refinement import RootTerrain
from surface_floor import MeshGrade
from limit_apical_seats import LimitSubdivision
import read_current_v2441_cambial_keys as reader
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
MANIFEST={
'camellia-japonica':('native-v24731-living-cambium-owner-clean','Camellia-Japonica-Winter-Rose-v2.4.7.3.1-Living-Cambium-Owner-Continuity.blend','39c27e4a53e2aa0879774c47078cc479b0ef89c277501bd84560a12cb663bccb',29247343,'native-v24731-living-cambium-owner-clean-reopen','d9604607b4fe861531dc47be9b57b23d380c455b67f85f471f49c0820d606f23','Current actual accepted V24731 source'),
'rhododendron-arboreum':('native-v246-cambial-union-growing-flower-clean','Rhododendron-Arboreum-Crimson-Corymb-v2.4.6-Cambial-Unions-Growing-Flower-Seats.blend','3ec935547ab83c2b77beb7930c777953c82e25b262a013a7a5cf919bd3bb2aaf',42808625,'native-v246-cambial-union-growing-flower-clean-reopen','4eb8767457402052c84334144f8aa05f3fc8d327697fe1b4b2eccbaa226c805e','Earlier actual accepted V246 root/body source; not current V24731 native')
}
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,x):return tuple(v*x for v in a)
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a):return math.sqrt(sum(x*x for x in a))
def unit(a):
 n=norm(a);return mul(a,1/n)if n>1e-14 else None
def mean(values):
 vs=list(values);return tuple(sum(p[j]for p in vs)/len(vs)for j in range(3))
def face_n(q):
 # Same shell winding and actual one-level tessellated subpatch vertices.
 return unit(add(cross(sub(q[1],q[0]),sub(q[2],q[0])),cross(sub(q[2],q[0]),sub(q[3],q[0]))))
def percent(vals,t):
 if not vals:return None
 vals=sorted(vals);return vals[round(t*(len(vals)-1))]
def statistics(v):
 return dict(samples=len(v),median_deg=percent(v,.50),p90_deg=percent(v,.90),max_deg=max(v)if v else None,over_75deg=sum(x>75 for x in v),over_100deg=sum(x>100 for x in v))
def inspect(slug):
 subpath,name,dig,size,rd,rhash,scope=MANIFEST[slug];p=ROOT/slug/rd/'native-reopen-receipt.json';assert sha(p)==rhash
 rr=json.loads(p.read_text());reader.SPECS[slug]=(subpath,name,dig,size);native=reader.CambialKeys(slug);cfg,axes,sites=graph(slug);skin=SealedSkinV246(cfg,axes,slug);assert tuple(skin.faces)==native.faces and skin.proof==rr['whole_connected_skin']
 rootids={a.id for a in axes if a.kind=='root'};idx_to_ring={i:q for i,q in enumerate(skin.descriptors)}
 def parts(face):
  return {idx_to_ring[i][0]for i in face}
 def lower(v):
  i,k,j=idx_to_ring[v];return i==0 and skin.plans[i]['us'][k]<=.17
 localfaces=[i for i,f in enumerate(native.faces)if parts(f)&rootids or (0 in parts(f) and all(lower(v)for v in f))]
 cc=LimitSubdivision(native.faces,[]);stencils={};edges=collections.defaultdict(list);needed=set();classes={}
 for i in localfaces:
  f=native.faces[i];q=parts(f);root=q&rootids
  typ='actual_root_mixed_trunk_junction'if root and 0 in q else('actual_root_rib_tissue'if root else 'actual_lower_trunk_tissue')
  patch=cc.patch(i);cc.patches[i]=patch
  for j,q0 in enumerate(patch):
   key=(i,j);classes[key]=(typ,min(root)if root else 0);stencils[key]=q0
   for d,v in enumerate(q0):
    needed.update(v);edge=tuple(sorted((id(v),id(q0[(d+1)%4]))));edges[edge].append(key)
 needed.update(i for i,q in idx_to_ring.items()if q[0]in rootids or lower(i))
 sample=native.subset(sorted(needed));frames=sorted(native.coords);terrain=RootTerrain(cfg,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid]);proof=[]
 for frame in (85,180,365,720):
  f0=frames[bisect.bisect_right(frames,frame)-1];f1=frames[bisect.bisect_left(frames,frame)];t=(frame-f0)/(f1-f0)if f0!=f1 else 0.
  values={i:tuple(a+(b-a)*t for a,b in zip(sample[f0][i],sample[f1][i]))for i in needed}
  def point(st):return tuple(sum(v*values[i][j]for i,v in st.items())for j in range(3))
  q={k:tuple(point(x)for x in st)for k,st in stencils.items()}
  visible={k:max(z-grade.low(x,y)for x,y,z in vs)>1e-5 for k,vs in q.items()};normals={k:face_n(vs)for k,vs in q.items()if visible[k]}
  turns=collections.defaultdict(list);hard=[]
  for e,sides in edges.items():
   if len(sides)!=2:continue
   a,b=sides;u=normals.get(a);v=normals.get(b)
   if u is None or v is None:continue
   typ='actual_root_mixed_trunk_junction'if any(classes[k][0]=='actual_root_mixed_trunk_junction'for k in sides)else('actual_root_rib_tissue'if any(classes[k][0]=='actual_root_rib_tissue'for k in sides)else'actual_lower_trunk_tissue')
   theta=math.degrees(math.acos(max(-1.,min(1.,sum(x*y for x,y in zip(u,v))))));turns[typ].append(theta)
   if theta>75 and typ=='actual_root_mixed_trunk_junction':hard.append(dict(actual_source_original_faces=[a[0],b[0]],actual_root_ids=sorted({classes[k][1]for k in sides}-{0}),actual_visible_limit_normal_turn_deg=theta,actual_visible_near_grade_patch_centers_m=[mean(q[k])for k in sides]))
  rootnotes=[]
  for aid in sorted(rootids):
   own=[k for k in q if classes[k][1]==aid and classes[k][0]=='actual_root_rib_tissue'];v=[p for k in own for p in q[k] if p[2]-grade.low(p[0],p[1])>1e-5];allv=[p for k in own for p in q[k]];assert allv
   rootnotes.append(dict(root=aid,visible_surface_patches=sum(visible[k]for k in own),peak_actual_above_grade_m=max(z-grade.low(x,y)for x,y,z in allv),actual_outer_visible_radius_m=max((math.hypot(x,y)for x,y,z in v),default=0.)))
  # True complete native basal ring coordinates, measure angular shape around
  # original living trunk center. Ring sectors missing actual root sockets
  # remain excluded, not silently interpolated into a false smooth cylinder.
  ringrows=[]
  for k,u in enumerate(skin.plans[0]['us']):
   if u>.17:continue
   rs=[i for i,(a0,k0,_)in idx_to_ring.items()if a0==0 and k0==k];ps=[values[i]for i in rs]
   if len(ps)<8:continue
   center,_,_=skin.paths[0].at(u)if frame>=85 else (mean(ps),None,None)
   rad=[math.hypot(x-center[0],y-center[1])for x,y,z in ps];z=percent([p[2]for p in ps],.5)
   ringrows.append(dict(source_trunk_station=u,actual_ring_visible_z_m=z,actual_retained_ring_sample_count=len(ps),actual_ring_radial_min_m=min(rad),actual_ring_radial_mean_m=sum(rad)/len(rad),actual_ring_radial_max_m=max(rad),actual_ring_asymmetry_ratio=max(rad)/max(min(rad),1e-7)))
  proof.append(dict(frame=frame,actual_native_body_key_bracket=[f0,f1],actual_root_and_lower_trunk_one_level_limit_visible_normal_turns={ty:statistics(vals)for ty,vals in turns.items()},actual_root_mixed_seam_hardest_visible_turns=sorted(hard,key=lambda x:-x['actual_visible_limit_normal_turn_deg'])[:24],actual_source_root_rib_surface_contact=rootnotes,actual_native_basal_trunk_ring_radial_profiles=ringrows))
 return dict(species=slug,scope=scope,actual_source_local_native_sha256=dig,actual_source_full_stock_receipt_sha256=rhash,actual_native_stored_topology_identical=True,actual_original_root_grade_unchanged=True,actual_real_root_collar_limit_source_faces=len(localfaces),actual_real_root_collar_limit_subpatches=len(stencils),actual_source_previous_stock_root_contact=rr['v22_actual_root_terrain_contact'],source_measurements=proof)
if __name__=='__main__':
 assert len(os.sched_getaffinity(0))==1 and 'bpy'not in sys.modules
 resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(100,100));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 out=D/'actual-root-collar-true-stored-limit-census.json';assert not out.exists()
 result={'scope':'Actual read-only native stored body geometry root zone local limit tessellation, derived source physical evidence only, no visual/native render/revision. Cam exact current, Rho prior explicitly.','species':[inspect(slug)for slug in MANIFEST]}
 out.write_text(json.dumps(result,indent=2)+'\n')
 for d in result['species']:
  print(d['species'],[(q['frame'],q['actual_root_and_lower_trunk_one_level_limit_visible_normal_turns'].get('actual_root_mixed_trunk_junction'),[(x['root'],x['visible_surface_patches'])for x in q['actual_source_root_rib_surface_contact']])for q in d['source_measurements']],flush=True)
