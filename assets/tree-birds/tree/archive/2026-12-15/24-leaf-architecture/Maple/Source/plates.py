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
for p in sorted((P/'profile').glob('profile-*.png')):
    t=int(p.stem.split('B')[1]);raw=p.read_bytes()
    with Image.open(p)as i:assert i.mode=='RGBA' and i.size==(390,844)
    result=P/('Registered-Maple-%04d.png'%t)
    with tempfile.TemporaryDirectory()as working:
        path=Path(working)/'template.svg';encoded=base64.b64encode(raw);replaced=template.replace(tree,encoded)
        assert replaced.replace(encoded,tree)==template
        path.write_bytes(replaced)
        subprocess.run(['inkscape',str(path),'--export-width=390','--export-height=844','--export-filename='+str(result)],check=True)
    raw_icon=result.read_bytes()
    with Image.open(result)as i:assert i.size==(390,844)
    book['stages'].append(dict(frame=t,raw=H(raw),registered=H(raw_icon)))
    pp[t]=result
assert len(pp)==4
(r/'checks'/'registered-profile.json').write_text(json.dumps(book,indent=2))
board('Maple-Profile-at-Each-Age','A maple in the same profile','390 × 844 each','The registered landscape masks and foreground grass are unchanged. These are Blender placement studies.',
      [(pp[t],name,'B / %04d'%t)for t,name in [(1,'First shoot'),(760,'Young branches'),(3004,'Mature winter'),(3098,'Mature summer')]],4,1,True)
board('Maple-Whole-Tree-in-Portrait','The whole tree in portrait','390 × 844 each','The top label covers the stage’s upper margin, not the tree. The uncropped native plates and the unchanged B profile are also included.',
      [(select('tall','BD'+str(t)),name,'BD / %04d'%t)for t,name in [(760,'Earlier growth'),(3004,'Mature winter'),(3098,'Mature summer')]],3,1,True,True)
if '--portraits-only' in sys.argv:raise SystemExit(0)
board('Maple-Between-the-Lobes','Between the Lobes','SAME WOOD, FINER LEAF',
      'The first leaf and the mature leaf share the same refinement. The original tree, its leaves’ attachments and seasons continue.',
      [(select('still',tag),name,tag)for tag,name in [('F1','The first shoot'),('BE1','Its first leaf'),('F1801','Older wood'),
         ('BA2970','The autumn stalk'),('BF3039','A mature branch’s new leaf'),('F3098','The mature crown')]],3,2)
compar=[];material=[]
for tag,label in [('BA2970','Autumn attachment'),('BB3029','Spring stalk'),('BC3044','Young blades')]:
    a=select('before',tag);b=select('after',tag);x=json.loads(a.with_suffix('.json').read_text());y=json.loads(b.with_suffix('.json').read_text())
    for k in ('frame','camera','world','focus','aperture','type','lens','fit','scale','shift_x','shift_y','w','h','samples','exposure','white_balance_temperature'):
        assert x[k]==y[k],(tag,k,x[k],y[k])
    with Image.open(a)as u,Image.open(b)as v:
        assert u.size==v.size==(x['w'],x['h'])
        delta=ImageChops.difference(u.convert('RGB'),v.convert('RGB'))
        stats=ImageStat.Stat(delta)
        mad=sum(stats.mean)/3.
        assert mad>0.
    material.append(dict(camera=tag,matching_pose=x,before_sha=H(a.read_bytes()),after_sha=H(b.read_bytes()),mean_abs_rgb_0_255=mad))
    compar.append((a,label,tag+' / before'))
compar+=[(select('after',tag),label,tag+' / after')for tag,label in [('BA2970','Autumn attachment'),('BB3029','Spring stalk'),('BC3044','Young blades')]]
board('Maple-Matched-Leaf-Study','The same leaf and camera','BEFORE ABOVE  /  AFTER BELOW',
      'In the lower row, the basal and distal rings still meet the same tissue. The span between them has a continuous shape.',
      compar,3,2)
(r/'checks'/'matched.json').write_text(json.dumps(material,ensure_ascii=False,indent=2))
