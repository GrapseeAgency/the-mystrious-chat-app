"""Actual wider Cam young aerial assembly sampled from original life
clock and true physical free ring temporal source. All visible original
actors, complete two living axes, original donors and original leaf
birth/scale/fade. f115 uses exact latest peer-crown/root23 baseline.
Other stages retain original rooted source, no new grade changes claimed.
No native or whole continuous lifecycle acceptance."""
import ast,hashlib,json,math,types,collections,random
from pathlib import Path
import numpy as np
from plant_graph import graph,depth_fraction,length_fraction,source_mounted_tracks
from vascular_skin_final import Skin
from animation_plan import scale_rows,visibility_rows,evaluated_scalar_rows,pioneer_rows,upper_individual_leaf_rows,foliage_rows,wind_bin,wind_samples
from juvenile_arrangement import JUVENILE_ARRANGEMENT,flex_upper_blade
from juvenile_foliage_spacing import JUVENILE_FOLIAGE_SPACING,flex_foliage_member
from camellia_crown_orientation import camellia_crown_roll,cluster_signature
from floral_ap3_camellia_young_free_shoot_internodes_dec28 import source as old_free
from floral_ap3_camellia_live_free_ring_temporal_dec28 import align,shorten
from floral_ap3_camellia_live_owner_mount_table_dec28 import surface_mount
from floral_ap3_camellia_pioneer_true_station_mount_v2_dec28 import mount as true_pioneer_mount
from floral_ap3_camellia_pioneer_mixed_collar_mount_v2_dec28 import mount as true_collar_mount
from floral_ap3_camellia_terminal_woody_neck_dec28 import taper_existing_tube
from floral_ap3_camellia_existing_left_leaf_rest_dec28 import apply as left
from floral_ap3_camellia_young_alternate_blade_unfold_dec28 import apply as unfold
from floral_ap3_camellia_active_2614_alternate_unfold_dec28 import apply as secondary
from floral_ap3_camellia_peer_crown_root23_composed_v2_dec28 import reconstruct as exact_peer
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source';TARGET=(2608,2609)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class Mats(dict):
 def __missing__(self,k):self[k]=len(self);return self[k]
def rows_at(site,frame):
 k='upper'if site.get('individual_upper')else 'pioneer'if site.get('interim')else 'foliage';r=scale_rows(upper_individual_leaf_rows(site)if k=='upper'else pioneer_rows(site)if k=='pioneer'else foliage_rows(site));w=evaluated_scalar_rows(r,frame);h=next(v for f,v in reversed(visibility_rows(r))if f<=frame);return k,w,h

def make_context():
 cfg,axes,sites=graph('camellia-japonica');skin=Skin(cfg,axes,'camellia-japonica');M=Mats();org=types.ModuleType('actual_cam_full_stage_source_donors');s=(E/'organs.py').read_text();exec(compile(s.replace('from mathutils import Vector','from floral_ap3_source_vector_double_dec28 import Vector'),str(E/'organs.py'),'exec'),org.__dict__)
 pred=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py';assert sha(pred)=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7';names={'qt_mul','qt_normal','quat_xyz','matrix','rotation'};nodes=[n for n in ast.parse(pred.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names];rot=next(n for n in nodes if n.name=='rotation');s=ast.unparse(rot).replace('rotation(s, roll)','rotation(s, roll, frame)').replace('], 115)','], frame)').replace('matrix(host) @ matrix(wind)','matrix(wind) @ matrix(host)');nodes=[ast.parse(s).body[0]if n.name=='rotation'else n for n in nodes];ns=dict(np=np,math=math,wind_bin=wind_bin,wind_samples=wind_samples,evaluated_scalar_rows=evaluated_scalar_rows);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(pred),'exec'),ns)
 return cfg,axes,sites,skin,M,org,ns['rotation']

def donor(org,cfg,sites,M,i,frame,rotation):
 s=sites[i];k,w,hidden=rows_at(s,frame)
 if hidden:return None
 g=org.juvenile_upper_leaf_geo(False,cfg,s['variant'],M)if k=='upper'else org.pioneer_geo(False,cfg,s['variant'],M)if k=='pioneer'else org.adult_annual_foliage_geo(False,cfg,s['variant'],M)[0]
 u=JUVENILE_ARRANGEMENT['camellia-japonica'];fol=JUVENILE_FOLIAGE_SPACING.get('camellia-japonica',{})
 if i in u:_,pitch,roll=u[i];flex_upper_blade(g,pitch,roll)
 if i in fol:
  for member,pitch,roll in fol[i]:flex_foliage_member(g,False,member,pitch,roll)
 left(g,i,s,w,frame);unfold(g,i,s,w,frame);secondary(g,i,s,w,frame)
 roll=s['real_leaf_azimuth']if k=='upper'else camellia_crown_roll(s,cluster_signature(g))if k=='foliage'else 0.
 local=w*np.asarray(g.v)@rotation(s,roll,frame).T
 return g,local,k,w

def juvenile_core_actors(cfg,axes,skin,raw,frame,org,M):
 from plant_graph import along
 from floral_ap3_camellia_pointed_apex_existing_donor_v2_dec28 import pose,reshape
 def host(t):
  t=np.asarray(t);t=t/np.linalg.norm(t);z=np.array((0.,0.,1.));v=np.cross(z,t);K=np.array(((0.,-v[2],v[1]),(v[2],0.,-v[0]),(-v[1],v[0],0.)));return np.eye(3)+K+K@K/(1.+t[2])
 rng=random.Random(cfg['seed']+503);g=org.Geo();S=.026;org.tube(g,[(0,0,0),(0,0,S*.5),(0,0,S)],[.0021,.0016,.001],M['twig_cam'],7)
 for k in range(3):org.leaf(g,False,(0,0,S*(k+1)/3),k*2.399963,.037+.012*k,.022,.006,.05+.10*k,rng,M,True)
 q,t=along(axes[0].points,.0125);w=evaluated_scalar_rows(scale_rows([(1,.88),(35,1),(102,.77),(151,.00001),(720,.00001)]),frame);out={}
 if w>.00001:out['seed']=dict(points=w*np.asarray(g.v)@host(t).T+q,faces=g.f)
 m=org.Geo();org.ellipsoid(m,(0,0,.012),(.0055,.0050,.013),M['leaf_new'],10,7)
 for k in range(3):org.leaf(m,False,(0,0,.006+k*.002),k*2.399963,.018+.003*k,.007,.002,rng.uniform(.8,1.1),rng,M,True)
 w=evaluated_scalar_rows(scale_rows([(1,.72),(65,1),(axes[0].end-6,1),(axes[0].end+4,.00001),(720,.00001)]),frame)
 if w>.00001:
  pp=pose(skin,raw,frame);reshape(m,pp);out['main-meristem']=dict(points=w*np.asarray(m.v)@host(pp['tangent']).T+np.asarray(pp['center']),faces=m.f)
 return out

def stage(frame):
 assert frame in (85,115,145,188)
 cfg,axes,sites,skin,M,org,rotation=make_context();raw=skin.positions(frame);tracks=source_mounted_tracks(skin,axes,sites,skin.slug,[frame]);raw=np.asarray(raw);oldraw,shift,_,_=old_free(skin,raw,frame)
 if frame==115:
  S,C,oldactors,moves,cap,*_=exact_peer(E,skin,list(map(tuple,raw)),tracks,sites,M);oldwood=np.asarray(C.points);faces=C.faces;oldrows={k:dict(points=np.asarray(v['points']),faces=v['faces'])for k,v in oldactors.items()}
 else:
  oldwood=oldraw;faces=skin.faces;oldrows={}
 prior=D/'floral-ap3-camellia-true-front-ring0-temporal-dec28-proof.json';assert sha(prior)=='34bc76e3e62b583b041f99c36c871f25c5cfb12a16bafc43d54925c49f54f2c4';pr=json.loads(prior.read_text());assert frame in pr['actual_native_parent_key_dates']
 by={r['axis']:next(x for x in r['actual_date_rows']if x['frame']==frame)for r in pr['actual_axis_rows']};idx=collections.defaultdict(list)
 for j,(a,k,c) in enumerate(skin.descriptors):
  if a in TARGET:idx[a,k].append(j)
 W=oldwood.copy();actual={};moves_sites=[]
 for a in TARGET:
  n=len(skin.plans[a]['us']);N=np.array([raw[idx[a,k]]for k in range(n)]);O=np.array([oldraw[idx[a,k]]for k in range(n)]);R=align(O,N,protected=0);x=by[a];V,d,arc=shorten(R,x['actual_cap_ring'],x['desired_arc_m'],protected=0);assert abs(arc-x['actual_active_arc_m'])<1e-12
  anchor=N[0].mean(0);V=np.concatenate((N[:1],np.asarray(V[1:]-anchor,dtype='<f4')+anchor),axis=0);d0=W[idx[a,0]].mean(0)-V[0].mean(0);assert np.max(np.linalg.norm(W[idx[a,0]]-V[0]-d0,axis=1))<1e-10;V+=d0
  for k in range(n):W[idx[a,k]]=V[k]
  actual[a]=V
 rows={};affected=[]
 for i,s in enumerate(sites):
  dat=donor(org,cfg,sites,M,i,frame,rotation)
  if dat is None:continue
  g,local,k,w=dat;name='leaf-'+str(i);loc=np.asarray(s['point'])+np.asarray(dict(tracks[i])[frame]if i in tracks else(0.,0.,0.))
  if frame!=115:
   z,_=shift(s['axis'],loc);oldrows[name]=dict(points=local+loc+z,faces=g.f)
  else:assert name in oldrows
  if s['axis'] not in TARGET:rows[name]=oldrows[name];continue
  a=s['axis'];R=actual[a];centers=R.mean(1)
  if k in ('upper','pioneer'):
   base=local[:6].mean(0);ptip=local[12:18].mean(0);radius=float(np.linalg.norm(local[:6]-base,axis=1).max());owner,meta=(surface_mount(R,skin.plans[a]['us'],s,base,ptip-base,radius,frame,axes,skin.slug,True)if k=='upper'else true_pioneer_mount(R,skin.plans[a]['us'],s,base,ptip-base,radius,frame,axes,skin.slug));candidate=local+owner
   if k=='pioneer'and s['station']<skin.plans[a]['us'][0]:
    V,mixed=true_collar_mount(skin,W,faces,raw,s,local,frame)
    if V is not None:candidate=V;meta=mixed
    else:meta['actual_mixed_ray_hold']=mixed
  else:
   assert i in (3742,3746)and s['station']==1. and length_fraction(axes[a],frame)>.999999
   cap=centers[-1];t=cap-centers[-2];t/=np.linalg.norm(t);r=float(np.linalg.norm(R[-1]-cap,axis=1).max());local,factor=taper_existing_tube(local,r);base=local[:8].mean(0);sr=float(np.linalg.norm(local[:8]-base,axis=1).max());owner=cap-t*min(.00065,.35*r,.75*sr)-base;candidate=local+owner;meta=dict(actual_parent_cap_radius_m=r,actual_neck_factor=factor,actual_child_parent_ratio=sr/r)
  rows[name]=dict(points=candidate,faces=g.f);affected.append(dict(site=i,axis=a,kind=k,original_scale=w,actual_mount=meta))
 if frame==115:
  assert set(rows)|{'main-meristem'}==set(oldrows);rows['main-meristem']=oldrows['main-meristem']
 core=juvenile_core_actors(cfg,axes,skin,raw,frame,org,M)
 for name,x in core.items():
  if name not in rows:oldrows[name]=x;rows[name]=x
 return skin,oldwood,W,faces,oldrows,rows,affected
