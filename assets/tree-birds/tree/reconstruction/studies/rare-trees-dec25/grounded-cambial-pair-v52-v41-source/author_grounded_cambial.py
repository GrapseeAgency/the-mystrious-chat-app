#!/usr/bin/env python3
"""Author one additive native grounded cambium revision from exact previous editable.
No native render, no original/poster overwrite, no previous geometry-source replacement.
"""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
import bpy
SELF=Path(__file__).resolve().parent
if str(SELF) not in sys.path:sys.path.insert(0,str(SELF))
from grounded_root_relief import source_arrays,repose,verify_unchanged
from grounded_bark import fields,build,P,D,A
TREE="Original seed topology | anatomical rings and rooted flares"
ORIGINAL_NOTE="00 | Botanical provenance and authored lifecycle map"
NEW_NOTE="01 | Grounded cambial living root and bark revision"
AGES=(0.,.038,.083,.13,.18,.236,.29,.345,.404,.46,.516,.576,.635,.691,.748,.807,.86,.906,.955,1.)
CONF={
 "ginkgo":{"prior_name":"Autumn-Gold-Ginkgo-Cambial-Crown-v5.1.blend","prior_sha":"c77ef4d4bb428187cd5f4fa9e7c318478c06314e6cfa081d7ae9d7b46800254e","original_edition":"native-v5.1","manifest_sha":"ffe48e8464b57645251ad246c9a33cc7aa6c69b4d747c2e0c2e42da0c32aa71d","cache_sha":"2888154105dbeaa30751b839f484ecbfc9187ae308399b39dd5234c9cd095481","nv":529964,"nf":572794,"axes":19092,"new_name":"Autumn-Gold-Ginkgo-Grounded-Cambial-Crown-v5.2.blend","new_edition":"native-v5.2","title":"Autumn Gold Ginkgo | Grounded Cambial Crown V5.2"},
 "sweetgum":{"prior_name":"American-Sweetgum-Cambial-Crown-v4.blend","prior_sha":"ee4547f1bf104ca9c6613f79e2ad62ade1256e322875e9013457152b1835481b","original_edition":"native-v4","manifest_sha":"c0b080f1e27f3cd13c918ee83d364c0c0ef6d1ff0257d2155270210d615f3555","nv":290447,"nf":308379,"axes":5865,"new_name":"American-Sweetgum-Grounded-Cambial-Crown-v4.1.blend","new_edition":"native-v4.1","title":"American Sweetgum | Grounded Cambial Crown V4.1"}}
NAMES=("Geometry-Metadata.json","Dense-Vertex-Map.i32le","Face-Offsets.i32le","Face-Indices.i32le","Face-Material-Roles.i32le","Original-Organ-Rows.json")
ATTRS=("original_host","stable_organ_id","branch_id","spur_id","born_age","leaf_phase","leaf_scale","rest_angles","ground_seat")
def need(v,m):
 if not bool(v):raise RuntimeError(m)
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def raw(p,sz=80_000_000):
 need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=sz,"bounded original source file")
 return p.read_bytes()
def member(path,rec):
 b=raw(path);need(len(b)==rec["bytes"] and digest(b)==rec["sha256"],"exact original source topology member "+path.name);return b
def source_inputs(species,stage,cache,proof_path,proof_sha):
 cfg=CONF[species];man=raw(stage/"source-manifest.json",32_000)
 need(digest(man)==cfg["manifest_sha"],"exact original authored pure source manifest")
 for n,v in json.loads(man)["files"].items():member(stage/n,v)
 pp=raw(proof_path,96_000);need(digest(pp)==proof_sha,"exact independently pinned new grounded source proof")
 proof=json.loads(pp);need(proof["species"]==species and proof["old_master_sha256"]==cfg["prior_sha"] and
  proof["source_relief_sha256"]==sha(SELF/"grounded_root_relief.py") and proof["bark_source_sha256"]==sha(SELF/"grounded_bark.py"),"source proof and actual current editable lineage")
 if species=="ginkgo":
  cc=raw(cache/"Exact-Ginkgo-Cambial-Cache-Manifest.json",96_000)
  need(digest(cc)==cfg["cache_sha"]==proof["existing_cache_sha256"],"exact independently verified existing Ginkgo source cache");members=json.loads(cc)["members"]
  need(len(members)==34,"exact full original source cache manifest")
  need(all(members[x["key"]]["sha256"]==x["old_key_sha256"] for x in proof["keys"]),"exact original native key byte pins")
 else:
  need(proof["existing_source_manifest_sha256"]==cfg["manifest_sha"],"same original Sweetgum source closure")
  members=proof["original_topology_members"]
  need(set(members)==set(NAMES),"exact source-only generated topology data, not binary transfer")
 a=[member(cache/n,members[n]) for n in NAMES]
 meta=json.loads(a[0]);dense=np.frombuffer(a[1],dtype="<i4");off=np.frombuffer(a[2],dtype="<i4");flat=np.frombuffer(a[3],dtype="<i4");roles=np.frombuffer(a[4],dtype="<i4")
 rows=json.loads(a[5]);hosts=np.unique(np.asarray([x["host"] for q in rows for x in q],dtype=np.int32))
 need((len(meta["axes"]),int(dense.max())+1,len(off)-1)==(cfg["axes"],cfg["nv"],cfg["nf"]) and len(roles)==cfg["nf"],"exact original axes and closed indexed topology")
 need(len(proof["keys"])==20 and len(proof["midpoints"])==19 and len(hosts)==proof["original_organ_hosts"],"complete actual source age proof")
 return proof,meta,dense,off,flat,roles,hosts
def coords(obj):
 out=np.empty(len(obj.vertices)*3,dtype=np.float32);obj.vertices.foreach_get("co",out);return out.reshape(-1,3)
def key_coords(key,n):
 out=np.empty(n*3,dtype=np.float32);key.data.foreach_get("co",out);return out.reshape(-1,3)
def topology(mesh):
 start=np.empty(len(mesh.polygons),dtype=np.int32);count=np.empty(len(mesh.polygons),dtype=np.int32);verts=np.empty(len(mesh.loops),dtype=np.int32);roles=np.empty(len(mesh.polygons),dtype=np.int32)
 if len(mesh.polygons):
  mesh.polygons.foreach_get("loop_start",start);mesh.polygons.foreach_get("loop_total",count);mesh.polygons.foreach_get("material_index",roles)
 if len(mesh.loops):mesh.loops.foreach_get("vertex_index",verts)
 return start,count,verts,roles
def verify_topology(mesh,off,flat,roles):
 start,count,verts,rr=topology(mesh)
 need(np.array_equal(start,off[:-1]) and np.array_equal(count,np.diff(off)) and np.array_equal(verts,flat) and np.array_equal(rr,roles),"exact original native face order, winding and material slots")
def stable_val(v):
 if isinstance(v,(str,int,float,bool)) or v is None:return v
 if isinstance(v,bpy.types.ID):return ("ID",v.bl_rna.identifier,"scene" if isinstance(v,bpy.types.Scene) else v.name)
 try:return [stable_val(a) for a in v]
 except TypeError:return str(type(v).__name__)
def anim(id):
 ad=getattr(id,"animation_data",None)
 if ad is None:return None
 ac=ad.action
 curves=[]
 if ac is not None:
  for f in ac.fcurves:
   curves.append((f.data_path,f.array_index,[(tuple(k.co),tuple(k.handle_left),tuple(k.handle_right),k.interpolation) for k in f.keyframe_points]))
 drivers=[]
 for f in ad.drivers:
  r=f.driver;drivers.append((f.data_path,f.array_index,r.type,r.expression,[(v.name,v.type,[(stable_val(t.id),t.data_path) for t in v.targets]) for v in r.variables]))
 return {"action":None if ac is None else ac.name,"curves":curves,"drivers":drivers}
def ngraph(t):
 if t is None:return None
 return {"name":t.name,"nodes":[(n.name,n.bl_idname,[(q.identifier,stable_val(q.default_value)) for q in n.inputs if hasattr(q,"default_value")]) for n in sorted(t.nodes,key=lambda k:k.name)],"links":sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in t.links),"animation":anim(t)}
def protected_scene(s,wood):
 """Hash all nonwood mesh geometries, organ records, rig, cameras, lighting and clocks.
 The only exclusions are the allowed woody shape coordinates, new bark attributes,
 four/three wood material node trees and the new scene title/revision text.
 """
 h=hashlib.sha256()
 def add(x):
  if isinstance(x,np.ndarray):x=np.ascontiguousarray(x).tobytes()
  elif not isinstance(x,bytes):x=json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
  h.update(len(x).to_bytes(8,"little"));h.update(x)
 add({"frames":[s.frame_start,s.frame_end,s.render.fps,s.frame_current],"age":s["Growth age"],"season":s["Season clock"],"animation":anim(s),"camera":s.camera.name,"world":s.world.name})
 excluded={m.name for m in wood.data.materials}
 for o in sorted(s.objects,key=lambda q:q.name):
  add([o.name,o.type,tuple(o.location),tuple(o.rotation_euler),tuple(o.scale),o.parent.name if o.parent else None,o.hide_render,anim(o),[(m.name,m.type,stable_val(m.node_group) if m.type=="NODES" else None) for m in o.modifiers]])
  if o.type=="MESH":
   add([m.name if m else None for m in o.data.materials])
   if o==wood:
    add([k.name for k in o.data.shape_keys.key_blocks]);add(anim(o.data.shape_keys));continue
   add(coords(o.data))
   for z in topology(o.data):add(z)
   for k in ATTRS:
    if k in o.data.attributes:
     attr=o.data.attributes[k];vec=attr.data_type=="FLOAT_VECTOR";dt=np.int32 if attr.data_type=="INT" else np.float32
     out=np.empty(len(attr.data)*(3 if vec else 1),dtype=dt);attr.data.foreach_get("vector" if vec else "value",out);add([o.name,k,attr.data_type]);add(out)
  elif o.type=="CAMERA":
   c=o.data;add([c.lens,c.sensor_fit,c.sensor_width,c.sensor_height,c.clip_start,c.clip_end,c.dof.use_dof,c.dof.focus_distance,c.dof.aperture_fstop,anim(c)])
  elif o.type=="LIGHT":
   add([o.data.type,o.data.energy,tuple(o.data.color),getattr(o.data,"angle",0.)])
 for m in sorted(bpy.data.materials,key=lambda q:q.name):
  if m.name not in excluded:add(ngraph(m.node_tree))
 for n in sorted(bpy.data.node_groups,key=lambda q:q.name):add(ngraph(n))
 add(ngraph(s.world.node_tree))
 add(bpy.data.texts[ORIGINAL_NOTE].as_string())
 return h.hexdigest()
def publish_revision(a):
 cfg=CONF[a.species];source=Path(bpy.data.filepath).resolve();need(source.name==cfg["prior_name"] and sha(source)==cfg["prior_sha"],"exact prior separately portable editable")
 s=bpy.context.scene;need(bpy.app.version==(4,3,2) and (s.frame_start,s.frame_end,s.render.fps)==(1,640,24),"original native animation clock")
 old_note=bpy.data.texts[ORIGINAL_NOTE].as_string();old_json=json.loads(old_note)
 need(old_json["edition"]==cfg["original_edition"] and NEW_NOTE not in bpy.data.texts,"original lineage and no source overwrite")
 need(a.out.is_dir() and not a.out.is_symlink() and not list(a.out.iterdir()) and source.parent!=a.out.resolve(),"fresh additive output only")
 proof,meta,dense,off,flat,roles,hosts=source_inputs(a.species,a.source_stage,a.cache,a.source_proof,a.source_proof_sha)
 wood=s.objects[TREE];mesh=wood.data;keys=mesh.shape_keys.key_blocks;need(len(keys)==20 and len(mesh.vertices)==cfg["nv"],"exact original native growth bank")
 verify_topology(mesh,off,flat,roles);s.frame_set(s.frame_current);bpy.context.view_layer.update();before=protected_scene(s,wood);roots,root_ids,trunk,target=source_arrays(meta,dense,off,flat)
 manifest=[]
 for i,age in enumerate(AGES):
  k=keys[i];need(k.name==("Basis | living nursery stem" if i==0 else f"Age {i:02d} | {age:.3f} structural envelope"),"exact original age key identity")
  pp=proof["keys"][i];need(pp["key"]=="Wood-Age-"+format(age,".3f").replace(".","p")+".f32le","exact source key order")
  original=key_coords(k,cfg["nv"]);need(digest(original.tobytes())==pp["old_key_sha256"],"exact prior authored native key bytes")
  new=repose(original,roots,a.species,target,trunk);changed=verify_unchanged(original,new,target,hosts);need(digest(new.tobytes())==pp["new_key_sha256"] and len(changed)==pp["changed_vertices"],"exact independently measured grounded source key")
  if len(changed):k.data.foreach_set("co",new.reshape(-1));need(digest(key_coords(k,cfg["nv"]).tobytes())==pp["new_key_sha256"],"actual assigned native key readback")
  manifest.append({"key":k.name,"sha256":pp["new_key_sha256"],"changed_vertices":len(changed)})
  if i==19:adult=new
 print("GROUNDED_NATIVE_STAGE exact 20 key bank assigned without organ/crown movement",flush=True)
 arrays=fields(meta,dense,adult)
 for n,v in zip(("rest","flow","birth"),arrays):
  q=proof["bark_fields"][n];need(v.nbytes==q["bytes"] and digest(v.tobytes())==q["sha256"],"exact measured original-direction bark attributes")
 build(mesh,s,a.species,arrays);mesh.update();s.frame_set(s.frame_current);bpy.context.view_layer.update()
 verify_topology(mesh,off,flat,roles);need(protected_scene(s,wood)==before and bpy.data.texts[ORIGINAL_NOTE].as_string()==old_note,"all prior nonwood geometry, motion, cameras, clocks and prior provenance unchanged")
 s.name=cfg["title"]
 rev={"schema":"anuxeve.rare-tree.grounded-cambial-native-revision.v1","edition":cfg["new_edition"],"species":a.species,"prior_portable_master_sha256":cfg["prior_sha"],"original_provenance_sha256":digest(old_note.encode()),"prior_source_manifest_sha256":cfg["manifest_sha"],"source_proof_sha256":a.source_proof_sha,"protected_scene_sha256":before,"key_positions":manifest,"bark_fields":proof["bark_fields"],"scope":"Original roots and contiguous basal trunk lowered by a single column map, original XY and all stable organ hosts untouched. Species-specific age/axis-directed shallow bark with no cellular slabs. New visual proof still required."}
 note=bpy.data.texts.new(NEW_NOTE);note.write(json.dumps(rev,sort_keys=True,indent=2));dest=a.out/cfg["new_name"];need(not dest.exists(),"fresh native output only")
 print("GROUNDED_NATIVE_STAGE preserved prior scene, source and editable age/annual rig",flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
 need(dest.is_file() and sha(source)==cfg["prior_sha"],"actual native derivative and unchanged original")
 rr={**rev,"native_master":dest.name,"native_master_bytes":dest.stat().st_size,"native_master_sha256":sha(dest)}
 with (a.out/dest.name.replace(".blend",".author.json")).open("x") as f:json.dump(rr,f,sort_keys=True,indent=2)
 print("RARE_NATIVE_EDITABLE "+json.dumps({"native_master":dest.name,"native_master_bytes":rr["native_master_bytes"],"native_master_sha256":rr["native_master_sha256"],"edition":cfg["new_edition"]},sort_keys=True),flush=True)
def main():
 p=argparse.ArgumentParser();p.add_argument("--species",choices=tuple(CONF),required=True)
 for n in ("source-stage","cache","source-proof","out"):p.add_argument("--"+n,type=Path,required=True)
 p.add_argument("--source-proof-sha",required=True);a=p.parse_args(sys.argv[sys.argv.index("--")+1:]);publish_revision(a)
if __name__=="__main__":main()
