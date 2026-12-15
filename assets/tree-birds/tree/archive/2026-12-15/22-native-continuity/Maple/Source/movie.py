"""Turn chronologically sampled, native Cycles images into a silent small-screen study."""
from pathlib import Path
import sys,subprocess,json,hashlib,tempfile
from PIL import Image
root=Path(__file__).resolve().parent.parent
folder=Path(sys.argv[1]).resolve()
dest=root/'Maple-After-the-Rain.mp4'
timeline=json.loads((folder/'timeline.json').read_text())
fps=12
parent=Path(sys.argv[2]).resolve()
previous=parent/'Maple-Paired-Buds.mp4'
receipt=json.loads((parent/'checks/movie.json').read_text())
assert len(timeline)>0 and all(a[0]<b[0]for a,b in zip(timeline,timeline[1:]))
def digest(v):return hashlib.sha256(v).hexdigest()
assert digest(previous.read_bytes())==receipt['movie_sha256']=='13e8db9653afbf9cbded3a9a8468a81de4d7de24d75f552cb8c4c9deae944d65'
assert timeline[0][0]>receipt['frames'][-1]['blender_frame']
sources=[(time,lens,folder/('maple-%03d.png'%j),'direct')for j,(time,lens)in enumerate(timeline)]
for lens,times in [('F',[2781,2797,2824,2897,2940]),('AX',[2836]),('AV',[2843]),('AW',[2853,2864])]:
    for t in times:
        path=root/'proof'/('Maple-%04d.png'%t if lens=='F'else 'Study-%s-%04d.png'%(lens,t))
        sources.append((t,lens,path,'full frame reduced'))
sources.sort()
assert len(sources)==33 and all(x[0]<y[0]for x,y in zip(sources,sources[1:]))
tool=['ffmpeg','-y','-nostdin','-loglevel','error','-threads','2','-filter_threads','1']
poses=[]
for j,(frame,lens,original,kind)in enumerate(sources):
    f=folder/('cut-%03d.png'%j)
    with Image.open(original)as im:assert im.size[0]*3==im.size[1]*4
    if kind=='direct':f.write_bytes(original.read_bytes())
    else:subprocess.run(tool+['-i',str(original),'-vf','scale=512:384:flags=lanczos','-frames:v','1',str(f)],check=True)
    with Image.open(f) as im:
        width,height=im.size
        assert (width,height)==(512,384)
        pixels=digest(im.convert('RGB').tobytes())
        poses.append(dict(index=len(receipt['frames'])+j,source_camera=lens,source_frame=frame,pixels=pixels,
            origin=kind,source_file=original.name,source_sha256=digest(original.read_bytes())))
assert len({a['pixels']for a in poses})==len(poses)
second=folder/'new-turn.mp4'
subprocess.run(tool+['-framerate',str(fps),'-start_number','0','-i',str(folder/'cut-%03d.png'),'-frames:v',str(len(poses)),
    '-c:v','libx264','-preset','slow','-threads','2','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart','-an',str(second)],check=True)
playlist=folder/'cuts.ffconcat'
playlist.write_text("ffconcat version 1.0\n"+''.join("file '"+str(f)+"'\n" for f in (previous,second)))
subprocess.run(tool+['-f','concat','-safe','0','-i',str(playlist),'-c','copy','-movflags','+faststart',str(dest)],check=True)
n=len(poses)+len(receipt['frames'])

measure=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
    'stream=codec_name,width,height,nb_frames,duration,avg_frame_rate','-of','json',str(dest)]))['streams'][0]
assert (measure['width'],measure['height'])==(width,height) and int(measure['nb_frames'])==n
assert abs(float(measure['duration'])-n/fps)<.001 and measure['avg_frame_rate']==str(fps)+'/1'
counts=subprocess.check_output(tool+['-xerror','-i',str(dest),'-f','framemd5','-']).decode()
checks=[row.split(',')[-1].strip()for row in counts.splitlines()if row and row[0]!='#']
assert len(checks)==len(set(checks))==n
old=[x['encoded_frame_decoded_md5']for x in receipt['frames']]
assert checks[:len(old)]==old
for p,c in zip(poses,checks[len(old):]):p['decoded_md5']=c
detail=root/'Maple-New-Growth.mp4'
subprocess.run(tool+['-framerate','6','-start_number','0','-i',str(folder/'cut-%03d.png'),'-frames:v',str(len(poses)),
    '-c:v','libx264','-preset','slow','-threads','2','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart','-an',str(detail)],check=True)
small=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
    'stream=codec_name,width,height,nb_frames,duration,avg_frame_rate','-of','json',str(detail)]))['streams'][0]
assert int(small['nb_frames'])==len(poses)and abs(float(small['duration'])-len(poses)/6)<.001
raw=subprocess.check_output(tool+['-xerror','-i',str(detail),'-f','framemd5','-']).decode()
study=[row.split(',')[-1].strip()for row in raw.splitlines()if row and row[0]!='#']
assert len(study)==len(set(study))==len(poses)
for p,c in zip(poses,study):p['detail_md5']=c
(root/'checks/movie.json').write_text(json.dumps(dict(stream=measure,sha256=digest(dest.read_bytes()),
    consecutive_unique_decoded_frames=len(set(checks)),timing='Compressed scene time, chronological camera cuts, no interpolation, no optical flow.',
    detail_stream=small,detail_sha256=digest(detail.read_bytes()),previous_unchanged=receipt,continuation=poses),indent=2))
print(measure)
