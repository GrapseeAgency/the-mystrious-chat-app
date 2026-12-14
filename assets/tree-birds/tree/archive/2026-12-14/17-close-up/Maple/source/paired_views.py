"""A companion study, not the native-motion cut. 21 pairs of intact Blender stills.
Run python3 source/paired_views.py path/to/temporary-pages  (inside this package).
Requires Inkscape, DejaVu fonts, FFmpeg/ffprobe with libx264 and the ssim filter.
Use --preview to render sample plates only. The SVGs are scratch files because they
resolve original source locations; all artwork sources are in proof/ and this script.
"""
from pathlib import Path
import argparse, hashlib, html, json, os, re, struct, subprocess
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('scratch',type=Path)
p.add_argument('--preview',action='store_true')
arg=p.parse_args()
root=Path(__file__).resolve().parent.parent
temp=arg.scratch.resolve()
temp.mkdir(exist_ok=True,parents=True)
out=root/'Maple-From-Crown-to-Edge.mp4'
report=root/'checks'/'paired_views.json'
pages=[
 (1, 'F',760,'A leader rises','Two side shoots flank a slender stem.','Seedling','Young tree'),
 (1260,'V',1260,'The first fork','A thin branch meets the young trunk.','Crown','Fork'),
 (1801,'V',1801,'Wood fills the fork','Its base broadens with the trunk.','Crown','Fork'),
 (2486,'AG',2479,'Before the canopy','Look below the twig for a tiny red flower.','Crown','Flower'),
 (2486,'AL',2486,'A flower opens','Pale petals sit between the red sepals.','Crown','Flower'),
 (2486,'AG',2495,'The sepals turn back','The centre darkens as the flower ages.','Crown','Flower'),
 (2546,'O',2522,'The first keys','Paired wings form under the leaves.','Crown','Fruit'),
 (2546,'AM',2546,'The older wood','Fine pale rims catch light across the bark.','Crown','Bark'),
 (2546,'O',2561,'Wings in the shade','Each wing now extends past its seed.','Crown','Fruit'),
 (2546,'AH',2561,'A leaf in summer','Follow this point on the twig into spring.','Crown','Leaf site'),
 (2596,'AH',2596,'Autumn colour','The same leaf turns amber.','Crown','Leaf site'),
 (2596,'AJ',2596,'A closer look','Fine teeth break up the edge of each lobe.','Crown','Leaf edge'),
 (2596,'AH',2606,'The last fans','Gaps open in the crown as leaves fall.','Crown','Leaf site'),
 (2645,'AH',2645,'Bare wood','A small bud remains on the twig.','Crown','Leaf site'),
 (2670,'AD',2657,'Between two scales','A closer look at the bud on that twig.','Crown','Bud'),
 (2670,'AD',2666,'A folded blade','The new leaf opens along the ribs.','Crown','Leaf'),
 (2670,'AD',2671,'A new palm','The lobes of this spring’s leaf part.','Crown','Leaf'),
 (2727,'AE',2680,'A growing tip','Watch the twig on the right.','Crown','Shoot'),
 (2727,'AE',2698,'Opposite pairs','The same twig reaches further left.','Crown','Shoot'),
 (2727,'AE',2720,'This year’s wood','The shoot now crosses the sky.','Crown','Shoot'),
 (2727,'AN',2772,'At the second pair','The wood thickens beneath young leaves.','Crown','Leaf pair')]
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def which(cam,frame):
    f=root/'proof'/('Maple-%04d.png'%frame if cam=='F' else 'Study-%s-%04d.png'%(cam,frame))
    with f.open('rb') as fp:
        a=fp.read(24)
        assert a[:8]==b'\x89PNG\r\n\x1a\n'
        w,h=struct.unpack('>II',a[16:])
        assert w*3==h*4 and w>=872
    return f
def label(x,y,text,size,colour='#1d322a',bold=False,end=False,tracking=0,face='Sans'):
    weight='bold' if bold else 'normal';anchor='end' if end else 'start'
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="DejaVu {face}" font-size="{size}" fill="{colour}" font-weight="{weight}" letter-spacing="{tracking}">{html.escape(text)}</text>'
def image(f,y):
    return f'<image x="32" y="{y}" width="872" height="654" xlink:href="{html.escape(f.as_uri())}"/>'
def on_frame(cam,frame,name,f):return dict(subject=name,camera=cam,frame=frame,path=f.relative_to(root).as_posix(),sha256=digest(f))
def plate(index,entry):
    f,cam,t,title,caption,top,bottom=entry
    first=which('F',f);second=which(cam,t)
    head='#943d23';body='#3e5046'
    svg=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="936" height="1664" viewBox="0 0 936 1664">',
        '<rect width="936" height="1664" fill="#f7f4ec"/>',
        label(32,57,'JAPANESE MAPLE    /    STILL STUDY',25,head,True,False,1.5),
        label(904,57,'%02d    /    %02d'%(index+1,len(pages)),25,head,True,True,1),
        label(29,135,title,57,face='Serif'),image(first,168),
        label(32,886,caption,34,body),image(second,924),
        label(32,1631,top.upper()+'    F %04d'%f,26,body,True,False,1),
        label(904,1631,bottom.upper()+'    %s %04d'%(cam,t),26,body,True,True,1),
        '<rect x="0" y="1657" width="%g" height="7" fill="#943d23"/>'%((index+1)*936/len(pages)),'</svg>']
    dest=temp/('page-%02d.svg'%index)
    dest.write_text('\n'.join(svg))
    png=dest.with_suffix('.png')
    subprocess.run(['inkscape',str(dest),'--export-filename='+str(png)],check=True)
    print(index,title,flush=True)
    return dict(time_seconds=2*index,title=title,caption=caption,upper=on_frame('F',f,top,first),lower=on_frame(cam,t,bottom,second),plate_sha256=digest(png))
os.environ['OMP_NUM_THREADS']='1'
rows=[plate(i,x) for i,x in enumerate(pages)if not arg.preview or i in (0,3,5,17)]
if arg.preview:raise SystemExit
fps=24;hold=2
ff=['ffmpeg','-v','error','-nostdin','-y','-filter_threads','1','-filter_complex_threads','1','-threads','1']
source=str(temp/'page-%02d.png')
subprocess.run(ff+['-framerate','1/2','-i',source,'-vf','fps=24,format=yuv420p','-frames:v',str(fps*hold*len(rows)),
    '-c:v','libx264','-preset','fast','-tune','stillimage','-threads','1','-g','48','-sc_threshold','0','-crf','19',
    '-x264-params','rc-lookahead=6:bframes=3:sync-lookahead=0:ipratio=1.0:mbtree=0','-an','-movflags','+faststart',str(out)],check=True)
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
    'stream=codec_name,width,height,nb_frames,duration,avg_frame_rate','-of','json',str(out)]))['streams'][0]
assert meta['width']==936 and meta['height']==1664 and meta['avg_frame_rate']=='24/1'
assert int(meta['nb_frames'])==fps*hold*len(rows) and abs(float(meta['duration'])-hold*len(rows))<.001
# Compare the decoded middle frame of every hold with the exact registration plate.
fil=r'[0:v]select=eq(mod(n\,48)\,24),setpts=N/(24*TB)[movie];[1:v]format=yuv420p,setpts=N/(24*TB)[paper];[movie][paper]ssim=stats_file=ssim.txt:shortest=1'
subprocess.run(ff+['-xerror','-i',str(out),'-threads','1','-framerate','24','-i',source,'-filter_complex',fil,
    '-frames:v',str(len(rows)),'-f','null','-'],cwd=temp,check=True)
values=[float(x)for x in re.findall(r'All:([0-9.]+)',(temp/'ssim.txt').read_text())]
assert len(values)==len(rows)and min(values)>.95,values
for row,v in zip(rows,values):row['decoded_middle_frame_ssim']=v
assert len({r['plate_sha256']for r in rows})==len(rows)
record=dict(metadata=meta,movie_sha256=digest(out),duration_per_pair_seconds=2,pages=rows,
    scope='A portrait succession of pairs of unretouched Cycles stills. Two seconds per page, full image area fitted proportionally. The two source dates are printed separately. No synthetic motion, no claim that each pair uses the same frame.')
report.write_text(json.dumps(record,indent=2,ensure_ascii=False))
print(meta,'Minimum central-frame SSIM',min(values))


