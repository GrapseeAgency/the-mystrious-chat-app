#!/usr/bin/env python3
"""Asymmetric Grounded Crown V4.1r2: same original exact root review optics, no master save."""
import argparse,hashlib,json,math,re,sys
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

PLAN_SHA="77fac29fc899614d66c0ace2cd4b4396197dc9640886787787680a81571f4755"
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
def main():
 p=argparse.ArgumentParser();p.add_argument("--species",choices=("sweetgum",),required=True);p.add_argument("--shot",choices=("adult-root-front",),required=True);p.add_argument("--plan",type=Path,required=True)
 p.add_argument("--master-sha",required=True);p.add_argument("--master-bytes",type=int,required=True);p.add_argument("--raw",type=Path,required=True)
 a=p.parse_args(sys.argv[sys.argv.index("--")+1:]);plan=a.plan
 need(plan.is_file() and not plan.is_symlink() and sha(plan)==PLAN_SHA,"exact approved source-derived camera plan")
 cfg=json.loads(plan.read_bytes())["species"][a.species];shot=cfg["shots"][a.shot];src=Path(bpy.data.filepath).resolve();s=bpy.context.scene
 need(a.species=="sweetgum" and bpy.app.version==(4,3,2) and src.name=="American-Sweetgum-Asymmetric-Grounded-Crown-v4.1r2.blend" and s.name=="American Sweetgum | Asymmetric Grounded Crown V4.1r2" and
   a.master_sha=="138769f31816ac302cf11a188a713d5459dd159b7524ad92fbef7e046af8cf01" and a.master_bytes==38016656 and src.stat().st_size==a.master_bytes and sha(src)==a.master_sha and (s.frame_start,s.frame_end,s.render.fps)==(1,640,24),"exact actual newly authored grounded master")
 oldnote=bpy.data.texts["00 | Botanical provenance and authored lifecycle map"].as_string()
 note=json.loads(oldnote);grounded=bpy.data.texts["01 | Grounded cambial living root and bark revision"].as_string();rev=json.loads(grounded);asym=json.loads(bpy.data.texts["02 | Asymmetric rooted shoulders and bark"].as_string());ed="4.1r2";n=cfg["native_surface_vertices"]
 need(asym["edition"]=="native-v4.1r2" and asym["species"]=="sweetgum" and asym["source_proof_sha256"]=="98b234bfe687fc0c3949908b46d2e0b4eae44ebf8cbaebd7ea9130fe9ee2cda2" and asym["prior_master_sha256"]=="179f29f741e117659e6870cca0391c50865b8a544d9a028fe1a4db0c24cc66ac" and asym["protected_scene_sha256"]=="b2b9158f038107ea5a401751b135589ded0df2553a02aec6bd86b02de0cfbeb1" and asym["original_grounded_note_sha256"]==hashlib.sha256(grounded.encode()).hexdigest()=="b021a4c4b2dfb7fc8d4b8c904d0026dfdfe3cccedded8272c7a7ed0b773fdfe7" and asym["bark_graph_sha256"]=="192cdbd77758960ca9c2ccb57dc4e9fc748bc0517c0db82c0fd55155fb95f399","exact actual asymmetric seated wood and bark lineage, earlier grounded note retained")
 need(hashlib.sha256(oldnote.encode()).hexdigest()=="fcc879305938b5a9efb1c73af3858662a19d8c9d053e32b82948b17b0fb2e369" and
   rev["original_provenance_sha256"]==hashlib.sha256(oldnote.encode()).hexdigest() and note["edition"]=="native-v4" and
   rev["edition"]=="native-v4.1" and rev["species"]=="sweetgum" and rev["prior_portable_master_sha256"]=="ee4547f1bf104ca9c6613f79e2ad62ade1256e322875e9013457152b1835481b" and
   rev["source_proof_sha256"]=="31a3d104c512862d3a5398eec1b8059736b3e3985903ebdb72a2d791907b92ca" and
   rev["protected_scene_sha256"]=="b2b9158f038107ea5a401751b135589ded0df2553a02aec6bd86b02de0cfbeb1" and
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
  details={"root_axes":root_counts,"note":"Exact original source camera and root geometry addresses. Actual wood/soil/grass visibility must be judged in this new native image; no earlier matched Sweetgum close pixels asserted."}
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
 elif view=="matched-old":
  cam=temporary_camera(s,shot["eye"],shot["target"],shot["lens_mm"],True,shot["fstop"]);probe=xyz[xyz[:,2]>=.01]
  details={"matched_previous_master_sha256":cfg["previous_clean_master_sha256"],"matched_previous_native_proof_sha256":cfg["previous_native_autumn_proof_sha256"]}
 else:
  need(view=="authored-portrait","unknown anatomy view");cam=s.objects[PORTRAIT];s.camera=cam;probe=xyz[xyz[:,2]>=.01]
  details={"camera":"exact default authored portrait"}
 bpy.context.view_layer.update();projection=fit(s,cam,probe);threshold=.99 if view not in ("authored-portrait","matched-old") else .966
 need(projection["inside_fraction"]>=threshold,"actual review geometry unexpectedly cropped; do not silently reframe")
 r.engine="CYCLES";r.threads_mode="FIXED";r.threads=2;r.use_persistent_data=False;r.use_stamp=False;r.film_transparent=False
 r.image_settings.file_format="PNG";r.image_settings.color_mode="RGB";r.image_settings.color_depth="8";r.image_settings.compression=35
 c=s.cycles;c.device="CPU";c.samples=16;c.use_denoising=True;c.denoiser="OPENIMAGEDENOISE";c.denoising_input_passes="RGB_ALBEDO_NORMAL";c.denoising_prefilter="ACCURATE";c.denoising_use_gpu=False
 c.use_adaptive_sampling=True;c.adaptive_min_samples=8;c.adaptive_threshold=.042;c.seed=4018;c.use_animated_seed=False
 filename=f"Cambial-{a.species}-{a.shot}-f{f:04d}.png";dest=a.raw/filename;need(not dest.exists(),"fresh private PNG");r.filepath=str(dest)
 bpy.ops.render.render(write_still=True)
 need(dest.is_file() and 1024<dest.stat().st_size<4_000_000 and sha(src)==a.master_sha,"actual native output and immutable original source")
 data={"schema":"anuxeve.rare-tree.asymmetric-review-native-root.sweetgum.v4.1r2","species":a.species,"edition":ed,"shot":a.shot,"frame":f,"view":view,
  "source_sha256":a.master_sha,"source_unchanged":True,"plan_sha256":PLAN_SHA,"width":W,"height":H,"samples":16,"denoiser":"OPENIMAGEDENOISE",
  "growth_age":float(s["Growth age"]),"season_clock":float(s["Season clock"]),"projection":projection,"anatomy":details,
  "camera":{"location":list(cam.matrix_world.translation),"rotation_euler":list(cam.rotation_euler),"lens_mm":float(cam.data.lens),"sensor_height_mm":float(cam.data.sensor_height)},
  "raw_png":{"file":filename,"bytes":dest.stat().st_size,"sha256":sha(dest)}}
 with (a.raw/"Native-Cambial-Review-Witness.json").open("x") as x:json.dump(data,x,sort_keys=True,indent=2)
 print("RARE_NATIVE_FILM_SAMPLE "+json.dumps({"frame":f,"file":filename,"sha256":data["raw_png"]["sha256"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
