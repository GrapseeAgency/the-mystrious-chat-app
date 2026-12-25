#!/usr/bin/env python3
"""One exact inherited matched root lens on the actual r3 fine-root garden.
Native source template only: no launch before actual master author/reopen
receipts exist and root assigns single official guarded optical slot.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
TREE="Original seed topology | anatomical rings and rooted flares"
NOTE="03 | Fine tapered roots, real loam and curved meadow"
CONFIG={
 "ginkgo":{"name":"Autumn-Gold-Ginkgo-Fine-Root-Garden-v5.2r3.blend","title":"Autumn Gold Ginkgo | Fine Root Garden V5.2r3","edition":"native-v5.2r3-garden","shot":"adult-root-front-cropped","plan_sha":"f82a1f69406fba75f15ce83f3275755296903f7060d74a4e8263c9e0a63d09cd","previous_png":"482d84f64a1f74bfa149e8cba41559d956acc4a43940a8c8e018ca052fefdcaf","previous_receipt":"bcd694c0d68b0351173d5aab990c73bc5f26656e6045b441dd73144c70830bef","root_source_sha":"4d4e8084dbcea67c0a3cff25222490a82678d2df5c8c0ea52c0141441e0f45c5","meadow_source_sha":"ac8365ebc993500f931931088057f718cb85a4552a845982e6208b3c9a160fff","previous_master":"52144e8ce9ed117a9af3d5933e66634064a26b3fc2fc84b3cd42dbbf993965f9"},
 "sweetgum":{"name":"American-Sweetgum-Fine-Root-Garden-v4.1r3.blend","title":"American Sweetgum | Fine Root Garden V4.1r3","edition":"native-v4.1r3-garden","shot":"adult-root-front","plan_sha":"77fac29fc899614d66c0ace2cd4b4396197dc9640886787787680a81571f4755","previous_png":"239ef37e3cdbafad70ac8c9fdb98159751f36dfdbc7ae28afb65489c966e9fc5","previous_receipt":"623f243e05354876b6adcdd35f11017edd8be45e00a838693625597346fc3ae0","root_source_sha":"774797b81d3991d8deda330927ec421eda1dcd22601c908791fab8e63f32f97f","meadow_source_sha":"abf06b1f13ea1ee3956a4007d2956126e5c8faa00ab1fb9bb05a4dfd5396359f","previous_master":"138769f31816ac302cf11a188a713d5459dd159b7524ad92fbef7e046af8cf01"}}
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
 ap.add_argument("--master-sha",required=True);ap.add_argument("--master-bytes",type=int,required=True);ap.add_argument("--author-native-receipt",type=Path,required=True);ap.add_argument("--author-native-receipt-sha",required=True);ap.add_argument("--native-readback",type=Path,required=True);ap.add_argument("--native-readback-sha",required=True)
 a=ap.parse_args(sys.argv[sys.argv.index("--")+1:]);k=a.species;c=CONFIG[k];src=Path(bpy.data.filepath).resolve();s=bpy.context.scene
 need(a.shot==c["shot"] and sha(a.plan)==c["plan_sha"] and bpy.app.version==(4,3,2) and src.name==c["name"] and s.name==c["title"] and src.stat().st_size==a.master_bytes and sha(src)==a.master_sha and (s.frame_start,s.frame_end,s.render.fps)==(1,640,24),"exact new actual r3 native source and unchanged inherited lens")
 ar=receipt(a.author_native_receipt,a.author_native_receipt_sha);rb=receipt(a.native_readback,a.native_readback_sha)
 embedded=json.loads(bpy.data.texts[NOTE].as_string());rn=bpy.data.texts["02 | Asymmetric rooted shoulders and bark"].as_string()
 need(all(embedded[q]==ar[q] for q in embedded) and ar["new_master"]=={"name":src.name,"bytes":a.master_bytes,"sha256":a.master_sha} and ar["edition"]==rb["edition"]==c["edition"] and ar["original_r2_master_sha256"]==rb["original_r2_master_sha256"]==c["previous_master"] and ar["root_source_proof_sha256"]==rb["root_source_proof_sha256"]==c["root_source_sha"] and ar["meadow_source_proof_sha256"]==rb["meadow_source_proof_sha256"]==c["meadow_source_sha"] and rb["master_sha256"]==a.master_sha and rb["source_unchanged"] is True and rb["author_receipt_sha256"]==a.author_native_receipt_sha and ar["actual_native_keys"]==rb["native_key_positions"] and ar["actual_bark_graphs"]==rb["bark_graphs"] and ar["actual_meadow"]==rb["actual_meadow"] and ar["actual_loam"]==rb["actual_loam"] and hashlib.sha256(rn.encode()).hexdigest()==ar["older_root_note_sha256"],"exact actual saved new root/loam/tuft note and independent stock witness, not copied digest guesses")
 cfg=json.loads(a.plan.read_bytes())["species"][k];shot=cfg["shots"]["adult-root-front"];f=shot["frame"];W,H=shot["resolution"]
 need(shot["view"]=="root" and f==506 and (W,H)==(768,512),"exact previously approved same-lens root date/raster")
 need(a.raw.is_dir() and not a.raw.is_symlink() and not list(a.raw.iterdir()),"fresh private image/witness directory")
 s.frame_set(f);r=s.render;r.resolution_x=W;r.resolution_y=H;r.resolution_percentage=100
 bpy.context.view_layer.update();xyz=positions(s,cfg["native_surface_vertices"]);cam=temporary_camera(s,shot["eye"],shot["target"],shot["lens_mm"]);vs=[];root_counts={}
 for q in cfg["root_axis_ranges"]:
  row=xyz[expand(q["index_ranges"],cfg["native_surface_vertices"])];visible=row[row[:,2]>grade(row[:,0],row[:,1])+.004]
  need(len(visible)>10,"same unchanged actual root shoulder source threshold");vs.append(visible);root_counts[str(q["axis"])]=len(visible)
 trunk=xyz[expand(cfg["trunk_index_ranges"],cfg["native_surface_vertices"])];vs.append(trunk[(trunk[:,2]>=0)&(trunk[:,2]<.78)]);probe=np.concatenate(vs)
 bpy.context.view_layer.update();projection=fit(s,cam,probe);need(projection["inside_fraction"]>=.99,"actual inherited root samples not silently cropped")
 crop=None
 if k=="ginkgo":
  x0,y0,x1,y1=(96,32,618,448);mn,mx=projection["uv_min"],projection["uv_max"];margins=(mn[0]*W-x0,mn[1]*H-y0,x1-mx[0]*W,y1-mx[1]*H);need(min(margins)>=16.,"same exact actual cropped root margin")
  r.use_border=True;r.use_crop_to_border=True;r.border_min_x=x0/W;r.border_min_y=y0/H;r.border_max_x=x1/W;r.border_max_y=y1/H
  need(tuple(round(v,9) for v in (r.border_min_x,r.border_min_y,r.border_max_x,r.border_max_y))==tuple(round(v,9) for v in (x0/W,y0/H,x1/W,y1/H)),"same exact prior crop at full original camera/raster")
  crop={"full_reference_resolution":[W,H],"pixel_bounds_bottom_origin_exclusive":[x0,y0,x1,y1],"output_resolution":[x1-x0,y1-y0],"actual_projected_margins_pixels":list(margins),"previous_same_crop_png_sha256":c["previous_png"],"scope":"Same 522x416 crop at 768x512 camera/ray density. OIDN context differs at crop edges from a full frame."};W,H=x1-x0,y1-y0
 r.engine="CYCLES";r.threads_mode="FIXED";r.threads=2;r.use_persistent_data=False;r.use_stamp=False;r.film_transparent=False
 r.image_settings.file_format="PNG";r.image_settings.color_mode="RGB";r.image_settings.color_depth="8";r.image_settings.compression=35
 cy=s.cycles;cy.device="CPU";cy.samples=16;cy.use_denoising=True;cy.denoiser="OPENIMAGEDENOISE";cy.denoising_input_passes="RGB_ALBEDO_NORMAL";cy.denoising_prefilter="ACCURATE";cy.denoising_use_gpu=False;cy.use_adaptive_sampling=True;cy.adaptive_min_samples=8;cy.adaptive_threshold=.042;cy.seed=4018;cy.use_animated_seed=False
 name=f"Cambial-{k}-{a.shot}-f{f:04d}.png";dest=a.raw/name;need(not dest.exists(),"fresh private image");r.filepath=str(dest)
 bpy.ops.render.render(write_still=True)
 need(dest.is_file() and 1024<dest.stat().st_size<4_000_000 and sha(src)==a.master_sha,"actual native output and unchanged immutable scene master")
 data={"schema":"anuxeve.rare-tree.fine-root-garden-r3-matched-native-optics.v1","species":k,"edition":c["edition"],"shot":a.shot,"frame":f,"view":"root","source_sha256":a.master_sha,"source_unchanged":True,"plan_sha256":c["plan_sha"],"root_source_proof_sha256":c["root_source_sha"],"meadow_source_proof_sha256":c["meadow_source_sha"],"author_native_receipt_sha256":a.author_native_receipt_sha,"native_readback_sha256":a.native_readback_sha,"previous_matched_native_png_sha256":c["previous_png"],"previous_matched_native_receipt_sha256":c["previous_receipt"],"width":W,"height":H,"crop":crop,"samples":16,"denoiser":"OPENIMAGEDENOISE","growth_age":float(s["Growth age"]),"season_clock":float(s["Season clock"]),"projection":projection,"root_axes":root_counts,"camera":{"location":list(cam.matrix_world.translation),"rotation_euler":list(cam.rotation_euler),"lens_mm":float(cam.data.lens),"sensor_height_mm":float(cam.data.sensor_height)},"raw_png":{"file":name,"bytes":dest.stat().st_size,"sha256":sha(dest)},"scope":"Actual native same inherited root camera and real scene. No saved master change, artistic final acceptance, film or transfer claim."}
 with (a.raw/"Native-Cambial-Review-Witness.json").open("x") as witness_file:json.dump(data,witness_file,sort_keys=True,indent=2)
 print("RARE_NATIVE_FILM_SAMPLE "+json.dumps({"frame":f,"file":name,"sha256":data["raw_png"]["sha256"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
