"""V244 native candidate: true mature/juvenile apical LIMIT-surface insertion with unchanged organ anatomy.

Reuse prior exact traced species organ geometry, current authored body shape
keys and root/terrain model. No direct execution, scene save, render, native
claim or binary transfer. The parent must review actual author integration.
"""
import math,random
from apical_node_plan import GOLDEN
from limit_support_track import native_limit_tracks
from organs_traced import Geo,leaf,shell_grid,ellipsoid
from juvenile_living_organs_v241 import age_material
TAU=math.tau

def make_vegetative_meristem(cfg,rho,M,Vector):
 """Compact real overlapping protective bud scales and folded leaf sheaths.
 Rhodo measured winter bud dimensions inform conservative active bud model;
 Cam vegetative bud smaller than flower bud, illustrative dimensions.
 No additional mature/winter decorative bud, use existing meristem motion.
 """
 rng=random.Random(cfg['seed']+242671);g=Geo()
 H=.0115 if rho else .0086;R=.00285 if rho else .00240
 ellipsoid(g,(0,0,H*.48),(R*.72,R*.72,H*.385),M['leaf_new'],12,8)
 # Real scale shells around the apical bud, different axial levels and
 # tapered curved edges, not a uniform decorative ball.
 for i in range(9 if rho else 8):
  a=i*2.399963+rng.uniform(-.07,.07);tier=i//3;z0=H*(.04+.19*tier)
  l=H*(.72-.13*tier)*rng.uniform(.94,1.05);w=R*(.90-.055*tier)
  def profile(u,v,_i):
   width=w*max(.03,math.sin(math.pi*u)**(.59 if rho else .75))
   radial=R*(.58+.4*math.sin(math.pi*u))*(1-.60*u**3)-R*.08*v*v
   return (z0+l*u,width*v,radial)
  def tx(p):
   z,y,x=p
   return Vector((x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a),z))
  shell_grid(g,profile,8,4,M['sepal'] if tier<2 else M['leaf_new'],M['twig_rho' if rho else 'twig_cam'],.00023 if rho else .00018,tx)
 # Existing true leaf geometry in a miniature protective/developing stage.
 for k in range(3 if rho else 2):
  phi=k*2.399963+(.45 if rho else .7);L=(.013+.004*k) if rho else (.010+.004*k)
  leaf(g,rho,(0,0,H*(.76+.07*k)),phi,L,L*(.33 if rho else .49),.0038 if rho else .0032,1.20-.10*k,rng,M,young=True)
 return g

def make_leaf_donor(cfg,rho,node,M):
 """Same real native species leaf generator: one finite-thickness leaf
 plus actual petiole/veins on exact local origin. No pictures or cards."""
 g=Geo();rng=random.Random(cfg['seed']+242899+node['id']*7339)
 leaf(g,rho,(0,0,0),0.,node['leaf_length_m'],node['leaf_width_m'],node['petiole_length_m'],node['adult_leaf_tilt'],rng,M,young=False)
 assert g.leaf_count==1 and len(g.leaf_ranges)==1 and tuple(g.leaf_ranges[0]['pivot'])==(0.,0.,0.)
 return g

def apical_rgba(age,maturity):return (float(age),float(maturity),0.,1.)

def apical_maturing_material(bpy,original,young_material,cache):
 # Reuse independent V241 warm senescence layer but add new-growth colour
 # transition before it. Adult donor materials stay byte-identical in scene.
 if original.name in cache:return cache[original.name]
 m=age_material(bpy,original,cache)
 if original.name in ('leaf_dark','leaf_green','leaf_deep'):
  nd=m.node_tree.nodes;lk=m.node_tree.links
  rgb=next(x for x in nd if x.bl_idname=='ShaderNodeSeparateColor' and x.inputs['Color'].is_linked and x.inputs['Color'].links[0].from_node.label=='Juvenile leaf chronological tissue age')
  for sen in [x for x in nd if x.label=='Gradual low-shade evergreen leaf senescence']:
   socket=sen.inputs[1];prev=socket.links[0].from_socket if socket.is_linked else None;value=tuple(socket.default_value)
   grow=nd.new('ShaderNodeMixRGB');grow.blend_type='MIX';grow.label='Actual new leaf unfolds pale and matures to original dark source leaf'
   lk.new(rgb.outputs['Green'],grow.inputs[0]);grow.inputs[1].default_value=tuple(young_material.diffuse_color)
   if prev:lk.new(prev,grow.inputs[2])
   else:grow.inputs[2].default_value=value
   lk.new(grow.outputs['Color'],socket)
 m['v242_new_leaf_maturation']=True
 return m

def native_surface_node(bpy,scene,core,axes,node,coll,obj,bulk_rows,Matrix,rows,proof):
 """Use independently computed local native smooth-limit seat rows at
 every visible native frame. Same original control topology and phyllotaxy;
 physical insertion is now into the actual refined bark, not the cage."""
 n=node['id'];o=obj('V242 apical real node %03d'%n,None,coll)
 o.rotation_mode='QUATERNION';o.rotation_quaternion=Matrix((node['actual_radial_direction'],node['actual_side_direction'],node['actual_trunk_tangent'])).transposed().to_quaternion()
 o['v242_actual_apical_node']=n;o['source_axis_id']=0;o['source_arc_station']=node['station'];o['v242_triangle_indices']=list(node['triangle_indices']);o['v242_triangle_weights']=list(node['barycentric_weights']);o['v242_actual_radial_direction']=node['actual_radial_direction'];o['v242_original_leader_pioneer_site']=-1 if node['original_leader_pioneer_site'] is None else node['original_leader_pioneer_site']
 o['v244_actual_limit_surface_seat']=True
 o['v244_source_tissue_track_samples']=proof['source_support_samples']
 o['v244_source_limit_body_inset_min_m']=proof['minimum_local_true_bark_inset_m']
 o['v244_source_limit_body_inset_max_m']=proof['maximum_local_true_bark_inset_m']
 bulk_rows(o,'location',rows,3)
 return o

def support_at(o,f,Vector):
 fs=[next(fc for fc in o.animation_data.action.fcurves if fc.data_path=='location' and fc.array_index==i) for i in range(3)]
 return Vector(tuple(fc.evaluate(f) for fc in fs))

def fallen_leaf(bpy,node,model,leaf_mesh,support,environment,obj,bulk_rows,scale_keys,grade,terrain,Vector,Quaternion):
 """A genuine full-size detached match to the aged formation leaf. Moves
 from its actual native support pose outward, drifts, lands on real original
 soil triangle envelope. No simulated or fake pixels."""
 i=node['id'];drop=node['abscission_frame'];start=support_at(support,drop,Vector);start_q=support.rotation_quaternion.normalized()
 # The attached pitch and wind keys are zero at abscission. Thus the detached
 # object's full-size starting world pose equals the actual last source seat
 # orientation, rather than snapping detached tissue from elsewhere.
 radial=Vector(node['actual_radial_direction']);radial.z=0.
 assert radial.length>.35;radial.normalize();side=Vector((-radial.y,radial.x,0.))
 phi=i*GOLDEN;drift=.14+.12*math.sqrt(max(0.,start.z))+.055*(i%4)
 target=start+radial*drift+side*(.08*math.sin(phi))
 normal_world=start_q@Vector(model.leaf_ranges[0]['blade_normal']);end_q=(normal_world.rotation_difference(Vector((0,0,1)))@start_q).normalized()
 transformed=[end_q@Vector(v) for v in model.v]
 footprint=[min(transformed,key=lambda x:x.x),max(transformed,key=lambda x:x.x),min(transformed,key=lambda x:x.y),max(transformed,key=lambda x:x.y),Vector((0,0,0))]
 b=terrain.b;r0=math.hypot(target.x,target.y);a0=math.atan2(target.y,target.x)
 choices=[(target.x,target.y)]
 for r in (max(r0,b*1.45),max(r0,b*2.0),max(r0,b*2.8),max(r0,b*3.6),max(r0,b*4.6)):
  for a in (a0,a0+.33,a0-.33,a0+.68,a0-.68,a0+1.15,a0-1.15):choices.append((r*math.cos(a),r*math.sin(a)))
 safe=[(x,y) for x,y in choices if (Vector((x-start.x,y-start.y,0.)).dot(radial)>0.015) and all(math.hypot(x+v.x,y+v.y)>b*1.3 and terrain.root_influence(x+v.x,y+v.y)[0]<.08 for v in footprint)]
 assert safe,'no plausible outward source floor patch for actual young shed leaf'
 x,y=min(safe,key=lambda q:(math.hypot(q[0]-target.x,q[1]-target.y),q))
 z=max(grade.low(x+v.x,y+v.y)-v.z for v in transformed)+.00015;end=Vector((x,y,z))
 duration=max(14,min(42,round(20+7*math.sqrt(max(0.,start.z-z)))));land=drop+duration
 o=obj('V242 fallen actual leader leaf %03d'%i,leaf_mesh,environment);o.rotation_mode='QUATERNION'
 o['v242_leaf_id']=i;o['v242_abscission_frame']=drop;o['v242_landing_frame']=land;o['v242_actual_start_world_m']=tuple(start);o['v242_actual_landing_world_m']=tuple(end);o['v242_source_support_name']=support.name
 loc=[(1,tuple(start))];rot=[(1,tuple(start_q))]
 for f in range(drop,land+1,2):
  u=(f-drop)/duration;flutter=math.sin(math.pi*u)
  p=Vector((start.x+(end.x-start.x)*u+.032*flutter*math.sin(3*math.pi*u+phi),start.y+(end.y-start.y)*u+.027*flutter*math.cos(3*math.pi*u+phi),start.z+(end.z-start.z)*u**1.55))
  q=start_q.slerp(end_q,u);q=(Quaternion((0,0,1),.38*flutter*math.sin(4*math.pi*u+phi))@q).normalized()
  loc.append((f,tuple(p)));rot.append((f,tuple(q)))
 if loc[-1][0]!=land:loc.append((land,tuple(end)));rot.append((land,tuple(end_q)))
 else:loc[-1]=(land,tuple(end));rot[-1]=(land,tuple(end_q))
 loc.append((720,tuple(end)));rot.append((720,tuple(end_q)))
 bulk_rows(o,'location',loc,3);bulk_rows(o,'rotation_quaternion',rot,4)
 scale_keys(o,[(1,.00001),(drop-1,.00001),(drop,1.),(720,1.)],share=False)
 bulk_rows(o,'color',[(1,apical_rgba(.61,1)),(drop,apical_rgba(.61,1)),(land,apical_rgba(.82,1)),(min(720,land+60),apical_rgba(.94,1)),(720,apical_rgba(.94,1))],4)
 return o

def native_apical_nodes(bpy,scene,core,cfg,axes,slug,nodes,leafc,environment,obj,bulk_rows,scale_keys,M,materials,grade,terrain,Matrix,Vector,Quaternion,skin):
 """Independent leaf expansion at measured actual insertion pivots and
 individual age/physical abscission. Never generates new mature/dormant
 leaves after the original leader length extension ends.
 """
 rho=slug.startswith('rho');supports=[];attached=[];falls=[];cache={}
 tracks,proof=native_limit_tracks(core,skin,nodes,axes)
 for node in nodes:
  i=node['id'];assert node['emergence_frame']<=axes[0].end
  support=native_surface_node(bpy,scene,core,axes,node,leafc,obj,bulk_rows,Matrix,tracks[i],proof[i]);supports.append(support)
  g=make_leaf_donor(cfg,rho,node,M);mesh=g.mesh(bpy,'V242 actual pioneer leaf %03d'%i,materials)
  for index in set(g.mi):mesh.materials[index]=apical_maturing_material(bpy,materials[index],materials[M['leaf_new']],cache)
  o=obj('V242 attached actual leader leaf %03d'%i,mesh,leafc);o.parent=support;o.location=(0.,0.,0.);o.rotation_mode='XYZ'
  o['v242_leaf_id']=i;o['v242_leaf_source_axis']=0;o['v242_leaf_source_station']=node['station'];o['v242_leaf_emergence_frame']=node['emergence_frame'];o['v242_leaf_full_frame']=node['full_frame'];o['v242_abscission_frame']=node['abscission_frame']
  bulk_rows(o,'rotation_euler',[(f,(0.,x,0.)) for f,x in node['attached_pitch_rows']],3)
  scale_keys(o,node['attached_scale_rows'],share=False)
  # Native very subtle leaf flutter around its physical insertion; zero at
  # detachment so the actual detached full-size counterpart has exact pose.
  start=node['emergence_frame'];drop=node['abscission_frame'];frames=sorted({1,start,drop-1,drop,720,*range(start,drop,8)})
  wind=[]
  for f in frames:
   env=max(0.,min(1.,(f-start)/6,(drop-f)/8)) if start<f<drop else 0.
   wind.append((f,(.014*env*math.sin(f*.11+i*1.7),.025*env*math.sin(f*.14+i*2.1),.012*env*math.cos(f*.10+i*.9))))
  bulk_rows(o,'delta_rotation_euler',wind,3)
  bulk_rows(o,'color',[(1,apical_rgba(0,0)),(node['emergence_frame'],apical_rgba(0,0)),(node['full_frame'],apical_rgba(0,1)),(node['senescence_frame'],apical_rgba(0,1)),(drop-1,apical_rgba(.60,1)),(drop,apical_rgba(.61,1))],4)
  attached.append(o)
  falls.append(fallen_leaf(bpy,node,g,mesh,support,environment,obj,bulk_rows,scale_keys,grade,terrain,Vector,Quaternion))
 return dict(supports=supports,attached=attached,fallen=falls,age_materials=cache,physical_limit_surface_track_proof=proof)
