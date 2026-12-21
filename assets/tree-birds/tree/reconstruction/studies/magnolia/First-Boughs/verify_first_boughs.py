"""Portable derivative of the observed f3770 Orchard source check. Read-only, VIEWPORT only.
No detached mesh, render, scene save or other time evaluation.
"""
from pathlib import Path
from collections import Counter,defaultdict
import bpy,hashlib,json,math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
MASTER="9f25761bc645c631be460fcfbd079863273f24b2512f6dea591a36654ef557b7"
SIGNED="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
SC="01 • Magnolia | Orchard"
GROUND="Orchard floor • 01 only"
FRAME=3770
AXES={"trunk","trunk-0","trunk-lateBasal","trunk-lateSkirtLeft"}
ORIGINAL_POSE={'trunk': {'camera_visibility': True, 'hide_render': False, 'reachable_xy_m': 0.6800007502676749, 'root_center': [0.025878581154888385, 0.0006018950948694394, -0.021162019693292677], 'span_xyz_m': [0.46373859617595026, 0.6163776276425764, 4.111718688160181]}, 'trunk-0': {'camera_visibility': True, 'hide_render': False, 'reachable_xy_m': 0.7277142571491976, 'root_center': [-0.09794338565147519, -0.3882182568254872, 2.731990620493889], 'span_xyz_m': [0.6549975705908678, 0.3682841916979905, 0.8232741355895996]}, 'trunk-lateBasal': {'camera_visibility': True, 'hide_render': False, 'reachable_xy_m': 0.6646001361133989, 'root_center': [0.05855305232197081, -0.2871109605800892, 2.271124839782715], 'span_xyz_m': [0.6893792344340423, 0.10389847910544814, 0.29596734046936035]}, 'trunk-lateSkirtLeft': {'camera_visibility': True, 'hide_render': False, 'reachable_xy_m': 1.6379051040209924, 'root_center': [0.02724979449298534, -0.2121831350420391, 1.9104381501674652], 'span_xyz_m': [1.5554254430306464, 0.6038050347235212, 1.1673641204833984]}}
REFERENCE_ORIENTATION=[[0.9902673363685608, 0.011388910003006458, -0.1387113481760025], [-0.1391780972480774, 0.08103327453136444, -0.9869463443756104], [-8.385303118529919e-09, 0.9966463446617126, 0.08182969689369202]]
BANKS={
"Bud • winter casing":"bud", "Field / Spur casings":"bud", "Field / Young tips":"young_tip",
"Leaf • living calendar":"leaf", "Field / Soft terminal leaves":"leaf", "Field / Nursery flush":"leaf",
"Flower • before leaves":"flower", "Field / Side flowers":"flower","Field / Early cups":"flower",
"Falling tepals • spring":"fall","Field / First fallen tepals":"fall","Field / Outermost tepals":"fall",
"Field / Fruit set":"fruit","Field / Circlet • stipule rings and leaf scars":"wood_detail",
"Field / Feather shoots":"wood_detail","Field / Healing • early wood":"wood_detail","Field / Spur wood":"wood_detail",
}
def need(x,msg):
 if not x:raise RuntimeError(msg)
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def array(col,field,width,dtype):
 a=np.empty((len(col),width),dtype=dtype);col.foreach_get(field,a.ravel());return a
def obj_world(o):
 m=np.asarray(o.matrix_world,dtype=float)
 v=array(o.data.vertices,"co",3,"<f4")
 return v@m[:3,:3].T+m[:3,3]
def get_bvh(o,positions):
 o.data.calc_loop_triangles()
 idx=array(o.data.loop_triangles,"vertices",3,"<i4")
 return BVHTree.FromPolygons(positions.tolist(),idx.tolist(),all_triangles=True)
def hit_edges(bvh,edges,lenmax=.55):
 hits=[]
 for a,b in edges:
  ray=b-a;n=float(np.linalg.norm(ray))
  if not 1e-7<n<lenmax:continue
  p,_,_,d=bvh.ray_cast(Vector(a),Vector(ray/n),n)
  if p is not None and 1e-7<d<n-1e-7:
   val=np.asarray(p,dtype=float)
   need(np.linalg.norm(val-(a+ray/n*d))<8e-6,"triangle crossing not confirmed on own source mesh edge")
   hits.append(val.tolist())
 return hits
def mx_coord(e,m):
 a=np.asarray(e.bound_box,dtype=float)
 need(a.shape==(8,3) and np.isfinite(a).all(),"invalid source bounds")
 return a@m[:3,:3].T+m[:3,3]
def mod_flags(o):
 result=[]
 for m in o.modifiers:
  r={"name":m.name,"type":m.type,"viewport":bool(m.show_viewport),"render":bool(m.show_render)}
  if m.type=="SUBSURF":r.update(levels=int(m.levels),render_levels=int(m.render_levels),
       scheme=m.subdivision_type,use_limit_surface=bool(m.use_limit_surface))
  elif m.type=="NODES":r["node_group"]=m.node_group.name if m.node_group else None
  result.append(r)
 return result
def geom_est(e):
 m=e.data
 v,ed,l,f=map(len,(m.vertices,m.edges,m.loops,m.polygons))
 return max(0,l-2*f),72*v+32*ed+52*l+36*f+16*sum(len(a.data) for a in m.attributes)
def main():
 source=Path(bpy.data.filepath)
 need(bpy.app.version==(4,3,2) and sha("/proc/self/exe")==SIGNED and source.stat().st_size==103964138
      and sha(source)==MASTER,"wrong immutable input")
 original=ORIGINAL_POSE
 s=bpy.data.scenes[SC]
 need(s.timeline_markers["09 · Cup season"].frame==3769 and s.timeline_markers["09 · Summer"].frame==3881,
      "authored calendar marker mismatch")
 bpy.context.window.scene=s
 s.frame_set(FRAME)
 d=bpy.context.evaluated_depsgraph_get()
 layer=bpy.context.view_layer
 need(d.mode=="VIEWPORT" and layer.name=="ViewLayer" and s.camera.name=="First Wood • orchard"
      and s.world.name=="Meadow • cool skylight","wrong source scene/optics/evaluation mode")
 arms={o["V67 ID"]:o for o in s.objects if o.get("V67 ID") in AXES}
 need(set(arms)==AXES,"source named three-bough family changed")
 need(all(arms[name].get("support")=="trunk" for name in AXES-{"trunk"}),"source branch parent lineage lost")
 floor=s.objects[GROUND]
 g=floor.evaluated_get(d)
 gm=np.asarray(g.matrix_world,dtype=float)
 need(floor.data.name=="Plane.001" and GROUND in layer.objects and g.visible_camera and not g.hide_render and
      all(m and m.name=="Meadow • ground" for m in g.data.materials),"wrong actual Orchard grade")
 world={};native={};poses={};modifiers={};tris=0;bytes_geo=0
 for k,o in sorted(arms.items()):
  e=o.evaluated_get(d);native[k]=e
  need(e.visible_camera and not e.hide_render and o.visible_get(view_layer=layer) and e.data.polygons,
       f"{k}: original axis not visible")
  w=obj_world(e);world[k]=w
  h=w[:16].mean(axis=0);span=np.ptp(w,axis=0)
  reach=float(np.linalg.norm((w-h)[:,:2],axis=1).max())
  need(np.max(np.abs(h-original[k]["root_center"]))<2e-6 and np.max(np.abs(span-original[k]["span_xyz_m"]))<2e-6
        and abs(reach-original[k]["reachable_xy_m"])<2e-6,f"{k}: archived actual pose does not match")
  poses[k]={"source_object":o.name,"first_16_center_world_m":h.tolist(),"xyz_span_m":span.tolist(),
           "reachable_xy_m":reach,"native_counts":[len(e.data.vertices),len(e.data.edges),len(e.data.polygons)]}
  modifiers[k]=mod_flags(o)
  z,y=geom_est(e);tris+=z;bytes_geo+=y
 gv=obj_world(g)
 bvh_root=get_bvh(g,gv)
 roots=native["trunk"];trunk_world=world["trunk"]
 root_rows=array(roots.data.edges,"vertices",2,"<i4")
 root_candidates=trunk_world[root_rows]
 root_hits=hit_edges(bvh_root,root_candidates[np.any(root_candidates[:,:,2]<.16,axis=1)])
 trunk_bvh=get_bvh(roots,trunk_world)
 branch_contacts={}
 for name in sorted(AXES-{"trunk"}):
  e=native[name]; w=world[name]
  edges=w[array(e.data.edges,"vertices",2,"<i4")]
  base=np.asarray(poses[name]["first_16_center_world_m"])
  near=np.linalg.norm(edges-base,axis=2).min(axis=1)<.20
  hits=hit_edges(trunk_bvh,edges[near])
  branch_contacts[name]={"tested_actual_near_heel_mesh_edges":int(near.sum()),"positive_native_tri_crossings":len(hits),
                        "sample_crossing_world_m":hits[:4]}
 # Actual geometry is always inventoried by depsgraph source emitter. A
 # Geometry-Nodes emitter is not itself proof of attachment to a named branch.
 observed=Counter(); catalog=defaultdict(set); sample={};unknown=Counter()
 authentic_prototype_fields={}
 fore=[]
 allowed_visual={"leaf","bud","young_tip","flower","wood_detail"}
 for it in d.object_instances:
  if not it.is_instance or not it.parent or not it.object:continue
  parent=it.parent.original.name
  e=it.object
  if e.type!="MESH" or e.hide_render or not e.visible_camera or not e.data or not len(e.data.polygons):continue
  m=np.asarray(it.matrix_world,dtype=float)
  need(np.isfinite(m).all(),"unusable instance transform")
  if np.min(np.linalg.norm(m[:3,:3],axis=0))<1.e-7 or abs(np.linalg.det(m[:3,:3]))<=1.e-20:continue
  if parent not in BANKS:unknown[parent]+=1;continue
  cat=BANKS[parent]
  observed[parent]+=1
  catalog[parent].add(e.data.name)
  if parent not in sample:
   sample[parent]={"actual_mesh":e.data.name,"actual_source_owner":parent,"persistent_id":list(it.persistent_id),
    "materials":[a.name if a else None for a in e.data.materials],"world_origin_m":m[:3,3].tolist()}
  if cat in allowed_visual:
   key=(e.data.as_pointer(),e.data.name)
   if key not in authentic_prototype_fields:authentic_prototype_fields[key]=geom_est(e)
   fore.append(mx_coord(e,m))
 need(sha(source)==MASTER,"immutable original changed")
 blockers=[]
 if not root_hits:blockers.append("actual trunk edge contact to native Orchard terrain not confirmed")
 if any(not x["positive_native_tri_crossings"] for x in branch_contacts.values()):
  blockers.append("at least one named original bough needs exact child-edge/trunk-triangle contact")
 semantic_unknown={n:c for n,c in unknown.items() if n.startswith(("Field / ","Bud","Flower","Leaf"))}
 if semantic_unknown:blockers.append("unclassified original living actor")
 # Avoid claiming renderer eligibility merely because a source viewport fit.
 # Authored render level reconciliation is a separate admission no matter size.
 different={k:[m for m in ms if m["viewport"]!=m["render"] or
     (m["type"]=="SUBSURF" and m["levels"]!=m["render_levels"])] for k,ms in modifiers.items()}
 different={k:v for k,v in different.items() if v}
 if different:blockers.append("original render eval separately required; viewport bake is not exact render geometry")
 axis_bounds=np.concatenate([world[k] for k in sorted(world)])
 R=np.asarray(REFERENCE_ORIENTATION,dtype=float)
 ground_anchor=np.array([0.,0.,float(gv[:,2].mean())])
 B=(axis_bounds-ground_anchor)@R
 body= np.concatenate([B]+[(u-ground_anchor)@R for u in fore]) if fore else B
 def ask_width(a):
  lo,hi=a.min(axis=0),a.max(axis=0)
  asp=576./512.
  return {"range_m":[lo.tolist(),hi.tolist()],
    "width_at_four_percent_margin_m":float(max(-lo[0]/(.49-.04),hi[0]/(1-.49-.04),
              -lo[1]*asp/(.12-.04),hi[1]*asp/(1-.12-.04)))}
 floor_tri,floor_bytes=geom_est(g)
 bytes_geo+=floor_bytes
 unique_bytes=sum(b for _,b in authentic_prototype_fields.values())
 peak_work=bytes_geo+unique_bytes+len(fore)*768+len(authentic_prototype_fields)*65536+14_435_152+3_000_000
 if peak_work>110_100_480 or len(fore)>7200:blockers.append("compact viewport estimate outside original cap")
 # Dimension of material-capable scene serialization is not known from a
 # working-memory model, say explicitly what was and wasn't measured.
 summary={"scope":"f3770 exact original Orchard; VIEWPORT source witnesses only, no rendering or candidate save",
     "source_SHA256":MASTER,"embedded_archived_juvenile_points_only":True,"source_frame":FRAME,
     "scene":SC,"actual_native_camera":s.camera.name,"owner_axis_poses":poses,
     "authored_modifier_modes":modifiers,"render_difference_by_owner":different,
     "root_contact_original_grade":{"verified_stem_segment_triangle_crossings":len(root_hits),"sample":root_hits[:4],
             "source_object":GROUND,"world_matrix":gm.tolist()},
     "three_bough_native_contacts":branch_contacts,
     "emitter_counts":dict(observed),"plant_type_counts":dict(Counter({cat:sum(observed[n] for n in BANKS if BANKS[n]==cat)
                     for cat in set(BANKS.values())})),
     "actual_donor_names_by_owner":{k:sorted(v) for k,v in catalog.items()},"first_real_donor_sample_by_owner":sample,
     "unclassified_scene_dressing_counts":dict(unknown),
     "compare_view_crop":{"new_camera_scope":"not authored camera or rendered pixels; whole target body and live organ bounds only",
          "orientation_fixed_at_authored_f1258_reference":R.tolist(),"grade_anchor_world":ground_anchor.tolist(),
          "resolution":[576,512],"ground_anchor_uv_from_bottom":[.49,.12],
          "four_axes":ask_width(B),"four_axes_and_original_living_organs":ask_width(body)},
     "viewport_working_projection":{"tree_and_terrain_tris_no_donor_expansion":int(tris+floor_tri),
         "live_render_candidate_context_instances_not_necessarily_in_target_crop":len(fore),
         "unique_organ_prototype_mesh_count":len(authentic_prototype_fields),
         "estimated_raw_bytes_including_whole_original_packed_ceiling":int(peak_work),"unchanged_cap_bytes":110_100_480,
         "proposed_future_blend_ceiling_bytes":32*1024**2,"proposed_future_writer_cutoff_bytes":36*1024**2,
         "exact_final_file_or_original_render_dependency_size":"NOT MEASURED"},
     "disposition":"HOLD exact render, no artifact" if blockers else "read-only eligibility, no artifact",
     "blockers":blockers}
 print("FIRST_BOUGHS_SOURCE_ONLY "+json.dumps(summary,ensure_ascii=False,sort_keys=True,allow_nan=False),flush=True)
 if blockers:raise SystemExit(17)
if __name__=="__main__":main()
