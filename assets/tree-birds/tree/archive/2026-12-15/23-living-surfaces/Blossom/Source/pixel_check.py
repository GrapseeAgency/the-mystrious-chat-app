"""Separate optical check. Decode the RGB pixels with ImageMagick 7.
Output compares exact matched images, not a claim about sensed bark physiology.
"""
import sys,math,json,struct,subprocess
from pathlib import Path
p=Path(__file__).resolve().parent.parent/'Proof'
B=json.loads((p/'Before/before.json').read_text())['frames']
S={r['file']:r for r in json.loads((p/'Studio/studio.json').read_text())['frames']}
def rgb(f):return subprocess.check_output(['magick',str(f),'-colorspace','sRGB','-depth','8','RGB:-'])
reports=[]
for old in B:
 new=S[old['file']];w,h=old['size']
 assert all(new[k]==old[k]for k in ('size','view','frame','samples','matrix','optics','station'))
 before=rgb(p/'Before'/old['file']);after=rgb(p/'Studio'/old['file'])
 assert len(before)==len(after)==w*h*3
 shifts=[max(abs(before[i+j]-after[i+j])for j in range(3))for i in range(0,len(before),3)]
 report=dict(frame=old['frame'],view=old['view'],width=w,height=h,mean_max_channel_delta=round(sum(shifts)/len(shifts),4),
     exact_matches=sum(v==0 for v in shifts),pixels_changed_by_at_least_12=sum(v>=12 for v in shifts),source_file=old['file'])
 assert report['exact_matches']<=w*h
 reports.append(report)
assert max(r['pixels_changed_by_at_least_12'] for r in reports if r['frame']>=1327)>1000
data=dict(pairs=reports,scope='Whole-image RGB channel differences of matched native renders. Denoising may propagate faint changes beyond bark edges. The checks establish a visible change with an unchanged camera, not photometric realism.')
dest=p/'Matched-Pixels.json'
if '--verify' in sys.argv:assert data==json.loads(dest.read_text())
else:dest.write_text(json.dumps(data,indent=2))
print('PASS',len(reports),'registered RGB image pairs')
