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
page('At-the-Node','01   /   SIDE VEINS','A place on the twig',
    'One socket from summer to autumn, through winter and into a second spring.',
    [('AH',2561,'In the shade'),('AH',2596,'Turning amber'),('AH',2606,'The last fans'),
     ('AH',2645,'A bud in winter'),('AD',2666,'The next leaf parts'),('AH',2693,'A new palm')],
    'AH returns to the same point on the twig. AD shows the same bud up close. Numbers are Blender frames.')
page('Opening','02   /   SIDE VEINS','The folded palm',
    'Watch the two sides of the bud move apart before the new leaf opens.',
    [('AD',2657,'At the seam'),('AD',2666,'A narrow fan'),('AD',2671,'The lobes part'),
     ('AD',2681,'Fully spread'),('AJ',2693,'The new edge'),('AJ',2561,'One summer earlier')],
    'AD eases back as the palm spreads. AJ looks along the edge of two different leaves at the same site.')
page('A-New-Pair','03   /   SIDE VEINS','Two leaves at a time',
    'Look for the same twig emerging on the right. Its leaf pairs turn as the shoot grows.',
    [('AE',2680,'The young shoot'),('AE',2698,'Lengthening'),('AE',2720,'Four pairs along the twig'),
     ('AK',2720,'Between the nodes'),('AN',2705,'At the second pair'),('AN',2772,'The twig thickens')],
    'AE stays near the base. AN moves with the second pair as the twig grows and bends in the breeze.')
page('Flowers-and-Keys','04   /   SIDE VEINS','Under the flowers',
    'The small red sepals bend away from the pale petals. Later, paired wings form.',
    [('AG',2479,'Opening'),('AG',2486,'Petals and sepals'),('AL',2486,'Pollen sacs'),
     ('AG',2495,'The flower ages'),('O',2522,'The first keys'),('O',2561,'Wings in the shade')],
    'AG and AL follow one flower. O shows developing fruits on the same tree, not an individual flower-to-key identification.')
page('Wood','05   /   SIDE VEINS','The surface of a branch',
    'The same lower fork through four ages, then two closer looks at the older wood.',
    [('V',1260,'Young wood'),('V',1801,'The shoulder broadens'),('V',2190,'The older fork'),
     ('V',2546,'Mature wood'),('AI',2546,'Bark at the junction'),('AM',2546,'Pale rims on the bark')],
    'The older bark keeps its grain as the branch thickens. These are native surface and lighting changes in Blender.')
page('On-the-Tree','06   /   SIDE VEINS','The whole maple',
    'From the first two forks to an older crown, followed through the seasons.',
    [('F',1,'First forks'),('F',760,'The young leader'),('F',1260,'New side branches'),('F',1801,'The crown fills out'),
     ('F',2486,'Spring flowering'),('F',2546,'Midsummer shade'),('F',2596,'Autumn colour'),('F',2645,'Resting wood'),
     ('F',2670,'The next flush'),('F',2727,'New wood at the rim')],
    'F follows the crown as it spreads. For the actual difference in size, use the fixed view in Maple-At-One-Scale.')
observations=[('AH',2561,'The summer blade'),('AH',2596,'The same leaf turns'),('AD',2671,'A new palm'),('AE',2720,'A shoot against the sky'),('AG',2486,'Pollen sacs and petals'),('AI',2546,'Along the old wood')]
w,h=1572,290+len(observations)*624+110
begin(w,h,'07   /   MATCHED VIEWS','First Green and Side Veins',
    'The same tree at the same frame, using the same camera, focus and exposure.')
text(54,301,'FIRST GREEN',23,gray,bold=True,spacing=1.8);text(798,301,'SIDE VEINS',23,rust,bold=True,spacing=1.8)
pairs=[]
for i,(cam,t,title) in enumerate(observations):
    y=331+624*i;before,after=pair(cam,t);pairs.append(checksum(before,after))
    image(54,y,720,540,before);image(798,y,720,540,after)
    text(54,y+579,title,26,ink,bold=True);text(1518,y+579,cam+'    '+str(t),22,rust,bold=True,end=True)
(K/'comparison.json').write_text(json.dumps(dict(matched_views=pairs,method='Used byte-identical published First Green stills and original sightlines on the left. Re-opened the new master and rendered each pose with those retained cameras on the right. Frame, lens, exposure and sample counts are in the sightlines reports.'),indent=2))
finish('Side-Veins-Comparison',w,h,'Six paired Cycles views. Left: original First Green renders. Right: new renders from the same maple.')
w,h=1044,2606
begin(w,h,'A CLOSER LOOK','Side Veins','Where a small vein meets a tooth on the leaf.')
image(54,278,936,702,src('AJ',2596))
text(54,1024,'A leaf in autumn',31,ink,bold=True)
text(990,1024,'AJ   2596',21,rust,bold=True,end=True)
image(54,1073,456,342,src('AH',2561));image(534,1073,456,342,src('AD',2671))
text(54,1457,'Earlier that summer',26,ink,bold=True)
text(534,1457,'The next spring',26,ink,bold=True)
image(54,1503,456,342,src('AL',2486));image(534,1503,456,342,src('AI',2546))
text(54,1885,'A flower opens',26,ink,bold=True);text(534,1885,'An older fork',26,ink,bold=True)
image(54,1938,456,342,src('F',760));image(534,1938,456,342,src('F',2727))
text(54,2323,'A young crown',26,ink,bold=True)
text(534,2323,'An older crown',26,ink,bold=True)
box(54,2365,936,2,line)
text(54,2422,'In spring, a new leaf opens at last year’s node.',26,body)
text(54,2465,'The two crown views follow the tree at different distances.',26,body)
finish('Side-Veins',w,h,'Anuxeve    /    Japanese maple    /    Blender Cycles')
