"""Compose source-labelled review profiles and still boards from unretouched native renders."""
from pathlib import Path
import base64,hashlib,sys,subprocess,re,json,tempfile
from html import escape
from PIL import Image
root=Path(__file__).resolve().parent.parent
template=Path(sys.argv[1]).read_bytes();digest=lambda b:hashlib.sha256(b).hexdigest()
assert digest(template)=='38889d4a658498a5b3b641e8b82bf34180ca48e6bff817dc4cc267d46f0b9501'
tree,grass0,grass1=None,None,None
grass0,tree,grass1=re.findall(rb'data:image/png;base64,([a-zA-Z0-9+/=]+)',template)
assert grass0==grass1 and grass0!=tree
art=root/'Proof'
items={}
book=dict(template=digest(template),all_non_tree_elements=digest(template.replace(tree,b'@TREE@')),grass=digest(base64.b64decode(grass0)),panels=[])
for par in sorted((art/'profile').glob('profile-*.png')):
    assert Image.open(par).mode=='RGBA' and Image.open(par).size==(390,844)
    t=int(par.stem.split('B')[1]);frame=art/('Maple-Profile-%04d.png'%t)
    with tempfile.TemporaryDirectory() as dr:
        path=Path(dr)/'plate.svg';q=base64.b64encode(par.read_bytes());written=template.replace(tree,q)
        assert written.replace(q,tree)==template
        path.write_bytes(written)
        subprocess.run(['inkscape',str(path),'--export-width=390','--export-height=844','--export-filename='+str(frame)],check=True)
    book['panels'].append(dict(frame=t,alpha=digest(par.read_bytes()),phone=digest(frame.read_bytes())))
    items[t]=frame
def board(name,title,side,body,imgs,layout=(4,1),phone=False):
    nx,ny=layout
    w,h=(390,844)if phone else (460,345)
    gap=21; pad=46; top=154
    W=2*pad+nx*w+(nx-1)*gap;H=top+ny*(h+68)+64
    b=[f'<svg width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">']
    b.append(f'<rect width="{W}" height="{H}" fill="#f4f1e8"/>')
    def t(x,y,line,sz,color='#293328',font='DejaVu Sans',wgt='normal',a='start'):
        b.append(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{sz}" font-weight="{wgt}" fill="{color}" text-anchor="{a}">{escape(line)}</text>')
    t(pad,47,'ANUXEVE  /  JAPANESE MAPLE',17,'#8d5038',wgt='bold')
    t(pad,120,title,52,font='DejaVu Serif')
    t(W-pad,116,side,21,a='end')
    for i,(p,label,stamp) in enumerate(imgs):
        j,k=i%nx,i//nx;x=pad+j*(w+gap);y=top+k*(h+68)
        assert p.is_file(),p
        rel=p.relative_to(root).as_posix()
        b.append(f'<rect x="{x-1}" y="{y-1}" width="{w+2}" height="{h+2}" fill="#bbbbaa"/>')
        b.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" xlink:href="{rel}"/>')
        t(x,y+h+32,label,20,wgt='bold')
        t(x+w,y+h+32,stamp,16,'#8d5038',a='end')
    t(pad,H-25,body,18)
    b.append('</svg>')
    svg=root/(name+'.svg');svg.write_text('\n'.join(b))
    subprocess.run(['inkscape',str(svg),'--export-filename='+str(svg.with_suffix('.png'))],check=True)
if items:
    board('Maple-Profile-Seasons','The seasons on a phone','390 × 844 each','Same garden masks and phone framing. The tree layer was rendered in Blender; these are not app screenshots.',
        [(items[t],label,'B / %04d'%t)for t,label in [(2972,'Autumn colour'),(3004,'Quiet winter'),(3029,'New spring'),(3098,'Mature summer')]],phone=True)
    board('Maple-Growing-in-Profile','One maple, growing','390 × 844 each','The root and phone camera stay fixed, from the small shoot through the mature crown.',
        [(items[t],label,'B / %04d'%t)for t,label in [(1,'First shoot'),(760,'Young tree'),(3004,'Mature winter'),(3098,'Mature summer')]],phone=True)
    (root/'checks'/'profile.json').write_text(json.dumps(book,indent=2))
def find(where,key):
    q=list((art/where).glob('*-'+key+'.png'));assert len(q)==1,(key,q);return q[0]
if len(list((art/'still').glob('still-*.png')))==17:
    board('Maple-Under-Silver-Wood','Under Silver Wood','THE SAME BRANCH','The youngest twig changes while the older wood stays. Compare the revealed leaf scar and the new shoot.',
        [(find('still',lab),name,lab)for lab,name in [('BA2970','A late leaf'),('BA3004','A leaf scar'),('BA3019','The first opening'),('BB3029','Spring leaves'),('BC3044','One new pair'),('BC3083','The branch hardens')]],(3,2))
    board('Maple-A-Season-of-Change','A season of change','ONE CROWN','An older summer makes way for bare wood and a new crown. Winged fruit follows the small spring flowers.',
        [(find('still',lab),name,lab)for lab,name in [('F2972','Autumn'),('F3004','Winter'),('AG3026','Flowers'),('F3033','Spring'),('O3064','Paired wings'),('F3089','Summer')]],(3,2))
