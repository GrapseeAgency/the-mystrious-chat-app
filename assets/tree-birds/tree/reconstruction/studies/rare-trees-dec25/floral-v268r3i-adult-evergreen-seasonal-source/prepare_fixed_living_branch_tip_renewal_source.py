#!/usr/bin/env python3
"""Create a separate adult source stage: spring tip extension on the four
persistent H3 young axes, real terminal leaf motion and no changes to graph IDs."""
import argparse, pathlib, shutil, hashlib, json
p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('output');p.add_argument('--previous-manifest',required=True);a=p.parse_args()
src=pathlib.Path(a.source);out=pathlib.Path(a.output);prior=pathlib.Path(a.previous_manifest);expected=json.loads(prior.read_text())['prepared_source_sha256'];assert all(hashlib.sha256((src/n).read_bytes()).hexdigest()==h for n,h in expected.items());out.mkdir(exist_ok=False)
for n in expected:shutil.copy2(src/n,out/n)
f=out/'seasonal_tip_renewal.py'
f.write_text('''"""Real adult spring extension of persistent former juvenile laterals."""
from plant_graph import Axis,ArcPath,add,sub,mul,unit,cross,dot,norm,depth_fraction,length_fraction,smooth,smooth_path
import math

def renewal_branch_plan(axes,sites,rho):
 out=[]
 for k,host in enumerate(axes[-4:]):
  hp=ArcPath(host.points,host.radii);q,t,r=hp.at(.975)
  # Start inside the last existing tapered tissue, not outside the old apex.
  side=unit(cross(t,(0.,0.,1.)));up=unit(cross(side,t))
  direction=unit(add(t,add(mul(side,(-1)**k*(.12+.04*k)),mul(up,.19 if rho else .09))))
  L=(.105+.012*k) if rho else (.073+.009*k)
  P=[q]
  for j in range(1,7):
   u=j/6.;P.append(add(q,add(mul(direction,L*u),add(mul(up,L*.065*math.sin(math.pi*u/2)),mul(side,L*.033*math.sin(math.pi*u))))))
  P=smooth_path(P,3);r0=min(r*.80,.0018 if rho else .0014)
  radii=[r0*(1.-.83*j/(len(P)-1)) for j in range(len(P))]
  # Start after the existing late-winter/early-spring bloom. Natural branch
  # timing differs among individual hosts but no old leaf is removed here.
  b=(430 if rho else 415)+k*5;end=b+34
  branch=Axis(len(axes)+k,host.id,.975,3,P,radii,b,end,True,'wood')
  path=ArcPath(P,radii);members=[]
  # Real alternate leaf stations, with denser terminal Rhodo leaf spacing.
  stations=(.34,.52,.66,.77) if rho else (.29,.45,.61,.76)
  for j,u in enumerate(stations):
   point,tangent,radius=path.at(u)
   birth=next(frame for frame in range(b,end+1) if length_fraction(branch,frame)>=u/.84)+1
   azimuth=(k*.80+j*2.399963229728653+.11*math.sin(k*3.2+j))%(2*math.pi)
   members.append(dict(station=u,point=point,tangent=tangent,radius=radius,birth=birth,azimuth=azimuth,variant=(k*3+j)%8,phase=((k*17+j*11)%41)/41))
  out.append((branch,members))
 return out

def leaf_scale_rows(s):
 b=s['birth'];return [(1,.00001),(b-1,.00001),(b,.045),(b+5,.39),(b+12,.81),(b+21,1.),(720,1.)]

def _tip_taper(u):
 profile=((0.,1.),(.60,1.),(.80,.95),(.90,.75),(.96,.42),(.985,.19),(1.,.085))
 for (a,x),(b,y) in zip(profile,profile[1:]):
  if u<=b:return x+(y-x)*max(0.,(u-a)/(b-a))
 return profile[-1][1]

def leaf_seat_rows(branch,member):
 rows=[]
 for f in range(1,721):
  front=length_fraction(branch,f);u=member['station'];radius=member['radius']
  r=radius*depth_fraction(branch,f)*_tip_taper(u/max(front,1e-9))
  # The true petiole begins just inside the bevel polygon on the old
  # branch-facing side of the local surface. No axial/off-host travel.
  rows.append((f,.82*r))
 return rows
''')
o=out/'organs.py';x=o.read_text();assert x.count('assert len(self.leaf_pivots)==3 and all(q is not None for q in values)')==1
o.write_text(x.replace('assert len(self.leaf_pivots)==3 and all(q is not None for q in values)','assert len(self.leaf_pivots) in (1,3) and all(q is not None for q in values)'))
author=out/'author.py';s=author.read_text()
s=s.replace('from graph_text_codec import','from seasonal_tip_renewal import renewal_branch_plan,leaf_scale_rows,leaf_seat_rows\nfrom graph_text_codec import',1)
at='stage("all_shoot_instances_ready"'
idx=s.index(at)
s=s[:idx]+'''# Separate true adult terminal shoot actors on the existing H3 low laterals.
# Their ordinary native spline controls and leaf seats are editable and
# leave every original graph owner/index and juvenile frame unchanged.
adult_tip_extensions=[];adult_tip_leaves=[];adult_tip_donors=[]
for j in range(8):
 g=upper_individual_leaf_geo(rho,cfg,j,M);g.fixed_renewal=True
 adult_tip_donors.append(g.mesh(bpy,slug+" | actual adult new individual fixed leaf %d"%j,materials))
for branch,members in renewal_branch_plan(axes,sites,rho):
 o=curve_for(branch);o["adult_renewal_extension"]=True
 o["real_existing_host_axis"]=branch.parent
 o["source_parent_overlap_station"]=branch.station
 o.hide_render=True;o.keyframe_insert(data_path='hide_render',frame=1)
 o.keyframe_insert(data_path='hide_render',frame=branch.birth-1)
 o.hide_render=False;o.keyframe_insert(data_path='hide_render',frame=branch.birth)
 o.keyframe_insert(data_path='hide_render',frame=720)
 adult_tip_extensions.append(o)
 for j,m in enumerate(members):
  o=obj("Adult live renewal petiole seat %04d-%02d"%(branch.id,j),None,leafc,m['point'])
  o.rotation_mode='QUATERNION';o.rotation_quaternion=V((0,0,1)).rotation_difference(V(m['tangent']).normalized())
  o["adult_renewal_extension_id"]=branch.id;o["actual_arc_station"]=m['station']
  radial=o.rotation_quaternion@V((math.cos(m['azimuth']),math.sin(m['azimuth']),0.))
  rows=[(f,tuple(V(m['point'])+radial*r)) for f,r in leaf_seat_rows(branch,m)]
  bulk_rows(o,'location',rows,3)
  leafob=mesh_link("Adult true new branch tip leaf %04d-%02d"%(branch.id,j),adult_tip_donors[m['variant']],leafc,o)
  leafob.rotation_euler=(0.,0.,m['azimuth']);fixed_renewal_keys(leafob,leaf_scale_rows(m))
  leafob["persistent_adult_new_leaf"]=True;adult_tip_leaves.append(leafob)
scene["adult_live_renewal_extension_count"]=len(adult_tip_extensions)
scene["adult_live_renewal_individual_leaf_count"]=len(adult_tip_leaves)
''' + s[idx:]
s=s.replace('Fresh V268R3i52 actual spring leaf maturation','Fresh V268R3i53d live adult terminal renewal axes and actual separate leaves, actual spring leaf maturation')
s=s.replace('"graph_text_codec.py"))','"graph_text_codec.py","seasonal_tip_renewal.py"))')
s=s.replace('"graph_text_codec.py","author.py")','"graph_text_codec.py","seasonal_tip_renewal.py","author.py")')
s=s.replace('Young-V268R3i52.blend','Young-V268R3i53d.blend')
author.write_text(s)
for f in out.glob('*.py'):compile(f.read_text(),str(f),'exec')
files={f.name:dict(bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()) for f in sorted(out.glob('*.py'))}
print(json.dumps(dict(scope='Pure additive adult native author source; no native run',previous_manifest_sha256=hashlib.sha256(prior.read_bytes()).hexdigest(),prepared_source_sha256={n:v['sha256'] for n,v in files.items()},files=files),indent=2,sort_keys=True))
