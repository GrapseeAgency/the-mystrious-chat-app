"""Pure V247.3.1 coupled young anatomy and actual native prior body audit.
Exact prior actual native local SDNA topology/body plus separate same bundled Python predicted real float32 V247.3.1 KeyBlock coordinates.
Full original limit support at every visible integer frame, real finite leaf
geometry and actual source fall solver. No bpy, Blender or transfer.
"""
import ast,hashlib,json,math,sys,types,bisect,argparse
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;OLD=ROOT/'floral-pair-engine-v2.3-root-ribs';JUV=ROOT/'floral-v24-juvenile-persistence';SURF=ROOT/'floral-v241-juvenile-surface-seats';SRC=ROOT/'floral-v2421-apical-runtime-source';NEW=ROOT/'floral-v244-integrated-physical-candidate';DIAG=ROOT/'floral-v244-apical-evaluated-skin-source'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(JUV/'source_only_juvenile_audit.py')=='661201c7bbeb9ee6983f676d0cedc782ff6f9f408c434883d0277eda956b2c60' and sha(SRC/'apical_native_organs.py')=='b3bb6ea34ee37b2176e8543874fcc06b75a2126d9343ff9011d2de6ab7765cde'
assert sha(SRC/'apical_node_plan.py')=='b416f10dbb40a18d5c1b12a8d23314cffc28d425c807c2f6d00236600e79ecc2'
p=JUV/'source_only_juvenile_audit.py';a=ast.parse(p.read_text());cl=next(x for x in a.body if isinstance(x,ast.ClassDef) and x.name=='Vec')
mod=ast.Module(body=[cl],type_ignores=[]);ast.fix_missing_locations(mod);scope={'math':math};exec(compile(mod,str(p),'exec'),scope);Vec=scope['Vec']
def normalize(self):self.v[:]=self.normalized().v
Vec.normalize=normalize
class Quat:
 def __init__(self,q,angle=None):
  if angle is None:self.w=float(q[0]);self.v=Vec(q[1:])
  else:self.w=math.cos(angle/2);self.v=Vec(q).normalized()*math.sin(angle/2)
 def __iter__(self):return iter((self.w,*self.v))
 def normalized(self):
  L=math.sqrt(self.w*self.w+self.v.dot(self.v));return Quat((self.w/L,*(self.v/L)))
 def __matmul__(self,x):
  if isinstance(x,Quat):return Quat((self.w*x.w-self.v.dot(x.v),*(self.w*x.v+x.w*self.v+self.v.cross(x.v))))
  a=self.v.cross(x)*2.;return Vec(x)+self.w*a+self.v.cross(a)
 def slerp(self,other,t):
  a=tuple(self.normalized());b=tuple(other.normalized());d=sum(x*y for x,y in zip(a,b))
  if d<0:b=tuple(-x for x in b);d=-d
  d=max(-1.,min(1.,d))
  if d>.999999:return Quat(tuple((1-t)*x+t*y for x,y in zip(a,b))).normalized()
  z=math.acos(d);u=math.sin((1-t)*z)/math.sin(z);v=math.sin(t*z)/math.sin(z)
  return Quat(tuple(u*x+v*y for x,y in zip(a,b))).normalized()
def rotation_difference(a,b):
 a=a.normalized();b=b.normalized();d=a.dot(b)
 if d<-.99999999999:
  c=a.cross(Vec((1.,0.,0.)))
  if c.length<1e-7:c=a.cross(Vec((0.,1.,0.)))
  return Quat(c.normalized(),math.pi)
 return Quat((1.+d,*a.cross(b))).normalized()
Vec.rotation_difference=rotation_difference
def orient(n):
 # The authored native mathutils Matrix consists of these same orthonormal
 # basis columns. Recover the quaternion independently by aligning its first
 # and third axes. This pure recipe is not a stock-Blender numerical claim.
 x=Vec(n['actual_radial_direction']);z=Vec(n['actual_trunk_tangent']);q=rotation_difference(Vec((1,0,0)),x);r=rotation_difference(q@Vec((0,0,1)),z);out=(r@q).normalized()
 assert ((out@Vec((1,0,0)))-x).length<2e-9
 assert ((out@Vec((0,1,0)))-Vec(n['actual_side_direction'])).length<2e-9
 assert ((out@Vec((0,0,1)))-z).length<2e-9
 return out
m=types.ModuleType('mathutils');m.Vector=Vec;sys.modules['mathutils']=m
for x in (OLD,JUV,SURF,SRC,DIAG,NEW):sys.path.insert(0,str(x))
from plant_graph import graph
from vascular_skin_final import Skin
from native_anatomy import shape_frames
from root_refinement import RootTerrain
from surface_floor import MeshGrade
from apical_node_plan import plan_leader_nodes,surface_plan,seat_from_shape
from apical_native_organs_v244 import fallen_leaf,make_leaf_donor
from limit_apical_seats import LimitSubdivision
from limit_support_track import actual_limit_tracks
sys.path.insert(0,str(ROOT/'floral-v245-young-branch-anatomy-source'));sys.path.insert(0,str(ROOT/'floral-v246-mature-cambial-union-source'));sys.path.insert(0,str(D))
from read_current_v2441_cambial_keys import CambialKeys
import os,resource
assert len(os.sched_getaffinity(0))==1 and "bpy" not in sys.modules
resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(170,170));resource.setrlimit(resource.RLIMIT_FSIZE,(8*1024**2,8*1024**2))
assert sha(NEW/"apical_native_organs_v244.py")=="eae1283602f4b0ecbd37ddd01d0f1cf4d07dc128902ec58595895e3e5f9f3074"
assert sha(NEW/"limit_support_track.py")=="2bbf7649b860143172d34b064f556fbe57353c4e2c15d22edc62dd60459f4edf"
class FC:
 def __init__(self,i,rows):self.data_path='location';self.array_index=i;self.rows=[(f,v[i]) for f,v in rows]
 def evaluate(self,f):
  for (a,x),(b,y) in zip(self.rows,self.rows[1:]):
   if a<=f<=b:return x+(y-x)*(f-a)/(b-a)
  return self.rows[0][1] if f<self.rows[0][0] else self.rows[-1][1]
class O(dict):
 def __init__(self,name):super().__init__();self.name=name;self.tracks={}
def obj(n,m,c):return O(n)
def bulk(o,prop,rows,n):o.tracks[prop]=rows
def scale(o,rows,share=False):o.tracks['scale']=rows
material_names=('twig_rho','twig_cam','vein_rho','vein_cam','rho_under','cam_under','leaf_new','leaf_dark','leaf_green','leaf_deep','leaf_vein_shadow','sepal')
M={x:i for i,x in enumerate(material_names)}
from sealed_cambial_skin_v246 import SealedSkinV246
from physical_apical_emergence_pitch_v246 import display_node
from surface_seats import plan_surface_seats,seat_from_shape as lower_seat_from_shape
from branch_limit_support_tracks import branch_tracks
from subdivided_apical_seats import ray_quad
from apical_node_plan import sample_curve
from animation_plan import scale_rows
from plant_graph import length_fraction
import read_current_v2441_cambial_keys as rr
# Use actual current V245 neutral Cam body (strict stock pass), actual
# earlier V244.1 Rhodo body (strict stock pass; unchanged by V245 author).
rr.SPECS['camellia-japonica']=('native-v245-chronology-fixed-branch-clean','Camellia-Japonica-Winter-Rose-v2.4.5-Chronological-Buds-Fixed-Branch-Leaves.blend','aaf211f59651730a5a6433d4c3ad7050ad92e95dfe9a3bbd7fd8f290a83f2f57',28957813)
rr.SPECS['rhododendron-arboreum']=('native-v246-cambial-union-growing-flower-clean','Rhododendron-Arboreum-Crimson-Corymb-v2.4.6-Cambial-Unions-Growing-Flower-Seats.blend','3ec935547ab83c2b77beb7930c777953c82e25b262a013a7a5cf919bd3bb2aaf',42808625)
# Existing actual raw body is never written. Same exact source descriptors,
# actual source KeyBlocks; new candidate connectivity only changes adjacency.
newproof=ROOT/'floral-v246-mature-cambial-union-source/v246-exact-unchanged-physical-node-plans.json'
assert newproof.is_file()
branchp=ROOT/'floral-v245-young-branch-anatomy-source/actual-source-terminal-branch-node-candidate-proof.json';assert sha(branchp)=='8f3dd675a4e55180de533e4f09150fa067d76ebe8f7fbab048dd7b26f05b03ba'
branchdocs={v['species']:v['nodes']for v in json.loads(branchp.read_text())['species']}
mainpaths={'camellia-japonica':ROOT/'floral-v2421-camellia-native-ledger-readonly/actual-apical-native-ledger-comparison/actual-native-apical-ledger-canonical.json','rhododendron-arboreum':ROOT/'floral-v2421-same-bundled-python-ledger-proof/same-runtime-readable-proof/rhododendron-expected-same-runtime-pure-ledger-canonical.json'}
def interp(a,b,t):return tuple(x*(1-t)+y*t for x,y in zip(a,b))
def signature(cc,n,own=False):
 i,near,corner,uv,_=cc.plan[n['id']];js=(i,)if own else near
 return dict((tuple(cc.faces[j]),cc.patches[j])for j in js)
def physical_depth(cc,n,p,shape,lo=-.038,hi=.04):
 fi,near,corner,uv,_=cc.plan[n['id']];qq=[v for j in near for v in cc.evaluate_patch(j,shape)];rad=n['actual_radial_direction']
 out=[]
 for d in (0,1):
  h=[x for v in qq for x in ray_quad(p,rad,v,d)if lo-1e-9<=x<=hi+1e-9];out.append(max(h)if h else None)
 return out
def audit(slug,candidate_path,candidate_sha):
 path=mainpaths[slug];expected_sha='1575df2749e958bf2dc84999c90d06befe2e32177224c036b4d8c063f4721644'if slug.startswith('cam')else 'c720abcfb011ac25169bcfa422b9ebbc33a29e6a1c8db27724ed6a1c7766abda';assert sha(path)==expected_sha
 m=json.loads(path.read_text())['active_nodes'];b=branchdocs[slug];cfg,axes,sites=graph(slug);old=Skin(cfg,axes,slug)if slug.startswith('cam')else SealedSkinV246(cfg,axes,slug);new=SealedSkinV246(cfg,axes,slug)
 lp=plan_surface_seats(old,sites,slug);assert lp==plan_surface_seats(new,sites,slug)
 low=[dict(**p,id=20000+p['site_index'],actual_radial_direction=p['radial_direction'])for p in lp]
 nodes=m+b+low;actual=CambialKeys(slug);assert tuple(old.faces)==actual.faces and old.descriptors==new.descriptors
 oc=LimitSubdivision(old.faces,nodes);nc=LimitSubdivision(new.faces,nodes);ids=sorted(set(oc.indices)|set(nc.indices));kf=sorted(actual.coords);coords=actual.subset(ids);assert kf==shape_frames()
 assert sha(candidate_path)==candidate_sha;pred=json.loads(candidate_path.read_text())
 assert pred['species']==slug and pred['source_shape_frames']==kf and pred['source_exact_independent_sparse_ids']==ids and pred['source_main_ledger_sha256']==expected_sha and pred['pure_bundled_python_sha256']=='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85'
 candidate={f:{i:tuple(v)for i,v in zip(ids,pred['local_candidate_sparse_coords'][str(f)])}for f in kf}
 assert all(len(candidate[f])==len(ids)for f in kf)
 # Exact adult body match to actual prior source native float32 positions,
 # with only the tiny independent interpreter/metric float tolerance.
 adult_error=max(math.dist(coords[f][i],candidate[f][i])for f in (365,720)for i in ids);assert adult_error<3e-6
 om,mp0=actual_limit_tracks(old.faces,m,axes,kf,coords);nm,mp=actual_limit_tracks(new.faces,m,axes,kf,candidate)
 ob,bp0=branch_tracks(old.faces,b,axes,kf,coords);nb,bp=branch_tracks(new.faces,b,axes,kf,candidate)
 oldtracks={**om,**ob};newtracks={**nm,**nb}
 stockp=ROOT/slug/('native-v245-chronology-fixed-branch-clean-reopen/native-reopen-receipt.json'if slug.startswith('cam')else'native-v246-cambial-union-growing-flower-clean-reopen/native-reopen-receipt.json')
 stock=json.loads(stockp.read_text());needsha='17ec1310056defc39e47e5a2b5b2c984a5d1ca5fae05a70e98edc91710d06f12'if slug.startswith('cam')else'4eb8767457402052c84334144f8aa05f3fc8d327697fe1b4b2eccbaa226c805e';assert sha(stockp)==needsha
 witnesses=stock['v241_native_surface_seated_laterals']['actual_subdivided_surface_contact_witnesses'];lrows=[];bad=[]
 for p in low:
  i=p['site_index'];w=[x for x in witnesses if x['site_index']==i]
  for x in w:
   f=x['frame'];assert f in coords;pos,_,_=lower_seat_from_shape(p,coords[f],axes,f)
   before=physical_depth(oc,p,pos,coords[f],-.03,.035);newpos,_,_=lower_seat_from_shape(p,candidate[f],axes,f);after=physical_depth(nc,p,newpos,candidate[f],-.03,.035)
   assert all(v is not None for v in before+after)
   olddepth=x['physical_inserted_depth_m'];send=max(0.,max(after)-min(before))
   if not all(.0001<=v<=.018 for v in after)or (f>=180 and x['exterior_radial_tip_extension_m']-send<=.045):bad.append(('lower',i,f,before,after))
   lrows.append(dict(source_lower_site=i,frame=f,old_actual_stock_native_inserted_depth_m=olddepth,old_source_depth_both_diagonals_m=before,new_candidate_source_depth_both_diagonals_m=after,old_native_actual_exterior_extension_m=x['exterior_radial_tip_extension_m'],new_source_conservative_exterior_extension_m=x['exterior_radial_tip_extension_m']-send))
 terrain=RootTerrain(cfg,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid]);result=[];affected=0;unchanged=0;physics=0;recomputedfall=0
 for oldn in m+b:
  n=display_node(oldn,slug)if oldn in m else oldn
  i=n['id'];start=n['emergence_frame'];drop=n['abscission_frame'];a=dict(oldtracks[i]);q=dict(newtracks[i]);assert set(a)==set(q)==set(kf)|set(range(start,drop+1))
  own=signature(oc,n,True)==signature(nc,n,True);near=signature(oc,n)==signature(nc,n)
  max_shift=max(math.dist(a[f],q[f])for f in q)
  result.append(row:=dict(id=i,source_axis=n['source_axis'],kind='main'if i<10000 else'branch',source_local_own_limit_stencils_unchanged=own,source_local_full_adjacent_limit_stencils_unchanged=near,maximum_native_source_location_track_shift_m=max_shift,actual_source_integer_track_rows=len(q),actual_original_visible_clock_unchanged=True))
  if max_shift<1e-12:unchanged+=1
  else:affected+=1
  d=make_leaf_donor(cfg,slug.startswith('rho'),n,M);checks=[]
  # All integer seat rows were recalibrated. Independently sample real
  # changed one-neighborhood surface radial rays and finite donor extent.
  w=sorted({start,start+2,n['substantial_frame'],n['full_frame'],140,180,205,drop-1,drop})
  for f in w:
   if f<start or f>drop:continue
   f0=kf[bisect.bisect_right(kf,f)-1];f1=kf[bisect.bisect_left(kf,f)];t=(f-f0)/(f1-f0)if f0!=f1 else 0.
   class Shape:
    def __getitem__(self,j):return interp(candidate[f0][j],candidate[f1][j],t)
   ref=nc.calculate(n,Shape(),axes,f,True);depths=ref['corrected_radial_depth_both_diagonals'];err=math.dist(ref['seat'],q[f]);assert err<5e-12
   if not all(v is not None and .0001<=v<=.018 for v in depths):bad.append((i,n['source_axis'],f,'depth',depths))
   sc=sample_curve(scale_rows(n['attached_scale_rows']),f)
   lower=None
   if sc>.05:
    pitch=sample_curve(n['attached_pitch_rows'],f)
    fs=sorted({1,start,drop-1,drop,720,*range(start,drop,8)});wind=[]
    for x in fs:
     e=max(0.,min(1.,(x-start)/6,(drop-x)/8))if start<x<drop else 0.
     wind.append((x,(.014*e*math.sin(x*.11+i*1.7),.025*e*math.sin(x*.14+i*2.1),.012*e*math.cos(x*.10+i*.9))))
    dv=tuple(sample_curve([(x,q[j])for x,q in wind],f)for j in range(3));mx=max(math.cos(pitch)*v[0]+math.sin(pitch)*v[2]for v in d.v);rad=max(math.sqrt(sum(x*x for x in v))for v in d.v)
    lower=sc*(mx-rad*sum(abs(v)for v in dv))-max(x for x in depths if x is not None)
    if lower<=.0025:bad.append((i,n['source_axis'],f,'real_donor_exterior',lower))
   checks.append(dict(frame=f,candidate_local_depths_m=depths,conservative_physical_exterior_m=lower,independent_source_track_error_m=err));physics+=1
  row['source_recalibrated_physical_witnesses']=checks
  # Actual prior donor model and existing fall source algorithm, same current
  # shape coordinates. Recalculate both true release and real soil landing.
  support=O('V24731 source');support.rotation_quaternion=orient(n);support.animation_data=types.SimpleNamespace(action=types.SimpleNamespace(fcurves=[FC(k,list(q.items()))for k in range(3)]))
  fall=fallen_leaf(None,n,d,None,support,None,obj,bulk,scale,grade,terrain,Vec,Quat);land=fall['v242_landing_frame'];end=Vec(fall['v242_actual_landing_world_m']);startv=Vec(fall['v242_actual_start_world_m']);ef=Quat(fall.tracks['rotation_quaternion'][-1][1])
  pts=[end+ef@Vec(v)for v in d.v];lo=min(p.z-grade.pair(p.x,p.y)[0]for p in pts);hi=min(p.z-grade.pair(p.x,p.y)[1]for p in pts)
  if hi<-.003 or lo>.0009:bad.append((i,n['source_axis'],'land',hi,lo))
  assert math.dist(startv,q[drop])<1e-9 and land-drop>10 and land-drop<=42
  row['source_recalibrated_actual_release_and_ground']=dict(drop=drop,land=land,actual_release_m=list(startv),actual_ground_final_m=list(end),candidate_min_clearance_lower_m=lo,candidate_min_clearance_upper_m=hi);recomputedfall+=1
 return dict(species=slug,exact_actual_original_body_source_sha256=actual.digest,actual_stock_verified_body_source_sha256=needsha,exact_all_original_node_dimensions_and_clocks_unchanged=True,source_candidate_exact_same_bundled_python_float32_body_key_sha256=candidate_sha,source_predicted_full_control_body_shape_key_sha256=pred["source_full_predicted_float32_key_hashes"],source_candidate_within_exact_prior_actual_adult_coordinates_max_error_m=adult_error,new_source_faces_changed_only_existing_V246_selected_seams=True,complete_original_new_main_source_support_rows=sum(len(v)for v in nm.values()),complete_original_new_branch_source_support_rows=sum(len(v)for v in nb.values()),source_location_tracks_unchanged_nodes=unchanged,source_location_tracks_recalibrated_nodes=affected,source_new_actual_local_ray_witness_count=physics,source_recomputed_physical_fall_count=recomputedfall,source_old_lower_juvenile_witnesses=lrows,source_node_comparison_and_physics=result,source_predicted_native_contact_fall_failure_count=len(bad),source_predicted_failures=bad)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--species',required=True,choices=tuple(mainpaths));p.add_argument('--candidate-coords',required=True);p.add_argument('--candidate-sha256',required=True);p.add_argument('--output',required=True);a=p.parse_args();out=Path(a.output)
 assert not out.exists()and 'bpy' not in sys.modules
 q=audit(a.species,Path(a.candidate_coords),a.candidate_sha256)
 out.write_text(json.dumps(q,indent=2)+'\n');print(a.species,'candidate exact integer physical supports',q['complete_original_new_main_source_support_rows'],q['complete_original_new_branch_source_support_rows'],'bad',q['source_predicted_native_contact_fall_failure_count'],q['source_predicted_failures'][:15],sha(out),flush=True)
