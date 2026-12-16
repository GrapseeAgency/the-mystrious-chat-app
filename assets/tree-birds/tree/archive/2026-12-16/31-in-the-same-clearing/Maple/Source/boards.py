"""Physical render comparisons and editorial plates for the same maple."""
from pathlib import Path
from PIL import Image,ImageChops
from html import escape
import numpy as np,json,subprocess,hashlib
r=Path(__file__).resolve().parent.parent;P=r/'Proof'
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def get(area,t):
 p,=list((P/area).glob('*-'+t+'.png'))
 return p
def variants(a,b,x,y,same_camera):
 old,new=get(a,x),get(b,y)
 read=lambda p:json.loads(p.with_suffix('.json').read_text())
 q,w=read(old),read(new)
 keys=['scene','frame','resolution','samples','exposure']
 if same_camera:keys+=['world','ortho','lens','use_dof','fstop']
 assert all(q[k]==w[k]for k in keys),(a,x,[(k,q[k],w[k])for k in keys if q[k]!=w[k]])
 im=np.asarray(Image.open(old).convert('RGB'),dtype='f');v=np.asarray(Image.open(new).convert('RGB'),dtype='f')
 delta=float(np.abs(im-v).mean())
 def energy(Z):
  Y=np.abs(np.diff(Z,axis=0)).mean(2)
  Ht,Wt=Y.shape
  a=Y[round(.63*Ht):round(.93*Ht),round(.10*Wt):round(.90*Wt)]
  return float(np.quantile(np.median(a,axis=1),.97)),float(np.mean(a))
 return dict(old_hash=h(old),new_hash=h(new),frame=q['frame'],same_camera=same_camera,mean_abs_rgb_change=delta,
             old_lower_field_energy=energy(im),new_lower_field_energy=energy(v),exact_image=(delta==0.0))
report={}
report['matched_time_and_native_portrait_framing']=[variants('compare-old','compare-new',a,b,False)for a,b in [('PO0168','MO0168'),('PL0001','MC0001'),
    ('PL0610','MC0610'),('PL0760','MC0760'),('PL1801','MC1801'),('PL2972','MC2972'),('PL3004','MC3004'),('PL3098','MC3098')]]
report['new_foreground_on_same_exact_camera']=[variants('old-apron','new-apron','QC'+str(x).zfill(4),'MC'+str(x).zfill(4),True)for x in (610,1801,3004)]
report['original_landscape_and_close_unchanged']=[variants('outdoor-before','outdoor-after','F0365','F0365',True),
     variants('root-before','root-after','OA0104','OA0104',True)]
assert all(q['exact_image']for q in report['original_landscape_and_close_unchanged'])
assert all(q['mean_abs_rgb_change']>.03 for n in ('matched_time_and_native_portrait_framing','new_foreground_on_same_exact_camera')for q in report[n])
(r/'checks'/'matched-optics.json').write_text(json.dumps(report,indent=2))
def plate(file, title, aside, caption, entries, nx, ny):
 w,h=270,584;outer=42;gap=17;top=139;row=641
 W=nx*w+(nx-1)*gap+2*outer;H=top+ny*row+42
 S=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}">',
    f'<rect width="{W}" height="{H}" fill="#f4f1e7"/>']
 def tx(x,y,t,n=18,c='#263327',f='DejaVu Sans',a='start',b='normal'):
  S.append(f'<text x="{x}" y="{y}" fill="{c}" font-family="{f}" text-anchor="{a}" font-weight="{b}" font-size="{n}">{escape(t)}</text>')
 tx(outer,43,'ANUXEVE  /  JAPANESE MAPLE',16,'#92513b',b='bold');tx(outer,105,title,46,f='DejaVu Serif');tx(W-outer,102,aside,18,a='end')
 for i,(p,label,timing)in enumerate(entries):
  x=outer+(i%nx)*(w+gap);y=top+(i//nx)*row
  S.append(f'<rect x="{x-1}" y="{y-1}" width="{w+2}" height="{h+2}" fill="#bfc0ac"/>')
  S.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" xlink:href="{p.relative_to(r).as_posix()}"/>')
  tx(x,y+h+27,label,16,b='bold');tx(x,y+h+48,timing,13,'#8f5a41')
 tx(outer,H-25,caption,16);S.append('</svg>')
 p=r/(file+'.svg');p.write_text('\n'.join(S))
 subprocess.run(['inkscape',str(p),'--export-filename='+str(p.with_suffix('.png'))],check=True)
def e(a,*L):return [(get(a,t),caption,t)for t,caption in L]
plate('Maple-In-the-Same-Clearing','In the same clearing','ONE MAPLE FROM WING TO CROWN',
      'The exact same native tissue and season tracks, seen through an optional seedling-to-crown portrait.',
      e('rank',('MO0001','The fallen wing'),('MO0066','The first seed leaves'),('MO0104','A living first fork'))+
      e('compare-new',('MC0001','The matching first pose'))+
      e('rank',('MC0365','The young tree'))+
      e('compare-new',('MC0760','Juvenile wood'),('MC1801','The older shape'),('MC2972','Mature autumn')),4,2)
plate('Maple-Seasons-in-the-Same-Frame','The seasons in one frame','NO CAMERA CHANGE ACROSS THE SEASONS',
      'The native mature lens and body registration remain locked through these portraits; the tree, leaves and color change.',
      e('rank',('MC3026','Spring: flowers return'))+
      e('compare-new',('MC3098','Summer: the green crown'),('MC2972','Autumn: color and fall'),('MC3004','Winter: the same wood')),4,1)
plate('Maple-Without-the-Seam','Without the seam','THE SAME CAMERA / THE SAME DATES',
      'Only the opt-in lower meadow changes between each pair. The new foreground uses one irregular field, not repeating grass tiles.',
      e('old-apron',('QC0610','Previous foreground'))+e('new-apron',('MC0610','Continuous meadow'))+
      e('old-apron',('QC1801','Previous foreground'))+e('new-apron',('MC1801','Continuous meadow'))+
      e('old-apron',('QC3004','Previous foreground'))+e('new-apron',('MC3004','Continuous meadow')),6,1)
plate('Maple-Reading-the-Same-Tree','Reading the same tree','PREVIOUS PORTRAIT AND NEW, SAME SOURCE TREE',
      'The early fork, winter wood and leafy crown are unchanged. Natural camera framing, not stretched or replaced geometry.',
      e('compare-old',('PL0001','Previous first pose'))+e('compare-new',('MC0001','New first pose'))+
      e('compare-old',('PL0610','Previous juvenile'))+e('compare-new',('MC0610','New juvenile'))+
      e('compare-old',('PL2972','Previous autumn'))+e('compare-new',('MC2972','New autumn'))+
      e('compare-old',('PL3004','Previous winter'))+e('compare-new',('MC3004','New winter')),4,2)
