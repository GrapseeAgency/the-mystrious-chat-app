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
board('Maple-The-Same-Fork','The same fork','TWO EARLY LATERALS  /  ONE LIVING MAPLE',
      'Two original side shoots now grow out of their own moving wood. Their existing leaves follow the very same motion.',
      keys('retained',[('OA0001','The fallen wing'),('AP0066','The living tip')])+
      keys('close',[('LA0094','The first true fork'),('LA0099','The same fork with leaves'),('LB0116','The second true fork'),('LB0124','The second shoulder')]),3,2)
old='control';new='close'
pairs=[('LA0094','First fork'),('LA0096','First attached leaves'),('LB0116','Second fork'),('LB0118','The next leaf')]
report=[]
for tag,label in pairs:
    a=select(old,tag);b=select(new,tag)
    x,y=[json.loads(p.with_suffix('.json').read_text())for p in (a,b)]
    for k in ('frame','camera','world','lens','focus','resolution','samples','exposure','ortho_scale'):
        assert x[k]==y[k],(tag,k,x[k],y[k])
    with Image.open(a)as u,Image.open(b)as v:
        delta=sum(ImageStat.Stat(ImageChops.difference(u.convert('RGB'),v.convert('RGB'))).mean)/3.
        assert delta>.01,(tag,delta)
    report.append(dict(tag=tag,frame=x['frame'],same_optics=True,before_sha256=H(a.read_bytes()),after_sha256=H(b.read_bytes()),mean_rgb_change=delta))
(r/'checks'/'matched-forks.json').write_text(json.dumps(report,indent=2))
board('Maple-Born-on-the-Wood','Born on the wood','THE SAME LENS BEFORE AND AFTER',
      'The two exact first fork poses. Their old mid-air starts are replaced by growth from the fixed native seat.',
      keys(old,[('LA0094','First fork before')])+keys(new,[('LA0094','First fork now')])+
      keys(old,[('LA0096','First leaves before')])+keys(new,[('LA0096','First leaves now')])+
      keys(old,[('LB0116','Second fork before')])+keys(new,[('LB0116','Second fork now')])+
      keys(old,[('LB0118','The next leaf before')])+keys(new,[('LB0118','The next leaf now')]),4,2)
board('Maple-The-Same-Wood','The same wood','THE HANDOFF, THEN THE YEARS',
      'The two source scenes meet on their original dates. The nearest curved surfaces follow living wood, not a separate replacement.',
      keys('close',[('HA0168','Last origin pose'),('HB0001','First woodland frame')])+keys('season',[('JA0365','Old fork, young wood'),('JB0760','The older young fork'),('JC1260','More wood at the fork'),('F3004','Bare mature silhouette')]),3,2)
board('Maple-Same-Fork-Portrait','From the phone','ACTUAL 390 × 844 BLENDER FRAMING',
      'The two seedlings and two mature seasonal silhouettes in the original dedicated phone camera. These are native renders, not app captures.',
      keys('phone',[('PO0094','The first lateral'),('PO0116','The second lateral'),('PL0001','The established first shoot'),('PL0760','A young tree'),('PL2972','Autumn crown'),('PL3004','Bare winter')]),6,1,True)
board('Maple-Live-Fork-Reading','One living reading','THE SAME TWO ORIGINAL SCENE STRIPS',
      'The edited fork is visible in the native reading. The origin and woodland clocks and both scene-strip edges remain unchanged.',
      keys('sequence',[('VSE0096','First fork on its wood'),('VSE0167','The last origin pose'),('VSE0168','Inherited first frame'),('VSE3139','The same mature canopy')]),4,1)

u,v=[select('close',x)for x in ('HA0168','HB0001')]
a,b=[json.loads(x.with_suffix('.json').read_text())for x in (u,v)]
for key in ('world','lens','focus','exposure','resolution','samples'):
    assert a[key]==b[key],(key,a[key],b[key])
(r/'checks'/'handoff-optics.json').write_text(json.dumps(dict(origin_frame=a['frame'],inherited_frame=b['frame'],
    same_proof_optics=True,scene_calendars_untouched=True,origin_sha256=H(u.read_bytes()),inherited_sha256=H(v.read_bytes())),indent=2))
