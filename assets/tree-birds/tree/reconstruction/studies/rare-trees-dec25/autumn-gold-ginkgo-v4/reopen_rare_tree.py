#!/usr/bin/env python3
"""Blender native lifecycle readback of one new editable only; no render or save."""
import argparse,hashlib,json,math,sys
from collections import Counter
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
PINS={"ginkgo":("Autumn-Gold-Ginkgo-Sun-Through-the-Fans-v4.blend","Autumn Gold Ginkgo | Sun Through the Fans",418591,82374)}
VISITS={1:"graft or seed-origin young plant",82:"first branches",233:"juvenile leafy crown",382:"late adult release and resting scaffold",
 447:"mature reproductive spring",506:"mature summer",552:"ripening autumn",585:"release and/or settled cohort",615:"winter rest",640:"next spring opening foliage"}
NAME="Original seed topology | anatomical rings and rooted flares"
PEAK={"ginkgo":572}
PREV={"ginkgo":"968567e0b7fc955be6bff4a5c8ec81352755e20d779d9c0ac43cc2cd40d8850f"}
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def xyz_range(vs):
 return [[min(q[d] for q in vs),max(q[d] for q in vs)] for d in range(3)]
def check(s,kind,nv):
 need(NAME in s.objects and s.objects[NAME].type=="MESH","continuous source scaffold missing")
 tree=s.objects[NAME]
 need(len(tree.data.vertices)==nv and len(tree.data.shape_keys.key_blocks)==20 and len(tree.modifiers)==1,"native editable growth gate")
 out=[];organs=[o for o in s.objects if o.type=="MESH" and "original_host" in o.data.attributes]
 known={"leaf":[],"nursery":[],"litter":[],"bud":[],"capsule":[],"pistil":[],"raceme":[],"pollen":[]}
 attrs=set();young=sum(o.name.startswith("Nursery-only fewer shallow lobes") for o in s.objects);spur_rows=Counter();spur_hosts={}
 for o in organs:
  a=o.data.attributes
  need(all(q in a for q in ("original_host","stable_organ_id","branch_id","spur_id","born_age","leaf_phase","ground_seat")),"bad source point attributes")
  need(all(0<=q.value<nv for q in a["original_host"].data),"dangling organ-to-wood address")
  if o.name.startswith(("Nursery form","Leaf and falling cohort")):
   for x,br,sp,host in zip(a["stable_organ_id"].data,a["branch_id"].data,a["spur_id"].data,a["original_host"].data):
    need(x.value not in attrs,"duplicated live stable organ ID");attrs.add(x.value)
    if kind=="ginkgo" and br.value>1015 and sp.value==30000*br.value:
     k=br.value;spur_rows[k]+=1;spur_hosts.setdefault(k,set()).add(host.value)
  for k,prefix in (("leaf","Leaf and falling cohort"),("nursery","Nursery form"),("litter","Own last-fall litter"),
      ("bud","Dormant true twig buds"),("capsule","Capsule /"),("pistil","Pistil /"),("raceme","Raceme /"),("pollen","Pollen /")):
   if o.name.startswith(prefix):known[k].append(o.name);break
 need(len(attrs)==PINS[kind][3],"live source leaf count changed")
 note=json.loads(bpy.data.texts["00 | Botanical provenance and authored lifecycle map"].as_string())
 need(note["edition"]=="native-v4" and note["previous_v3_clean_native_sha256"]==PREV[kind] and note["published_v1_source_commit"]=="24252930474264f3f965a2269afd5fd7362d51cb","exact separate native V4 lineage")
 micro={}
 if kind=="ginkgo":
  need(known["pollen"] and not known["capsule"] and not known["pistil"] and not known["raceme"],"male ginkgo cannot carry a capsule/flower")
  need(note["v3_preserved_axes"]==12961 and note["v4_additional_shoulder_laterals"]==132 and note["new_anatomical_short_shoots"]==14440 and note["fine_terminal_axes"]==3090 and len(spur_rows)==14440 and
       Counter(spur_rows.values())==Counter({3:4814,4:4840,5:4786}) and all(len(s)==1 and min(s)>=36919 for s in spur_hosts.values()),"true added spur support IDs were lost")
  need(len(tree.data.materials)==4 and sum(x.material_index==3 for x in tree.data.polygons)==187720,"scarred dark woody spur surfaces absent")
  donor=s.objects.get("pollen | manually modelled native detail")
  local=[v.co for v in donor.data.vertices];z=max(v.z for v in local)-min(v.z for v in local)
  wd=max(max(q[j] for q in local)-min(q[j] for q in local) for j in (0,1))
  need(.018<=z<=.023 and .004<=wd<=.008 and len(local)>=3200,"male pollen cone donor anatomy/size not exact")
  pigment_witness=[]
  for i in range(4):
   mat=bpy.data.materials["leaf | ginkgo pigment "+str(i)+"-0"]
   ns=mat.node_tree.nodes
   translucent=[n for n in ns if n.bl_idname=="ShaderNodeBsdfTranslucent"]
   mix=[n for n in ns if n.bl_idname=="ShaderNodeMixShader"]
   need(len(translucent)==1 and len(mix)==1 and abs(mix[0].inputs[0].default_value-.29)<.0001,"actual live lamina transmission not witnessed")
   colors=[list(n.inputs[2].default_value) for n in ns if n.bl_idname=="ShaderNodeMixRGB" and n.blend_type=="MIX" and n.inputs[2].default_value[0]>.86 and n.inputs[2].default_value[1]>.59]
   need(len(colors)==1 and colors[0][2]<.08,"clear yellow autumn lamina pigment not witnessed")
   pigment_witness.append(colors[0])
  micro={"autumn_linear_rgba":pigment_witness,"thin_leaf_transmission_fraction":.29,"v4_added_shoulder_laterals":132,"short_shoot_axes":len(spur_rows),"short_shoot_fan_seats":sum(spur_rows.values()),"dark_scarred_polygons":187720,"fine_long_sprays":3090,
         "male_pollen_local_length_m":z,"male_pollen_local_width_m":wd,"male_only":True}
 else:
  need(note["fine_terminal_axes"]==3833 and young==4 and len(known["nursery"])==4 and known["pistil"] and known["capsule"] and known["raceme"],"true juvenile lamina donors or separate reproductive sites absent")
  for group in known["nursery"]:
   ob=s.objects[group]
   refs=[n.inputs["Object"].default_value for n in ob.modifiers[0].node_group.nodes if n.bl_idname=="GeometryNodeObjectInfo"]
   need(any(q and q.name.startswith("Nursery-only fewer shallow lobes") for q in refs),"juvenile still uses one generic adult leaf")
  pigments=[]
  for i in range(4):
   mt=bpy.data.materials["capsule | native reproductive surface "+str(i)]
   ramps=[n.color_ramp for n in mt.node_tree.nodes if n.bl_idname=="ShaderNodeValToRGB"]
   need(len(ramps)==1 and len(ramps[0].elements)==7,"capsule green-to-brown palette shader missing")
   colors=[(float(e.position),list(e.color)) for e in ramps[0].elements]
   need(colors[0][1]==colors[-1][1] and colors[2][1]!=colors[0][1] and colors[3][1]==colors[2][1],"different current green and retained brown pigment not encoded")
   pigments.append(colors)
  micro={"fine_terminal_axes":3833,"independent_nursery_lamina_donors":young,"capsule_palette_stations":pigments}
 names={a:k for k,b in known.items() for a in b}
 visits={**VISITS,PEAK[kind]:"actual full attached autumn color before abscission"}
 for f,label in sorted(visits.items()):
  s.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()
  e=tree.evaluated_get(d);cam=s.camera.evaluated_get(d);count=Counter();org_minmax={};points=[]
  # Per-instance matrices verify actual native evaluated positions. No source geometry is expanded per leaf.
  for inst in d.object_instances:
   if not inst.is_instance or inst.parent is None:continue
   k=names.get(inst.parent.original.name)
   if not k:continue
   v=inst.matrix_world.translation
   need(all(math.isfinite(t) for t in v) and min(v)>-16 and max(v)<32,"leaf leaked an offstage donor transform")
   count[k]+=1
   r=org_minmax.get(k)
   if r is None:org_minmax[k]=[float(v.z),float(v.z)]
   else:r[0]=min(r[0],float(v.z));r[1]=max(r[1],float(v.z))
  m=e.to_mesh()
  try:
   need(len(m.vertices)==nv,"native shape-key/wind indexing changed")
   xyz=np.empty(nv*3,dtype=np.float32);m.vertices.foreach_get("co",xyz)
   xyz=xyz.reshape(nv,3).astype(np.float64)
   mt=np.array(e.matrix_world,dtype=np.float64);vs=xyz@mt[:3,:3].T+mt[:3,3]
   root=world_to_camera_view(s,cam,Vector((0.,0.,0.)));above=vs[vs[:,2]>=.01]
   # Exact lens model derived from current evaluated native camera, cross-checked against
   # Blender's own world_to_camera_view on 17 actual woody vertices each date.
   need(cam.data.type=="PERSP","unexpected native projection")
   inv=np.array(cam.matrix_world.normalized().inverted(),dtype=np.float64);loc=above@inv[:3,:3].T+inv[:3,3]
   z=-loc[:,2];need(np.all(np.abs(z)>1e-10),"camera touched living wood")
   ports=np.array([list(v) for v in cam.data.view_frame(scene=s)],dtype=np.float64);ports=ports[:,:2]/(-ports[:,2,None])
   pos=loc[:,:2]/z[:,None];uv=(pos-ports.min(axis=0))/(ports.max(axis=0)-ports.min(axis=0));pix=np.column_stack([uv,z])
   for k in np.linspace(0,len(above)-1,17,dtype=int):
    check=np.array(world_to_camera_view(s,cam,Vector(above[k])))
    need(np.max(np.abs(check-pix[k]))<.00008,"analytic projection differs from native optics")
   ext=np.column_stack([vs.min(axis=0),vs.max(axis=0)]).tolist();grid=np.column_stack([pix.min(axis=0),pix.max(axis=0)]).tolist()
   clipped=float(np.mean((uv[:,0]<.003)|(uv[:,0]>.997)|(uv[:,1]<.006)|(uv[:,1]>.994)|(z<=0)))
   need(abs(root.x-.5)<.04 and .04<root.y<.43 and clipped<.033,"full portrait texture excludes a substantial visible woody area")
  finally:e.to_mesh_clear()
  out.append({"frame":f,"subject":label,"growth_age":s["Growth age"],"season_clock":s["Season clock"],
       "native_organ_counts":dict(count),"organ_height_ranges_m":org_minmax,"wood_bounds_m":ext,"root_anchor_camera":[float(q) for q in root],"above_grade_wood_uvz":grid,"above_grade_woody_crop_fraction":clipped})
 by={x["frame"]:x for x in out}
 def count(f,k):return by[f]["native_organ_counts"].get(k,0)
 def height(f):return by[f]["wood_bounds_m"][2][1]
 need(height(1)<.54 and height(82)>1.3 and height(506)>11.,"young-to-adult silhouette growth did not evaluate")
 need(count(1,"nursery")>1 and count(506,"leaf")>(35000 if kind=="sweetgum" else 40000),"nursery to substantial full foliage cohort did not evaluate")
 need(count(PEAK[kind],"leaf")>=.95*count(506,"leaf"),"selected autumn color does not retain peak attached foliage")
 need(count(615,"leaf")<=350 and count(615,"litter")>400,"true bare winter and last-autumn leaf litter not witnessed")
 need(count(640,"leaf")>(35000 if kind=="sweetgum" else 40000) and count(640,"leaf")>count(615,"leaf")*4,"on-tree spring foliage failed to open again")
 if kind=="ginkgo":need(count(447,"pollen")>=25,"mature ginkgo's male spring strobili absent")
 else:need(count(447,"raceme")>=25 and count(447,"pistil")>=25 and count(615,"capsule")>=25,"subtle sweetgum spring organs or persistent winter capsules absent")
 return out,micro
def main():
 q=argparse.ArgumentParser();q.add_argument("--species",choices=tuple(PINS),required=True);q.add_argument("--master-sha",required=True);q.add_argument("--out",type=Path,required=True)
 a=q.parse_args(sys.argv[sys.argv.index("--")+1:]);f=Path(bpy.data.filepath).resolve();s=bpy.context.scene;n,title,nv,l=PINS[a.species]
 need(bpy.app.version==(4,3,2) and f.name==n and sha(f)==a.master_sha and s.name==title and (s.frame_start,s.frame_end,s.render.fps)==(1,640,24),"not the exact allowed same species editable")
 need(a.out.is_dir() and not list(a.out.iterdir()) and not a.out.is_symlink(),"fresh readback output only")
 x,micro=check(s,a.species,nv);need(sha(f)==a.master_sha,"source unexpectedly changed")
 output={"scope":"Blender 4.3.2 native shape key, geometry nodes, ages and evaluated instance readback; no shaded render, device or app proof.",
   "master_sha256":a.master_sha,"species":a.species,"source_unchanged":True,"edition":"native-v4","anatomy_in_editable":micro,"frames":x}
 with (a.out/"Native-Lifecycle-Readback.json").open("x") as o:json.dump(output,o,indent=2,sort_keys=True)
 print("RARE_NATIVE_READBACK",json.dumps({"frames":[p["frame"] for p in x],"species":a.species},sort_keys=True),flush=True)
if __name__=="__main__":main()
