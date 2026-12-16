"""Compose boards from released PNGs, keeping every individual native plate."""
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
from html import escape
import subprocess,json,hashlib
r=Path(__file__).resolve().parent.parent;P=r/'Proof'
H=lambda b:hashlib.sha256(b).hexdigest()
def export(svg,png):
    subprocess.run(['inkscape',str(svg),'--export-filename='+str(png)],check=True)
def select(m,tag):
    q=list((P/m).glob('*-'+tag+'.png'));assert len(q)==1,(m,tag,q);return q[0]
def board(file,title,aside,body,data,nx,ny,portrait=False,topband=False):
    Wt,Ht=(390,844)if portrait else(454,341)
    edge=45;gap=20;head=154;gap0=65
    w=nx*Wt+(nx-1)*gap+2*edge;h=head+ny*(Ht+gap0)+65
    b=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}">',
       f'<rect width="{w}" height="{h}" fill="#f5f2e9"/>']
    if topband:
        b.append('<defs><linearGradient id="portrait-cap" x1="0%" y1="0%" x2="0%" y2="100%"><stop offset="0%" stop-color="#0a1510" stop-opacity="1"/><stop offset="66%" stop-color="#0a1510" stop-opacity="1"/><stop offset="100%" stop-color="#0a1510" stop-opacity="0"/></linearGradient></defs>')
    def word(x,y,phrase,size=18,shade='#263629',face='DejaVu Sans',weight='normal',align='start'):
        b.append(f'<text x="{x}" y="{y}" fill="{shade}" font-size="{size}" font-family="{face}" font-weight="{weight}" text-anchor="{align}">{escape(str(phrase))}</text>')
    word(edge,47,'ANUXEVE  /  JAPANESE MAPLE',17,'#8f5239',weight='bold')
    word(edge,119,title,51,face='DejaVu Serif')
    word(w-edge,116,aside,21,align='end')
    for i,(p,title0,t) in enumerate(data):
        x=edge+(i%nx)*(Wt+gap);y=head+(i//nx)*(Ht+gap0)
        assert p.is_file()
        b.append(f'<rect x="{x-1}" y="{y-1}" width="{Wt+2}" height="{Ht+2}" fill="#bcbfae"/>')
        b.append(f'<image x="{x}" y="{y}" width="{Wt}" height="{Ht}" xlink:href="{p.relative_to(r).as_posix()}"/>')
        if topband:
            b.append(f'<rect x="{x}" y="{y}" width="{Wt}" height="237" fill="url(#portrait-cap)"/>')
            word(x+23,y+48,'WHOLE JAPANESE MAPLE',14,'#adbda6',weight='bold')
            word(x+23,y+93,title0,29,'#eff0e5','DejaVu Serif')
        word(x,y+Ht+31,title0,20,weight='bold');word(x+Wt,y+Ht+31,t,16,'#91583f',align='end')
    word(edge,h-26,body,17)
    b.append('</svg>')
    svg=r/(file+'.svg');svg.write_text('\n'.join(b));export(svg,svg.with_suffix('.png'))



def keys(group,rows):
    return [(select(group,tag),label,tag)for tag,label in rows]
board('Maple-Through-the-Grain','Through the grain','THE SAME MAPLE  /  WOOD AND TIME',
      'The same small forks feed into an uninterrupted-looking lower leader. Four exact original ring pairs now grow together.',
      keys('retained',[('OA0001','The settled wing'),('AP0066','The first living end'),('LA0099','The first true fork')])+
      keys('close',[('JA0365','The young trunk'),('G10760','Silver bark emerging'),('G11260','The old living axis')]),3,2)
pairs=['G00365','JA0365','G10760','G20760','G11260','G31801']
report=[]
for t in pairs:
    a=select('control',t);b=select('close',t)
    x,y=[json.loads(p.with_suffix('.json').read_text())for p in (a,b)]
    for k in ('frame','camera','world','lens','focus','resolution','samples','exposure','ortho_scale'):
        assert x[k]==y[k],(t,k,x[k],y[k])
    with Image.open(a)as u,Image.open(b)as v:
        diff=sum(ImageStat.Stat(ImageChops.difference(u.convert('RGB'),v.convert('RGB'))).mean)/3.
        if t=='G31801':
            assert diff==0.,(t,diff)
        else:
            assert diff>.006,(t,diff)
    report.append(dict(tag=t,frame=x['frame'],same_optics=True,before_sha256=H(a.read_bytes()),after_sha256=H(b.read_bytes()),
        mean_rgb_change=diff,mature_covered_control=(t=='G31801'),optics=x))
(r/'checks'/'matched-grain.json').write_text(json.dumps(report,indent=2))
board('Maple-The-Old-Bands','The old bands','MATCHED NATIVE OPTICS  /  SAME POSES',
      'Same plant, same dates, same lenses. The four original joints retain their own stem positions.',
      keys('control',[('JA0365','Previous young wood'),('G10760','Previous silver transition'),('G11260','Previous older grain')])+
      keys('close',[('JA0365','Continuous young wood'),('G10760','Continuous silver transition'),('G11260','Continuous older grain')]),3,2)
board('Maple-Colour-of-the-Bole','The colour of the bole','LIVE AGE CHANGES  /  NO NEW BRANCHES',
      'The colour changes along native wood rather than stopping at the edge of a modeling section.',
      keys('close',[('G00365','Lower trunk in youth'),('G10760','The early silver'),('G11260','The older taper')])+
      keys('older',[('GB1801','Bole and mature shoots'),('GB2972','Old bark in autumn'),('GB3004','The same bark in winter')]),3,2)
board('Maple-Grain-in-Portrait','In portrait','THE ORIGINAL PHONE CAMERA',
      'The known origin and the established age states in native Blender. No runtime or app screen is claimed.',
      keys('retained',[('PO0094','The original small shoot')])+keys('phone',[('PL0760','The juvenile form'),('PL1801','The later crown'),
         ('PL2972','Mature autumn'),('PL3004','Bare winter'),('PL3098','Green return')]),6,1,True)
board('Maple-The-Grain-Reading','The living reading','THE SAME TWO ORIGINAL SCENE STRIPS',
      'The existing native reading runs through the same handoff and exact established seasonal dates.',
      keys('retained',[('VSE0167','Last origin frame')])+keys('sequence',[('VSE0168','Established first frame'),('VSE0927','Same sampled young tree'),('VSE3139','The mature autumn crown')]),4,1)
