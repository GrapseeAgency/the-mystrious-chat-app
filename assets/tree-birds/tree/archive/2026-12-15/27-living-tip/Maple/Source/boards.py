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
board('Maple-The-Living-Tip','The Living Tip','SAME STEM  /  SAME LEAF SEAT',
    'The seed leaves stay on their original ring as more stem grows above. The later pair keeps its own higher ring.',
    keys('retained',[('OA0001','The wing on the floor')])+keys('early',[('OA0056','The hook lifting'),('OA0066','A living end on the stem'),
         ('AP0066','The tapered tip up close'),('OA0078','The first true blade'),('OA0091','The fixed pair opens')]),3,2)
board('Maple-The-First-Fall','The first small fall','FOUR EARLY BLADES  /  ONE SEEDLING',
    'Each released blade starts in its exact last attached pose. The small litter rests before the inherited first frame.',
    keys('ground',[('LF0132','Still on the stem'),('LF0135','The first seed leaf in air'),('LF0139','Its partner lets go'),
        ('LF0146','The small seed leaves rest'),('LF0151','The first true blade lets go'),('LF0155','The second true blade follows'),
        ('LF0162','The early litter settles'),('LF0168','The same ground at the seam')]),4,2)
board('Maple-One-Life','One continuous life','LIVE BLENDER SCENE STRIPS',
    'The strip uses frames 1–167 of the origin, then the established tree from its exact first frame. The source calendars do not move.',
    keys('sequence',[('VSE0001','The settled wing'),('VSE0167','The closing origin pose'),('VSE0168','Inherited first frame'),
                     ('VSE3139','The same tree in autumn')]),4,1)
rows=[('control','OA0066','The previous shoot'),('early','OA0066','A live growing tip')]
controls=[]
for group,tag,label in rows:
    p=select(group,tag);controls.append((p,json.loads(p.with_suffix('.json').read_text())))
u,v=[q for p,q in controls]
for k in ('frame','camera','world','lens','focus','resolution','samples','exposure'):
    assert u[k]==v[k],(k,u[k],v[k])
with Image.open(controls[0][0])as a, Image.open(controls[1][0])as b:
    d=sum(ImageStat.Stat(ImageChops.difference(a.convert('RGB'),b.convert('RGB'))).mean)/3.
    assert d>.05
(r/'checks'/'matched-tip.json').write_text(json.dumps(dict(frame=66,old=H(controls[0][0].read_bytes()),new=H(controls[1][0].read_bytes()),same_optics=True,mean_rgb_change=d,optics=v),indent=2))
board('Maple-One-Living-Node','One living node','MATCHED LENS AT FRAME 66',
    'The paired seed leaves now stay at the same piece of tissue while the tip grows above.',
    [(select(g,t),label,t)for g,t,label in rows],2,1)
board('Maple-The-Phone-Handoff','The phone handoff','390 × 844 NATIVE FRAMING',
    'Origin 168 and the inherited first frame use the same camera and old wood. The mature crown keeps the established portrait lens.',
    keys('phone',[('PO0067','First seed leaves'),('PO0168','The end of the origin'),('PL0001','The same first shoot')])+
    keys('retained-portrait',[('PL2972','Autumn crown'),('PL3004','Winter crown'),('PL3098','Green return')]),6,1,True)
