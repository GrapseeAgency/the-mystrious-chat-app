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
    compare=name=="Maple-Fork-Comparison"
    ht=385+n*660+(370 if compare else 0)
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1664" height="{ht}" viewBox="0 0 1664 {ht}"><title>{escape(title)}</title><rect width="1664" height="{ht}" fill="{paper}"/>']
    txt(64,68,'ANUXEVE    /    JAPANESE MAPLE',20,accent,wt='bold',space=2.15)
    txt(1600,68,eyebrow,25,muted,anchor='end')
    txt(60,151,title,68,ink,'DejaVu Serif')
    txt(64,216,desc,29,muted)
    parts.append('<path d="M64 253H1600" fill="none" stroke="#c5c9bb" stroke-width="2"/>')
    return (name,ht)
def still(fn,row,col,title,tag,caption,framed=False):
    path='proof/'+fn+'.png';assert (p/path).is_file()
    x=72+col*780;y=286+row*660+(370 if compare and row==2 else 0)
    h=925. if compare and row==1 else 555.
    parts.append(f'<image x="{x}" y="{y}" width="740" height="{h}" preserveAspectRatio="none" xlink:href="{path}"/>')
    y+=round(h-555)
    txt(x,y+590,title,27,ink,wt='bold');txt(x+740,y+589,tag,20,accent,wt='bold',anchor='end',space=1.1);txt(x,y+624,caption,23,muted)
def export(info,foot):
    name,ht=info
    parts.append(f'<path d="M64 {ht-67}H1600" fill="none" stroke="#c5c9bb" stroke-width="2"/>')
    txt(64,ht-24,foot,23,muted);parts.append('</svg>')
    path=p/(name+'.svg');path.write_text('\n'.join(parts))
    subprocess.run(['inkscape',str(path),'--export-filename='+str(path.with_suffix('.png'))],check=True)
evidence=[]
board=panel('Maple-Fork-Comparison','Under the bark','Follow the bend, the low branch and the ridges at the foot. Both columns show the same tree.','Rootward    /    One Bark',3)
for i,(file,t,lens,msg) in enumerate([
    ('Collar-1801',1801,'R','The inner rings no longer show at the first bend'),
    ('Study-D-2605',2605,'D','The low branches under autumn leaves'),
    ('Collar-2190',2190,'R','Older bark follows the rising elbow')]):
    src=prior/'proof'/(file+'.png');target=p/'proof'/('Rootward-%04d.png'%t)
    assert h(src)+'  proof/'+src.name in (prior/'SHA256SUMS').read_text()
    shutil.copyfile(src,target)
    path='proof/'+file+'.png'
    assert h(src)!=h(p/path)
    evidence.append(dict(frame=t,camera=lens,prior_source='proof/'+src.name,new_file=path,old_sha256=h(src),new_sha256=h(p/path)))
    still(target.stem,i,0,'Rootward',lens+'   '+str(t).zfill(4),'Original render')
    still(file,i,1,'One Bark',lens+'   '+str(t).zfill(4),msg)
export(board,'Blender Cycles    /    Within each pair the camera, frame, lighting and render settings match.')
(p/'checks/comparison.json').write_text(json.dumps(evidence,indent=2))
board=panel('Maple-One-Bark','One Bark','A small stem thickens through the seasons. New bark closes over the growing wood.','Acer palmatum',4)
for j,(file,t,cam,title,desc) in enumerate([
    ('Maple-0001',1,'F','First leaves','The new shoot catches the light'),
    ('Maple-0760',760,'F','A young tree','Slender branches stretch above the grass'),
    ('Collar-1260',1260,'R','The first fork','A low limb takes its own direction'),
    ('Study-X-1801',1801,'X','Around the elbow','The skin turns with the bend in the stem'),
    ('Study-W-2190',2190,'W','A shaded bough','Ridges pick up light on the far side'),
    ('Maple-2596',2596,'F','Autumn colour','Leaves turn orange and red at different times'),
    ('Maple-2645',2645,'F','Bare branches','The winter canopy reveals the older wood'),
    ('Maple-2670',2670,'F','Another spring','Young leaves open again on the same limbs')]):
    still(file,j//2,j%2,title,f'{cam}   {t:04d}',desc)
export(board,'Blender Cycles    /    F follows the crown. R looks across the foot. X and W show the wood from two sides.')
board=panel('Maple-Lower-Bough','The lower bough','A fixed camera watches the same limb and the surface beneath it through four stages.','Acer palmatum   /   Detail',2)
wood={row['frame']:row for row in jas('ground')['wood']}
for j,(t,title) in enumerate([(1260,'A slender trunk'),(1801,'Closing over the bend'),(2190,'Spreading at the base'),(2546,'Mature bark')]):
    still('Collar-'+str(t),j//2,j%2,title,f'R   {t}',f"Wood inside the bark   ·   {wood[t]['wood_mm']:.2f} mm across")
export(board,'One camera position. The measurements follow the original wood ring inside the bark, not the tips of the root flares.')

