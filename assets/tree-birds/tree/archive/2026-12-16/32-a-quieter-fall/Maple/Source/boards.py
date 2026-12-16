"""Native before/after views, quiet ground and the same old tree."""
import json,numpy as np,subprocess,hashlib
from pathlib import Path
from PIL import Image
from html import escape
r=Path(__file__).resolve().parent.parent;P=r/'Proof';H=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
def get(group,t):
 q,=list((P/group).glob('*-'+t+'.png'))
 return q
def read(q):return json.loads(q.with_suffix('.json').read_text())
def compare(ga,gb,t):
 a,b=[get(x,t)for x in (ga,gb)];x,y=read(a),read(b)
 fields=('frame','camera','scene','view','resolution','ortho','lens','world','fstop','use_dof','exposure','samples')
 assert all(x[k]==y[k]for k in fields),(ga,gb,t,[(k,x[k],y[k])for k in fields if x[k]!=y[k]])
 p=np.asarray(Image.open(a).convert('RGB'),dtype='f');q=np.asarray(Image.open(b).convert('RGB'),dtype='f')
 d=np.abs(p-q);peak=float(d.max());m=float(d.mean())
 return dict(view=t,before=H(a),after=H(b),same_native_optics=True,mean_rgb_difference=m,peak_channel_difference=peak,exact_image=peak==0.)
wide=[compare('old-match','match',f'MC{v:04d}')for v in range(2982,3004,4)]
near=[compare('close-old','close-match',f'LC{v:04d}')for v in (2979,2984,2989)]
untouched=[compare('control-old','outcome',f'MC{v:04d}')for v in (2930,3004,3026)]
assert all(q['exact_image']for q in untouched)
assert sum(q['mean_rgb_difference']>.10 for q in wide)>=3
assert sum(q['mean_rgb_difference']>.025 for q in near)>=2
(r/'checks'/'native-matched-photos.json').write_text(json.dumps(dict(whole_portrait=wide,close=near,unchanged_other_seasons=untouched),indent=2))
def layout(fn,title,aside,caption,rows,nx,ny,portrait):
 w,h=(264,572)if portrait else(437,328)
 out=38;gap=16;top=143;stride=h+66
 W=out*2+nx*w+(nx-1)*gap;H=top+ny*stride+45
 root=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}">',
       f'<rect width="{W}" height="{H}" fill="#f5f2e9"/>']
 def t(a,b,s,k=18,c='#29382b',f='DejaVu Sans',weight='normal',a0='start'):
  root.append(f'<text x="{a}" y="{b}" font-size="{k}" fill="{c}" font-weight="{weight}" font-family="{f}" text-anchor="{a0}">{escape(s)}</text>')
 t(out,45,'ANUXEVE  /  JAPANESE MAPLE',16,'#985a3e',weight='bold');t(out,111,title,47,f='DejaVu Serif')
 t(W-out,109,aside,17,a0='end')
 for i,(p,k,q)in enumerate(rows):
  x=out+(i%nx)*(w+gap);y=top+(i//nx)*stride
  root.append(f'<rect x="{x-1}" y="{y-1}" width="{w+2}" height="{h+2}" fill="#bcbcaa"/>')
  root.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" xlink:href="{p.relative_to(r).as_posix()}"/>')
  t(x,y+h+28,k,17,weight='bold');t(x,y+h+49,q,13,'#8f543e')
 t(out,H-24,caption,17)
 root.append('</svg>');o=r/(fn+'.svg');o.write_text('\n'.join(root),encoding='utf-8')
 subprocess.run(['inkscape',str(o),'--export-filename='+str(o.with_suffix('.png'))],check=True)
def cards(g,p):return [(get(g,t),caption,t)for t,caption in p]
def pairs(a,b,arr,labels):
 return sum((cards(a,[(key,labels[0])])+cards(b,[(key,labels[1])])for key in arr),[])
layout('Maple-A-Quieter-Fall','A quieter fall','BEFORE / AFTER AT THE SAME NATIVE FRAME',
 'The same canopy and leaf blades. The shorter individual trips leave fewer leaves hanging in the same curtain.',
 pairs('old-match','match',('MC2982','MC2986','MC2990'),('Original fall','Varied shorter flights')),6,1,True)
layout('Maple-Same-Leaf-Bed','The same leaf bed','CLOSE VIEW / MATCHED LENS AND DATES',
 'Shorter flights above the same moss, with the original landing dates unchanged.',
 pairs('close-old','close-match',('LC2979','LC2984','LC2989'),('Previous air','Quieter air')),2,3,False)
layout('Maple-From-Wing-to-Next-Leaf','From wing to next leaf','THE EXACT SAME NATIVE MAPLE',
 'The childhood tree, settled winter and new spring stay intact; the changed movement is limited to the adult fall.',
 cards('retained',[('MO0001','Fallen wing'),('MC0365','The young maple'),('MC2400','The older crown')])+
 cards('match',[('MC2986','A quieter fall')])+cards('outcome',[('MC3004','Original settled winter'),('MC3026','Original fresh spring')]),6,1,True)
