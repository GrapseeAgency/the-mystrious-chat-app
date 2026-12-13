"""Edition plates made from the preceding and current camera exposures."""
from pathlib import Path
import json, hashlib, shutil, subprocess, sys
from html import escape
p=Path(__file__).resolve().parent.parent
prior=Path(sys.argv[1])
h=lambda x: hashlib.sha256(x.read_bytes()).hexdigest()
jas=lambda key: json.loads((p/'checks'/(key+'.json')).read_bytes())
ink='#212b23';paper='#faf8f2';muted='#4b5c4d';accent='#8c3924'
def txt(x,y,msg,size=24,col=ink,face='DejaVu Sans',wt='normal',anchor='start',space=0.):
    parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-family="{face}" font-weight="{wt}" fill="{col}" text-anchor="{anchor}" letter-spacing="{space}">{escape(msg)}</text>')
def panel(name,title,desc,eyebrow,n):
    global parts,compare
    compare=name=="Maple-Comparison"
    ht=385+n*660-(60 if compare else 0)
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1664" height="{ht}" viewBox="0 0 1664 {ht}"><title>{escape(title)}</title><rect width="1664" height="{ht}" fill="{paper}"/>']
    txt(64,68,'ANUXEVE    /    JAPANESE MAPLE',20,accent,wt='bold',space=2.15)
    txt(1600,68,eyebrow,25,muted,anchor='end')
    txt(60,151,title,68,ink,'DejaVu Serif')
    txt(64,216,desc,29,muted)
    parts.append('<path d="M64 253H1600" fill="none" stroke="#c5c9bb" stroke-width="2"/>')
    return (name,ht)
def still(fn,row,col,title,tag,caption,framed=False):
    path='proof/'+fn+'.png';assert (p/path).is_file()
    x=72+col*780;y=286+row*660-(60 if compare and row==2 else 0)
    h=740*706/1056 if compare and row==1 else 555.
    parts.append(f'<image x="{x}" y="{y}" width="740" height="{h}" preserveAspectRatio="none" xlink:href="{path}"/>')
    y+=round(h-555)
    txt(x,y+590,title,27,ink,wt='bold');txt(x+740,y+589,tag,20,accent,wt='bold',anchor='end',space=1.1);txt(x,y+624,caption,23,muted)
def export(info,foot):
    name,ht=info
    parts.append(f'<path d="M64 {ht-67}H1600" fill="none" stroke="#c5c9bb" stroke-width="2"/>')
    txt(64,ht-24,foot,23,muted);parts.append('</svg>')
    path=p/(name+'.svg');path.write_text('\n'.join(parts))
    subprocess.run(['inkscape',str(path),'--export-filename='+str(path.with_suffix('.png'))],check=True)
series=jas('growth')['frames'];evidence=[]
board=panel('Maple-Comparison','Beneath the crown','The same maple at matching frames. Follow the young leader and the branch below the leaves.','Summer wood    /    Keys in the wind',3)
for i,(file,t,lens,msg) in enumerate([('Maple-0760',760,'F','A change of direction as the leader rises'),('Study-C-2592',2592,'C','The lower arm bends and carries living leaves'),('Maple-2596',2596,'F','Light passes through the outer canopy')]):
    src=prior/'proof'/(file+'.png');target=p/'proof'/('Earlier-%04d.png'%t)
    assert h(src)+'  proof/'+src.name in (prior/'SHA256SUMS').read_text()
    shutil.copyfile(src,target)
    path='proof/'+file+'.png'
    evidence.append(dict(frame=t,prior_file=path,old_sha256=h(src),new_sha256=h(p/path)))
    still(target.stem,i,0,'Earlier',lens+'   '+str(t).zfill(4),'Summer wood   ·   original render')
    still(file,i,1,'New',lens+'   '+str(t).zfill(4),msg)
export(board,'Blender Cycles    /    C shows the old branch at its original angle. F follows the tree from the first fork.')
(p/'checks/comparison.json').write_text(json.dumps(evidence,indent=2))
board=panel('Maple-Keys-in-the-Wind','Keys in the wind','A sapling grows into a spreading tree. Its tiny flowers give rise to winged fruit called keys.','Acer palmatum',4)
site=jas('flight')['original_pairs']
for j,(file,t,cam,title,desc) in enumerate([
    ('Maple-0001',1,'F','The first leaf pairs','A slender stem in the grass'),
    ('Maple-0760',760,'F','Into the opening','New side stems catch the light'),
    ('Maple-1260',1260,'F','A spreading fork','The trunk thickens under the smaller branches'),
    ('Study-M-2486',2486,'MACRO','Small flowers in spring','Wine-red sepals around pale petals'),
    ('Study-M-2561',2561,'MACRO','Two wings, one fruit','A pair matures on the same stalk'),
    ('Maple-2596',2596,'F','Autumn light','Seeds begin falling before the last leaves'),
    ('Maple-2645',2645,'F','After leaf fall','Bare wood remains above the clearing'),
    ('Maple-2670',2670,'F','Opening again','New foliage and flowers return')]):
    still(file,j//2,j%2,title,f'{cam}   {t:04d}',desc)
export(board,'Native Blender Cycles    /    Camera F follows the tree. Camera O follows one flowering stem.')
board=panel('Maple-Flower-Study','From flower to fruit','One small cluster on one branch. The camera follows its stem as the wind shifts.','Acer palmatum   /   Detail',3)
for j,(t,title,desc) in enumerate([(2478,'Opening buds','The calyx unfurls as the foliage emerges'),(2486,'The cluster in bloom','Not every flower will make a fruit'),(2500,'The first paired keys','The petals fade and a new wing takes shape'),(2561,'Ripening','The wings broaden and begin to dry'),(2615,'After release','The empty branching stalk hangs on'),(2666,'Another spring','Fresh blooms at this same site')]):
    still('Study-M-'+str(t),j//2,j%2,title,f'FRAME {t}',desc)
export(board,'A native Blender study. Each mature key separates from its partner and follows a different path to the ground.')

