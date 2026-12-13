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
board=panel('Maple-Comparison','Look closer','One tree in the same light. Compare the wings, the lower trunk and the autumn canopy.','Keys in the wind    /    Rootward',3)
for i,(old,file,t,lens,msg) in enumerate([
    ('Study-M-2561','Study-O-2561',2561,'O','Curved wings with veins in the thin membrane'),
    ('Study-D-2605','Study-D-2605',2605,'D','Silvery skin and a thicker base at the soil line'),
    ('Maple-2596','Maple-2596',2596,'F','The same crown with curled leaf tips')]):
    src=prior/'proof'/(old+'.png');target=p/'proof'/('Earlier-%04d.png'%t)
    assert h(src)+'  proof/'+src.name in (prior/'SHA256SUMS').read_text()
    shutil.copyfile(src,target)
    path='proof/'+file+'.png'
    assert h(src)!=h(p/path)
    evidence.append(dict(frame=t,camera=lens,prior_source='proof/'+src.name,prior_file=path,old_sha256=h(src),new_sha256=h(p/path)))
    still(target.stem,i,0,'Keys in the wind',lens+'   '+str(t).zfill(4),'Original render')
    still(file,i,1,'Rootward',lens+'   '+str(t).zfill(4),msg)
export(board,'Blender Cycles    /    Each pair uses one lens and one frame number. The original renders are unaltered.')
(p/'checks/comparison.json').write_text(json.dumps(evidence,indent=2))
board=panel('Maple-Rootward','Rootward','The trunk thickens, the leaves turn and a winged seed finds its way back to the ground.','Acer palmatum',4)
camname='R'
for j,(file,t,cam,title,desc) in enumerate([
    ('Maple-0001',1,'F','First leaves','A slender stem rises through the grass'),
    ('Maple-0760',760,'F','Out of the shade','The young leader changes direction'),
    ('Maple-1260',1260,'F','A spreading fork','Young wood carries a wider canopy'),
    ('Collar-2546',2546,camname,'Where the roots begin','The foot spreads unevenly through the grass'),
    ('Study-O-2561',2561,'O','Wings in the light','Faint veins cross the ripening fruit'),
    ('Maple-2596',2596,'F','Autumn colour','Curls form at the edges of the leaves'),
    ('Study-Q-2619',2619,'Q','Down to the moss','A winged seed reaches the ground'),
    ('Maple-2670',2670,'F','Another spring','Fresh foliage opens on the same branches')]):
    still(file,j//2,j%2,title,f'{cam}   {t:04d}',desc)
export(board,'Blender Cycles    /    Camera F follows the tree. '+camname+' stays at its foot. O follows a stem and Q follows a single seed.')
board=panel('Maple-Root-Study','The foot of the tree','The same base at four ages. Watch the grass give way as the bark spreads into low ridges.','Acer palmatum   /   Detail',2)
wood={row['frame']:row for row in jas('ground')['wood']}
for j,(t,title) in enumerate([(1260,'A young trunk'),(1801,'The base begins to spread'),(2190,'Shoulders in the grass'),(2546,'A mature flare')]):
    still('Collar-'+str(t),j//2,j%2,title,f'{camname}   {t}',f"Basal wood inside the bark   ·   {wood[t]['wood_mm']:.2f} mm across")
export(board,'Camera '+camname+' stays in place. The measurements follow the original ring of wood beneath the changing outer bark.')

