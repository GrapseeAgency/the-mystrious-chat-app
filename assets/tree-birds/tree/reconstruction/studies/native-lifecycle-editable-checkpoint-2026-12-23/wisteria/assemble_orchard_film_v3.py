"""Join only all 288 audited frames into the final 18-second native Wisteria film."""
import argparse,hashlib,json,os,re,resource,shutil,subprocess
from pathlib import Path
import orchard_film_queue_v3 as q

MOVIE="Wisteria-Orchard-Native-Lifecycle-v3.mp4"
def main():
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument("shards",type=Path);a.add_argument("out",type=Path);z=a.parse_args()
 z.out=z.out.absolute()
 q.need(z.out.parent.is_dir() and not z.out.parent.is_symlink() and not z.out.exists() and not z.out.is_symlink(),"Fresh output directory")
 q.need(shutil.disk_usage(z.out.parent).free>=1024*2**20,"Fresh encoder scratch floor")
 parts=q.collect(z.shards.absolute())
 z.out.mkdir(mode=0o700)
 links=z.out/"inputs";links.mkdir(mode=0o700)
 work=z.out/"encoder-only";work.mkdir(mode=0o700)
 mp=z.out/MOVIE;h=work/"visible-rgb.framemd5"
 ff=Path("/usr/bin/ffmpeg");probe=Path("/usr/bin/ffprobe")
 def restrict():
  resource.setrlimit(resource.RLIMIT_AS,(4*2**30,4*2**30))
  resource.setrlimit(resource.RLIMIT_FSIZE,(32*2**20,32*2**20))
  resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 def run(cmd,seconds):
  env=dict(PATH="/usr/bin:/bin",LANG="C.UTF-8",HOME=str(work),TMPDIR=str(work))
  result=subprocess.run(cmd,cwd=work,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,timeout=seconds,preexec_fn=restrict,check=True)
  q.need(len(result.stdout)+len(result.stderr)<=32*1024,"Encoder diagnostic bound")
  return result.stdout
 ok=False
 try:
  for i,(p,row) in enumerate(parts):
   q.need(row["film_index"]==i and not p.is_symlink(),"Wrong link identity")
   dest=links/f"v3-{i:04d}.png"
   os.link(p,dest,follow_symlinks=False)
  # Dual output: per-sample RGB fingerprints before compression, plus the final
  # H.264. No fps filter, motion estimation, interpolation, retiming or overlays.
  common=[str(ff),"-nostdin","-hide_banner","-v","error","-protocol_whitelist","file,pipe","-threads","2",
          "-framerate","16","-start_number","0","-f","image2","-i",str(links/"v3-%04d.png")]
  run(common+["-map","0:v:0","-an","-frames:v","288","-fps_mode","passthrough",
              "-c:v","libx264","-threads","2","-preset","medium","-crf","18","-pix_fmt","yuv420p",
              "-map_metadata","-1","-movflags","+faststart",str(mp),
              "-map","0:v:0","-an","-frames:v","288","-fps_mode","passthrough",
              "-c:v","rawvideo","-threads","2","-pix_fmt","rgb24","-f","framemd5",str(h)],240)
  rows=[x.split(",") for x in q.read(h,128*1024).decode("ascii").splitlines() if not x.startswith("#")]
  q.need(len(rows)==288 and all(len(r)==6 and int(r[2])==i and int(r[3])==1 and int(r[4])==q.WIDTH*q.HEIGHT*3
        and re.fullmatch(r"[0-9a-f]{32}",r[5].strip()) for i,r in enumerate(rows)),"Wrong pre-encode RGB or timestamps")
  q.need(len({r[5].strip() for r in rows})==288,"Identical decoded pictures; no frozen duplicates allowed")
  metadata=json.loads(run([str(probe),"-v","error","-protocol_whitelist","file","-count_frames",
       "-show_entries","stream=codec_name,width,height,pix_fmt,r_frame_rate,avg_frame_rate,nb_read_frames,duration:format=duration",
       "-print_format","json",str(mp)],100))
  streams=metadata["streams"]
  q.need(len(streams)==1,"Unexpected extra streams")
  f=streams[0]
  q.need((f["codec_name"],f["width"],f["height"],f["pix_fmt"],f["r_frame_rate"],f["avg_frame_rate"],
          int(f["nb_read_frames"]),float(f["duration"]),float(metadata["format"]["duration"]))
         ==("h264",q.WIDTH,q.HEIGHT,"yuv420p","16/1","16/1",288,18.0,18.0),"Decoded duration/count discrepancy")
  runs=q.collect(z.shards.absolute())
  q.need([r["sha256"] for _,r in runs]==[r["sha256"] for _,r in parts],"Source frames changed during encode")
  report=dict(contract="wisteria.native.film.v3",title="Wisteria orchard life cycle",source_blender_sha256=q.SCENE,
              renderer_sha256=q.RENDER,video_sha256=q.sha(mp,32*2**20),video_bytes=mp.stat().st_size,
              width=q.WIDTH,height=q.HEIGHT,fps=16,frames=288,duration_seconds=18.0,codec="h264",
              native_timeline=[dict(index=r["film_index"],source_frame=r["source_frame"],
                                    sha256=r["sha256"]) for _,r in parts])
  (z.out/"film-receipt.json").write_text(json.dumps(report,sort_keys=True,separators=(",",":"))+"\n")
  print(json.dumps({k:v for k,v in report.items() if k!="native_timeline"},sort_keys=True));ok=True
 finally:
  shutil.rmtree(links)
  shutil.rmtree(work)
  if not ok and mp.is_file():mp.unlink()
if __name__=="__main__":main()
