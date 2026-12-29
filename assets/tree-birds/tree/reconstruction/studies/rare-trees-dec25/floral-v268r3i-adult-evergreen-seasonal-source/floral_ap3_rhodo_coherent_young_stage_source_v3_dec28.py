"""Actual larger young Rhodo stages with six-axis monotonic physical
candidate, original living foliage donors, dynamic original terminal bud
role, prior V4c baseline. Source only; no native/whole-life claim."""
import ast,json,hashlib,math,random,types
from pathlib import Path
import numpy as np
from plant_graph import graph,length_fraction,source_mounted_tracks,depth_fraction,along
from vascular_skin_final import Skin
from animation_plan import branch_rows,scale_rows,visibility_rows,evaluated_scalar_rows,pioneer_rows,upper_individual_leaf_rows,foliage_rows,wind_bin,wind_samples
from juvenile_arrangement import JUVENILE_ARRANGEMENT,flex_upper_blade
from juvenile_foliage_spacing import JUVENILE_FOLIAGE_SPACING,flex_foliage_member
from rhododendron_crown_orientation import rho_crown_roll,rho_cluster_signature
from floral_ap3_rhodo_dec28_qualified_artist_candidate import QUALIFIED_LEAVES
from floral_ap3_rhodo_terminal_preformed_blade_unfold_dec28 import apply as terminal
from floral_ap3_rhodo_v4c_leaf4674_physical_early_rest_dec28 import apply as rest
from floral_ap3_rhodo_young_free_lateral_internodes_v4b_dec28 import source
from floral_ap3_rhodo_young_crown_monotonic_envelope_v2_dec28 import apply as monotonic
from floral_ap3_rhodo_terminal_4621_true_neck_dec28 import pose as terminal_pose
from floral_ap3_rhodo_true_pioneer_and_lateral_seats_dec28 import pioneer as true_pioneer,lateral as true_lateral
from floral_ap3_rhodo_living_tip_primordia_dec28 import live_tip_poses
from floral_ap3_rhodo_supported_living_tip_v2_dec28 import build
from floral_ap3_juvenile_root_transition_dec28 import transition
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class Mats(dict):
 def __missing__(self,k):self[k]=len(self);return self[k]
def rows_at(s,f):
 k='upper'if s.get('individual_upper')else 'pioneer'if s.get('interim')else 'foliage';c=scale_rows(upper_individual_leaf_rows(s)if k=='upper'else pioneer_rows(s)if k=='pioneer'else foliage_rows(s));w=evaluated_scalar_rows(c,f);h=next(v for q,v in reversed(visibility_rows(c))if q<=f);return k,w,h

def stage(f):
 assert f in(85,115,145,188);slug='rhododendron-arboreum';cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug);raw=skin.positions(f);tracks=source_mounted_tracks(skin,axes,sites,slug,[f]);Q,oldstation,_=source(skin,raw,f);Z,station,meta=monotonic(skin,Q,f,np.asarray(raw));assert all(x['pass_free_arc']for x in meta);b=cfg['base_radius']*depth_fraction(axes[0],f);O=transition(skin,Q,f,b);N=transition(skin,list(map(tuple,Z)),f,b);assert O.faces==N.faces
 M=Mats();org=types.ModuleType('actual_rho_full_young_stage');s=(E/'organs.py').read_text();exec(compile(s.replace('from mathutils import Vector','from floral_ap3_source_vector_double_dec28 import Vector'),str(E/'organs.py'),'exec'),org.__dict__)
 pred=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py';assert sha(pred)=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7';names={'qt_mul','qt_normal','quat_xyz','matrix','rotation'};nodes=[n for n in ast.parse(pred.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names];rot=next(n for n in nodes if n.name=='rotation');s=ast.unparse(rot).replace('rotation(s, roll)','rotation(s, roll, frame)').replace('], 115)','], frame)').replace('matrix(host) @ matrix(wind)','matrix(wind) @ matrix(host)');nodes=[ast.parse(s).body[0]if n.name=='rotation'else n for n in nodes];ns=dict(np=np,math=math,wind_bin=wind_bin,wind_samples=wind_samples,evaluated_scalar_rows=evaluated_scalar_rows);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(pred),'exec'),ns)
 upper=JUVENILE_ARRANGEMENT[slug];fol=JUVENILE_FOLIAGE_SPACING.get(slug,{});old={};new={};affected=[];idx={k:[j for j,(a,k0,c)in enumerate(skin.descriptors)if a==3446 and k0==k]for k in(14,15)}
 # Later original branches use legacy native curves outside integrated
 # skin. Preserve original path/radii/clock and shift rigidly with original
 # parent site; actual native curve surface explicitly held.
 def inherited(a,u,fn):
  if a in skin.plans:return np.asarray(fn(a,u))
  x=axes[a];assert x.parent>=0;return inherited(x.parent,x.station,fn)
 legacy=[]
 for a in axes:
  if a.id in skin.plans:continue
  length,dep=branch_rows(a);l=evaluated_scalar_rows(length,f);d=evaluated_scalar_rows(dep,f)
  if l<=0 or d<=0:continue
  od=inherited(a.id,a.station,oldstation);nd=inherited(a.id,a.station,station);P0=np.asarray(a.points)+od;P1=P0+nd;legacy.append(dict(axis=a.id,parent=a.parent,original_birth=a.birth,original_end=a.end,actual_original_length_scalar=l,actual_original_depth_scalar=d,actual_old_source_path_sha256=phash(P0),actual_new_source_path_sha256=phash(P1),actual_original_radii_sha256=hashlib.sha256(np.asarray(a.radii,dtype='<f8').tobytes()).hexdigest(),actual_native_curve_surface_held=True,actual_rigid_attachment_delta_m=nd.tolist()))
 for i,s in enumerate(sites):
  k,w,h=rows_at(s,f)
  if h:continue
  v=s['variant'];g=org.juvenile_upper_leaf_geo(True,cfg,v,M)if k=='upper'else org.pioneer_geo(True,cfg,v,M)if k=='pioneer'else org.adult_annual_foliage_geo(True,cfg,v,M)[0]
  if i in upper:_,pitch,roll=upper[i];flex_upper_blade(g,pitch,roll)
  if i in fol:
   for member,pitch,roll in fol[i]:flex_foliage_member(g,True,member,pitch,roll)
  if i in QUALIFIED_LEAVES:
   vv,p,r=QUALIFIED_LEAVES[i];assert vv==v;w115=rows_at(s,115)[1];t=max(0.,min(1.,w/max(1e-12,w115)));dose=t*t*(3.-2.*t);flex_upper_blade(g,p*dose,r*dose)
  terminal(g,i,s,w,f);rest(g,i,s,w,f);roll=s['real_leaf_azimuth']if k=='upper'else rho_crown_roll(s,rho_cluster_signature(g))if k=='foliage'else 0.
  loc=np.asarray(s['point'])+np.asarray(dict(tracks[i])[f]if i in tracks else(0.,0.,0.))+inherited(s['axis'],s['station'],oldstation);P=w*np.asarray(g.v)@ns['rotation'](s,roll,f).T+loc;d=inherited(s['axis'],s['station'],station);V=P+d;key='leaf-'+str(i);old[key]=dict(points=P,faces=g.f)
  if i==4621:
   assert k=='foliage'and s['axis']==3446 and length_fraction(axes[3446],f)>.999999;V,neck=terminal_pose(V,Z[idx[15]],Z[idx[14]]);affected.append(dict(name=key,site=i,axis=s['axis'],kind=k,original_scale=w,actual_neck=neck))
  elif i in (4619,4620,4624):
   assert k=='pioneer';V,mount=true_pioneer(V,skin,Z,s,f,g.leaf_pivots);affected.append(dict(name=key,site=i,axis=s['axis'],kind=k,original_scale=w,actual_persistent_node_mount=mount))
  elif i==2290:
   assert k=='foliage';V,mount=true_lateral(V,skin,Z,s,f);affected.append(dict(name=key,site=i,axis=s['axis'],kind=k,original_scale=w,actual_lateral_mount=mount))
  elif np.linalg.norm(d)>1e-10:affected.append(dict(name=key,site=i,axis=s['axis'],kind=k,original_scale=w,actual_rigid_owner_delta_m=d.tolist()))
  new[key]=dict(points=V,faces=g.f)
  if affected and affected[-1]['name']==key:affected[-1]['actual_neck_vertices']=list(range(32))if k=='foliage'else [j for lo,hi,*_ in g.leaf_pivots for j in range(lo,min(lo+18,hi))]
 tips_old={x['axis']:x for x in live_tip_poses(skin,Q,f)};tips_new={x['axis']:x for x in live_tip_poses(skin,list(map(tuple,Z)),f)};assert set(tips_old)==set(tips_new)
 for a,p in tips_old.items():
  name='tip-'+str(a);g=build(p,org,M);h=build(tips_new[a],org,M);old[name]=dict(points=g['points'],faces=g['faces']);new[name]=dict(points=h['points'],faces=h['faces']);assert fhash(g['faces'])==fhash(h['faces'])
  if phash(g['points'])!=phash(h['points']):affected.append(dict(name=name,axis=a,kind='tip',original_scale=p['scale'],actual_neck_vertices=list(h['base_ring'])+list(h['cap_ring'])))
 rng=random.Random(cfg['seed']+503);g=org.Geo();S=.026;org.tube(g,[(0,0,0),(0,0,S*.5),(0,0,S)],[.0021,.0016,.001],M['twig_rho'],7)
 for k in range(3):org.leaf(g,True,(0,0,S*(k+1)/3),k*2.399963,.037+.012*k,.012,.006,.05+.10*k,rng,M,True)
 def host(t):t=np.asarray(t);t=t/np.linalg.norm(t);return ns['matrix'](np.array((1+t[2],-t[1],t[0],0.)))
 q,t=along(axes[0].points,.0125);w=evaluated_scalar_rows(scale_rows([(1,.88),(35,1),(102,.77),(151,.00001),(720,.00001)]),f)
 if w>.00001:old['seed']=dict(points=w*np.asarray(g.v)@host(t).T+q,faces=g.f);new['seed']=old['seed']
 g=org.Geo();org.ellipsoid(g,(0,0,.012),(.0055,.0050,.013),M['leaf_new'],10,7)
 for k in range(3):org.leaf(g,True,(0,0,.006+k*.002),k*2.399963,.018+.003*k,.0045,.002,rng.uniform(.8,1.1),rng,M,True)
 u=length_fraction(axes[0],f);q,t=along(axes[0].points,u);w=evaluated_scalar_rows(scale_rows([(1,.72),(65,1),(axes[0].end-6,1),(axes[0].end+4,.00001),(720,.00001)]),f)
 if w>.00001:
  last=max(k for a,k,c in skin.descriptors if a==0);ids=[j for j,(a,k,c)in enumerate(skin.descriptors)if a==0 and k==last];d=np.asarray(Q)[ids].mean(0)-np.asarray(raw)[ids].mean(0);e=Z[ids].mean(0)-np.asarray(Q)[ids].mean(0);old['main-meristem']=dict(points=w*np.asarray(g.v)@host(t).T+q+d,faces=g.f);new['main-meristem']=dict(points=old['main-meristem']['points']+e,faces=g.f)
  if np.linalg.norm(e)>1e-10:affected.append(dict(name='main-meristem',axis=0,kind='main-meristem',original_scale=w,actual_rigid_owner_delta_m=e.tolist(),actual_neck_vertices=list(range(62))))
 if f==115:
  p=json.load(open(D/'floral-ap3-rhodo-free-lateral-v4c-native-composed-source-dec28-proof.json'));assert phash(O.points)==p['new_root_raw_sha256'];by={r['name']:r for r in p['actual_compound_actor_geometry']};assert all(n in old and phash(old[n]['points'])==x['raw_f32_hash']and fhash(old[n]['faces'])==x['faces_sha256']for n,x in by.items())
 return skin,O,N,old,new,affected,meta,legacy
