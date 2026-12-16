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
plan=json.loads((r/'Source'/'view-plan.json').read_text())['shots']
a,b=plan
def tag(s,d=0):return s['tag']+('%04d'%(s['first_frame']+d))
matches=[]
for h0 in plan:
    for dt in (3,5):
        t=tag(h0,dt);a0=select('control',t);b0=select('close',t)
        ao,bo=[json.loads(p.with_suffix('.json').read_text())for p in (a0,b0)]
        for k in ('frame','camera','world','lens','focus','resolution','samples','exposure','ortho_scale'):
            assert ao[k]==bo[k],(t,k,ao[k],bo[k])
        with Image.open(a0)as x,Image.open(b0)as y:
            d=sum(ImageStat.Stat(ImageChops.difference(x.convert('RGB'),y.convert('RGB'))).mean)/3.
            assert d>.006,(t,d)
        matches.append(dict(shot=t,same_optics=True,before_sha256=H(a0.read_bytes()),after_sha256=H(b0.read_bytes()),mean_rgb_change=d))
(r/'checks'/'matched-shoots.json').write_text(json.dumps(matches,indent=2))
board('Maple-From-the-Forks','From the forks','THE SAME TREE TAKING ITS SHAPE',
      'The first fork from the previous study feeds forward into two real growing cohorts, then the established tree.',
      keys('retained',[('OA0001','The original fallen wing'),('LA0099','The original first fork')])+
      keys('close',[(tag(a,3),'New tissue on the first shoot'),(tag(b,3),'New tissue on the next shoot')])+
      keys('ages',[('F0760','The juvenile framework'),('F2972','The autumn crown')]),3,2)
board('Maple-Shoots-on-Their-Wood','Shoots on their wood','BEFORE AND AFTER  /  SAME LENS',
      'The old shoots reached adult length in a few poses. The same shoots now lengthen more gradually from their own tissue.',
      keys('control',[(tag(a,3),'Previous first flush +3')])+keys('close',[(tag(a,3),'Native first flush +3')])+
      keys('control',[(tag(a,5),'Previous first flush +5')])+keys('close',[(tag(a,5),'Native first flush +5')])+
      keys('control',[(tag(b,3),'Previous next flush +3')])+keys('close',[(tag(b,3),'Same next flush +3')])+
      keys('control',[(tag(b,5),'Previous next flush +5')])+keys('close',[(tag(b,5),'Same next flush +5')]),4,2)
board('Maple-Stations-of-Growth','Stations of growth','YOUNG WOOD, THEN FULL SEASONS',
      'Only the local onset of these young shoots changes. The previous canopy and true seasonal clock remain in place.',
      keys('close',[(tag(a,5),'First later leaves'),(tag(b,5),'Next flush and leaves')])+
      keys('ages',[('F0220','The following young tree'),('F0365','More years of growth'),('F1801','The older framework'),('F3004','The same bare crown')]),3,2)
board('Maple-Crown-in-Portrait','The crown in portrait','ACTUAL NATIVE PROFILE OPTICS',
      'The same original phone framing from its first young cohort to the green, autumn and bare mature crown.',
      keys('phone',[('PL0045','First young cohort'),('PL0180','The next growth'),('PL0760','Juvenile tree'),
                    ('PL1801','Maturing crown'),('PL2972','Autumn'),('PL3004','Bare winter')]),6,1,True)
board('Maple-The-Crown-Reading','The continuous crown','THE SAME LIVE NATIVE STRIPS',
      'Both original source clocks and the live handoff remain. The new growth is visible within that same reading.',
      keys('sequence',[('VSE0168','The unchanged handoff'),('VSE%04d'%(167+a['first_frame']+3),'The first young cohort'),('VSE%04d'%(167+b['first_frame']+5),'The next young cohort'),
                        ('VSE3139','The mature autumn crown')]),4,1)
