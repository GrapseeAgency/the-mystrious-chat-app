#!/usr/bin/env python3
"""One actual matched f506 optical shot of the exact new R4 native scene.
Same physical camera, crop, samples and official OIDN settings as previous
real native reference. No native launch by source author or master change.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
TREE="Original seed topology | anatomical rings and rooted flares"
NOTE="04 | Metric root crests, living bark and fine turf"
CONFIG={
 "ginkgo": {
  "name": "Autumn-Gold-Ginkgo-Root-and-Grain-v5.2r4.blend",
  "title": "Autumn Gold Ginkgo | Metric Roots and Living Grain V5.2r4",
  "edition": "native-v5.2r4-root-grain-turf",
  "shot": "adult-root-front-cropped",
  "plan_sha": "f82a1f69406fba75f15ce83f3275755296903f7060d74a4e8263c9e0a63d09cd",
  "master": [
   72107285,
   "4a98be675bbcfb4cc24d778a724f573fec9d22049a7f74b1eb379e8db78de72e"
  ],
  "author": [
   8313,
   "58798f8a98efe44e8ce6a2b184a3b3a481d2d9f60ba46de5f803f4123db68a3c"
  ],
  "readback": [
   24829,
   "ea15997b52aefd6211617ca6a78a16b20e9ce5b4af9088a38ffd85cdcae22f11"
  ],
  "prior_master": "58a5302b56d16a2502281ccec23a930b5e3fdd624ffc2f3f45ae008c2a663201",
  "previous_png": "3758f2b82f0af81450eab07f2dca0335865a2a904a5385b7ebb240c738711eb3",
  "previous_witness": "b857bdb3c12b81245bd594b417e7c529a63afc6f3814eca45d892a4c43fe61a5",
  "prior_scope": "Actual previous r3 native PNG and private source witness saved after 16/16 render; final progress wrapper failed after save. Previously art-rejected; no prior successful guard claim."
 },
 "sweetgum": {
  "name": "American-Sweetgum-Root-and-Grain-v4.1r4.blend",
  "title": "American Sweetgum | Metric Roots and Living Grain V4.1r4",
  "edition": "native-v4.1r4-root-grain-turf",
  "shot": "adult-root-front",
  "plan_sha": "77fac29fc899614d66c0ace2cd4b4396197dc9640886787787680a81571f4755",
  "master": [
   47809440,
   "013fe0820ab4f9345fb704efdef22e08112a0ded44fa879e18a6c00f77a04a79"
  ],
  "author": [
   8160,
   "ba4b1bcea013080ac5696a4ebf3c85777a56b8467a05fe5abf4ab14845c4c47c"
  ],
  "readback": [
   30541,
   "220a348f99df861e19a797348a33614a9218ec67e4de0a2ba4b10a284e2ec5c4"
  ],
  "prior_master": "18af429ff92c0146223255be5d71261286950eb10746e64aadb37e19721cb703",
  "previous_png": "780843140779340cfcc451c35437615d09273db4fd149500a72747ad87aa4493",
  "previous_witness": "3cc47f531ac09271e0bd2990da82569769f4dac46b1eeb65149c81e4a473b78b",
  "prior_scope": "Actual previous independently guarded r3 native root optics passed technically; art rejected."
 }
}
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def receipt(p,h):
 need(p.is_file() and not p.is_symlink() and p.stat().st_size<96*1024 and sha(p)==h,"exact actual pinned stock receipt")
 return json.loads(p.read_bytes())
def expand(ranges,n):
 a=np.asarray([v for lo,hi in ranges for v in range(lo,hi+1)],dtype=np.int32)
 need(len(a)>0 and np.min(a)>=0 and np.max(a)<n and len(np.unique(a))==len(a),"exact original evaluated source vertex addresses");return a
def grade(x,y):return .008*np.cos(.71*x+.48*y)-.008+.026*np.sin(.14*x)*np.sin(.12*y)-.016*(1-np.exp(-.22*(x*x+y*y)))
def positions(s,n):
 d=bpy.context.evaluated_depsgraph_get();tree=s.objects[TREE].evaluated_get(d);m=tree.to_mesh()
 try:
  need(len(m.vertices)==n,"actual native original anatomical surface indexing")
  a=np.empty(n*3,dtype=np.float32);m.vertices.foreach_get("co",a);xyz=a.reshape(n,3).astype(np.float64)
  t=np.asarray(tree.matrix_world,dtype=np.float64);xyz=xyz@t[:3,:3].T+t[:3,3]
 finally:tree.to_mesh_clear()
 need(np.all(np.isfinite(xyz)),"finite native evaluated root")
 return xyz
def temporary_camera(s,eye,aim,lens):
 data=bpy.data.cameras.new("Read-only cambial review lens");data.type="PERSP";data.sensor_fit="VERTICAL";data.sensor_height=24.;data.lens=lens;data.clip_start=.008;data.clip_end=420.;data.dof.use_dof=False;data.dof.aperture_fstop=6.8
 eye=Vector(list(eye));aim=Vector(list(aim));data.dof.focus_distance=(aim-eye).length;cam=bpy.data.objects.new(data.name,data);s.collection.objects.link(cam);cam.location=eye;cam.rotation_euler=(aim-eye).to_track_quat("-Z","Y").to_euler();s.camera=cam
 return cam
def fit(s,cam,xyz):
 d=bpy.context.evaluated_depsgraph_get();c=cam.evaluated_get(d);inv=np.array(c.matrix_world.normalized().inverted(),dtype=np.float64);loc=xyz@inv[:3,:3].T+inv[:3,3];z=-loc[:,2]
 need(np.all(z>0.),"root target intersects inherited camera")
 ports=np.asarray([list(v) for v in c.data.view_frame(scene=s)],dtype=np.float64);ports=ports[:,:2]/(-ports[:,2,None]);pos=loc[:,:2]/z[:,None];uv=(pos-ports.min(axis=0))/(ports.max(axis=0)-ports.min(axis=0))
 for j in np.linspace(0,len(xyz)-1,min(17,len(xyz)),dtype=int):
  v=world_to_camera_view(s,c,Vector(xyz[j].tolist()));need(np.max(np.abs(np.array(v)-np.array([uv[j,0],uv[j,1],z[j]])))<.00012,"actual inherited native projection witness")
 ok=(uv[:,0]>=0)&(uv[:,0]<=1)&(uv[:,1]>=0)&(uv[:,1]<=1)
 return {"inside_fraction":float(np.mean(ok)),"uv_min":uv.min(axis=0).tolist(),"uv_max":uv.max(axis=0).tolist(),"samples":len(xyz)}
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--species",choices=tuple(CONFIG),required=True);ap.add_argument("--shot",required=True);ap.add_argument("--plan",type=Path,required=True);ap.add_argument("--raw",type=Path,required=True)
 ap.add_argument("--master-sha",required=True);ap.add_argument("--master-bytes",type=int,required=True);ap.add_argument("--author-native-receipt",type=Path,required=True);ap.add_argument("--author-native-receipt-sha",required=True);ap.add_argument("--native-readback",type=Path,required=True);ap.add_argument("--native-readback-sha",required=True);ap.add_argument("--previous-witness",type=Path,required=True);ap.add_argument("--previous-witness-sha",required=True)
 a=ap.parse_args(sys.argv[sys.argv.index("--")+1:]);k=a.species;c=CONFIG[k];src=Path(bpy.data.filepath).resolve();s=bpy.context.scene
 need(a.shot==c["shot"] and sha(a.plan)==c["plan_sha"] and bpy.app.version==(4,3,2) and src.name==c["name"] and s.name==c["title"] and [src.stat().st_size,sha(src)]==c["master"]==[a.master_bytes,a.master_sha] and (s.frame_start,s.frame_end,s.render.fps)==(1,640,24),"actual exact newly authored and independent reopened r4 native source")
 need([a.author_native_receipt.stat().st_size,a.author_native_receipt_sha]==c["author"] and [a.native_readback.stat().st_size,a.native_readback_sha]==c["readback"] and a.previous_witness_sha==c["previous_witness"],"actual current exact author, stock readback and previous matched optical witness")
 ar=receipt(a.author_native_receipt,a.author_native_receipt_sha);rb=receipt(a.native_readback,a.native_readback_sha);previous=receipt(a.previous_witness,a.previous_witness_sha)
 embedded=json.loads(bpy.data.texts[NOTE].as_string());earlier=bpy.data.texts["03 | Fine tapered roots, real loam and curved meadow"].as_string()
 need(all(embedded[q]==ar[q] for q in embedded) and ar["new_master"]=={"name":src.name,"bytes":a.master_bytes,"sha256":a.master_sha} and ar["edition"]==rb["edition"]==c["edition"] and ar["actual_r3_parent_sha256"]==rb["actual_r3_parent_sha256"]==c["prior_master"] and rb["master_sha256"]==a.master_sha and rb["source_unchanged"] is True and rb["author_receipt_sha256"]==a.author_native_receipt_sha and ar["actual_native_keys"]==rb["native_key_positions"] and all(ar[q]==rb[q] for q in ("bark_fields","bark_graphs","curvilinear_chart","actual_grass","protected_scene_sha256")) and hashlib.sha256(earlier.encode()).hexdigest()==ar["earlier_r3_native_note_sha256"],"actual native root/physical grain/dense fine meadow and exact actual stock lineage")
 cfg=json.loads(a.plan.read_bytes())["species"][k];shot=cfg["shots"]["adult-root-front"];frame_ix=shot["frame"];W,H=shot["resolution"]
 need(shot["view"]=="root" and frame_ix==506 and (W,H)==(768,512) and previous["source_sha256"]==c["prior_master"] and previous["frame"]==frame_ix and previous["shot"]==a.shot and previous["samples"]==16 and previous["denoiser"]=="OPENIMAGEDENOISE","exact previously observed same r3 native lens/date/raster/quality")
 need(a.raw.is_dir() and not a.raw.is_symlink() and not list(a.raw.iterdir()),"fresh private optical artifacts only")
 s.frame_set(frame_ix);r=s.render;r.resolution_x=W;r.resolution_y=H;r.resolution_percentage=100
 bpy.context.view_layer.update();xyz=positions(s,cfg["native_surface_vertices"]);cam=temporary_camera(s,shot["eye"],shot["target"],shot["lens_mm"]);vs=[];root_counts={}
 for q in cfg["root_axis_ranges"]:
  row=xyz[expand(q["index_ranges"],cfg["native_surface_vertices"])];visible=row[row[:,2]>grade(row[:,0],row[:,1])+.004]
  need(len(visible)>10,"actual original individually embedded root shoulder present");vs.append(visible);root_counts[str(q["axis"])]=len(visible)
 trunk=xyz[expand(cfg["trunk_index_ranges"],cfg["native_surface_vertices"])];vs.append(trunk[(trunk[:,2]>=0)&(trunk[:,2]<.78)]);probe=np.concatenate(vs)
 bpy.context.view_layer.update();projection=fit(s,cam,probe);need(projection["inside_fraction"]>=.99,"actual inherited source root samples not silently cropped")
 camera={"location":list(cam.matrix_world.translation),"rotation_euler":list(cam.rotation_euler),"lens_mm":float(cam.data.lens),"sensor_height_mm":float(cam.data.sensor_height)}
 need(camera==previous["camera"],"actual lens exactly identical to genuine earlier matched r3, before native render")
 crop=None
 if k=="ginkgo":
  x0,y0,x1,y1=(96,32,618,448);mn,mx=projection["uv_min"],projection["uv_max"];margins=(mn[0]*W-x0,mn[1]*H-y0,x1-mx[0]*W,y1-mx[1]*H);need(min(margins)>=16. and projection["inside_fraction"]==1.,"same previously approved actual crop/reference density/root margins")
  r.use_border=True;r.use_crop_to_border=True;r.border_min_x=x0/W;r.border_min_y=y0/H;r.border_max_x=x1/W;r.border_max_y=y1/H
  need(tuple(round(v,9) for v in (r.border_min_x,r.border_min_y,r.border_max_x,r.border_max_y))==tuple(round(v,9) for v in (x0/W,y0/H,x1/W,y1/H)),"same inherited full physical camera crop")
  crop={"full_reference_resolution":[W,H],"pixel_bounds_bottom_origin_exclusive":[x0,y0,x1,y1],"output_resolution":[x1-x0,y1-y0],"actual_projected_margins_pixels":list(margins),"previous_same_crop_png_sha256":c["previous_png"],"scope":"Same 522x416 crop at 768x512 camera and ray density; OIDN context differs from full-frame edges."};W,H=x1-x0,y1-y0
 else:r.use_border=False;r.use_crop_to_border=False
 r.engine="CYCLES";r.threads_mode="FIXED";r.threads=2;r.use_persistent_data=False;r.use_stamp=False;r.film_transparent=False
 r.image_settings.file_format="PNG";r.image_settings.color_mode="RGB";r.image_settings.color_depth="8";r.image_settings.compression=35
 cy=s.cycles;cy.device="CPU";cy.samples=16;cy.use_denoising=True;cy.denoiser="OPENIMAGEDENOISE";cy.denoising_input_passes="RGB_ALBEDO_NORMAL";cy.denoising_prefilter="ACCURATE";cy.denoising_use_gpu=False;cy.use_adaptive_sampling=True;cy.adaptive_min_samples=8;cy.adaptive_threshold=.042;cy.seed=4018;cy.use_animated_seed=False
 name=f"Cambial-{k}-{a.shot}-f{frame_ix:04d}.png";dest=a.raw/name;need(not dest.exists(),"new private image only");r.filepath=str(dest)
 bpy.ops.render.render(write_still=True)
 need(dest.is_file() and 1024<dest.stat().st_size<4_000_000 and sha(src)==a.master_sha,"actual native image saved and immutable source exact")
 data={"schema":"anuxeve.rare-tree.r4-matched-root-lens-native-optics.v1","species":k,"edition":c["edition"],"shot":a.shot,"frame":int(frame_ix),"view":"root","source_sha256":a.master_sha,"source_unchanged":True,"plan_sha256":c["plan_sha"],"root_source_proof_sha256":ar["root_source_proof_sha256"],"bark_source_proof_sha256":ar["bark_source_proof_sha256"],"meadow_contact_proof_sha256":ar["meadow_contact_proof_sha256"],"fine_grass_source_proof_sha256":ar["fine_grass_source_proof_sha256"],"native_author_receipt_sha256":a.author_native_receipt_sha,"native_readback_sha256":a.native_readback_sha,"previous_native_png_sha256":c["previous_png"],"previous_native_witness_sha256":a.previous_witness_sha,"previous_optical_scope":c["prior_scope"],"width":W,"height":H,"crop":crop,"samples":16,"denoiser":"OPENIMAGEDENOISE","growth_age":float(s["Growth age"]),"season_clock":float(s["Season clock"]),"projection":projection,"root_axes":root_counts,"camera":camera,"raw_png":{"file":name,"bytes":dest.stat().st_size,"sha256":sha(dest)},"scope":"One actual native same inherited lens r4 root/soil/physical bark and dense fine grass. No master change, no art acceptance, film or transfer claim."}
 with (a.raw/"Native-Cambial-Review-Witness.json").open("x") as witness_file:json.dump(data,witness_file,sort_keys=True,indent=2)
 print("RARE_NATIVE_FILM_SAMPLE "+json.dumps({"frame":int(frame_ix),"file":name,"sha256":data["raw_png"]["sha256"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
