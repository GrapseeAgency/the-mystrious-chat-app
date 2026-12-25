#!/usr/bin/env python3
"""Asymmetric Grounded Crown V5.2r2: exact matched root crop, no master save."""
import argparse,hashlib,json,math,re,sys
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

PLAN_SHA="f82a1f69406fba75f15ce83f3275755296903f7060d74a4e8263c9e0a63d09cd"
CROP=(96,32,618,448) # exact binary normalized borders at original 768x512; bottom-origin
TREE="Original seed topology | anatomical rings and rooted flares"
PORTRAIT="Portrait | tracking one same rooted specimen"
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def expand(ranges,n):
 a=np.asarray([v for lo,hi in ranges for v in range(lo,hi+1)],dtype=np.int32)
 need(len(a)>0 and np.min(a)>=0 and np.max(a)<n and len(np.unique(a))==len(a),"exact original evaluated vertex addresses");return a
def grade(x,y):return .008*np.cos(.71*x+.48*y)-.008+.026*np.sin(.14*x)*np.sin(.12*y)-.016*(1-np.exp(-.22*(x*x+y*y)))
def positions(s,n):
 d=bpy.context.evaluated_depsgraph_get();tree=s.objects[TREE].evaluated_get(d);m=tree.to_mesh()
 try:
  need(len(m.vertices)==n,"actual native anatomical surface vertex indexing")
  a=np.empty(n*3,dtype=np.float32);m.vertices.foreach_get("co",a);xyz=a.reshape(n,3).astype(np.float64)
  t=np.asarray(tree.matrix_world,dtype=np.float64);xyz=xyz@t[:3,:3].T+t[:3,3]
 finally:tree.to_mesh_clear()
 need(np.all(np.isfinite(xyz)),"finite actual Blender evaluated geometry")
 return xyz
def fit(s,cam,xyz):
 d=bpy.context.evaluated_depsgraph_get();c=cam.evaluated_get(d)
 inv=np.array(c.matrix_world.normalized().inverted(),dtype=np.float64);loc=xyz@inv[:3,:3].T+inv[:3,3];z=-loc[:,2]
 need(np.all(z>0.),"anatomy target intersects camera")
 ports=np.asarray([list(v) for v in c.data.view_frame(scene=s)],dtype=np.float64);ports=ports[:,:2]/(-ports[:,2,None]);pos=loc[:,:2]/z[:,None]
 uv=(pos-ports.min(axis=0))/(ports.max(axis=0)-ports.min(axis=0))
 for k in np.linspace(0,len(xyz)-1,min(17,len(xyz)),dtype=int):
  v=world_to_camera_view(s,c,Vector(xyz[k].tolist()));need(np.max(np.abs(np.array(v)-np.array([uv[k,0],uv[k,1],z[k]])))<.00012,"actual native camera projection witness differs")
 ok=(uv[:,0]>=0)&(uv[:,0]<=1)&(uv[:,1]>=0)&(uv[:,1]<=1)
 return {"inside_fraction":float(np.mean(ok)),"uv_min":uv.min(axis=0).tolist(),"uv_max":uv.max(axis=0).tolist(),"samples":len(xyz)}
def temporary_camera(s,eye,aim,lens,dof=False,fstop=6.8):
 data=bpy.data.cameras.new("Read-only cambial review lens");data.type="PERSP";data.sensor_fit="VERTICAL";data.sensor_height=24.;data.lens=lens;data.clip_start=.008;data.clip_end=420.
 data.dof.use_dof=bool(dof);data.dof.aperture_fstop=float(fstop)
 eye=Vector(list(eye));aim=Vector(list(aim));data.dof.focus_distance=(aim-eye).length
 cam=bpy.data.objects.new(data.name,data);s.collection.objects.link(cam);cam.location=eye;cam.rotation_euler=(aim-eye).to_track_quat("-Z","Y").to_euler();s.camera=cam
 return cam
def exact_short_shoot(s,xyz,q,shot):
 """Bind four true authored fan seats to actual on-branch evaluated matrices."""
 host_index=int(q["source_rows"][0]["host"]);need(host_index==207797,"exact pinned living spur host")
 host=xyz[host_index];wood=xyz[np.concatenate((expand(q["wood_spur_ranges"],len(xyz)),expand(q["adjacent_parent_ranges"],len(xyz))))]
 expected={r["index"]:r for r in q["source_rows"]};rows={};donors={}
 for variant in sorted({r["variant"] for r in q["source_rows"]}):
  name=f"Leaf and falling cohort {variant}";obj=s.objects.get(name)
  need(obj is not None and obj.type=="MESH" and len(obj.modifiers)==1,"actual original fan cohort exists")
  attrs=obj.data.attributes;refs=[n.inputs["Object"].default_value for n in obj.modifiers[0].node_group.nodes if n.bl_idname=="GeometryNodeObjectInfo"]
  donor=s.objects.get(f"True ginkgo leaf {variant} | lamina and veins")
  need(donor is not None and donor in refs and s.objects[TREE] in refs,"original leaf prototype and continuously evaluated wood input")
  local=np.asarray([list(v.co) for v in donor.data.vertices],dtype=np.float64)
  need(len(local)>200 and np.all(np.isfinite(local)) and .08<max(np.linalg.norm(local,axis=1))<.14,"actual natural-size fan and long petiole geometry")
  donors[name]=local
  for i,v in enumerate(attrs["stable_organ_id"].data):
   if v.value not in expected:continue
   z=expected[v.value]
   need(v.value not in rows and z["variant"]==variant and attrs["original_host"].data[i].value==host_index and
      attrs["branch_id"].data[i].value==q["original_spur_axis"] and attrs["spur_id"].data[i].value==195330000 and
      abs(attrs["leaf_scale"].data[i].value-z["scale"])<1e-6 and abs(attrs["leaf_phase"].data[i].value-z["phase"])<1e-6 and
      abs(attrs["born_age"].data[i].value-z["age"])<1e-6 and
      np.max(np.abs(np.asarray(attrs["rest_angles"].data[i].vector)-[z["tilt"],z["roll"],z["spin"]]))<3e-6,"original stable fan point identity, seat, size and angles")
   rows[v.value]=name
 need(set(rows)==set(expected),"same four genuine source fan IDs")
 d=bpy.context.evaluated_depsgraph_get();attached={};total=0
 for inst in d.object_instances:
  if not inst.is_instance or inst.parent is None:continue
  parent=inst.parent.original.name
  if not parent.startswith("Leaf and falling cohort "):continue
  total+=1
  if parent not in donors:continue
  matrix=inst.matrix_world.copy();t=np.asarray(matrix.translation,dtype=np.float64)
  if np.linalg.norm(t-host)>0.00015:continue
  scale=np.asarray(matrix.to_scale(),dtype=np.float64)
  hits=[i for i,z in expected.items() if rows[i]==parent and np.max(np.abs(scale-z["scale"]))<0.00007]
  need(len(hits)==1 and hits[0] not in attached,"actual evaluated attached instance must map uniquely by exact variant, host and true scale")
  m=np.asarray(matrix,dtype=np.float64);v=donors[parent]@m[:3,:3].T+m[:3,3]
  need(np.all(np.isfinite(v)),"actual native instance matrix applied to original donor vertices")
  attached[hits[0]]=(v,float(np.linalg.norm(t-host)),float(scale.mean()))
 summer=shot["frame"]==506
 need((summer and total==78312 and set(attached)==set(expected)) or (not summer and total==0 and not attached),"same original native summer cluster / bare winter transition")
 probe=np.concatenate([wood]+[v[0] for v in attached.values()])
 target=host+np.asarray(q["relative_target_offset_m"]);eye=target+np.asarray(q["eye_direction"])*float(shot["distance_m"])
 cam=temporary_camera(s,eye,target,shot["lens_mm"],False)
 details={"original_spur_axis":q["original_spur_axis"],"original_long_shoot_parent_axis":q["original_long_shoot_axis"],
  "actual_evaluated_host":host.tolist(),"source_spur_length_m":q["spur_length_m"],"source_parent_length_m":q["parent_length_m"],
  "stable_source_fan_ids":sorted(rows),"native_attached_fan_ids":sorted(attached),"native_whole_attached_fans":total,
  "native_attachment_error_m":{str(i):v[1] for i,v in attached.items()},"native_instance_scales":{str(i):v[2] for i,v in attached.items()},
  "scope":"Actual four original point records, named original donor geometry and unique evaluated matrices by exact host/variant/scale. No hidden vegetation, no per-pixel identity or occlusion guarantee; compare actual beauty pixels at fixed physical scale."}
 return cam,probe,details
def main():
 p=argparse.ArgumentParser();p.add_argument("--species",choices=("ginkgo",),required=True);p.add_argument("--shot",choices=("adult-root-front-cropped",),required=True);p.add_argument("--plan",type=Path,required=True)
 p.add_argument("--master-sha",required=True);p.add_argument("--master-bytes",type=int,required=True);p.add_argument("--raw",type=Path,required=True)
 a=p.parse_args(sys.argv[sys.argv.index("--")+1:]);plan=a.plan
 need(plan.is_file() and not plan.is_symlink() and sha(plan)==PLAN_SHA,"exact approved source-derived camera plan")
 cfg=json.loads(plan.read_bytes())["species"][a.species];shot=cfg["shots"]["adult-root-front"];src=Path(bpy.data.filepath).resolve();s=bpy.context.scene
 need(bpy.app.version==(4,3,2) and src.name=="Autumn-Gold-Ginkgo-Asymmetric-Grounded-Crown-v5.2r2.blend" and s.name=="Autumn Gold Ginkgo | Asymmetric Grounded Crown V5.2r2" and
   a.master_sha=="52144e8ce9ed117a9af3d5933e66634064a26b3fc2fc84b3cd42dbbf993965f9" and a.master_bytes==61778890 and src.stat().st_size==a.master_bytes and sha(src)==a.master_sha and (s.frame_start,s.frame_end,s.render.fps)==(1,640,24),"exact actual newly authored grounded master")
 oldnote=bpy.data.texts["00 | Botanical provenance and authored lifecycle map"].as_string()
 note=json.loads(oldnote);grounded=bpy.data.texts["01 | Grounded cambial living root and bark revision"].as_string();rev=json.loads(grounded);asym=json.loads(bpy.data.texts["02 | Asymmetric rooted shoulders and bark"].as_string());ed="5.2r2";n=cfg["native_surface_vertices"]
 need(asym["edition"]=="native-v5.2r2" and asym["species"]=="ginkgo" and asym["source_proof_sha256"]=="05bef6ec9e8e4401a2552f9e890c6dfcb0021f68ad8795b3cdc978696617639f" and asym["prior_master_sha256"]=="22d1905496626235c58967fcb3e1582d29732ce4e187022d34f5871eba69f2b0" and asym["protected_scene_sha256"]=="f8cd8872d5bd7380ef2b7d26d2bf4bb8dddcc5a26100afab3fa423f9f7a2043d" and asym["original_grounded_note_sha256"]==hashlib.sha256(grounded.encode()).hexdigest()=="095fa6182ed7d7d7a065c8cc5d901a553d96d5228fdf11cd728177556b7444ba" and asym["bark_graph_sha256"]=="29b70b64aa673fa1a6e7fde11391631b5fb4126700a296261c62f0e084683c81","exact actual asymmetric root and new bark lineage, earlier actual native note retained")
 need(hashlib.sha256(oldnote.encode()).hexdigest()=="44d4139f2b2b3e8fa27d1f13bcba92d6a29fcc0252cbbb1f9e138f83cc589b95" and
   rev["original_provenance_sha256"]==hashlib.sha256(oldnote.encode()).hexdigest() and note["edition"]=="native-v5.1" and
   rev["edition"]=="native-v5.2" and rev["species"]=="ginkgo" and rev["prior_portable_master_sha256"]=="c77ef4d4bb428187cd5f4fa9e7c318478c06314e6cfa081d7ae9d7b46800254e" and
   rev["source_proof_sha256"]=="f8e6dd4c1e1bc5a174e7ea9da2ea577bbaebac71449e9b472e88e2b726dc6109" and
   rev["protected_scene_sha256"]=="f8cd8872d5bd7380ef2b7d26d2bf4bb8dddcc5a26100afab3fa423f9f7a2043d" and
   note["exact_source_cache_manifest_sha256"]==cfg["exact_source_cache_manifest_sha256"] and
   note["total_wood_vertices"]==n and note["continuous_cambial_surface"]["welded_parent_sockets"]==cfg["native_welded_sockets"] and
   note["native_anatomy_branch_camera_axis"]==cfg["branch"]["original_axis"],"exact actual new revision and retained original provenance")
 need(a.raw.is_dir() and not a.raw.is_symlink() and not list(a.raw.iterdir()),"only one fresh private shot")
 f=shot["frame"];W,H=shot["resolution"];s.frame_set(f);r=s.render;r.resolution_x=W;r.resolution_y=H;r.resolution_percentage=100
 bpy.context.view_layer.update();xyz=positions(s,n);view=shot["view"];details={}
 if view=="root":
  tree=s.objects[TREE];cam=temporary_camera(s,shot["eye"],shot["target"],shot["lens_mm"],False);vs=[];root_counts={}
  for q in cfg["root_axis_ranges"]:
   row=xyz[expand(q["index_ranges"],n)];visible=row[row[:,2]>grade(row[:,0],row[:,1])+.004]
   need(len(visible)>10,"actual individual root shoulder absent");vs.append(visible);root_counts[str(q["axis"])]=len(visible)
  trunk=xyz[expand(cfg["trunk_index_ranges"],n)];vs.append(trunk[(trunk[:,2]>=0)&(trunk[:,2]<.78)]);probe=np.concatenate(vs)
  details={"root_axes":root_counts,"note":"Source geometry fit. Actual wood/soil/grass visibility must be judged in native image.","prior_same_lens_master_sha256":"22d1905496626235c58967fcb3e1582d29732ce4e187022d34f5871eba69f2b0","prior_same_lens_root_front_crop_png_sha256":"44eba26fad7ca7ac24e4ad00a037f0f94290dabb13266d9025de907e86450656"}
 elif view in ("adult-collar","branch-birth"):
  q=cfg["branch"];neck=xyz[expand(q["neck_index_ranges"],n)];probe=xyz[expand(q["local_index_ranges"],n)]
  diam=float(np.max(np.linalg.norm(neck[:,None,:]-neck[None,:,:],axis=-1)));direction=np.asarray(q["view_direction"])
  if view=="adult-collar":
   need(diam>.07 and float(s["Growth age"])>.99,"adult original scaffold collar not present")
   target=(probe.min(axis=0)+probe.max(axis=0))*.5
  else:
   if a.shot=="branch-before-birth":need(diam<.002 and float(s["Growth age"])<q["birth_age"],"prebirth station not dormant")
   else:need(diam>.010 and float(s["Growth age"])>q["birth_age"],"same first scaffold did not emerge")
   target=neck.mean(axis=0)+np.asarray([0.,0.,.015])
  eye=target+direction*shot["distance_m"]+np.asarray([0.,0.,shot["elevation_m"]]);cam=temporary_camera(s,eye,target,shot["lens_mm"],False)
  details={"axis":q["original_axis"],"parent_axis":q["original_parent"],"native_neck_diameter_m":diam}
 elif view=="trunk":
  q=cfg["trunk_review"];probe=xyz[expand(q["index_ranges"],n)];target=(probe.min(axis=0)+probe.max(axis=0))*.5
  direction=np.asarray(q["view_direction"]);eye=target+direction*shot["distance_m"]+np.asarray([0,0,shot["elevation_m"]])
  cam=temporary_camera(s,eye,target,shot["lens_mm"],False)
  span=(probe.max(axis=0)-probe.min(axis=0));age=float(s["Growth age"])
  if a.shot=="adult-trunk":need(age>.99 and max(span[0],span[1])>.44,"actual original trunk adult girth absent")
  else:need(.20<=age<=.24 and max(span[0],span[1])<.12,"same original juvenile trunk station identity")
  details={"original_axis":0,"original_ring_range":q["original_ring_range"],"native_metric_span_m":span.tolist(),
   "scope":"Same original selected trunk rings; explicitly age-scaled camera distances preserve full bark patch, not an equal apparent size comparison."}
 elif view=="short-shoot":
  cam,probe,details=exact_short_shoot(s,xyz,cfg["short_shoot_review"],shot)
 elif view=="matched-old":
  cam=temporary_camera(s,shot["eye"],shot["target"],shot["lens_mm"],True,shot["fstop"]);probe=xyz[xyz[:,2]>=.01]
  details={"matched_previous_master_sha256":cfg["previous_clean_master_sha256"],"matched_previous_native_proof_sha256":cfg["previous_native_autumn_proof_sha256"]}
 else:
  need(view=="authored-portrait","unknown anatomy view");cam=s.objects[PORTRAIT];s.camera=cam;probe=xyz[xyz[:,2]>=.01]
  details={"camera":"exact default authored portrait"}
 bpy.context.view_layer.update();projection=fit(s,cam,probe);threshold=.99 if view not in ("authored-portrait","matched-old") else .966
 need(projection["inside_fraction"]>=threshold,"actual review geometry unexpectedly cropped; do not silently reframe")
 # Preserve original full camera and resolution. Crop only the real optical
 # region containing all original/revised root and lower-trunk source samples.
 # The x boundaries are multiples of three: division by 768 is exactly
 # representable in binary, avoiding a floating edge off by one pixel.
 x0,y0,x1,y1=CROP;need((W,H)==(768,512) and a.shot=="adult-root-front-cropped" and view=="root","only distinct exact root-region proof")
 mn,mx=projection["uv_min"],projection["uv_max"];margins=(mn[0]*W-x0,mn[1]*H-y0,x1-mx[0]*W,y1-mx[1]*H)
 need(min(margins)>=16.,"native actual root sample too close to prescribed crop; no silent crop expansion")
 r.use_border=True;r.use_crop_to_border=True;r.border_min_x=x0/W;r.border_max_x=x1/W;r.border_min_y=y0/H;r.border_max_y=y1/H
 need(tuple(round(v,9) for v in (r.border_min_x,r.border_min_y,r.border_max_x,r.border_max_y))==tuple(round(v,9) for v in (x0/W,y0/H,x1/W,y1/H)),"exact crop at original camera/raster")
 crop={"full_reference_resolution":[W,H],"pixel_bounds_bottom_origin_exclusive":[x0,y0,x1,y1],"output_resolution":[x1-x0,y1-y0],"actual_projected_margins_pixels":list(margins),
 "source_projected_old_pixel_bounds":[123,53,591,424],"source_projected_new_pixel_bounds":[207.42,121.91,516.88,423.13],"source_projected_original_count":543,"source_projected_grounded_count":313,"prior_same_crop_art_status":"Actual V5.2 crop visually rejected: broad exposed toes and smooth gray plaster bark.","prior_same_crop_png_sha256":"44eba26fad7ca7ac24e4ad00a037f0f94290dabb13266d9025de907e86450656","prior_same_crop_receipt_sha256":"d6244c4df41dd9f691657b248a3865833dc98d7b7cdd46623f3972be3e803bec",
 "native_full_frame_previous_failure":{"wall_cap_seconds":150,"last_observed_sample":1,"requested_samples":16,"native_log_bytes":16139,"native_log_sha256":"103ecff404ab390f6bff8195fa1bdb7461a3bb5c50131699c51e26f2de568357","raw_png_produced":False},
 "scope":"Exact comparison crop at unchanged full camera and per-pixel ray density, against actual previous V5.2 cropped art; the still-earlier full-frame attempt failed, not a full-frame rerun or pixel-equivalence assertion. OIDN may differ at crop edges because denoiser context is smaller; judge the visible inner root region, not pixels at the cropped border."}

 r.engine="CYCLES";r.threads_mode="FIXED";r.threads=2;r.use_persistent_data=False;r.use_stamp=False;r.film_transparent=False
 r.image_settings.file_format="PNG";r.image_settings.color_mode="RGB";r.image_settings.color_depth="8";r.image_settings.compression=35
 c=s.cycles;c.device="CPU";c.samples=16;c.use_denoising=True;c.denoiser="OPENIMAGEDENOISE";c.denoising_input_passes="RGB_ALBEDO_NORMAL";c.denoising_prefilter="ACCURATE";c.denoising_use_gpu=False
 c.use_adaptive_sampling=True;c.adaptive_min_samples=8;c.adaptive_threshold=.042;c.seed=4018;c.use_animated_seed=False
 filename=f"Cambial-{a.species}-{a.shot}-f{f:04d}.png";dest=a.raw/filename;need(not dest.exists(),"fresh private PNG");r.filepath=str(dest)
 bpy.ops.render.render(write_still=True)
 need(dest.is_file() and 1024<dest.stat().st_size<4_000_000 and sha(src)==a.master_sha,"actual native output and immutable original source")
 data={"schema":"anuxeve.rare-tree.asymmetric-review-native-root-crop.ginkgo.v5.2r2","species":a.species,"edition":ed,"shot":a.shot,"frame":f,"view":view,
  "source_sha256":a.master_sha,"exact_source_cache_manifest_sha256":cfg["exact_source_cache_manifest_sha256"],"source_unchanged":True,"plan_sha256":PLAN_SHA,"width":x1-x0,"height":y1-y0,"crop":crop,"samples":16,"denoiser":"OPENIMAGEDENOISE",
  "growth_age":float(s["Growth age"]),"season_clock":float(s["Season clock"]),"projection":projection,"anatomy":details,
  "camera":{"location":list(cam.matrix_world.translation),"rotation_euler":list(cam.rotation_euler),"lens_mm":float(cam.data.lens),"sensor_height_mm":float(cam.data.sensor_height)},
  "raw_png":{"file":filename,"bytes":dest.stat().st_size,"sha256":sha(dest)}}
 with (a.raw/"Native-Cambial-Review-Witness.json").open("x") as x:json.dump(data,x,sort_keys=True,indent=2)
 print("RARE_NATIVE_FILM_SAMPLE "+json.dumps({"frame":f,"file":filename,"sha256":data["raw_png"]["sha256"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
