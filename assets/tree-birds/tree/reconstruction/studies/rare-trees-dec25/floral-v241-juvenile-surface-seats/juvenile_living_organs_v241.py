"""V2.4 additive juvenile persistence for the six actual lower trunk shoots.

V2.4.1 moving true surface-support location source addition.
Only juvenile source cohorts that previously shrank the entire real woody
donor to 0 are changed. All adult, renewal, interim, flower, root, trunk,
branch graph and environmental source geometry remain the V2.3 baseline.
This module separates exact existing donor surface ranges and authors
physical leaf insertions and staged abscission; no new native execution here.
"""
from dataclasses import dataclass
from math import hypot,sin,cos,pi
from collections import defaultdict
from typing import Any
@dataclass
class LeafPiece:
 geo:Any
 pivot:tuple
 direction:tuple
 normal:tuple
 length_m:float
 width_m:float
 first_vertex:int
 first_face:int
 source_vertices:int
 source_faces:int

def split_donor(g,Geo,M,rho):
 """Every input face/vertex appears once, in wood or one actual leaf.
 Layer indices and polygon winding unchanged; leaf-local translations make
 measured petiole base the animation origin. No mesh resampling."""
 wood_mat=M['twig_rho' if rho else 'twig_cam']
 wood=Geo();leaves=[];vi=set();fi=set()
 for q in g.leaf_ranges:
  a,b=q['first_vertex'],q['last_vertex'];c,d=q['first_face'],q['last_face']
  assert 0<=a<b<=len(g.v) and 0<=c<d<=len(g.f)
  assert not vi.intersection(range(a,b)) and not fi.intersection(range(c,d))
  vi.update(range(a,b));fi.update(range(c,d))
  p=q['pivot'];piece=Geo()
  piece.v=[tuple(v[j]-p[j] for j in range(3)) for v in g.v[a:b]]
  piece.f=[tuple(k-a for k in face) for face in g.f[c:d]]
  piece.mi=list(g.mi[c:d]);piece.leaf_count=1
  assert all(0<=j<len(piece.v) for face in piece.f for j in face)
  assert all(m!=wood_mat for m in piece.mi)
  assert all(tuple(j+a for j in f)==old for f,old in zip(piece.f,g.f[c:d]))
  assert max(abs(point[j]+p[j]-src[j]) for point,src in zip(piece.v,g.v[a:b]) for j in range(3))<1e-12
  # First tube is the actual source petiole. Six basal ring vertices average
  # exactly the insertion at p, rather than a convenient arbitrary pivot.
  seat_error=max(abs(sum(v[j] for v in piece.v[:6])/6) for j in range(3))
  assert seat_error<2e-7,('petiole insertion is not source tube centre',seat_error)
  leaves.append(LeafPiece(piece,p,q['blade_direction'],q['blade_normal'],q['blade_length_m'],q['blade_width_m'],a,c,b-a,d-c))
 wfaces=[i for i in range(len(g.f)) if i not in fi];wverts=sorted(set(range(len(g.v)))-vi);remap={j:i for i,j in enumerate(wverts)}
 wood.v=[g.v[j] for j in wverts];wood.f=[tuple(remap[j] for j in g.f[i]) for i in wfaces];wood.mi=[g.mi[i] for i in wfaces]
 assert wfaces and wverts and set(wood.mi)=={wood_mat}
 assert len(leaves)==g.leaf_count and len(wood.v)+sum(x.source_vertices for x in leaves)==len(g.v) and len(wood.f)+sum(x.source_faces for x in leaves)==len(g.f)
 assert all(tuple(wverts[j] for j in face)==g.f[i] for face,i in zip(wood.f,wfaces))
 return wood,leaves

def wood_growth(site):
 """Silvicultural persistent small woody shoot: old establishment anchors
 retained; no whole-branch leaf senescence or disappearance."""
 b=site['birth'];assert site.get('juvenile') and not site.get('flower') and not site.get('interim')
 return [(1,.00001),(max(1,b-1),.00001),(b,.015),(b+15,.40),(b+30,1.),(720,1.)]

def leaf_plan(site,piece,index,count,shoot_length):
 """Stagger leaf emergence by measured insertion height and individual seat.
 Full-size blade retained until abscission; no terminal leaf shrink."""
 b=site['birth'];phase=site['phase'];z=max(0.,min(1.,piece.pivot[2]/max(.01,shoot_length)))
 start=b+max(6,round(5+14*z+((index*7)%5)))
 full=start+16+round(4*z)
 # Lower-shade juvenile leaves age gradually, and detach over a staggered
 # 38-frame window. Mature evergreen canopy and renewal cohorts unchanged.
 oldest=max(b+43,142+round(phase*29));drop=max(full+24,oldest+round(30*(count-1-index)/max(1,count-1))+((index*13)%5))
 senesce=max(full+9,drop-18)
 attached=[(1,.00001),(start-1,.00001),(start,.08),(start+7,.46),(full,1.),(drop-1,1.),(drop,.00001),(720,.00001)]
 assert b<start<full<senesce<drop<=270
 return dict(start=start,full=full,senesce=senesce,drop=drop,attached_scale=attached)

def interp(rows,f):
 if f<=rows[0][0]:return rows[0][1]
 for (a,x),(b,y) in zip(rows,rows[1:]):
  if a<=f<b:return x+(y-x)*(f-a)/(b-a)
 return rows[-1][1]

def plan_source_witness(site,pieces,shoot_length,scale_rows):
 wood=scale_rows(wood_growth(site));plans=[]
 for i,p in enumerate(pieces):
  plan=leaf_plan(site,p,i,len(pieces),shoot_length);a=scale_rows(plan['attached_scale'])
  # Every visible leaf petiole moves with the same exact central/subordinate
  # wood object scaling schedule in local coordinates. Leaf size independent.
  rows=[(f,tuple(v*t for v in p.pivot)) for f,t in wood]
  assert all(max(abs(q[j]-p.pivot[j]*s) for j in range(3))<1e-12 for (f,s),(f2,q) in zip(wood,rows) if f==f2)
  assert interp(wood,plan['drop'])==1. and interp(a,plan['drop']-1)==1.
  assert interp(a,plan['drop'])<=.00001
  # native socket key samples impose identical linear interpolation; verify
  # at every integer and half-frame while leaf is attached.
  error=0.
  for k in range(2,2*plan['drop']):
   f=k/2;pred=interp(wood,f)
   for j in range(3):error=max(error,abs(interp([(x,q[j]) for x,q in rows],f)-pred*p.pivot[j]))
  assert error<1e-12
  plans.append(dict(index=i,pivot_m=p.pivot,source_vertices=p.source_vertices,source_faces=p.source_faces,blade_length_m=p.length_m,blade_width_m=p.width_m,max_source_pivot_error_m=error,**plan))
 return dict(site_axis=site['axis'],wood_growth=wood,wood_at_mature=interp(wood,720),leaf_plans=plans)

def age_rgba(a):return (float(a),float(a),float(a),1.)

def age_material(bpy,original,cache):
 """Only the six juvenile cohorts get a separate senescence material.
 Retain original surface properties and procedural nodes; use object color
 R as a native keyed substantiated age factor, on both reflected and
 transmitted tint. Adult materials are never edited.
 """
 if original.name in cache:return cache[original.name]
 m=original.copy();m.name='V24 juvenile aging | '+original.name
 nd=m.node_tree.nodes;lk=m.node_tree.links
 info=nd.new('ShaderNodeObjectInfo');info.label='Juvenile leaf chronological tissue age'
 rgb=nd.new('ShaderNodeSeparateColor');rgb.mode='RGB';lk.new(info.outputs['Color'],rgb.inputs['Color'])
 # Brown/olive shaded senescent tissue rather than a generic constant tint
 # across all leaf sides. Exact existing materials remain underneath.
 brown=(.19,.13,.035,1.) if 'vein' in original.name else (.15,.085,.018,1.) if 'under' in original.name else (.19,.12,.025,1.)
 for n in list(nd):
  socket=n.inputs.get('Base Color') if n.bl_idname=='ShaderNodeBsdfPrincipled' else n.inputs.get('Color') if n.bl_idname=='ShaderNodeBsdfTranslucent' else None
  if socket is None:continue
  old=socket.links[0].from_socket if socket.is_linked else None;val=tuple(socket.default_value)
  mx=nd.new('ShaderNodeMixRGB');mx.blend_type='MIX';mx.label='Gradual low-shade evergreen leaf senescence'
  lk.new(rgb.outputs['Red'],mx.inputs[0])
  if old:lk.new(old,mx.inputs[1])
  else:mx.inputs[1].default_value=val
  mx.inputs[2].default_value=brown;lk.new(mx.outputs['Color'],socket)
 m['v24_juvenile_aging_source_material']=original.name;cache[original.name]=m;return m

def build_models(bpy,g,shoot_length,rho,Geo,materials,M,variant,cache):
 w,pieces=split_donor(g,Geo,M,rho)
 wd=w.mesh(bpy,'V24 durable juvenile twig %d'%variant,materials)
 model=[]
 for i,p in enumerate(pieces):
  # Source polygon material indices unchanged; duplicate only used slots for
  # the juvenile age shader. Exact leaf geometry remains each original part.
  lm=p.geo.mesh(bpy,'V24 juvenile actual leaf %d %02d'%(variant,i),materials)
  for index in set(p.geo.mi):lm.materials[index]=age_material(bpy,materials[index],cache)
  model.append((p,lm))
 return dict(wood=wd,pieces=model,shoot_length=shoot_length,source_wood_vertices=len(w.v),source_wood_faces=len(w.f))

def root_rotation(root,frame,Quaternion):
 """Blender quaternion delta rotation is applied before base rotation.
 Read the actual existing native action's four FCurve values; no wind change."""
 action=root.animation_data.action
 fs=[next(x for x in action.fcurves if x.data_path=='delta_rotation_quaternion' and x.array_index==i) for i in range(4)]
 delta=Quaternion(tuple(fc.evaluate(frame) for fc in fs)).normalized()
 return (delta @ root.rotation_quaternion.normalized()).normalized()

def root_position(root,frame,Vector):
 # V2.4.1 real cambial surface support has animated source-triangle
 # world-space location, not the old stationary centerline seat.
 assert root.get('v241_actual_surface_support') and root.parent is None
 action=root.animation_data.action
 fs=[next(x for x in action.fcurves if x.data_path=='location' and x.array_index==i) for i in range(3)]
 return Vector(tuple(fc.evaluate(frame) for fc in fs))

def native_juvenile_shoot(bpy,root,site,index,model,leaf_collection,environment,obj,bulk_rows,scale_keys,scale_rows,terrain_grade,terrain_model,Vector,Quaternion):
 """Author actual persistent woody shoot, individual seated leaf and detached
 matching native mate. No per-frame scene updates; use existing exact
 measured source. Verify the full native handoff separately."""
 wood=obj('V24 durable juvenile twig %04d'%index,model['wood'],leaf_collection)
 wood.parent=root;wood.location=(0.,0.,0.);wood['v24_persistent_juvenile_wood']=True;wood['juvenile_site']=index;wood['v241_true_surface_seated_shoot']=True;wood['v241_shoot_length_m']=model['shoot_length']
 wg=wood_growth(site);scale_keys(wood,wg);wrows=scale_rows(wg)
 leaves=[];falls=[]
 for j,(piece,mesh) in enumerate(model['pieces']):
  q=leaf_plan(site,piece,j,len(model['pieces']),model['shoot_length']);drop=q['drop']
  attached=obj('V24 attached juvenile leaf %04d-%02d'%(index,j),mesh,leaf_collection)
  attached.parent=root;attached['juvenile_site']=index;attached['juvenile_leaf']=j;attached['v24_pivot_m']=piece.pivot;attached['abscission_frame']=drop;attached['complete_expansion_frame']=q['full']
  bulk_rows(attached,'location',[(f,tuple(t*x for x in piece.pivot)) for f,t in wrows],3)
  scale_keys(attached,q['attached_scale'],share=False)
  bulk_rows(attached,'color',[(1,age_rgba(0)),(q['senesce'],age_rgba(0)),(drop-1,age_rgba(.60)),(drop,age_rgba(.61))],4)
  start_q=root_rotation(root,drop,Quaternion);start=root_position(root,drop,Vector)+start_q@Vector(piece.pivot)
  # Short low-shade leaf falls into existing local grade with true geometry
  # still full size. Distinct trajectory with drift based on site and leaf,
  # not a hidden shrink or a screen-space particle.
  phi=(index*2.399963+j*1.6180339887)%(2*pi);drift=.08+.025*(j%5)
  x=start.x+cos(phi)*drift;y=start.y+sin(phi)*drift
  # Keep away from stem/root center and outside trunk flare without moving the
  # attached origin. Original terrain is unchanged; near-base leaves travel
  # outward. Landed geometry is checked against actual native soil.
  rr=hypot(x,y)
  # Choose a real open patch between root shoulders. Evaluate leaf footprint,
  # not just the petiole centre; use the nearest eligible candidate rather
  # than put every leaf on a radial boundary. Source lower grade remains
  # unchanged. If no plausible nearby safe patch exists, stop authoring.
  angle=phi if rr<1e-7 else __import__('math').atan2(y,x)
  normal_world=start_q@Vector(piece.normal);flip=normal_world.rotation_difference(Vector((0,0,1)));end_q=(flip@start_q).normalized()
  # Strict exact source lower actual triangle envelope at every rotated leaf
  # vertex, not a floating plane. Landing has at least one underside contact.
  transformed=[end_q@Vector(v) for v in piece.geo.v]
  footprint=[min(transformed,key=lambda v:v.x),max(transformed,key=lambda v:v.x),min(transformed,key=lambda v:v.y),max(transformed,key=lambda v:v.y),Vector((0,0,0))]
  b=terrain_model.b
  candidates=[(x,y)]
  for r in (max(rr,b*1.45),max(rr,b*2.0),max(rr,b*2.6),max(rr,b*3.4),max(rr,b*4.6)):
   for a in (angle,angle+.33,angle-.33,angle+.74,angle-.74,angle+1.25,angle-1.25,angle+pi):
    candidates.append((r*cos(a),r*sin(a)))
  safe=[(xx,yy) for xx,yy in candidates if all(hypot(xx+v.x,yy+v.y)>b*1.3 and terrain_model.root_influence(xx+v.x,yy+v.y)[0]<.08 for v in footprint)]
  assert safe,'no real local ground patch for juvenile fallen blade'
  x,y=min(safe,key=lambda q:(hypot(q[0]-start.x,q[1]-start.y)+.15*hypot(q[0]-x,q[1]-y),q))
  z=max(terrain_grade.low(x+v.x,y+v.y)-v.z for v in transformed)+.00015
  end=Vector((x,y,z));duration=max(12,min(32,round(15+7*max(0,start.z-z))));land=drop+duration
  fall=obj('V24 fallen juvenile leaf %04d-%02d'%(index,j),mesh,environment)
  fall.rotation_mode='QUATERNION';fall['juvenile_site']=index;fall['juvenile_leaf']=j;fall['abscission_frame']=drop;fall['ground_contact_frame']=land;fall['v24_expected_start_world_m']=tuple(start);fall['v24_expected_ground_world_m']=tuple(end);fall['v24_source_local_pivot_m']=piece.pivot
  loc=[];rot=[]
  for f in range(drop,land+1,2):
   u=(f-drop)/duration;p=Vector((start.x+(end.x-start.x)*u+.022*sin(pi*u)*sin(2*pi*u+phi),start.y+(end.y-start.y)*u+.018*sin(pi*u)*cos(2*pi*u+phi),start.z+(end.z-start.z)*u**1.55))
   qf=start_q.slerp(end_q,u)
   # No rotation jump at handoff/landing; minor organic flutter mid-fall.
   flutter=Quaternion((0,0,1),.42*sin(pi*u)*sin(4*pi*u+phi));qf=(flutter@qf).normalized()
   loc.append((f,tuple(p)));rot.append((f,tuple(qf)))
  if loc[-1][0]!=land:loc.append((land,tuple(end)));rot.append((land,tuple(end_q)))
  else:loc[-1]=(land,tuple(end));rot[-1]=(land,tuple(end_q))
  loc=[(1,tuple(start))]+loc+[(720,tuple(end))];rot=[(1,tuple(start_q))]+rot+[(720,tuple(end_q))]
  bulk_rows(fall,'location',loc,3);bulk_rows(fall,'rotation_quaternion',rot,4)
  scale_keys(fall,[(1,.00001),(drop-1,.00001),(drop,1.),(720,1.)],share=False)
  bulk_rows(fall,'color',[(1,age_rgba(.61)),(drop,age_rgba(.61)),(land,age_rgba(.82)),(min(720,land+60),age_rgba(.94)),(720,age_rgba(.94))],4)
  leaves.append(attached);falls.append(fall)
 return wood,leaves,falls
