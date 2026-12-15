"""Compose boards from released PNGs, keeping every individual native plate."""
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
from html import escape
import subprocess,sys,re,json,base64,tempfile,hashlib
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


def keys(mode,arr):
    return [(select(mode,k),title,k) for k,title in arr]
board('Maple-Still-Under-the-Sky','Still Under the Sky','ONE ROOT  /  THE SAME CLEARING',
    'The soil moves gradually beneath the restored native grasses. The final seedling still meets the original tree at its signed first pose.',
    keys('ground',[('OA0001','A wing under the moss'),('OC0032','The root in section'),('OA0066','The original seed leaves'),('OA0113','A small shift in the air'),
                   ('OA0145','The edges of the meadow'),('OA0153','The clearing fills the view')]),3,2)
board('Maple-The-Whole-Crown','The whole crown','390 × 844 PORTRAIT FRAMING',
    'The lens holds steady through mature seasons. The summer panel uses the original smaller native test render in the same framing.',
    keys('portrait',[('PL0760','Young branches'),('PL1801','Intermediate wood'),('PL2972','Mature autumn'),('PL3004','Bare winter'),
                     ('PL3098','The green return')]),5,1,True)
board('Maple-From-Wing-to-Crown','From wing to crown','390 × 844 PORTRAIT FRAMING',
    'The origin closes on the inherited first frame at the same portrait lens. The last panel is a smaller native render of that summer framing.',
    keys('portrait',[('PO0001','A wing on the floor'),('PO0168','The end of the origin'),('PL0001','The established first frame'),('PL3098','The adult tree')]),4,1,True)
tags=[('OA0001','The same wing'),('OA0113','Stem and leaves'),('OA0145','Towards the clearing'),('OA0153','At the overlap')]
evidence=[]
for tag,title in tags:
    O=select('before',tag);N=select('after',tag)
    x=json.loads(O.with_suffix('.json').read_text());y=json.loads(N.with_suffix('.json').read_text())
    assert x['author'] is False and y['author'] is True
    for k in ('frame','camera','world','lens','focus','samples','resolution','exposure'):
        assert x[k]==y[k],(tag,k,x[k],y[k])
    with Image.open(O)as a,Image.open(N)as b:
        assert a.size==b.size
        mean=sum(ImageStat.Stat(ImageChops.difference(a.convert('RGB'),b.convert('RGB'))).mean)/3.
        if tag in ('OA0113','OA0145'):assert mean>.1,(tag,mean)
    evidence.append(dict(tag=tag,optics=x,difference_mean_rgb=mean,before=H(O.read_bytes()),after=H(N.read_bytes())))
board('Maple-The-Same-Ground','The same ground','SIGNED CONTROL ABOVE  /  NEW STUDY BELOW',
    'Same tree, camera and date in each column. The new ground is a gradual overlap, not a layer dissolved in the video.',
    [(select(mode,k),title,k+(' / earlier'if mode=='before'else' / now'))for mode in ('before','after')for k,title in tags],4,2)
(r/'checks'/'matched-grounds.json').write_text(json.dumps(evidence,indent=2))
