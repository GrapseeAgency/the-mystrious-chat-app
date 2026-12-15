"""Compose boards from released PNGs, keeping every individual native plate."""
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
from html import escape
import subprocess,sys,re,json,base64,tempfile,hashlib
r=Path(__file__).resolve().parent.parent;P=r/'Proof'
template=Path(sys.argv[1]).read_bytes()
H=lambda b:hashlib.sha256(b).hexdigest()
assert H(template)=='38889d4a658498a5b3b641e8b82bf34180ca48e6bff817dc4cc267d46f0b9501'
grass,tree,last=re.findall(rb'data:image/png;base64,([a-zA-Z0-9+/=]+)',template)
assert grass==last and grass!=tree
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

book=dict(template=H(template),unchanged_layout=H(template.replace(tree,b'@TREE@')),grass=H(base64.b64decode(grass)),stages=[])
pp={}
for p in sorted((P/'phone').glob('phone-*.png')):
    tag=p.stem.split('-')[-1];raw=p.read_bytes()
    with Image.open(p)as i:assert i.mode=='RGBA' and i.size==(390,844)
    result=P/('Registered-Maple-'+tag+'.png')
    with tempfile.TemporaryDirectory()as working:
        path=Path(working)/'template.svg';encoded=base64.b64encode(raw);replaced=template.replace(tree,encoded)
        assert replaced.replace(encoded,tree)==template
        path.write_bytes(replaced)
        subprocess.run(['inkscape',str(path),'--export-width=390','--export-height=844','--export-filename='+str(result)],check=True)
    raw_icon=result.read_bytes()
    with Image.open(result)as i:assert i.size==(390,844)
    camera=json.loads(p.with_suffix('.json').read_text())
    book['stages'].append(dict(tag=tag,raw=H(raw),registered=H(raw_icon),scene=camera['scene'],native_frame=camera['frame']))
    pp[tag]=result
assert len(pp)==6
def optical(mode,a,b):
    x=json.loads(select(mode,a).with_suffix('.json').read_text())
    y=json.loads(select(mode,b).with_suffix('.json').read_text())
    d=max(abs(i-j)for r,s in zip(x['world'],y['world'])for i,j in zip(r,s))
    assert d<2e-6 and x['ortho']==y.get('ortho',y.get('scale')) and x['resolution']==y['resolution'],(a,b,d,x['ortho'],y.get('ortho',y.get('scale')))
    return dict(frames=[x['frame'],y['frame']],camera_matrix_max_delta=d,ortho_span=x['ortho'])
book['native_phone_handoff']=optical('phone','OP168','B001')
(r/'checks'/'registered-profile.json').write_text(json.dumps(book,indent=2))
board('Maple-Origin-in-Profile','The same tree in profile','390 × 844 each','Unchanged landscape masks and foreground grass. Blender placement, not a live app or device capture.',
      [(pp[t],name,t)for t,name in [('OP168','Closing origin frame'),('B001','Opening inherited frame'),('B760','Young crown'),('B3004','Winter profile'),('B3098','Summer profile')]],5,1,True)
board('Maple-Where-the-Wing-Fell','Where the Wing Fell','ORIGIN  /  JAPANESE MAPLE',
      'A compression of developmental stages, not a day-by-day calendar. The root in panel two is shown through an explanatory cutaway.',
      [(select('origin',tag),name,tag)for tag,name in [('OA001','In the litter'),('OC032','A root under the surface'),('OA066','The first seed leaves'),
        (('OT090' if list((P/'origin').glob('*-OT090.png')) else 'OA083'),'The triangular true leaves'),('OA102','Later palmate foliage'),('OA168','The inherited first shoot')]],3,2)
board('Maple-Across-Its-Life','Across the same life','PUBLISHED TREE  /  GROWTH & SEASONS',
      'The origin joins the signed first shoot. All other pictures show the unchanged editable tree through growth and recurring seasons.',
      [(select('whole',tag),name,tag)for tag,name in [('F001','The signed first shoot'),('F760','Young branches'),('F1801','Maturing wood'),
         ('F2972','Mature autumn'),('F3004','Winter without leaves'),('AG3026','Small returning flowers'),
         ('O3064','A later pair of wind keys'),('F3098','Full green crown')]],4,2)
tail=json.loads(select('origin','OA168').with_suffix('.json').read_text())
head=json.loads(select('whole','F001').with_suffix('.json').read_text())
delta=max(abs(i-j)for r,s in zip(tail['world'],head['world'])for i,j in zip(r,s))
assert delta<2e-6 and all(tail[x]==head[x] for x in ('lens','focus','resolution','samples','exposure')),(delta,tail,head)
(r/'checks'/'matched-handoff-proof.json').write_text(json.dumps(dict(max_camera_component_delta=delta,origin=tail,original=head),indent=2))
board('Maple-The-Exact-Handoff','The exact handoff','TWO SCENES  /  SAME WOOD',
      'The same seven woody sections, ten young leaves and camera in both scenes.',
      [(select(mode,tag),name,tag)for mode,tag,name in [('origin','OA168','End of the new origin'),('whole','F001','First frame of the signed master')]],2,1)
