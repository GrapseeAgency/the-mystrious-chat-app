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
    before='proof/Earlier-%s-%04d.png'%(lens,t)
    after=src(lens,t)
    return before,after
def checksum(prior,present):
    left=read('sightlines-prior')[Path(prior).stem]
    right=read('sightlines-photos')[Path(present).stem]
    error=max(abs(p-q)for m,n in zip(left['world'],right['world'])for p,q in zip(m,n))
    matching={k:left[k]==right[k]for k in left if k!='world'}
    assert all(matching.values()) and error<.000002,(prior,error,matching)
    return dict(earlier=prior,earlier_png_sha256=digest(prior),current=present,current_png_sha256=digest(present),
      changed_pixels_encoded=digest(prior)!=digest(present),max_matrix_difference=error,matched=matching,frame=right['frame'],camera=right['camera'])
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
page('At-the-Node','01   /   PAIRED BUDS','A place on the twig',
    'One socket from summer to autumn, through winter and into a second spring.',
    [('AH',2561,'In the shade'),('AH',2596,'Turning amber'),('AH',2606,'The last fans'),
     ('AH',2645,'A bud in winter'),('AD',2666,'The next leaf parts'),('AH',2693,'A new palm')],
    'AH returns to the same point on the twig. AD shows the same bud up close. Numbers are Blender frames.')
page('Paired-Buds','02   /   PAIRED BUDS','Beside the leaf stalk',
    'The stem thickens where two leaves emerge. A small bud takes shape on each side.',
    [('AN',2687,'A tender stem'),('AN',2705,'The second node'),('AO',2705,'Beside the stalk'),
     ('AO',2720,'Two scales emerge'),('AO',2740,'Summer colour'),('AO',2772,'A bud held in the axil')],
    'AN and AO follow the second pair on the same shoot. These buds have not yet opened at the end of this study.')
page('A-New-Pair','03   /   PAIRED BUDS','Near the shoot tip',
    'Four leaf pairs open along one twig. Its tip carries the last two buds close together.',
    [('AE',2680,'The young shoot'),('AE',2698,'Lengthening'),('AE',2720,'Four pairs along the twig'),
     ('AK',2720,'Between the nodes'),('AP',2720,'The last two stalks'),('AP',2772,'Buds behind the stalks')],
    'AE stays near the base. AP follows the opposite pair at the very tip as the twig moves in the breeze.')
page('Flowers-and-Keys','04   /   PAIRED BUDS','A flower and its stem',
    'A fine stalk meets the twig. At its other end, a narrow cup supports each flower.',
    [('AR',2486,'The stem base'),('AS',2486,'Along the spray'),('AQ',2486,'Under the sepals'),
     ('AL',2486,'Pollen sacs'),('AG',2495,'The flower ages'),('O',2561,'Wings in the shade')],
    'AG, AL and AQ follow one flower. O shows developing fruit on this tree, not a one-to-one identification.')
page('Wood','05   /   PAIRED BUDS','The surface of a branch',
    'The same lower fork through four ages, then a closer look at old and new wood.',
    [('V',1260,'Young wood'),('V',1801,'The shoulder broadens'),('V',2190,'The older fork'),
     ('V',2546,'Mature wood'),('AI',2546,'Bark at the junction'),('AF',2726,'The new season')],
    'V stays with the same fork. AI and AF are closer studies on other parts of this tree.')
page('On-the-Tree','06   /   PAIRED BUDS','The whole maple',
    'From the first two forks to an older crown, followed through the seasons.',
    [('F',1,'First forks'),('F',760,'The young leader'),('F',1260,'New side branches'),('F',1801,'The crown fills out'),
     ('F',2486,'Spring flowering'),('F',2546,'Midsummer shade'),('F',2596,'Autumn colour'),('F',2645,'Resting wood'),
     ('F',2670,'The next flush'),('F',2727,'New wood at the rim')],
    'F follows the crown as it spreads. For the actual difference in size, use the fixed view in Maple-At-One-Scale.')
observations=[('AN',2687,'The opening pair'),('AN',2705,'The node broadens'),('AN',2720,'Growth at the node'),('AN',2772,'Resting buds at the node'),('AK',2720,'The twig above the joint'),('AF',2726,'Late spring'),('AG',2486,'Petals and sepals'),('AL',2486,'The pollen ring')]
w,h=1572,290+len(observations)*624+110
begin(w,h,'07   /   MATCHED VIEWS','Side Veins and Paired Buds',
    'The same tree at the same frame, using the same camera, focus and exposure.')
text(54,301,'SIDE VEINS',23,gray,bold=True,spacing=1.8);text(798,301,'PAIRED BUDS',23,rust,bold=True,spacing=1.8)
pairs=[]
for i,(cam,t,title) in enumerate(observations):
    y=331+624*i;before,after=pair(cam,t);pairs.append(checksum(before,after))
    image(54,y,720,540,before);image(798,y,720,540,after)
    text(54,y+579,title,26,ink,bold=True);text(1518,y+579,cam+'    '+str(t),22,rust,bold=True,end=True)
(K/'comparison.json').write_text(json.dumps(dict(matched_views=pairs,method='Used byte-identical published Side Veins stills and original sightlines on the left. Re-opened the new master and rendered each pose with those retained cameras on the right. Frame, lens, exposure and sample counts are in the sightlines reports.'),indent=2))
finish('Paired-Buds-Comparison',w,h,'Eight paired Cycles views. Left: original Side Veins renders. Right: new renders from the same maple.')
w,h=1044,2606
begin(w,h,'ONE NEW TWIG','Paired Buds','Where a new bud grows beside a leaf stalk.')
image(54,278,936,702,src('AO',2772))
text(54,1024,'At the second leaf pair',31,ink,bold=True)
text(990,1024,'AO   2772',21,rust,bold=True,end=True)
image(54,1073,456,342,src('AO',2705));image(534,1073,456,342,src('AP',2772))
text(54,1457,'Earlier on the same stem',26,ink,bold=True)
text(534,1457,'At the very tip',26,ink,bold=True)
image(54,1503,456,342,src('AQ',2486));image(534,1503,456,342,src('AI',2546))
text(54,1885,'Below a flower',26,ink,bold=True);text(534,1885,'An older fork',26,ink,bold=True)
image(54,1938,456,342,src('F',760));image(534,1938,456,342,src('F',2727))
text(54,2323,'A young crown',26,ink,bold=True)
text(534,2323,'An older crown',26,ink,bold=True)
box(54,2365,936,2,line)
text(54,2422,'The last two buds sit side by side at the end of a twig.',26,body)
text(54,2465,'The lower pair shows the tree at different distances.',26,body)
finish('Where-Buds-Form',w,h,'Anuxeve    /    Japanese maple    /    Blender Cycles')

