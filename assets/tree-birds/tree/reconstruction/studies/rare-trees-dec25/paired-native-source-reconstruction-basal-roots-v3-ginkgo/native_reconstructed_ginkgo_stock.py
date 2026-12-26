#!/usr/bin/env python3
"""Blender native lifecycle readback of one new editable only; no render or save."""
import argparse,hashlib,json,math,sys
from collections import Counter
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
PINS={"ginkgo":("Autumn-Gold-Ginkgo-Rooted-Reconstruction-v3.blend","Autumn Gold Ginkgo | Rooted Reconstruction V3",529990,82374)}
VISITS={1:"graft or seed-origin young plant",82:"first branches",233:"juvenile leafy crown",382:"late adult release and resting scaffold",
 447:"mature reproductive spring",506:"mature summer",552:"ripening autumn",585:"release and/or settled cohort",615:"winter rest",640:"next spring opening foliage"}
NAME="Original seed topology | anatomical rings and rooted flares"
PEAK={"ginkgo":572}
PREV={"ginkgo":"32fb53689ea155515115936ab19ac6156122c9a748dbef430824cfdd4a83fc4c"}
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def xyz_range(vs):
 return [[min(q[d] for q in vs),max(q[d] for q in vs)] for d in range(3)]
def native_cambial_topology(tree,note,nv):
 # True closed surface readback, not an appearance-only overlapping collar claim.
 m=tree.data;g=note["continuous_cambial_surface"];N=len(m.loops);F=len(m.polygons)
 need(g["axes"]-1==g["welded_parent_sockets"] and g["root_axes"]==7 and g["trunk_rings"]==87 and g["trunk_sides"]==42 and
      g["total_wood_vertices"]==nv and g["faces"]==F and len(m.vertices)==nv,"actual welded source topology declaration")
 lo=np.empty(N,dtype=np.int32);m.loops.foreach_get("vertex_index",lo)
 starts=np.empty(F,dtype=np.int32);sizes=np.empty(F,dtype=np.int32)
 m.polygons.foreach_get("loop_start",starts);m.polygons.foreach_get("loop_total",sizes)
 need(np.all(sizes>=3) and len(np.unique(lo))==nv,"native surface retains no loose vertices")
 nx=np.roll(lo,-1);nx[starts+sizes-1]=lo[starts]
 need(np.all(nx!=lo),"repeated adjacent native face vertex")
 keys=np.minimum(lo,nx).astype(np.int64)*nv+np.maximum(lo,nx)
 perm=np.argsort(keys);ordered=keys[perm];unique,first,count=np.unique(ordered,return_index=True,return_counts=True)
 ori=np.where(lo<nx,1,-1).astype(np.int32)[perm]
 need(np.all(count==2) and np.all(np.add.reduceat(ori,first)==0),"actual directed surface has seam or boundary edge")
 # Every physically welded root, scaffold and tiny twig belongs to the same closed
 # tree. This verifies native vertex connectivity in addition to edge incidence.
 E=len(unique);need(nv-E+F==2,"native closed genus-zero tree surface")
 par=list(range(nv))
 def find(i):
  while par[i]!=i:par[i]=par[par[i]];i=par[i]
  return i
 for a,b in zip(unique//nv,unique%nv):
  a=find(int(a));b=find(int(b))
  if a!=b:par[b]=a
 components=len({find(x) for x in range(nv)})
 need(components==1,"native branch/root attached mesh is disconnected")
 return {"native_closed_edges":E,"native_boundary_edges":0,"native_oriented_edge_pairs":E,"native_connected_components":components,"native_euler":2,"native_welded_parent_sockets":g["welded_parent_sockets"],"native_surface_vertices":nv,"native_surface_faces":F}
def root_grade(x,y):
 return .008*math.cos(.71*x+.48*y)-.008+.026*math.sin(.14*x)*math.sin(.12*y)-.016*(1-math.exp(-.22*(x*x+y*y)))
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
 need(note["edition"]=="native-source-reconstruction-basal-roots-v3-ginkgo" and note["previous_v4_clean_native_sha256"]==PREV[kind] and note["published_v1_source_commit"]=="24252930474264f3f965a2269afd5fd7362d51cb","exact separate native V5.1 source-cache lineage")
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
 micro.update(native_cambial_topology(tree,note,nv))
 need(note["continuous_cambial_surface"]["axes"]==19092 and note["continuous_cambial_surface"]["faces"]==572844 and micro["native_closed_edges"]==1102832,"exact native welded source count")
 roots=note["native_root_seats"]
 need(len(roots)==7 and len({q["axis"] for q in roots})==7 and all(q["distal"] and q["visible_shoulder"] and all(type(i)==int and 0<=i<nv for i in q["distal"]+q["visible_shoulder"]) for q in roots),"exact seven individual embedded roots")
 need(s.objects.get("Anatomy | embedded individual root buttresses") is not None and s.objects.get("Anatomy | integrated branch union") is not None and
      int(s.objects["Anatomy | integrated branch union"]["Original axis id"])==note["native_anatomy_branch_camera_axis"],"original rooted and branch-union review cameras")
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
   if f in (506,615):
    rw=[]
    for q in roots:
     tip=max(float(vs[i,2])-root_grade(float(vs[i,0]),float(vs[i,1])) for i in q["distal"])
     above_root=max(float(vs[i,2])-root_grade(float(vs[i,0]),float(vs[i,1])) for i in q["visible_shoulder"])
     need(tip<-.035 and above_root>.025,"root must visibly emerge then actually embed beneath native terrain")
     rw.append({"axis":q["axis"],"distal_max_above_ground_m":tip,"visible_shoulder_max_above_ground_m":above_root})
    micro["native_root_burial_f"+str(f)]=rw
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
 need(count(1,"nursery")>1 and count(506,"leaf")>65000,"nursery to substantial full foliage cohort did not evaluate")
 need(count(PEAK[kind],"leaf")>=.95*count(506,"leaf"),"selected autumn color does not retain peak attached foliage")
 need(count(615,"leaf")<=350 and count(615,"litter")>400,"true bare winter and last-autumn leaf litter not witnessed")
 need(count(640,"leaf")>65000 and count(640,"leaf")>count(615,"leaf")*4,"on-tree spring foliage failed to open again")
 if kind=="ginkgo":need(count(447,"pollen")>=25,"mature ginkgo's male spring strobili absent")
 else:need(count(447,"raceme")>=25 and count(447,"pistil")>=25 and count(615,"capsule")>=25,"subtle sweetgum spring organs or persistent winter capsules absent")
 return out,micro
CACHE_SHA="def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a"
BARK_SHA="392aaab5e268dcc068efab3384ef5916785edb138fff62f3fd72892baaec0756"
KEYAGES=(0.,.038,.083,.13,.18,.236,.29,.345,.404,.46,.516,.576,.635,.691,.748,.807,.860,.906,.955,1.)
def digest_arr(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def source_members(path,name,expected):
 p=path/name;need(p.is_file() and not p.is_symlink() and sha(p)==expected,"actual exact source cache manifest")
 j=json.loads(p.read_bytes())
 for k,r in j["members"].items():
  q=path/k;need(q.is_file() and not q.is_symlink() and q.stat().st_size==r["bytes"] and sha(q)==r["sha256"],"actual exact input source member "+k)
 return j
def static_stock(s,cache,bark):
 cm=source_members(cache,"Reconstructed-Cambial-Source-Cache.json",CACHE_SHA)
 bm=source_members(bark,"Reconstructed-Living-Bark-Source.json",BARK_SHA)
 tree=s.objects[NAME];m=tree.data;nv=529990
 note=json.loads(bpy.data.texts["00 | Botanical provenance and authored lifecycle map"].as_string())
 need(note["edition"]=="native-source-reconstruction-basal-roots-v3-ginkgo" and note["exact_new_source_cache_sha256"]==CACHE_SHA and note["actual_rooted_bark_source"]["source_bark_cache_sha256"]==BARK_SHA,"actual authored candidate source proof")
 topo=native_cambial_topology(tree,note,nv)
 need(topo["native_surface_faces"]==572844 and topo["native_closed_edges"]==1102832 and topo["native_connected_components"]==1,"actual source-gated welded geometry")
 kb=m.shape_keys.key_blocks;need(len(kb)==20,"all original exact 20 native shape keys")
 keyproof=[]
 for i,a in enumerate(KEYAGES):
  n="Wood-Age-"+format(a,".3f").replace(".","p")+".f32le"
  x=np.empty(nv*3,dtype="<f4");kb[i].data.foreach_get("co",x)
  need(x.nbytes==cm["members"][n]["bytes"] and digest_arr(x)==cm["members"][n]["sha256"],"actual native coordinate array equal to new pure source "+n)
  keyproof.append({"index":i,"name":kb[i].name,"age":a,"sha256":digest_arr(x)})
 nf=len(m.polygons);N=len(m.loops)
 lo=np.empty(N,dtype="<i4");m.loops.foreach_get("vertex_index",lo)
 need(digest_arr(lo)==cm["members"]["Face-Indices.i32le"]["sha256"],"exact native source face indices")
 starts=np.empty(nf,dtype="<i4");m.polygons.foreach_get("loop_start",starts)
 offsets=np.r_[starts,N].astype("<i4")
 need(digest_arr(offsets)==cm["members"]["Face-Offsets.i32le"]["sha256"],"exact native source face offsets")
 roles=np.empty(nf,dtype="<i4");m.polygons.foreach_get("material_index",roles)
 need(digest_arr(roles)==cm["members"]["Face-Material-Roles.i32le"]["sha256"],"exact native source original per-face material")
 attrproof={}
 for n,p,c in (("cambial_bark_axis_flow","Flow.f32le",3),("cambial_bark_birth_age","Birth.f32le",1),("living_bark_radial_metres","Radial.f32le",3),("living_bark_axial_metres","Axial.f32le",1)):
  at=m.attributes[n];need(at.domain=="POINT" and len(at.data)==nv,"actual native exact physical chart domain")
  x=np.empty(nv*c,dtype="<f4");at.data.foreach_get("vector" if c==3 else "value",x)
  h=digest_arr(x);need(h==bm["members"][p]["sha256"],"actual persisted exact native physical bark chart "+n)
  attrproof[n]={"sha256":h,"float_count":len(x)}
 img=bpy.data.images[note["actual_rooted_bark_source"]["native_atlas_name"]]
 need(img.packed_file is not None and tuple(img.size)==(640,1152) and img.colorspace_settings.name=="Non-Color","actual self-contained packed authored analytic bark atlas")
 f=np.empty(640*1152*4,dtype=np.float32);img.pixels.foreach_get(f);rgba=np.rint(np.clip(f,0,1)*255).astype(np.uint8)
 need(digest_arr(rgba)==bm["members"]["Stratified-RGBA.u8"]["sha256"],"actual native packed source pixels equal authored data")
 for role in (0,1):
  mat=m.materials[role];tex=[n for n in mat.node_tree.nodes if n.bl_idname=="ShaderNodeTexImage"]
  need(len(tex)==3 and all(n.image==img for n in tex) and not any(n.bl_idname in ("ShaderNodeTexNoise","ShaderNodeTexVoronoi") for n in mat.node_tree.nodes),"actual role0/1 curvilinear stratified material")
 return {"native_topology":topo,"actual_20_native_shape_keys":keyproof,"actual_native_face_indices_sha256":digest_arr(lo),
 "actual_native_face_offsets_sha256":digest_arr(offsets),"actual_native_face_roles_sha256":digest_arr(roles),
 "actual_native_metric_bark_fields":attrproof,"actual_native_packed_atlas_sha256":digest_arr(rgba),"actual_native_role_materials_preserved":True}
def main():
 q=argparse.ArgumentParser();q.add_argument("--scope",choices=("static","lifecycle"),required=True);q.add_argument("--species",choices=tuple(PINS),required=True);q.add_argument("--master-sha",required=True);q.add_argument("--cache",type=Path,required=True);q.add_argument("--bark",type=Path,required=True);q.add_argument("--out",type=Path,required=True)
 a=q.parse_args(sys.argv[sys.argv.index("--")+1:]);f=Path(bpy.data.filepath).resolve();s=bpy.context.scene;n,title,nv,l=PINS[a.species]
 need(bpy.app.version==(4,3,2) and f.name==n and sha(f)==a.master_sha and s.name==title and (s.frame_start,s.frame_end,s.render.fps)==(1,640,24),"exact new independent native source candidate")
 need(a.out.is_dir() and not list(a.out.iterdir()) and not a.out.is_symlink(),"fresh independent stock output")
 if a.scope=="static":
  proof=static_stock(s,a.cache,a.bark);frames=[0];out={"actual_static_source_stock":proof};name="Native-Static-Readback.json"
 else:
  x,micro=check(s,a.species,nv);frames=[v["frame"]for v in x];out={"anatomy_in_editable":micro,"frames":x};name="Native-Lifecycle-Readback.json"
 need(sha(f)==a.master_sha,"native actual editable unchanged")
 out.update({"scope":a.scope,"master_sha256":a.master_sha,"species":a.species,"source_unchanged":True,"edition":"native-source-reconstruction-basal-roots-v3-ginkgo","actual_source_cache_sha256":CACHE_SHA,"actual_source_bark_cache_sha256":BARK_SHA,"no_render_or_app_claim":True})
 with (a.out/name).open("x") as o:json.dump(out,o,indent=2,sort_keys=True);o.write("\n")
 print("RARE_NATIVE_READBACK",json.dumps({"frames":frames,"species":a.species},sort_keys=True),flush=True)
if __name__=="__main__":main()
