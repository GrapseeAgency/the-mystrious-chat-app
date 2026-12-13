"""Lossless-frame integrity and decode check; FFmpeg encodes the native PNGs in order."""
import numpy as np
from pathlib import Path
import hashlib,sys,subprocess,json
from PIL import Image
p=Path(sys.argv[1]);clip=Path('Kasumi-One-Flower-at-a-Time.mp4')
specs=[list(map(int,z.split(':'))) for z in (Path(__file__).parent/'pacing.txt').read_text().splitlines() if z]
frames=[(f,cam) for cam,a,b,c,n in specs for f in range(a,b+1,c)]
fps=15
files=sorted(p.glob('Kasumi-*.png'))
assert [int(z.stem[-4:]) for z in files]==[f for f,c in frames]
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert len({h(file) for file in files})==len(files)
framesizes=[];avgdelta=[];prev=None;proof=[]
for file,(f,cam) in zip(files,frames):
 with Image.open(file) as im:
  assert im.size==(432,576)
  data=np.array(im.convert('RGB'),dtype='int16')
 assert data.std()>3,f
 if prev is not None:avgdelta.append(float(abs(data-prev).mean()))
 prev=data;proof.append({'frame':f,'camera':cam,'png_sha256':h(file)})
subprocess.run(['ffmpeg','-loglevel','error','-framerate',str(fps),'-pattern_type','glob','-i',str(p/'Kasumi-*.png'),'-vf','format=yuv420p','-c:v','libx264','-threads','2','-preset','medium','-crf','13','-movflags','+faststart','-an','-y',str(clip)],check=True)
subprocess.run(['ffmpeg','-v','error','-xerror','-threads','2','-i',str(clip),'-f','null','-'],check=True)
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,r_frame_rate,duration,nb_frames','-of','json',str(clip)]))['streams'][0]
assert int(probe['nb_frames'])==len(files) and probe['r_frame_rate']==str(fps)+'/1'
report={'preview':probe,'master_sha256':h(Path('Wisteria-Kasumi.blend')),'movie_sha256':h(clip),'distinct_source_pngs':len(files),'minimum_adjacent_mean_rgb_change_8bit':min(avgdelta),'camera_start_end_step_samples':specs,'frames':proof}
Path('movie-check.json').write_text(json.dumps(report,indent=2))
print(probe)
