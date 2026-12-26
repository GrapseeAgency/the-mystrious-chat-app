"""Fresh V268R candidate, not an attempt to recreate a missing native V268 file.

Runs against the exact durable floral V2.3 engine. The old adult graph/organ
geometry remains an exact prefix. Early trunk extension and independent
radial wood clocks are slower; three real persistent early woody laterals
per species add locked photosynthetic sites. All old IDs and mature
flowering positions are retained, with juvenile emergence recomputed from
the actual new host growth. Roots remain the original asymmetric geometry,
but their early extension and cambial depth develop separately.
"""
from prior_plant_graph import *
import prior_plant_graph as prev
from root_refinement import refine_roots
from functools import lru_cache
from dataclasses import replace
import math, json, hashlib

def rhodo(a):
 return a.points[-1][2]>6.

def length_fraction(a,f):
 if a.kind=='trunk':
  return eased(((1,.017),(36,.043),(60,.071),(85,.108),(115,.195),
    (140,.292),(180,.495),(205,.68),(235,.895),(a.end,1.)),f)
 if a.kind=='root':
  # Root tips never accelerate to adult length before aerial establishment.
  # Root radial wood and longitudinal colonisation have different clocks.
  return eased(((1,.035),(26,.10),(65,.215),(115,.365),(160,.57),
    (205,.84),(a.end,1.)),f)
 return prev.length_fraction(a,f)

def depth_fraction(a,f):
 if a.kind=='trunk':
  return eased(((1,.026),(35,.043),(65,.065),(85,.095),(115,.145),
    (140,.205),(180,.36),(205,.51),(a.end,.81),(365,.965),(720,1.)),f)
 if a.kind=='root':
  return eased(((1,.075),(35,.105),(65,.15),(115,.245),(160,.38),
    (205,.51),(a.end,.66),(365,.965),(720,1.)),f)
 return prev.depth_fraction(a,f)

def reach_frame(a,u):
 lo=1;hi=a.end
 while lo<hi:
  m=(lo+hi)//2
  if length_fraction(a,m)>=u:hi=m
  else:lo=m+1
 return lo

@lru_cache(maxsize=2)
def source_graph(slug):
 cfg,axes,sites=prev.graph(slug)
 return cfg,refine_roots(cfg,axes,slug),sites

def extent(a):
 return ArcPath(a.points,a.radii)

def new_branch(cfg,axes,station,azimuth,dc,up,span):
 """True permanent smooth woody axis; starts at measured parent station and
    widens only as local cambium can support it. The adult short low branch
    is not deleted or replaced when higher laterals mature."""
 parent=axes[0]; q,t,r=extent(parent).at(station)
 side=(-math.sin(azimuth),math.cos(azimuth),0.)
 outward=(math.cos(azimuth),math.sin(azimuth),0.)
 p=[q]
 for i in range(1,7):
  u=i/6
  delta=add(mul(outward,dc*(1.04*u-.04*u*u)),
    add(mul(side,dc*.073*math.sin(PI*u)),(0.,0.,up*(.58*u+.42*u*u))))
  p.append(add(q,delta))
 P=smooth_path(p,3);birth=reach_frame(parent,station)+3
 r0=min(r*.19,(.021 if cfg['adult_height_m']>6 else .0148))
 radius=make_radii(P,r0,r0*.115,'wood',1,azimuth,cfg['adult_height_m']>6)
 return Axis(len(axes),0,station,1,P,radius,birth,birth+span,False,'wood')

@lru_cache(maxsize=2)
def graph(slug):
 cfg,old,oldsites=source_graph(slug);axes=[];sites=[]
 for a in old:
  if a.kind=='trunk':n=a
  elif a.kind=='root':n=replace(a,end=244+(a.id%7)*2)
  else:
   p=axes[a.parent];b=reach_frame(p,a.station)+3
   n=replace(a,birth=b,end=b+a.end-a.birth)
  axes.append(n)
 for site in oldsites:
  s=dict(site);a=axes[s['axis']];u=s['station'];b=reach_frame(a,u)+3 if u<1 else a.end+3
  s['birth']=b
  if s.get('interim'):
   fs=max(b+48,a.end+30)
   s.update(fade_start=fs,fade_end=fs+31)
  sites.append(s)
 # Species-specific architecture, not three identical branches. Rhododendron
 # carries stout ascending low axes; Camellia is a compact dense evergreen
 # shrub/small tree with more spreading, shorter shoots.
 rho=slug.startswith('rhodo')
 specs=((.067,1.26,.46,.21,27),(.105,3.71,.53,.32,29),(.137,5.91,.47,.37,30)) if rho else (
       (.060,.84,.31,.12,25),(.103,3.4,.38,.16,27),(.142,5.52,.33,.21,29))
 for j,(u,phi,L,rise,span) in enumerate(specs):
  a=new_branch(cfg,axes,u,phi,L,rise,span);axes.append(a);p=extent(a)
  # Born at actual persistent side nodes, not floating terminal stock.
  for k,v in enumerate((.24,.50,.79)):
   pt,t,_=p.at(v);b=reach_frame(a,v)+2
   fade=455+((j*31+k*17)%88)
   sites.append(dict(axis=a.id,point=pt,tangent=t,station=v,birth=b,
     flower=False,variant=(j*3+k*2)%8,phase=((j*19+k*13)%79)/79,
     interim=True,fade_start=fade,fade_end=fade+42,recovery_node=True))
  pt,t,_=p.at(1.)
  sites.append(dict(axis=a.id,point=pt,tangent=t,station=1.,birth=a.end+3,
    flower=False,variant=(j*3+1)%8,phase=((j*23+19)%79)/79,recovery_node=True))
 return cfg,axes,sites

def metric_graph_proof(slug):
 cfg,axes,sites=graph(slug);oldcfg,old,oldsites=source_graph(slug);paths=[extent(a) for a in axes]
 assert cfg==oldcfg and len(axes)==len(old)+3 and len(sites)==len(oldsites)+12
 # Actual original canonical adult centreline/radius, all former actor IDs,
 # attachment seats and flower identities remain; only clock fields differ.
 for n,o in zip(axes,old):
  assert (n.id,n.parent,n.station,n.order,n.points,n.radii,n.terminal,n.kind)==(o.id,o.parent,o.station,o.order,o.points,o.radii,o.terminal,o.kind)
 for n,o in zip(sites,oldsites):
  assert {k:v for k,v in n.items() if k not in ('birth','fade_start','fade_end')}=={k:v for k,v in o.items() if k not in ('birth','fade_start','fade_end')}
 for i,a in enumerate(axes):
  assert a.id==i and a.birth<a.end and all(x>0 for x in a.radii)
  if a.parent>=0:
   p=axes[a.parent];q,_,r=paths[p.id].at(a.station)
   assert norm(sub(a.points[0],q))<1e-9
   if a.kind!='root':assert length_fraction(p,a.birth)>=a.station and a.radii[0]<r*.57
   else:assert a.points[-1][2]<-.65*cfg['base_radius']
  # Continuous smoothstep clocks are monotonic on each segment; check sampled
  # quarter date as well, not only a few painted frame poses.
  for func in (length_fraction,depth_fraction):
   f0=func(a,1.)
   for qf in range(2,721):
    f1=func(a,qf)
    assert f1>=f0-1e-10
    f0=f1
   assert abs(f0-1.)<1e-10
 for s in sites:
  a=axes[s['axis']];pt,_,_=paths[a.id].at(s['station'])
  assert norm(sub(s['point'],pt))<1e-9
  assert length_fraction(a,s['birth'])>=s['station']-1e-10
 assert max(a.end for a in axes)<365
 assert max(s['birth'] for s in sites)<365
 added=axes[len(old):]
 early=[]
 for a in added:
  nodes=[s for s in sites[len(oldsites):] if s['axis']==a.id and s['birth']<=115]
  early.append(dict(axis=a.id,host_station=a.station,birth=a.birth,full_wood=a.end,
   live_length_m=paths[a.id].length*length_fraction(a,115),
   alive_leaf_seats_at_frame115=len(nodes),adult_radius_m=a.radii[0]))
 newh=paths[0].at(length_fraction(axes[0],115))[0][2]
 oldh=paths[0].at(prev.length_fraction(old[0],115))[0][2]
 assert newh<oldh*.59 and sum(x['alive_leaf_seats_at_frame115'] for x in early)>=3
 return dict(species=cfg['taxon'],axes=len(axes),sites=len(sites),
  original_axis_geometry_count=len(old),original_site_geometry_count=len(oldsites),
  added_real_woody_laterals=early,added_true_leaf_sites=12,
  original_axis_and_site_identity_preserved=True,cambial_clocks_monotonic=True,
  previous_f115_leader_center_m=oldh,recovery_f115_leader_center_m=newh,
  old_f115_trunk_radial_fraction=prev.depth_fraction(old[0],115),new_f115_trunk_radial_fraction=depth_fraction(axes[0],115),
  old_mature_height_m=cfg['adult_height_m'],maximum_birth=max(s['birth'] for s in sites),max_wood_end=max(a.end for a in axes),
  original_flower_sites=sum(s['flower'] for s in oldsites),
  new_flower_sites=sum(s['flower'] for s in sites),seed_and_adult_leader_centres_exact=True,
  scope='Pure rebuilt graph from durable V2.3 exact geometry; native work and art acceptance pending. Not former missing native V268.')
def validate(slug):
 return metric_graph_proof(slug)
