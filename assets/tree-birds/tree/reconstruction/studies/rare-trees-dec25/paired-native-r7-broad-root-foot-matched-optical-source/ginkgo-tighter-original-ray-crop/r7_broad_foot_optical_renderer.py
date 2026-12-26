#!/usr/bin/env python3
"""One actual matched or same-lens cropped f506 optical shot of the exact new R7 native scene.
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
NOTE="07 | Broad rooted cambial foot and living shoulders"
CONFIG={'ginkgo': {'name': 'Autumn-Gold-Ginkgo-Broad-Rooted-Foot-v5.2r7f.blend', 'title': 'Autumn Gold Ginkgo | Broad Rooted Foot V5.2r7f', 'edition': 'native-v5.2r7f-broad-root-foot', 'shot': 'adult-root-front-cropped', 'plan_sha': 'f82a1f69406fba75f15ce83f3275755296903f7060d74a4e8263c9e0a63d09cd', 'master': [72127693, 'c91c4270d5a0e12b6aa83246f3059fb8facd12cf289636510354fd47b578521e'], 'author': [8147, 'd1f0af1cd69f5efae92b00d6a7e3349eb78e01dd5913412a5ad9ad2b726bd408'], 'readback': [24911, '310806af940d71b8c4c8d92bfaa07a51eda9c662c758414eb5725c7010a4388a'], 'prior_master': 'ebba271bc7ca4c4fb53a4a7ff472b569d80dab34e1052df2e2d1d1caf66509fa', 'previous_png': 'f56f98ba279c867a0972680597e39ba5f609bad9dd6a2eca9601fdf70f68c36f', 'previous_witness': '9b55ecca9ef1946cf0c86a0aaf2f4db8a118a21bdbf76bc2e7a3858272836f04', 'previous_image_master': 'ebba271bc7ca4c4fb53a4a7ff472b569d80dab34e1052df2e2d1d1caf66509fa', 'previous_shot': 'adult-root-front-cropped', 'prior_scope': 'Distinct tighter source-proven R7 root-foot optical crop, same 768x512 original full ray lattice and exact existing f506 42mm camera, all seven roots and every measured lower trunk point retained. Original R7 larger crop timeout preserved; no same-scope retry, cap, quality, source or lens change. Previous actual R6 image region exactly comparable by crop, with disclosed OIDN different edge context.', 'crop': [172, 78, 552, 442], 'min_crop_margin': 16.0, 'crop_scope': 'Distinct tighter 380x364 inner crop from actual source-proven all-root bounds, same full 768x512 exact physical 42mm ray lattice and 16spp OIDN. Previous R6 native 522x416 image matching inner original rays; OIDN crop edge context differs. Larger R7 actual crop timeout retained.'}}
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
 need(a.shot==c["shot"] and sha(a.plan)==c["plan_sha"] and bpy.app.version==(4,3,2) and src.name==c["name"] and s.name==c["title"] and [src.stat().st_size,sha(src)]==c["master"]==[a.master_bytes,a.master_sha] and (s.frame_start,s.frame_end,s.render.fps)==(1,640,24),"actual exact newly authored and independent reopened R7 native source")
 need([a.author_native_receipt.stat().st_size,a.author_native_receipt_sha]==c["author"] and [a.native_readback.stat().st_size,a.native_readback_sha]==c["readback"] and a.previous_witness_sha==c["previous_witness"],"actual current exact author, stock readback and previous matched optical witness")
 ar=receipt(a.author_native_receipt,a.author_native_receipt_sha);rb=receipt(a.native_readback,a.native_readback_sha);previous=receipt(a.previous_witness,a.previous_witness_sha)
 embedded=json.loads(bpy.data.texts[NOTE].as_string());earlier=bpy.data.texts["06 | Living rounded root crests and fine fissures"].as_string()
 need(all(embedded[q]==ar[q]for q in embedded)and ar["new_master"]=={"name":src.name,"bytes":a.master_bytes,"sha256":a.master_sha} and ar["edition"]==rb["edition"]==c["edition"] and ar["prior_native_sha256"]==rb["prior_native_sha256"]==c["prior_master"] and rb["master_sha256"]==a.master_sha and rb["source_unchanged"] is True and rb["author_receipt_sha256"]==a.author_native_receipt_sha and all(ar[q]==rb[q]for q in ("actual_new_native_keys","actual_native_bark_fields","actual_native_curvilinear_chart","actual_native_grass","original_exact_scene_state")) and hashlib.sha256(earlier.encode()).hexdigest()==ar["original_exact_scene_state"]["prior_note_sha256"],"actual native exact broad rooted foot, true original prior chart/grass and independent stock provenance")
 cfg=json.loads(a.plan.read_bytes())["species"][k];shot=cfg["shots"]["adult-root-front"];frame_ix=shot["frame"];W,H=shot["resolution"]
 need(shot["view"]=="root" and frame_ix==506 and (W,H)==(768,512) and previous["source_sha256"]==c["previous_image_master"] and previous["frame"]==frame_ix and previous["shot"]==c["previous_shot"] and previous["samples"]==16 and previous["denoiser"]=="OPENIMAGEDENOISE","exact previously observed same r5 native lens/date/raster/quality")
 need(a.raw.is_dir() and not a.raw.is_symlink() and not list(a.raw.iterdir()),"fresh private optical artifacts only")
 s.frame_set(frame_ix);r=s.render;r.resolution_x=W;r.resolution_y=H;r.resolution_percentage=100
 bpy.context.view_layer.update();xyz=positions(s,cfg["native_surface_vertices"]);cam=temporary_camera(s,shot["eye"],shot["target"],shot["lens_mm"]);vs=[];root_counts={}
 for q in cfg["root_axis_ranges"]:
  row=xyz[expand(q["index_ranges"],cfg["native_surface_vertices"])];visible=row[row[:,2]>grade(row[:,0],row[:,1])+.004]
  need(len(visible)>10,"actual original individually embedded root shoulder present");vs.append(visible);root_counts[str(q["axis"])]=len(visible)
 trunk=xyz[expand(cfg["trunk_index_ranges"],cfg["native_surface_vertices"])];vs.append(trunk[(trunk[:,2]>=0)&(trunk[:,2]<.78)]);probe=np.concatenate(vs)
 bpy.context.view_layer.update();projection=fit(s,cam,probe);need(projection["inside_fraction"]>=.99,"actual inherited source root samples not silently cropped")
 camera={"location":list(cam.matrix_world.translation),"rotation_euler":list(cam.rotation_euler),"lens_mm":float(cam.data.lens),"sensor_height_mm":float(cam.data.sensor_height)}
 need(camera==previous["camera"],"actual lens exactly identical to genuine earlier matched r5, before native render")
 x0,y0,x1,y1=c["crop"];mn,mx=projection["uv_min"],projection["uv_max"];margins=(mn[0]*W-x0,mn[1]*H-y0,x1-mx[0]*W,y1-mx[1]*H);need(min(margins)>=c["min_crop_margin"] and projection["inside_fraction"]==1.,"exact same camera/ray density, all visible root shoulders and lower trunk fit chosen crop")
 def fraction(pixel,grid):
  # Blender RNA stores a binary32 border fraction. Place it at the first
  # representable value not below the exact intended full-raster boundary;
  # this preserves the integer ray lattice for non-binary-exact thirds.
  q=np.float32(pixel/grid)
  if float(q)*grid<pixel:q=np.nextafter(q,np.float32(np.inf))
  need(int(float(q)*grid)==pixel and abs(float(q)-pixel/grid)<1e-6,"exact requested integer native crop bound")
  return float(q)
 r.use_border=True;r.use_crop_to_border=True;r.border_min_x=fraction(x0,W);r.border_min_y=fraction(y0,H);r.border_max_x=fraction(x1,W);r.border_max_y=fraction(y1,H)
 need(tuple(int(float(v)*n)for v,n in zip((r.border_min_x,r.border_min_y,r.border_max_x,r.border_max_y),(W,H,W,H)))==(x0,y0,x1,y1),"actual integer native crop boundaries same primary rays")
 crop={"full_reference_resolution":[W,H],"pixel_bounds_bottom_origin_exclusive":[x0,y0,x1,y1],"output_resolution":[x1-x0,y1-y0],"actual_projected_margins_pixels":list(margins),"previous_actual_png_sha256":c["previous_png"],"scope":c["crop_scope"]};W,H=x1-x0,y1-y0
 r.engine="CYCLES";r.threads_mode="FIXED";r.threads=2;r.use_persistent_data=False;r.use_stamp=False;r.film_transparent=False
 r.image_settings.file_format="PNG";r.image_settings.color_mode="RGB";r.image_settings.color_depth="8";r.image_settings.compression=35
 cy=s.cycles;cy.device="CPU";cy.samples=16;cy.use_denoising=True;cy.denoiser="OPENIMAGEDENOISE";cy.denoising_input_passes="RGB_ALBEDO_NORMAL";cy.denoising_prefilter="ACCURATE";cy.denoising_use_gpu=False;cy.use_adaptive_sampling=True;cy.adaptive_min_samples=8;cy.adaptive_threshold=.042;cy.seed=4018;cy.use_animated_seed=False
 name=f"Cambial-{k}-{a.shot}-f{frame_ix:04d}.png";dest=a.raw/name;need(not dest.exists(),"new private image only");r.filepath=str(dest)
 bpy.ops.render.render(write_still=True)
 need(dest.is_file() and 1024<dest.stat().st_size<4_000_000 and sha(src)==a.master_sha,"actual native image saved and immutable source exact")
 data={"schema":"anuxeve.rare-tree.r7-broad-foot-matched-root-lens-native-optics.v1","species":k,"edition":c["edition"],"shot":a.shot,"frame":int(frame_ix),"view":"root","source_sha256":a.master_sha,"source_unchanged":True,"plan_sha256":c["plan_sha"],"geometry_proof_sha256":ar["geometry_proof_sha256"],"chart_proof_sha256":ar["chart_proof_sha256"],"turf_proof_sha256":ar["turf_proof_sha256"],"native_author_receipt_sha256":a.author_native_receipt_sha,"native_readback_sha256":a.native_readback_sha,"previous_native_png_sha256":c["previous_png"],"previous_native_witness_sha256":a.previous_witness_sha,"previous_optical_scope":c["prior_scope"],"width":W,"height":H,"crop":crop,"samples":16,"denoiser":"OPENIMAGEDENOISE","growth_age":float(s["Growth age"]),"season_clock":float(s["Season clock"]),"projection":projection,"root_axes":root_counts,"camera":camera,"raw_png":{"file":name,"bytes":dest.stat().st_size,"sha256":sha(dest)},"scope":"One actual native same inherited physical lens and integer rays, R7 broad rooted wood foot with unchanged prior material/ground source. No master change, no art acceptance, film or transfer claim."}
 with (a.raw/"Native-Cambial-Review-Witness.json").open("x") as witness_file:json.dump(data,witness_file,sort_keys=True,indent=2)
 print("RARE_NATIVE_FILM_SAMPLE "+json.dumps({"frame":int(frame_ix),"file":name,"sha256":data["raw_png"]["sha256"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
