#!/usr/bin/env python3
"""Blender native lifecycle readback of one new editable only; no render or save."""
import argparse,hashlib,json,math,sys
from collections import Counter
from pathlib import Path
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
PINS={
 "sweetgum":("American-Sweetgum-Held-Through-Winter.blend","American Sweetgum | Held Through Winter",51989,9191),
 "ginkgo":("Autumn-Gold-Ginkgo-One-Clean-Gold.blend","Autumn Gold Ginkgo | One Clean Gold",36919,11182)}
VISITS={1:"graft or seed-origin young plant",82:"first branches",233:"juvenile leafy crown",382:"mature bare scaffold",
 447:"mature reproductive spring",506:"mature summer",552:"ripening autumn",585:"release and/or settled cohort",615:"winter rest",640:"next spring"}
NAME="Original seed topology | anatomical rings and rooted flares"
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
 attrs=set()
 for o in organs:
  a=o.data.attributes
  need(all(q in a for q in ("original_host","stable_organ_id","branch_id","spur_id","born_age","leaf_phase","ground_seat")),"bad source point attributes")
  need(all(0<=q.value<nv for q in a["original_host"].data),"dangling organ-to-wood address")
  if o.name.startswith(("Nursery form","Leaf and falling cohort")):
   for x in a["stable_organ_id"].data:
    need(x.value not in attrs,"duplicated live stable organ ID");attrs.add(x.value)
  for k,prefix in (("leaf","Leaf and falling cohort"),("nursery","Nursery form"),("litter","Own last-fall litter"),
      ("bud","Dormant true twig buds"),("capsule","Capsule /"),("pistil","Pistil /"),("raceme","Raceme /"),("pollen","Pollen /")):
   if o.name.startswith(prefix):known[k].append(o.name);break
 need(len(attrs)==PINS[kind][3],"live source leaf count changed")
 if kind=="ginkgo":need(known["pollen"] and not known["capsule"] and not known["pistil"] and not known["raceme"],"male ginkgo cannot carry a capsule/flower")
 names={a:k for k,b in known.items() for a in b}
 for f,label in VISITS.items():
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
   vs=[p.co.copy() for p in m.vertices]
   root=world_to_camera_view(s,cam,Vector((0.,0.,0.)))
   above=[v for v in vs if v.z>=.01]
   pix=[world_to_camera_view(s,cam,v) for v in above]
   ext=xyz_range(vs);grid=xyz_range(pix)
   clipped=sum(u.x<.003 or u.x>.997 or u.y<.006 or u.y>.994 or u.z<=0 for u in pix)/len(pix)
   need(abs(root.x-.5)<.04 and .04<root.y<.43 and clipped<.033,"full portrait texture excludes a substantial visible woody area")
  finally:e.to_mesh_clear()
  out.append({"frame":f,"subject":label,"growth_age":s["Growth age"],"season_clock":s["Season clock"],
       "native_organ_counts":dict(count),"organ_height_ranges_m":org_minmax,"wood_bounds_m":ext,"root_anchor_camera":[float(q) for q in root],"above_grade_wood_uvz":grid,"above_grade_woody_crop_fraction":clipped})
 by={x["frame"]:x for x in out}
 def count(f,k):return by[f]["native_organ_counts"].get(k,0)
 def height(f):return by[f]["wood_bounds_m"][2][1]
 need(height(1)<.54 and height(82)>1.3 and height(506)>11.,"young-to-adult silhouette growth did not evaluate")
 need(count(1,"nursery")>1 and count(506,"leaf")>5000,"nursery to full foliage cohort did not evaluate")
 need(count(615,"leaf")<=350 and count(615,"litter")>400,"true bare winter and last-autumn leaf litter not witnessed")
 if kind=="ginkgo":need(count(447,"pollen")>=25,"mature ginkgo's male spring strobili absent")
 else:need(count(447,"raceme")>=25 and count(447,"pistil")>=25 and count(615,"capsule")>=25,"subtle sweetgum spring organs or persistent winter capsules absent")
 return out
def main():
 q=argparse.ArgumentParser();q.add_argument("--species",choices=tuple(PINS),required=True);q.add_argument("--master-sha",required=True);q.add_argument("--out",type=Path,required=True)
 a=q.parse_args(sys.argv[sys.argv.index("--")+1:]);f=Path(bpy.data.filepath).resolve();s=bpy.context.scene;n,title,nv,l=PINS[a.species]
 need(bpy.app.version==(4,3,2) and f.name==n and sha(f)==a.master_sha and s.name==title and (s.frame_start,s.frame_end,s.render.fps)==(1,640,24),"not the exact allowed same species editable")
 need(a.out.is_dir() and not list(a.out.iterdir()) and not a.out.is_symlink(),"fresh readback output only")
 x=check(s,a.species,nv);need(sha(f)==a.master_sha,"source unexpectedly changed")
 output={"scope":"Blender 4.3.2 native shape key, geometry nodes, ages and evaluated instance readback; no shaded render, device or app proof.",
   "master_sha256":a.master_sha,"species":a.species,"source_unchanged":True,"frames":x}
 with (a.out/"Native-Lifecycle-Readback.json").open("x") as o:json.dump(output,o,indent=2,sort_keys=True)
 print("RARE_NATIVE_READBACK",json.dumps({"frames":[p["frame"] for p in x],"species":a.species},sort_keys=True),flush=True)
if __name__=="__main__":main()
