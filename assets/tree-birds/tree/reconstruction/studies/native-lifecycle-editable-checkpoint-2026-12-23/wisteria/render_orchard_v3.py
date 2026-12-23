"""Native optics. Root separately authorizes one OIDN macro proof or one film shard."""
import argparse,hashlib,json,math,sys,time
from pathlib import Path
import bpy

DONOR="7af1ba1e0fc0c3223eb2bfe4045e5d0859314b395b158e946331249e7eff91fb"
def need(b,msg):
 if not b:raise RuntimeError(msg)
def sha(f):
 with f.open("rb") as h:return hashlib.file_digest(h,"sha256").hexdigest()
def film_map(i):
 # 288 individually evaluated source frames at 16fps = 18 real seconds.
 # Preserve extra screen time during the actual flower-opening camera passage.
 marks=((0,1),(60,200),(99,272),(131,343),(177,472),(218,590),(245,664),(287,809))
 for (u,f),(v,g) in zip(marks,marks[1:]):
  if u<=i<=v:return round(f+(g-f)*(i-u)/(v-u))
 raise ValueError("Clip timeline")
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("mode",choices=("proof","film"));p.add_argument("scene",type=Path)
 p.add_argument("digest");p.add_argument("out",type=Path)
 p.add_argument("--first",type=int,default=0);p.add_argument("--count",type=int,default=1)
 a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
 need(a.scene.is_file() and not a.scene.is_symlink() and a.scene.name=="Wisteria-Orchard-Native-Lifecycle-v3.blend"
      and a.scene.stat().st_size<=128*2**20 and sha(a.scene)==a.digest,"Exact authorized v3 Blender source")
 need(bpy.app.version==(4,3,2) and not bpy.data.filepath and not bpy.context.preferences.filepaths.use_scripts_auto_execute,"Exact factory runtime")
 need(a.out.is_dir() and not a.out.is_symlink() and not any(a.out.iterdir()),"Exact new output folder")
 timer=time.monotonic()
 need(bpy.ops.wm.open_mainfile(filepath=str(a.scene),load_ui=False,use_scripts=False)=={"FINISHED"},"v3 source failed to reopen")
 s=bpy.context.scene
 need(s.name=="Wisteria | orchard life cycle v3" and s["source_floret_digest"]==DONOR
      and s["mature_flower_instance_count"]==87 and not bpy.data.libraries and s.camera and
      s.render.engine=="CYCLES" and s.cycles.device=="CPU" and s.render.threads==2
      and all(i.source=="GENERATED" or i.type=="RENDER_RESULT" for i in bpy.data.images),"Native scene/donor/resources mismatch")
 s.render.resolution_x=384;s.render.resolution_y=682;s.render.resolution_percentage=100
 s.render.image_settings.file_format="PNG";s.render.image_settings.color_mode="RGB"
 s.render.image_settings.compression=14
 s.cycles.samples=16;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.036
 s.cycles.adaptive_min_samples=8;s.cycles.max_bounces=5
 s.cycles.use_denoising=True;s.cycles.denoiser="OPENIMAGEDENOISE"
 s.cycles.denoising_prefilter="ACCURATE";s.cycles.denoising_input_passes="RGB_ALBEDO_NORMAL"
 s.cycles.denoising_use_gpu=False
 if a.mode=="proof":
  need((a.first,a.count)==(0,1),"Single only");queue=[(99,272)]
 else:
  need(0<=a.first<288 and 1<=a.count<=8 and a.first+a.count<=288,"Eight true frames per supervised shard ceiling")
  queue=[(i,film_map(i)) for i in range(a.first,a.first+a.count)]
 need(all(1<=f<=816 for _,f in queue),"Outside continuous authored timeline")
 result=[]
 for i,f in queue:
  start=time.monotonic();s.frame_set(f)
  if a.mode=="proof":
   flowers=[q for q in s.objects if q.name.startswith("New rooted raceme ")]
   need(len(flowers)==87 and all(max(o.scale)>.07 for o in flowers) and abs(s.camera.data.ortho_scale-2.42)<.03,
        "Spring macro exact camera/live blossom context")
  path=a.out/f"v3-{i:04d}.png"
  s.render.filepath=str(path)
  bpy.ops.render.render(write_still=True)
  need(path.is_file() and path.stat().st_size<3*2**20,"Exact bounded render")
  result.append(dict(film_index=i,source_frame=f,file=path.name,bytes=path.stat().st_size,
                     sha256=sha(path),seconds=round(time.monotonic()-start,3)))
  print("V3_RENDER_FRAME "+json.dumps(result[-1],sort_keys=True),flush=True)
 need(sha(a.scene)==a.digest,"Scene digest changed")
 with (a.out/"receipt.json").open("x") as h:
  json.dump(dict(width=384,height=682,samples=16,source_sha256=a.digest,real_output_fps=16,
                 mode=a.mode,frames=result,elapsed=round(time.monotonic()-timer,3)),h,sort_keys=True)
if __name__=="__main__":main()
