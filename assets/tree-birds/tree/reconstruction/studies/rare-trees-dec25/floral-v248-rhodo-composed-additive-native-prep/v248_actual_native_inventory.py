"""Actual original native scene object roster and source state checksum.
Only read existing native objects; independent future stock checks retain
all original geometry/contact gates, which this inventory supplements.
"""
import hashlib,json
def actual_old_inventory(scene,new_object_name=None):
 rows=[]
 for o in sorted(scene.objects,key=lambda v:v.name):
  if o.name==new_object_name:continue
  data=o.data;act=o.animation_data.action if o.animation_data else None
  dad=o.parent.name if o.parent else None
  rows.append(dict(name=o.name,type=o.type,data_name=data.name if data else None,collections=sorted(c.name for c in o.users_collection),parent=dad,hide_render=bool(o.hide_render),hide_viewport=bool(o.hide_viewport),position=tuple(o.location),rotation_mode=o.rotation_mode,rotation_euler=tuple(o.rotation_euler),rotation_quaternion=tuple(o.rotation_quaternion),scale=tuple(o.scale),action=act.name if act else None,mesh_vertices=len(data.vertices)if o.type=='MESH'else None,mesh_polygons=len(data.polygons)if o.type=='MESH'else None))
 doc=dict(scope='Actual native original scene object inventory at existing saved scene frame; all former physical source gates independently preserved.',scene_name=scene.name,active_original_camera=scene.camera.name,original_frame_current=scene.frame_current,original_frame_subframe=scene.frame_subframe,original_timeline_start=scene.frame_start,original_timeline_end=scene.frame_end,original_fps=scene.render.fps,original_objects=len(rows),actual_object_roster_sha256=hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(',',':')).encode()).hexdigest())
 return doc
