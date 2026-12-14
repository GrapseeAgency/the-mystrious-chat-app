"""Check representative UI patches on all four registered portrait PNGs."""
from pathlib import Path
import sys,json,subprocess
frames,out=map(Path,sys.argv[1:])
areas={'system strip':(0,0,390,32),'avatar centre':(32,230,54,54),'name':(105,270,97,38),'profile text column':(18,362,179,375),'tabs':(12,333,264,24),'home indicator':(137,832,116,9)}
checks={}
for label,(x,y,w,h) in areas.items():
    data=subprocess.check_output(['ffmpeg','-loglevel','error','-threads','1','-pattern_type','glob','-i',str(frames/'Profile-*.png'),'-vf',f'crop={w}:{h}:{x}:{y}','-f','framemd5','-'],text=True)
    hashes=[v.split(',')[-1].strip() for v in data.splitlines()if v and not v.startswith('#')]
    assert len(hashes)==4 and len(set(hashes))==1
    checks[label]=dict(x=x,y=y,width=w,height=h,unique_lossless_crops=len(set(hashes)),first_md5=hashes[0])
out.write_text(json.dumps(dict(scope='Representative rectangles at the 390 by 844 layout only. Does not assess real-device touch or contrast.',frame_count=4,areas=checks),indent=2))
print({k:q['unique_lossless_crops']for k,q in checks.items()})




