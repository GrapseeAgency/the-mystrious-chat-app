#!/usr/bin/env python3
"""Actual same affected original primary branch macro, one phase per process.
The camera is anchored on exact unchanged evaluated native old parent rim,
same trunk reference and protected distal child ring, never changed collar.
No .blend save; compare before/after actual source camera and anchor bytes.
"""
import argparse,json,hashlib,sys,math
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
TREE="Original seed topology | anatomical rings and rooted flares"
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def unit(x):
 z=np.linalg.norm(x);need(z>1e-8,"actual nonzero physical source anchor direction");return x/z
def xyz(scene,n):
 d=bpy.context.evaluated_depsgraph_get();o=scene.objects[TREE].evaluated_get(d);m=o.to_mesh()
 try:
  need(len(m.vertices)==n,"actual original native wood vertex indexing")
  a=np.empty(n*3,np.float32);m.vertices.foreach_get("co",a);t=np.asarray(o.matrix_world,dtype=np.float64);x=a.reshape(n,3).astype(np.float64)@t[:3,:3].T+t[:3,3]
 finally:o.to_mesh_clear()
 need(np.all(np.isfinite(x)),"finite actual evaluated source positions");return x
def camera(scene,eye,target,lens):
 d=bpy.data.cameras.new("Read-only exact affected original primary lens");d.type="PERSP";d.sensor_fit="VERTICAL";d.sensor_height=24.;d.lens=lens;d.clip_start=.008;d.clip_end=420.;d.dof.use_dof=False
 c=bpy.data.objects.new(d.name,d);scene.collection.objects.link(c);c.location=Vector(eye.tolist());c.rotation_euler=(Vector(target.tolist())-c.location).to_track_quat("-Z","Y").to_euler();scene.camera=c
 return c
def main():
 ap=argparse.ArgumentParser()
 for n in ("plan","native-readback","raw"):ap.add_argument("--"+n,type=Path,required=True)
 ap.add_argument("--plan-sha",required=True);ap.add_argument("--species",required=True,choices=("ginkgo","sweetgum"));ap.add_argument("--phase",required=True,choices=("before","after"))
 ap.add_argument("--before-witness",type=Path);ap.add_argument("--before-witness-sha")
 a=ap.parse_args(sys.argv[sys.argv.index("--")+1:]);k=a.species;b=json.loads(a.plan.read_bytes());p=b[a.phase];src=Path(bpy.data.filepath).resolve();s=bpy.context.scene
 need(sha(a.plan)==a.plan_sha and b["species"]==k and b["schema"]=="anuxeve.rare-tree.c1-exact-affected-primary-matched-lens-plan.v1" and info(src)==p["master"] and info(a.native_readback)==p["readback"] and bpy.app.version==(4,3,2) and (s.frame_start,s.frame_end,s.render.fps)==(1,640,24),"actual exact same original native branch source and stock readback")
 r0=json.loads(a.native_readback.read_bytes());need(r0["master_sha256"]==p["master"]["sha256"] and r0["source_unchanged"] is True and r0["native_key_positions"][-1]["sha256"]==p["actual_source_adult_sha256"],"actual original saved native adult source and independent stock")
 n=r0["anatomy_in_editable"]["native_surface_vertices"];rule=b["camera_rule"];f=int(b["same_actual_source_frame"]);W,H=b["same_resolution"]
 need(f==615 and W==640 and H==512 and b["same_samples"]==16 and b["same_denoiser"]=="OPENIMAGEDENOISE" and b["same_sensor_height_mm"]==24. and b["same_lens_mm"]==52.,"exact actual same lens and original winter source date")
 s.frame_set(f);r=s.render;r.resolution_x=W;r.resolution_y=H;r.resolution_percentage=100
 bpy.context.view_layer.update();x=xyz(s,n)
 def ix(name):
  z=np.asarray(rule[name],np.int32);need(z.ndim==1 and len(np.unique(z))==len(z) and np.min(z)>=0 and np.max(z)<n,"actual original distinct physical source indices");return z
 ids=[ix(v) for v in ("unchanged_parent_rim_ids","unchanged_parent_trunk_reference_ids","unchanged_fixed_child_ring_ids")]
 ref=[x[z].mean(0) for z in ids];rc,tc,fc=ref;out=unit(np.r_[(rc-tc)[:2],0.]);d=unit(fc-rc);target=rc+float(rule["lead_m"])*d
 angle=math.radians(float(rule["horizontal_oblique_angle_degrees"]));vx,vy=out[:2];v=np.asarray([math.cos(angle)*vx-math.sin(angle)*vy,math.sin(angle)*vx+math.cos(angle)*vy,0.]);dist=float(rule["distance_m"])
 eye=target+dist*v+np.array([0.,0.,dist*float(rule["elevation_to_distance_ratio"])])
 cam=camera(s,eye,target,b["same_lens_mm"]);bpy.context.view_layer.update()
 camera0={"location":list(cam.matrix_world.translation),"rotation_euler":list(cam.rotation_euler),"lens_mm":float(cam.data.lens),"sensor_height_mm":float(cam.data.sensor_height)}
 anchors={name:hashlib.sha256(np.ascontiguousarray(x[z],dtype=np.float64).tobytes()).hexdigest() for name,z in zip(("actual_parent_rim","actual_parent_trunk_reference","actual_fixed_child_ring"),ids)}
 if a.phase=="after":
  need(a.before_witness is not None and a.before_witness_sha and sha(a.before_witness)==a.before_witness_sha,"exact genuine prior matched native before witness")
  before=json.loads(a.before_witness.read_bytes());need(before["schema"]=="anuxeve.rare-tree.c1-affected-primary-native-matched-optics.v1" and before["phase"]=="before" and before["species"]==k and before["axis"]==b["axis"] and before["frame"]==f and before["plan_sha256"]==a.plan_sha and before["source_sha256"]==b["before"]["master"]["sha256"] and before["camera"]==camera0 and before["actual_evaluated_unchanged_anchor_sha256"]==anchors,"actual same unchanged source anchors and exact physical camera as previously native rendered before")
 else:need(a.before_witness is None and a.before_witness_sha is None,"one distinct before source")
 probe=x[ix("local_actual_projection_subject_ids")];d=bpy.context.evaluated_depsgraph_get();cc=cam.evaluated_get(d)
 uv=[];dep=[]
 for q in probe:
  v=world_to_camera_view(s,cc,Vector(q.tolist()));uv.append([v.x,v.y]);dep.append(v.z)
 uv=np.asarray(uv);mn=uv.min(0);mx=uv.max(0);margin=float(np.min(np.r_[mn,1-mx]));need(np.min(dep)>0 and margin>=.08,"actual source subject fits same native lens before rendering")
 need(a.raw.is_dir() and not a.raw.is_symlink() and not list(a.raw.iterdir()),"fresh one native image and witness only")
 r.use_border=False;r.use_crop_to_border=False;r.engine="CYCLES";r.threads_mode="FIXED";r.threads=2;r.use_persistent_data=False;r.use_stamp=False;r.film_transparent=False
 r.image_settings.file_format="PNG";r.image_settings.color_mode="RGB";r.image_settings.color_depth="8";r.image_settings.compression=35
 cy=s.cycles;cy.device="CPU";cy.samples=16;cy.use_denoising=True;cy.denoiser="OPENIMAGEDENOISE";cy.denoising_input_passes="RGB_ALBEDO_NORMAL";cy.denoising_prefilter="ACCURATE";cy.denoising_use_gpu=False;cy.use_adaptive_sampling=True;cy.adaptive_min_samples=8;cy.adaptive_threshold=.042;cy.seed=4018;cy.use_animated_seed=False
 name=f"C1-{k}-primary-{b['axis']}-{a.phase}-f{f:04d}.png";dest=a.raw/name;need(not dest.exists(),"new actual image");r.filepath=str(dest);bpy.ops.render.render(write_still=True)
 need(dest.is_file() and 1024<dest.stat().st_size<4_000_000 and sha(src)==p["master"]["sha256"],"real actual native image and unchanged original source")
 data={"schema":"anuxeve.rare-tree.c1-affected-primary-native-matched-optics.v1","species":k,"axis":b["axis"],"phase":a.phase,"frame":f,"source_sha256":p["master"]["sha256"],"source_unchanged":True,"plan_sha256":a.plan_sha,"native_readback_sha256":p["readback"]["sha256"],"width":W,"height":H,"samples":16,"denoiser":"OPENIMAGEDENOISE","camera":camera0,"actual_evaluated_unchanged_anchor_sha256":anchors,"actual_source_projection":{"samples":len(probe),"uv_min":mn.tolist(),"uv_max":mx.tolist(),"minimum_margin":margin,"inside_fraction":1.},"actual_before_witness_sha256":a.before_witness_sha,"raw_png":{"file":name,**info(dest)},"scope":"Actual native source same affected original primary collar scene and physical lens. No source modification, actual before/after art acceptance pending."}
 with (a.raw/"Native-C1-Branch-Macro-Witness.json").open("x") as g:json.dump(data,g,sort_keys=True,indent=2)
 print("RARE_NATIVE_FILM_SAMPLE "+json.dumps({"frame":f,"file":name,"sha256":data["raw_png"]["sha256"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
