"""Read-only native Blender verification. Does not render or save."""
import bpy,sys,json,hashlib,argparse,math
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--sha256',required=True)
a=p.parse_args(sys.argv[sys.argv.index("--")+1:]);source_path=Path(a.input)
assert hashlib.sha256(source_path.read_bytes()).hexdigest()==a.sha256
bpy.ops.wm.open_mainfile(filepath=str(source_path),load_ui=False,use_scripts=False)
s=bpy.context.scene;assert s["taxon"].startswith(("Rhododendron","Camellia"))
G=json.loads(bpy.data.texts["Living tree axial graph.json"].as_string())
wo=[o for o in s.objects if "axis_id" in o];fol=[o for o in s.objects if o.name.startswith("Evergreen leaf cohort")]
pi=[o for o in s.objects if o.name.startswith("Juvenile pioneer foliage")]
bl=[o for o in s.objects if o.name.startswith("Open flower")];bd=[o for o in s.objects if o.name.startswith("Resting bud")];fr=[o for o in s.objects if o.name.startswith("Fruit capsule")]
assert len(wo)==len(G["axes"]) and len(fol)==sum(not x.get("interim",False) for x in G["sites"]) and len(pi)==sum(x.get("interim",False) for x in G["sites"])
assert len(bl)==sum(1 for x in G["sites"] if x["flower"])
assert len(bl)==len(bd)==len(fr)
seats=sorted([o for o in s.objects if o.name.startswith('Shoot seat ')],key=lambda o:int(o.name.split()[2]))
assert len(seats)==len(G['sites']) and not any(o.name.startswith('Breeze joint ') for o in s.objects)
for o,g in zip(seats,G['sites']):
 assert math.dist(tuple(o.location),g['point'])<2e-6 and o['parent_axis_id']==g['axis']
 assert o.animation_data and o.animation_data.action and 0<=o['wind_phase_slot']<48
wind_actions={o.animation_data.action.name for o in seats};assert len(wind_actions)<=48
wood_actions={o.data.animation_data.action.name for o in wo if G['axes'][o['axis_id']]['order']>=1}
assert len(wood_actions)<len(wo)
organ_actions={o.animation_data.action.name for o in fol+pi+bl+bd+fr};assert len(organ_actions)<len(fol+pi+bl+bd+fr)
wo.sort(key=lambda o:o["axis_id"])
for o,g in zip(wo,G["axes"]):
 pts=o.data.splines[0].points;assert len(pts)==len(g["points"])
 assert max(math.dist(tuple(p.co)[:3],tuple(q)) for p,q in zip(pts,g["points"]))<2e-6
 assert o["parent_axis"]==g["parent"] and abs(o["arc_station"]-g["station"])<1e-7
 assert o.data.dimensions=='3D' and o.data.use_fill_caps and o.data.materials
 if g['order']>=0:
  assert o.data.use_map_taper and o.data.taper_radius_mode=='MULTIPLY' and o.data.taper_object.name.startswith('Mapped distal growth taper')
organs=[m for m in bpy.data.meshes if ' | ' in m.name or m.name.startswith("Seedling")]
geo={};tot=0
for m in organs:
 assert m.vertices and m.polygons and m.materials
 assert all(math.isfinite(c) for v in m.vertices for c in v.co)
 m.calc_loop_triangles();tot+=len(m.loop_triangles)
 assert m.loop_triangles
 geo[m.name]={"vertices":len(m.vertices),"faces":len(m.polygons),"triangles":len(m.loop_triangles)}
from mathutils import Vector
# Geometric frontier evidence reported from the actual evaluated native mesh.
# The centerline/radius source stays immutable; the taper profile travels with reveal.
def arc_point(P,t):
 P=[Vector(p) for p in P];L=[(b-a).length for a,b in zip(P,P[1:])];d=t*sum(L)
 for i,l in enumerate(L):
  if d<=l or i==len(L)-1:return P[i].lerp(P[i+1],min(1,max(0,d/l))),(P[i+1]-P[i]).normalized()
  d-=l
 raise AssertionError('arc')
def tip_evidence():
 f=wo[0].data.bevel_factor_end;q,t=arc_point(G['axes'][0]['points'],f)
 ob=wo[0].evaluated_get(bpy.context.evaluated_depsgraph_get());me=ob.to_mesh()
 try:
  # Get actual evaluated end-front vertices near expected longitudinal plane.
  rows=[(abs((v.co-q).dot(t)),((v.co-q)-t*(v.co-q).dot(t)).length) for v in me.vertices]
  assert rows
  closest=min(a for a,b in rows);near=[b for a,b in rows if a<closest+.0008]
  return dict(arc_station=f,front_plane_error_m=closest,front_max_radial_m=max(near),near_vertices=len(near),actual_evaluated_vertices=len(me.vertices))
 finally:ob.to_mesh_clear()
assert s.objects.get('Advancing main apical vegetative bud') is not None
states={}
for f in (1,85,180,365,400,533,648,710):
 s.frame_set(f);bpy.context.view_layer.update()
 x=dict(trunk_fraction=float(wo[0].data.bevel_factor_end),trunk_bevel_depth=float(wo[0].data.bevel_depth),grown_axes=sum(o.data.bevel_factor_end>.999 for o in wo),evergreen_cohorts=sum(o.scale.x>.85 for o in fol),pioneer_leaves=sum(o.scale.x>.45 for o in pi),open_flowers=sum(o.scale.x>.45 for o in bl),buds=sum(o.scale.x>.4 for o in bd),fruit=sum(o.scale.x>.3 for o in fr))
 if f in (85,180):
  bud=s.objects['Advancing main apical vegetative bud'];q,_=arc_point(G['axes'][0]['points'],wo[0].data.bevel_factor_end)
  x['meristem_arc_error_m']=(bud.location-q).length
  assert x['meristem_arc_error_m']<3e-5
  x['native_tip_geometry']=tip_evidence()
 if f==365:
  x['visible_mature_leaf_geometry_instances']=sum(int(o.data.get('actual_leaf_blades',0)) for o in fol if o.scale.x>.85)
  assert x['visible_mature_leaf_geometry_instances']>50000
 states[str(f)]=x
 if f>=365:assert x['grown_axes']==len(wo) and x['evergreen_cohorts']>=.95*len(fol)
 if f==365:
  # Physical adult radius is equal to V1e source irrespective of sharing the
  # normalized Depth schedule across curves. Taper is a separate visible factor.
  max_radius_error=max(abs(bp.radius*o.data.bevel_depth-r) for o,g in zip(wo,G['axes']) for bp,r in zip(o.data.splines[0].points,g['radii']))
  assert max_radius_error<2e-6;x['metric_radius_pre_taper_max_error_m']=max_radius_error
  # One actual native parent governs each shoot's supported children.
  x['nonzero_wind_seats']=sum(abs(o.delta_rotation_quaternion.w-1)>1e-7 for o in seats)
  assert x['nonzero_wind_seats']>len(seats)*.75
 if f==180:assert x["pioneer_leaves"]>20
 if f==1:assert x['trunk_fraction']<.05 and x['open_flowers']==0
 if f==400:assert x['open_flowers']>len(bl)*.35
 if f==533:assert x['fruit']>0 and x['open_flowers']==0
 if f==648:assert x['buds']>0 and x['open_flowers']==0
assert states["1"]["trunk_fraction"]<states["85"]["trunk_fraction"]<states["180"]["trunk_fraction"]<states["365"]["trunk_fraction"]
assert s.camera.name=="Main fixed root portrait"
assert not any(i.source=='FILE' and not i.packed_file for i in bpy.data.images)
assert hashlib.sha256(source_path.read_bytes()).hexdigest()==a.sha256
print("NATIVE_REOPEN_VERIFIED",json.dumps(dict(taxon=s["taxon"],sha256=a.sha256,axis_count=len(wo),organ_prototypes=len(organs),prototype_triangles=tot,mesh_inventory=geo,woody_leafy_spurs=sum(q["kind"] in ("leafy-spur","inner-leafy-spur") for q in G["axes"]),inner_leafy_spurs=sum(q["kind"]=="inner-leafy-spur" for q in G["axes"]),native_actions=dict(shared_wind=len(wind_actions),shared_wood=len(wood_actions),shared_organ_subset=len(organ_actions),shoot_seats=len(seats)),states=states,camera=s.camera.name,editor_native=True,scope="native read-only source/animation state; no frame render or app parity"),separators=(',',':')))
