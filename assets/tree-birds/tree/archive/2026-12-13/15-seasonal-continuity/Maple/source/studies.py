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
    compare=False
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
board=panel('Maple-Windrows-Comparison','Under the branches','Where last season’s leaves go when the crown is bare. The two columns use matching views.','One Bark    /    Windrows',3)
for i,(old,newfile,t,lens,msg) in enumerate([
    ('One-Bark-Y-2645','Windrow-2645',2645,'Y','Sheltered leaves remain between the blades'),
    ('One-Bark-Z-2632','Study-Z-2632',2632,'Z','Dry edges catch the light'),
    ('One-Bark-F-2670','Maple-2670',2670,'F','New leaves open above the old ones')]):
    target=p/'proof'/(old+'.png')
    if lens=='F':
        src=prior/'proof'/(newfile+'.png')
        assert h(src)+'  proof/'+src.name in (prior/'SHA256SUMS').read_text()
        shutil.copyfile(src,target)
    path='proof/'+newfile+'.png'
    assert h(target)!=h(p/path)
    evidence.append(dict(frame=t,camera=lens,prior_file='proof/'+target.name,new_file=path,
        old_sha256=h(target),new_sha256=h(p/path),old_file_is_rendered_with_new_view=(lens!='F')))
    still(old,i,0,'One Bark',lens+'   '+str(t).zfill(4),'Earlier tree, same date')
    still(newfile,i,1,'Windrows',lens+'   '+str(t).zfill(4),msg)
export(board,'Blender Cycles    /    Y and Z use the same new lenses on both files. F is the original view.')
(p/'checks/comparison.json').write_text(json.dumps(evidence,indent=2))
board=panel('Maple-Windrows','Windrows','As the branches empty, the last leaves gather in the grass just below the fork.','Acer palmatum',4)
for j,(file,t,cam,title,desc) in enumerate([
    ('Maple-0001',1,'F','First leaves','The young stem stands just above the grass'),
    ('Maple-0760',760,'F','A higher shoot','Long, light branches grow into the opening'),
    ('Maple-2596',2596,'F','Autumn colour','The spreading crown turns red'),
    ('Maple-2618',2618,'F','In the air','The wind carries fans out from the boughs'),
    ('Windrow-2631',2631,'Y','Below the fork','Grass catches the falling leaves'),
    ('Study-Z-2632',2632,'Z','Resting on the bank','Dry edges curl between the blades'),
    ('Maple-2645',2645,'F','Winter branches','The light reaches the floor again'),
    ('Maple-2670',2670,'F','A new spring','The next generation of leaves opens')]):
    still(file,j//2,j%2,title,f'{cam}   {t:04d}',desc)
export(board,'Blender Cycles    /    F follows the crown. Y looks across the foot. Z is a closer view.')
board=panel('Maple-Frost','Beneath the maple','A single view of the grass, through autumn and into the next growing season.','Camera Y    /    Acer palmatum',3)
for j,(t,title,msg) in enumerate([
    (2596,'Shelter','The crown still shades the bank'),
    (2618,'In the air','Late leaves drift over the bank'),
    (2631,'Under the fork','A broken layer of leaves gathers in the grass'),
    (2645,'Bare branches above','Russet leaves cling to the bank'),
    (2669,'New growth above','Old leaves have lost some of their colour'),
    (2700,'Back into the grass','Old fans disappear into the bank')]):
    still('Windrow-'+str(t),j//2,j%2,title,f'Y   {t}',msg)
export(board,'Each leaf on the ground ages from the moment it lands.')
board=panel('Maple-At-Grass-Level','Among the blades','A closer look at the curved tips, the older veins and the rolled margins of the leaf.','Camera Z    /    Acer palmatum',2)
for j,(t,title,msg) in enumerate([
    (2621,'Still falling','Scarlet leaves drift over the copper ones'),
    (2632,'Fresh copper','Late arrivals lie near the earlier ones'),
    (2645,'After the fall','Deep russet takes the place of red'),
    (2669,'Returning light','Spring finds remnants of the old crown')]):
    still('Study-Z-'+str(t),j//2,j%2,title,f'Z   {t}',msg)
export(board,'Blender Cycles    /    All four exposures use the same lens on one patch of grass.')

