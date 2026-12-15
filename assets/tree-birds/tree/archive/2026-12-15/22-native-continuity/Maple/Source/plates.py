"""Small double-page botanical atlas. Always use the full, unaltered camera frame."""
from pathlib import Path
import json,subprocess,hashlib,struct,os
from html import escape
root=Path(__file__).resolve().parent.parent
obs=json.loads((root/'checks/readback.json').read_text())['frames']
panels={}
def trunk(f):return 'Base %.2f mm'%obs[str(f)]['base_diameter_mm']
def shoot(f):
    a,b=obs[str(f)]['tracked_pair_shoot_lengths_mm']
    return '%.1f and %.1f mm'%(a,b)
def plate(slug,no,title,deck,images,footer):
    assert len(images)==6
    w,h=1960,1394
    img=604
    src=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f'<title>{escape(title)}</title>',f'<rect width="{w}" height="{h}" fill="#f5f2e9"/>']
    def txt(x,y,t,size,colour='#24372f',weight='normal',tracking=0,position='start',face='Sans'):
        src.append(f'<text x="{x}" y="{y}" font-size="{size}" font-family="DejaVu {face}" font-weight="{weight}" fill="{colour}" letter-spacing="{tracking}" text-anchor="{position}">{escape(t)}</text>')
    def divider(y):src.append(f'<path stroke="#b7c0ac" stroke-width="2" d="M 50 {y} H 1910"/>')
    rust='#9b4228';soft='#596550'
    txt(50,54,'JAPANESE MAPLE     /     ACER PALMATUM',21,rust,'bold',2.3)
    txt(1910,54,'AFTER THE RAIN   /   %02d'%no,21,rust,'bold',2.3,'end')
    txt(47,132,title,64,face='Serif')
    txt(1910,127,deck,26,soft,position='end')
    divider(159)
    panels[slug]=[]
    for i,(lens,t,label,detail) in enumerate(images):
        name='Maple-%04d'%t if lens=='F' else 'Study-%s-%04d'%(lens,t)
        path='proof/'+name+'.png'
        png=(root/path).read_bytes();pw,ph=struct.unpack('>II',png[16:24])
        assert pw*3==ph*4
        x,y=50+628*(i%3),189+554*(i//3)
        src.append(f'<image x="{x}" y="{y}" width="{img}" height="{img*3//4}" xlink:href="{path}"/>')
        txt(x,y+490,label,28,weight='bold')
        txt(x+img,y+490,'%s  %04d'%(lens,t),20,rust,position='end')
        txt(x,y+522,detail,23,soft)
        panels[slug].append(dict(file=path,width=pw,height=ph,sha256=hashlib.sha256(png).hexdigest(),camera=lens,frame=t,caption=[label,detail]))
    divider(1293)
    txt(50,1348,footer,24,soft)
    txt(1910,1348,'ANUXEVE',22,weight='bold',tracking=2.3,position='end')
    src.append('</svg>')
    svg=root/(slug+'.svg');svg.write_text('\n'.join(src))
    subprocess.run(['inkscape',str(svg),'--export-filename='+str(svg.with_suffix('.png'))],check=True,env={**os.environ,'OMP_NUM_THREADS':'1'})
plate('Maple-The-Crown',1,'The first shoots, then shade','A moving camera follows the same maple.',[
    ('F',1,'First leaves',trunk(1)),('F',760,'A leader rises',trunk(760)),('F',1260,'Side branches spread',trunk(1260)),
    ('F',1801,'The older fork',trunk(1801)),('F',2781,'An autumn canopy',trunk(2781)),('F',2940,'Amber returns',trunk(2940))],
    'Measurements are across the first ring of the original wood. Framing follows the tree, so the scale varies.')
plate('Maple-After-the-Rain',2,'The next pair','Two small points at one node open at different times.',[
    ('AO',2772,'Beneath the leaf','Two buds sit inside the leaf bases.'),
    ('AU',2824,'After leaf fall','Look below the scales for the scar.'),
    ('AX',2836,'The scales lift','The first side starts to grow.'),
    ('AV',2843,'A single shoot',shoot(2843)),
    ('AW',2853,'Two growing tips',shoot(2853)),
    ('AW',2864,'The new leaf pairs',shoot(2864))],
    'Shoot lengths follow the centres of twelve rings from the base of each bud on shoot 16, pair two.')
plate('Maple-Through-the-Seasons',3,'One turn of the year','Old wood holds its place while the foliage changes.',[
    ('F',2772,'Autumn light','Scarlet spreads through the crown.'),
    ('F',2797,'Leaves fall','The gaps in the crown widen.'),
    ('F',2824,'Winter','Bare tips carry resting buds.'),
    ('AG',2846,'Red flowers','A cluster opens beneath the leaves.'),
    ('O',2897,'Paired wings','Two wings grow from a fruit.'),
    ('F',2897,'New green','The same tips now carry new leaves.')],
    'The calendar is compressed. The timing and shapes are modelled in Blender, not measured from a particular wild tree.')
(root/'checks/plates.json').write_text(json.dumps(panels,indent=2))
