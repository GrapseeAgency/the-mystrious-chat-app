"""Arrange original, unaltered native Blender frames on editable botanical plates."""
from pathlib import Path
from html import escape
import hashlib,json,subprocess,struct
P=Path(__file__).resolve().parent.parent
K=P/'checks'
def read(name):return json.loads((K/(name+'.json')).read_text())
def digest(name):return hashlib.sha256((P/name).read_bytes()).hexdigest()
green=read('first_green')
shoot=green['moving_branch'];start=round(green['break_at'])
def src(cam,t):
    if cam=='F':return 'proof/Maple-%04d.png'%t
    return 'proof/Study-%s-%04d.png'%(cam,t)
def pair(lens,t):
    before='proof/Windrows-%s-%04d.png'%(lens,t)
    after=src(lens,t)
    return before,after
def checksum(prior,present):
    left=read('sightlines-prior')[Path(prior).stem]
    right=read('sightlines-photos')[Path(present).stem]
    error=max(abs(p-q)for m,n in zip(left['world'],right['world'])for p,q in zip(m,n))
    matching={k:left[k]==right[k]for k in left if k!='world'}
    assert all(matching.values()) and error<.000002,(prior,error,matching)
    assert digest(prior)!=digest(present)
    return dict(earlier=prior,earlier_png_sha256=digest(prior),current=present,current_png_sha256=digest(present),
      max_matrix_difference=error,matched=matching,frame=right['frame'],camera=right['camera'])
paper='#f7f4ec';ink='#1d322a';body='#445943';rust='#92391f';gray='#536353';line='#c8cdb7'
serif='DejaVu Serif';sans='DejaVu Sans'
def text(x,y,t,pt=24,col=ink,font=sans,bold=False,end=False,spacing=0):
    align='end' if end else 'start';weight='bold' if bold else 'normal'
    pieces.append(f'<text x="{x}" y="{y}" font-family="{font}" font-weight="{weight}" fill="{col}" font-size="{pt}" text-anchor="{align}" letter-spacing="{spacing}">{escape(str(t))}</text>')
def box(x,y,w,h,c):
    pieces.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
def image(x,y,w,h,name):
    b=(P/name).read_bytes();a,c=struct.unpack('>II',b[16:24]);assert w*c==a*h,(name,w,h,a,c)
    pieces.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet" xlink:href="{name}"/>')
def begin(w,h,chapter,title,subtitle):
    global pieces
    pieces=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><title>{escape(title)}</title>']
    box(0,0,w,h,paper)
    text(54,62,'JAPANESE MAPLE    /    '+chapter,21,rust,bold=True,spacing=2)
    text(w-54,62,'Acer palmatum',25,body,serif,end=True)
    text(50,151,title,72,ink,serif)
    text(54,212,subtitle,28,body)
    box(54,246,w-108,2,line)
def finish(name,w,h,note):
    box(54,h-87,w-108,2,line)
    text(54,h-32,note,22,body)
    pieces.append('</svg>')
    v=P/('Maple-'+name+'.svg');v.write_text('\n'.join(pieces))
    subprocess.run(['inkscape',str(v),'--export-filename='+str(v.with_suffix('.png'))],check=True)
def page(name,chapter,title,subtitle,rows,note):
    h=285+632*(len(rows)//2)+89;w=1572
    begin(w,h,chapter,title,subtitle)
    for j,(cam,t,caption) in enumerate(rows):
        x=54+j%2*744;y=285+632*(j//2)
        image(x,y,720,540,src(cam,t))
        text(x,y+583,caption,28,ink,bold=True)
        text(x+720,y+583,'%s   %04d'%(cam,t),21,rust,bold=True,end=True,spacing=1.)
    finish(name,w,h,note)
def seen(lens):
    return sorted(int(p.stem.split('-')[-1]) for p in (P/'proof').glob('Study-%s-*.png'%lens))
def sequence(lens,titles):
    dates=seen(lens);assert len(titles)==len(dates),(titles,dates)
    return [(lens,d,q) for d,q in zip(dates,titles)]
page('In-the-Bud','01   /   FIRST GREEN','The opening palm',
    'A bud on the previous year’s wood. The camera eases back as the leaf unfolds.',
    sequence('AD',['Closed scales','At the seam','The first trace of red','A narrow fan','The tips part','A summer leaf']),
    'AD follows the same socket in every view. The numbers are Blender frames, not calendar dates.')
page('At-the-Tip','02   /   FIRST GREEN','Beyond last year’s tip',
    'At the end of the older wood, a new shoot adds length before it adds girth.',
    sequence('AE',['Before extension','The first internodes','The shoot lengthens','Opposite pairs open','Filling out','The tip settles']),
    'AE stays with the base of this one shoot. The lens and the field of view stay fixed as the branch moves.')
page('Tiny-Flowers','03   /   FIRST GREEN','Flowers under the leaves',
    'Early spring at a single flower, then a wider view of the developing keys.',
    [('AG',2479,'An opening bud'),('AG',2483,'Petals and sepals'),('AG',2486,'At the nectar ring'),('AG',2495,'The sepals roll back'),
     ('O',2502,'The young keys'),('O',2561,'Winged fruit')],
    'AG travels with the flower stalk. O shows paired fruit developing beneath a branch.')
page('The-First-Fork','04   /   FIRST GREEN','The surface of a branch',
    'The same lower fork through four ages, then a closer look at old and new wood.',
    [('V',1260,'Young wood'),('V',1801,'The shoulder broadens'),('V',2190,'Silver at the fork'),('V',2546,'Mature bark'),
     ('AI',2546,'At the junction'),('AF',2726,'On a new shoot')],
    'The lower wood keeps its grain as the branch thickens. AF looks at the last pair near a growing tip.')
page('One-Leaf','05   /   FIRST GREEN','A place on the twig',
    'Return to the same point on the same branch, from one summer to the next.',
    [('AH',2561,'Summer shade'),('AH',2596,'Autumn colour'),('AH',2606,'The last fans'),('AH',2645,'Resting bud'),
     ('AD',start+9,'Emerging from the scales'),('AH',2693,'A fresh blade')],
    'AH holds its framing at the petiole. AD is a second, closer observation at the same site.')
page('On-the-Tree','06   /   FIRST GREEN','The whole maple',
    'From the first two forks to an older crown, followed through the seasons.',
    [('F',1,'First forks'),('F',760,'The young leader'),('F',1260,'New side branches'),('F',1801,'The crown fills out'),
     ('F',2486,'Spring flowering'),('F',2546,'Midsummer shade'),('F',2596,'Autumn colour'),('F',2645,'Resting wood'),
     ('F',2670,'The next flush'),('F',2727,'New wood at the rim')],
    'F follows the crown as it spreads. For the actual difference in size, use the fixed view in Maple-Fixed-Scale.')
observations=[('AD',start,'An early spring bud'),('AD',start+9,'The opening leaf'),('AG',2486,'A single flower'),('AE',seen('AE')[-1],'The new shoot'),('V',2546,'Bark at the fork')]
w,h=1572,290+len(observations)*624+110
begin(w,h,'07   /   MATCHED VIEWS','Windrows and First Green',
    'The same tree at the same frame, with matched light, camera, focus and exposure.')
text(54,301,'WINDROWS',23,gray,bold=True,spacing=1.8);text(798,301,'FIRST GREEN',23,rust,bold=True,spacing=1.8)
pairs=[]
for i,(cam,t,title) in enumerate(observations):
    y=331+624*i;before,after=pair(cam,t);pairs.append(checksum(before,after))
    image(54,y,720,540,before);image(798,y,720,540,after)
    text(54,y+579,title,26,ink,bold=True);text(1518,y+579,cam+'    '+str(t),22,rust,bold=True,end=True)
(K/'comparison.json').write_text(json.dumps(dict(matched_views=pairs,method='Opened the earlier file separately, reconstructed observation lenses in the loaded copy only, and matched their evaluated transforms. Frame, lens, exposure and sample counts are in the sightlines reports.'),indent=2))
finish('First-Green-Comparison',w,h,'Five independent Blender Cycles comparisons. The earlier scene has not been overwritten.')
w,h=1044,2606
begin(w,h,'A CLOSER LOOK','First green','A year at the tip of a Japanese maple branch.')
image(54,278,936,702,src('AD',start+14))
text(54,1024,'A new leaf unfolds',31,ink,bold=True)
text(990,1024,'AD   %04d'%(start+14),21,rust,bold=True,end=True)
image(54,1073,456,342,src('AD',start));image(534,1073,456,342,src('AG',2486))
text(54,1457,'Two scales at the tip',26,ink,bold=True)
text(534,1457,'A flower in spring',26,ink,bold=True)
image(54,1503,456,342,src('AE',seen('AE')[-1]));image(534,1503,456,342,src('V',2546))
text(54,1885,'This year’s wood',26,ink,bold=True);text(534,1885,'The older fork',26,ink,bold=True)
image(54,1938,456,342,src('F',760));image(534,1938,456,342,src('F',2727))
text(54,2323,'A young crown',26,ink,bold=True)
text(534,2323,'An older crown',26,ink,bold=True)
box(54,2365,936,2,line)
text(54,2422,'The leaf and its bud share one point on last year’s branch.',26,body)
text(54,2465,'The two crown views follow the tree at different distances.',26,body)
finish('First-Green',w,h,'Anuxeve    /    Japanese maple    /    Blender Cycles')

