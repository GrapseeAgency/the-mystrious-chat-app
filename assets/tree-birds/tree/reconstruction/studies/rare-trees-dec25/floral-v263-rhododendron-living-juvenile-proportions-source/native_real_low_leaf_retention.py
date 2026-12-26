"""Future root-only actual native derivative of exact original V241
six Rhodo low evergreen shoots and 135 individual native leaf/fallen
counterparts. Apply V263 true source replacement-date retention; keep
all old actual leaf geometry, pivot, branch/root animation and emergence
clock, recalculate affected ACTUAL original native world handoff from
existing root support at new biological age, original physical fall path
and real original grade. No old native master write or worker launch.
This is source helper before separate actual same-age action remap.
"""
import math,json,hashlib
from pathlib import Path
from array import array
from math import hypot,sin,cos,pi
from mathutils import Vector,Quaternion
from animation_plan import scale_rows,visibility_rows
from juvenile_living_organs_v241 import split_donor,leaf_plan,root_rotation,root_position,age_rgba
from root_refinement import RootTerrain
from surface_floor import MeshGrade
from organs_traced import foliage_geo,Geo
P=Path(__file__).with_name('v263-actual-rhodo-young-age-and-living-low-evergreen-source-proof.json');PIN='da9e50cbd0ec54bb760ebf28357b22b2b6deee8f504392978fb06b08bc864ce8'
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def set_existing_rows(owner,prop,rows,components=1,interp='LINEAR'):
 a=owner.animation_data.action;need(a is not None,'actual original native owner action missing');dedup={int(f):v for f,v in rows};rows=sorted(dedup.items());need(rows and hasattr(a,'fcurves'),'actual original native action API')
 for i in range(components):
  q=[f for f in a.fcurves if f.data_path==prop and f.array_index==i];need(len(q)==1,'actual previous same original owner/curve absent: '+prop);fc=q[0];need(not fc.modifiers and not fc.sampled_points,'actual original owner unexpected modifier');kp=fc.keyframe_points;kp.clear();kp.add(len(rows));kp.foreach_set('co',array('f',(float(x)for f,v in rows for x in(f,v[i]if components>1 else v))))
  for k in kp:k.interpolation=interp
  fc.update();fc.update_autoflags(owner)
def own_scale(owner,rows):
 set_existing_rows(owner,'scale',[(f,(s,s,s))for f,s in rows],3);set_existing_rows(owner,'hide_render',[(f,bool(s))for f,s in visibility_rows(rows)],1,'CONSTANT')

def apply_actual_low_retention(bpy,scene,cfg,axes,sites,M,stage):
 need(sha(P)==PIN,'exact actual prior source low leaf retention proof changed');doc=json.loads(P.read_text());need(doc['source_actual_old_all_true_low_juvenile_donor_count']==135 and doc['source_actual_previous_graph_exact'],'actual source lower leaf roster proof differs');d={(r['source_old_existing_juvenile_site'],r['source_original_leaf']):r for r in doc['source_retained_low_evergreen_leaf_ownership_and_dates']};need(len(d)==135,'actual original lower subset identity differs');terrain=RootTerrain(cfg,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid]);rows=[];cache={}
 for (i,j),r in sorted(d.items()):
  s=sites[i];v=s['variant'];need(s.get('juvenile')and s['axis']==0,'actual exact lower source site not original low juvenile trunk shoot');old_att=scene.objects.get('V24 attached juvenile leaf %04d-%02d'%(i,j));fall=scene.objects.get('V24 fallen juvenile leaf %04d-%02d'%(i,j));wood=scene.objects.get('V24 durable juvenile twig %04d'%i);need(old_att is not None and fall is not None and wood is not None and old_att.data==fall.data and old_att.parent==wood.parent and fall.parent is None and old_att.get('abscission_frame')==fall.get('abscission_frame')==r['source_old_actual_drop'],'actual original native paired leaf/wood ownership or old drop identity differs');root=old_att.parent;need(root.get('v241_actual_surface_support'),'actual original native support seat lost');
  if v not in cache:
   g,S=foliage_geo(True,cfg,v,M,False);_,pieces=split_donor(g,Geo,M,True);cache[v]=(S,pieces)
  S,pieces=cache[v];piece=pieces[j];src=hashlib.sha256(json.dumps([piece.geo.v,piece.geo.f,piece.geo.mi],separators=(',',':')).encode()).hexdigest();need(src==r['source_old_exact_original_leaf_geometry_sha256']and tuple(piece.pivot)==tuple(r['source_old_true_pivot_m'])and len(piece.geo.v)==len(old_att.data.vertices) and len(piece.geo.f)==len(old_att.data.polygons),'actual exact prior same-source old physical leaf donor geometry differs');need(max(math.dist(tuple(a.co),p)for a,p in zip(old_att.data.vertices,piece.geo.v))<3e-7 and all(tuple(a.vertices)==p for a,p in zip(old_att.data.polygons,piece.geo.f)),'actual old native donor float32 geometry/face IDs differs');new=r['source_new_retained_true_drop'];sen=r['source_actual_new_senescence'];full=r['source_actual_new_full'];dropold=r['source_old_actual_drop']
  # Same old attached real donor, future native handoff regenerated in
  # world coordinates; no old geometry or original branch scale changed.
  old_mat=tuple(m.name for m in old_att.data.materials);own_scale(old_att,[tuple(x)for x in r['source_new_exact_attached_scale_rows']]);set_existing_rows(old_att,'color',[(1,age_rgba(0)),(sen,age_rgba(0)),(new-1,age_rgba(.60)),(new,age_rgba(.61))],4)
  start_q=root_rotation(root,new,Quaternion);start=root_position(root,new,Vector)+start_q@Vector(piece.pivot);phi=(i*2.399963+j*1.6180339887)%(2*pi);drift=.08+.025*(j%5);x=start.x+cos(phi)*drift;y=start.y+sin(phi)*drift;rr=hypot(x,y);angle=phi if rr<1e-7 else math.atan2(y,x);normal_world=start_q@Vector(piece.normal);end_q=(normal_world.rotation_difference(Vector((0,0,1)))@start_q).normalized()
  transformed=[end_q@a.co for a in old_att.data.vertices];footprint=[min(transformed,key=lambda v:v.x),max(transformed,key=lambda v:v.x),min(transformed,key=lambda v:v.y),max(transformed,key=lambda v:v.y),Vector((0,0,0))];b=terrain.b;candidates=[(x,y)]
  for rr0 in(max(rr,b*1.45),max(rr,b*2.0),max(rr,b*2.6),max(rr,b*3.4),max(rr,b*4.6)):
   for a in (angle,angle+.33,angle-.33,angle+.74,angle-.74,angle+1.25,angle-1.25,angle+pi):candidates.append((rr0*cos(a),rr0*sin(a)))
  safe=[(xx,yy)for xx,yy in candidates if all(hypot(xx+v.x,yy+v.y)>b*1.3 and terrain.root_influence(xx+v.x,yy+v.y)[0]<.08 for v in footprint)];need(safe,'actual new low leaf no root-aware old soil landing candidate');x,y=min(safe,key=lambda q:(hypot(q[0]-start.x,q[1]-start.y)+.15*hypot(q[0]-x,q[1]-y),q));z=max(grade.low(x+v.x,y+v.y)-v.z for v in transformed)+.00015;end=Vector((x,y,z));duration=max(12,min(32,round(15+7*max(0,start.z-z))));land=new+duration;loc=[];rot=[]
  for f in range(new,land+1,2):
   u=(f-new)/duration;p=Vector((start.x+(end.x-start.x)*u+.022*sin(pi*u)*sin(2*pi*u+phi),start.y+(end.y-start.y)*u+.018*sin(pi*u)*cos(2*pi*u+phi),start.z+(end.z-start.z)*u**1.55));qf=start_q.slerp(end_q,u);qf=(Quaternion((0,0,1),.42*sin(pi*u)*sin(4*pi*u+phi))@qf).normalized();loc.append((f,tuple(p)));rot.append((f,tuple(qf)))
  if loc[-1][0]!=land:loc.append((land,tuple(end)));rot.append((land,tuple(end_q)))
  else:loc[-1]=(land,tuple(end));rot[-1]=(land,tuple(end_q))
  loc=[(1,tuple(start))]+loc+[(720,tuple(end))];rot=[(1,tuple(start_q))]+rot+[(720,tuple(end_q))];set_existing_rows(fall,'location',loc,3);set_existing_rows(fall,'rotation_quaternion',rot,4);own_scale(fall,scale_rows([(1,.00001),(new-1,.00001),(new,1.),(720,1.)]));set_existing_rows(fall,'color',[(1,age_rgba(.61)),(new,age_rgba(.61)),(land,age_rgba(.82)),(min(720,land+60),age_rgba(.94)),(720,age_rgba(.94))],4)
  old_att['abscission_frame']=new;fall['abscission_frame']=new;fall['ground_contact_frame']=land;fall['v24_expected_start_world_m']=tuple(start);fall['v24_expected_ground_world_m']=tuple(end);old_att['v263_original_native_old_drop_frame']=dropold;fall['v263_original_native_old_drop_frame']=dropold
  lo=min((end.z+v.z-grade.pair(end.x+v.x,end.y+v.y)[0])for v in transformed);hi=min((end.z+v.z-grade.pair(end.x+v.x,end.y+v.y)[1])for v in transformed);need(hi>=-.003 and lo<=.0009 and old_mat==tuple(m.name for m in old_att.data.materials),'actual new same geometry matched ground/material gate differs')
  rows.append(dict(site=i,leaf=j,actual_old_native_abscission_frame=dropold,actual_new_biological_abscission_frame=new,actual_new_biological_landing_frame=land,actual_exact_old_leaf_geometry_sha256=src,actual_source_new_world_start_m=tuple(start),actual_source_new_world_end_m=tuple(end),actual_source_new_min_ground_lower_m=lo,actual_source_new_min_ground_upper_m=hi,actual_same_pair_leaf_data_identity=True))
  if len(rows)%25==0:stage('actual_old_low_evergreen_retained_and_fall_recomputed',leaves=len(rows))
 return dict(actual_original_low_leaf_pair_count=len(rows),actual_original_low_leaf_position_mesh_materials_preserved=True,actual_new_source_low_handoff_and_ground_rows=rows,actual_new_source_low_handoff_native_future_independent_display_clock_verification_required=True)
