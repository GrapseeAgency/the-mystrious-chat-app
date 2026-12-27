#!/usr/bin/env python3
"""Actual one V34 integrated physical cork+soil native proof after exact author/stock.
Adult root/bark uses the previous R10C published physical camera, exact
768x512 integer ray lattice and 225x213 historical ROI. Whole young uses
the original authored f82 portrait optics. No old PNG recovery, no new
master save, no production/art or app claim."""
import argparse,hashlib,json,math,sys
sys.dont_write_bytecode=True
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
MASTER="d5620b39e9edb18a38e6f8a5e02ae9a69ff00ac8d9a576a139ceff90c89fb7b8"
CACHE="6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb"
BARK="608278db77b4e19b77473f2577f994232822e31ecf044a4c2229ae3256fa7240"
PLAN_SHA="e451d46e1ac1e14b6dc7798a7188ac57f8118950a867faea53913a6aa984ab4e"
REVIEW_SHA="77fac29fc899614d66c0ace2cd4b4396197dc9640886787787680a81571f4755"
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def fraction(px,n):
 f=np.float32(px/n)
 if float(f)*n<px:f=np.nextafter(f,np.float32(np.inf))
 need(int(float(f)*n)==px and abs(float(f)-px/n)<1e-6,"exact inherited integer pixel ray")
 return float(f)
def historical_camera(s,eye,aim,lens):
 data=bpy.data.cameras.new("Read-only reconstructed historical root rays");data.type="PERSP";data.sensor_fit="VERTICAL";data.sensor_height=24.;data.lens=lens;data.clip_start=.008;data.clip_end=420.;data.dof.use_dof=False;data.dof.aperture_fstop=6.8
 eye=Vector(list(eye));aim=Vector(list(aim));data.dof.focus_distance=(aim-eye).length;cam=bpy.data.objects.new(data.name,data);s.collection.objects.link(cam);cam.location=eye;cam.rotation_euler=(aim-eye).to_track_quat("-Z","Y").to_euler();s.camera=cam
 return cam
def camera_record(c):
 return {"location":list(c.matrix_world.translation),"rotation_euler":list(c.rotation_euler),"lens_mm":float(c.data.lens),"sensor_height_mm":float(c.data.sensor_height)}
def grade(x,y):return .008*np.cos(.71*x+.48*y)-.008+.026*np.sin(.14*x)*np.sin(.12*y)-.016*(1-np.exp(-.22*(x*x+y*y)))
def project(s,cam,pts,W,H,roi):
 if not len(pts):return {"actual_points":0}
 a=np.asarray([tuple(world_to_camera_view(s,cam,Vector(x)))for x in pts],float)
 p=a[:,:2]*np.asarray((W,H));x0,y0,x1,y1=roi
 inside=(p[:,0]>=x0)&(p[:,0]<x1)&(p[:,1]>=y0)&(p[:,1]<y1)&(a[:,2]>0)
 return {"actual_points":len(pts),"actual_in_roi":int(inside.sum()),"actual_in_roi_fraction":float(inside.mean()),"pixel_bounds_bottom_origin":[p.min(0).tolist(),p.max(0).tolist()],"depth_range_m":[float(a[:,2].min()),float(a[:,2].max())]}
def geometry_witness(s,cam,wood,cache,note,W,H,roi):
 d=bpy.context.evaluated_depsgraph_get();o=wood.evaluated_get(d);m=o.to_mesh()
 try:
  nv=len(m.vertices);need(nv==290461,"actual source-gated current physical root geometry")
  a=np.empty(nv*3,np.float32);m.vertices.foreach_get("co",a);a=a.reshape(nv,3).astype(float);M=np.asarray(o.matrix_world,float);a=a@M[:3,:3].T+M[:3,3]
  roots=[]
  for row in note["native_root_seats"]:
   ids=np.asarray(row["visible_shoulder"]+row["distal"],np.int32);v=a[ids];h=v[:,2]-grade(v[:,0],v[:,1]);upper=v[h>.002]
   roots.append({"axis":row["axis"],"actual_visible_above_grade_source_points":len(upper),"actual_crest_max_above_grade_m":float(h.max()),"current_root_projection":project(s,cam,upper,W,H,roi)})
  cm=cache/"Reconstructed-Cambial-Source-Cache.json";need(sha(cm)==CACHE,"exact source candidate local vertex addresses");j=json.loads(cm.read_bytes())
  dm=cache/"Dense-Vertex-Map.i32le";need(sha(dm)==j["members"][dm.name]["sha256"],"actual dense map source pin")
  meta=cache/"Source-Geometry-Metadata.json";need(sha(meta)==j["members"][meta.name]["sha256"],"actual source axes")
  dense=np.fromfile(dm,dtype="<i4");md=json.loads(meta.read_bytes());tr=md["axes"][0]
  ids=dense[md["offset"][0]:md["offset"][0]+tr["rings"]*tr["sides"]];v=a[ids[ids>=0]]
  # lower trunk physiological bark height band, not obsolete old root IDs
  front=np.asarray(cam.matrix_world.translation,float)[:2];front/=np.linalg.norm(front)
  band=v[(v[:,2]>.20)&(v[:,2]<.56)&((v[:,:2]@front)>0.)]
  return {"actual_evaluated_root_axes":roots,"actual_bark_height_band_m":[.20,.56],"actual_front_bark_projection":project(s,cam,band,W,H,roi)}
 finally:o.to_mesh_clear()
def integrated_witness(s,cam,wood,ss,rs,frame,W,H,roi):
 d=bpy.context.evaluated_depsgraph_get();c=s.objects["Living outer cork | 214 mature trunk and root physical lamellae"];g=s.objects["Continuous textured near soil through far meadow"];out={}
 r=next(x for x in ss["actual_native_evaluated_frames"]if x["frame"]==frame);old=next(x for x in rs["actual_native_evaluated_geometry_and_age_frames"]if x["frame"]==frame);soil=next(x for x in ss["actual_integrated_soil_native_frames"]if x["frame"]==frame)
 for name,o,n,attr,expect,agehash in (("mother",wood,290461,"anuxeve_actual_evaluated_wood_growth_age",r["actual_source_mother_geometry_sha256"],old["actual_shader_age_attribute_sha256"]),("physical_cortex",c,4494,"anuxeve_actual_evaluated_wood_growth_age",r["actual_evaluated_cortex_positions_sha256"],None),("physical_soil",g,73441,"anuxeve_actual_ground_growth_age",soil["actual_soil_geometry_sha256"],soil["actual_soil_age_sha256"])):
  e=o.evaluated_get(d);m=e.to_mesh()
  try:
   v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get("co",v);a=np.empty(len(m.vertices),np.float32);m.attributes[attr].data.foreach_get("value",a);h=hashlib.sha256(v.tobytes()).hexdigest();ah=hashlib.sha256(a.tobytes()).hexdigest();need(len(a)==n and h==expect and np.max(np.abs(a-float(s["Growth age"])))<.00002 and (agehash is None or ah==agehash),"actual exact integrated source evaluated geometry/material age "+name)
   if name=="mother":need(h==old["actual_evaluated_root_geometry_sha256"],"actual unchanged V22 mother root native source")
   out["actual_"+name+"_native_sha256"]=h;out["actual_"+name+"_evaluated_age_sha256"]=ah
   if name=="physical_cortex":
    M=np.asarray(e.matrix_world,float);V=v.reshape(-1,3).astype(float);V=V@M[:3,:3].T+M[:3,3];out["actual_physical_cortex_projection"]=project(s,cam,V,W,H,roi)
  finally:e.to_mesh_clear()
 return out
def main():
 p=argparse.ArgumentParser();p.add_argument("--mode",choices=("matched-root-bark","whole-young"),required=True);p.add_argument("--raw",type=Path,required=True);p.add_argument("--cache",type=Path,required=True)
 p.add_argument("--plan",type=Path,required=True);p.add_argument("--review",type=Path,required=True);p.add_argument("--master-sha",required=True);p.add_argument("--author",type=Path,required=True);p.add_argument("--author-sha",required=True);p.add_argument("--stock",type=Path,required=True);p.add_argument("--stock-sha",required=True);p.add_argument("--rounded-stock",type=Path,required=True);p.add_argument("--rounded-stock-sha",required=True);a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
 src=Path(bpy.data.filepath).resolve();s=bpy.context.scene
 need(sha(a.author)==a.author_sha and sha(a.stock)==a.stock_sha and sha(a.rounded_stock)==a.rounded_stock_sha=="9a09577aa9a2b0675df6bc145d876b8bea2a7d3be80a995440aa53df08323231","exact actual independent integrated parent and original rounded-root stock")
 aa=json.loads(a.author.read_bytes());ss=json.loads(a.stock.read_bytes());rs=json.loads(a.rounded_stock.read_bytes());need(aa["schema"]=="anuxeve.sweetgum.v34.integrated-cork-soil-native-author" and ss["schema"]=="anuxeve.sweetgum.v34.integrated-cork-soil-independent-full-native-stock" and aa["output_sha256"]==ss["actual_master_sha256"]==a.master_sha and ss["actual_author_sha256"]==a.author_sha and ss["source_unchanged"] and aa["source_unchanged"] and ss["actual_parent_v22_stock_sha256"]==a.rounded_stock_sha and ss["actual_parent_v22_master_sha256"]==rs["actual_master_sha256"]=="fa0a51c4111bed96ff4a51e4f46054cae2a513bbb813e9f906ac31dda45f3218" and rs["all_actual_evaluated_material_age_vertices_match_scene"] and rs["actual_failed_old_null_driver_replaced_with_verified_shader_field"] and ss["actual_original_mother_bark_age_and_geometry_retained"] and ss["actual_original_native_soil_retained"] and aa["source_plan_sha256"]=="6cfd7af4fedc6b394274c0ab4af1760eafdc6822fc2d1e2724e4e92b2dc8131e" and aa["actual_integrated_physical_soil_proof_sha256"]==ss["actual_integrated_physical_soil_proof_sha256"]=="034461b88c9283d28b9b46c02130cf58adc8631a97d876ca7025e6cecb7fd4ee" and ss["actual_native_cortex_verts"]==4494 and ss["actual_native_cortex_faces"]==4280 and all(x["strict_plate_vs_actual_native_wood_crossing_count"]==0 and x["strict_actual_native_plate_pair_crossing_count"]==0 for x in ss["actual_native_evaluated_frames"]),"actual exact full integrated original wood/real cork/physical terrain stock")
 need(bpy.app.version==(4,3,2) and sha(src)==a.master_sha and s.name=="American Sweetgum | Rooted Reconstruction V1" and (s.frame_start,s.frame_end,s.render.fps)==(1,640,24),"exact actual newly independently stocked source")
 need(sha(a.plan)==PLAN_SHA and sha(a.review)==REVIEW_SHA and a.raw.is_dir() and not list(a.raw.iterdir()),"immutable published historical source optics and fresh raw output")
 plan=json.loads(a.plan.read_bytes());review=json.loads(a.review.read_bytes());note=json.loads(bpy.data.texts["00 | Botanical provenance and authored lifecycle map"].as_string());wood=s.objects["Original seed topology | anatomical rings and rooted flares"]
 need(note["exact_new_source_cache_sha256"]==CACHE and note["actual_rooted_bark_source"]["source_bark_cache_sha256"]==BARK and len(wood.data.vertices)==290461,"actual native source/cache/material identity")
 if a.mode=="matched-root-bark":
  shot=review["species"]["sweetgum"]["shots"]["adult-root-front"];frame=506;W,H=plan["old_full_integer_ray_lattice"];roi=plan["new_roi_integer_bottom_origin_exclusive"];samples=16
  need((W,H)==(768,512) and roi==[274,129,499,342] and shot["frame"]==frame and shot["lens_mm"]==40 and plan["samples"]==samples,"exact historical matched physical optics")
  s.frame_set(frame);s.render.resolution_x=W;s.render.resolution_y=H;s.render.resolution_percentage=100
  cam=historical_camera(s,shot["eye"],shot["target"],shot["lens_mm"]);bpy.context.view_layer.update()
  need(camera_record(cam)==plan["old_native_camera"],"actual exact old physical camera location/orientation/lens")
  projection=geometry_witness(s,cam,wood,a.cache,note,W,H,roi)
  projection.update(integrated_witness(s,cam,wood,ss,rs,frame,W,H,roi))
  name="Sweetgum-V34-Integrated-Physical-Cork-Soil-Matched-f0506.png"
 else:
  shot=review["species"]["sweetgum"]["shots"]["juvenile-portrait"];frame=82;W,H=shot["resolution"];roi=[0,0,W,H];samples=12
  need((W,H)==(384,682) and shot["frame"]==frame and shot["view"]=="authored-portrait","exact published authored whole young optics")
  s.frame_set(frame);s.render.resolution_x=W;s.render.resolution_y=H;s.render.resolution_percentage=100;bpy.context.view_layer.update()
  cam=s.camera;need(cam.name=="Portrait | tracking one same rooted specimen" and abs(cam.data.lens-43.)<1e-6,"actual original authored young camera")
  projection=geometry_witness(s,cam,wood,a.cache,note,W,H,roi)
  projection.update(integrated_witness(s,cam,wood,ss,rs,frame,W,H,roi))
  name="Sweetgum-V34-Integrated-Physical-Cork-Soil-Whole-Young-f0082.png"
 r=s.render;x0,y0,x1,y1=roi;r.use_border=a.mode=="matched-root-bark";r.use_crop_to_border=r.use_border
 if r.use_border:
  r.border_min_x=fraction(x0,W);r.border_min_y=fraction(y0,H);r.border_max_x=fraction(x1,W);r.border_max_y=fraction(y1,H)
  need(tuple(int(float(x)*n)for x,n in zip((r.border_min_x,r.border_min_y,r.border_max_x,r.border_max_y),(W,H,W,H)))==tuple(roi),"exact matched historical pixel rays")
 r.engine="CYCLES";r.threads_mode="FIXED";r.threads=2;r.use_persistent_data=False;r.use_stamp=False;r.film_transparent=False
 r.image_settings.file_format="PNG";r.image_settings.color_mode="RGB";r.image_settings.color_depth="8";r.image_settings.compression=35
 cy=s.cycles;cy.device="CPU";cy.samples=samples;cy.use_denoising=True;cy.denoiser="OPENIMAGEDENOISE";cy.denoising_input_passes="RGB_ALBEDO_NORMAL";cy.denoising_prefilter="ACCURATE";cy.denoising_use_gpu=False
 cy.use_adaptive_sampling=True;cy.adaptive_min_samples=8;cy.adaptive_threshold=.042;cy.seed=4018;cy.use_animated_seed=False
 dest=a.raw/name;need(not dest.exists(),"fresh distinct optical output")
 r.filepath=str(dest);bpy.ops.render.render(write_still=True)
 need(dest.is_file() and 1024<dest.stat().st_size<4_000_000 and sha(src)==a.master_sha,"actual one native candidate optical and source unchanged")
 j={"schema":"anuxeve.sweetgum.v34.integrated-physical-cork-soil-native-one-optic","mode":a.mode,"frame":frame,"native_master_sha256":a.master_sha,
 "source_unchanged":True,"camera":camera_record(cam),"sensor_fit":cam.data.sensor_fit,"camera_dof":bool(cam.data.dof.use_dof),"growth_age":float(s["Growth age"]),"season_clock":float(s["Season clock"]),
 "resolution":[x1-x0,y1-y0],"original_full_integer_ray_lattice":[W,H],"integer_bottom_origin_roi":roi,"samples":samples,"denoiser":"OPENIMAGEDENOISE","actual_source_projection":projection,
 "published_historical_root_plan_sha256":PLAN_SHA,"published_original_review_plan_sha256":REVIEW_SHA,"historical_actual_png_recovered":False,
 "matched_historical_root_camera_and_rays":a.mode=="matched-root-bark","raw_png":{"name":name,**info(dest)},"scope":"Actual one new local native source candidate optic; historical image unavailable and no before/after pixel or complete art acceptance claim."}
 with (a.raw/"Native-Optic-Witness.json").open("x") as f:json.dump(j,f,sort_keys=True,indent=2);f.write("\n")
 print("RARE_NATIVE_FILM_SAMPLE "+json.dumps({"frame":frame,"file":name,"sha256":j["raw_png"]["sha256"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
