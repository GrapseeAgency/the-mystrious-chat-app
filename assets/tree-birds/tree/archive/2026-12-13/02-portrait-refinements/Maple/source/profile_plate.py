"""Vector guide with embedded unmodified Cycles renders, not device screenshots."""
from pathlib import Path
from base64 import b64encode
from html import escape
D=Path(__file__).resolve().parent.parent
pieces=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1490" height="1190" viewBox="0 0 1490 1190">', '<title>Maple | proposed Anuxeve profile art area</title>']
def rect(x,y,w,h,fill,r=0,alpha=1):pieces.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" opacity="{alpha}"/>')
def label(x,y,v,sz,fc='#282c23',family='DejaVu Sans',align='start',weight='normal',tracking=0.):pieces.append(f'<text x="{x}" y="{y}" font-family="{family}" text-anchor="{align}" font-size="{sz}" font-weight="{weight}" fill="{fc}" letter-spacing="{tracking}">{escape(v)}</text>')
bg='#f5f3eb';fg='#272e24';green='#365144';rust='#9f3d22';muted='#565d51'
rect(0,0,1490,1190,bg)
label(67,56,'ANUXEVE   /   PROFILE STUDY',16,rust,weight='bold',tracking=2)
label(65,125,'One maple, three portrait crops',53,fg,'DejaVu Serif')
label(1420,56,'FRAME   803',15,muted,align='end',tracking=1.6)
label(67,167,'The root and crown stay between the reserved bands. Outer branches continue beyond the sides.',22,muted)
rect(67,195,1355,1,'#c9c9b9')
for j,(w,h,top,bottom,caption,center) in enumerate([(360,640,70,90,'Short',304),(390,844,86,110,'Narrow',777),(430,932,91,116,'Tall',1222)]):
    img=(D/'figures'/f'Maple-{w}x{h}.png').read_bytes()
    H=773;W=H*w/h;X=center-W/2;Y=266
    label(X,Y-24,caption,21,fg,weight='bold')
    label(X+W,Y-24,f'{w} × {h}',20,muted,align='end')
    pieces.append(f'<g transform="translate({X},{Y}) scale({H/h})">')
    rect(-3,-3,w+6,h+6,fg,5)
    pieces.append(f'<image x="0" y="0" width="{w}" height="{h}" xlink:href="data:image/png;base64,{b64encode(img).decode()}" preserveAspectRatio="xMidYMid meet"/>')
    for a,b,t in [(0,top,'HEADER'),(h-bottom,bottom,'CONTROLS')]:
        rect(0,a,w,b,'#13231c',0,.95)
        label(w/2,a+b/2+5,f'{t}   /   {b} PX',14,'#e7ecdc',align='middle',weight='bold',tracking=1.6)
    for a in [top,h-bottom]:rect(0,a-1,w,2,'#ffc876')
    pieces.append('</g>')
rect(67,1086,1355,1,'#c9c9b9')
label(67,1128,'Dark bands mark assumed UI space, not the current app. The unmarked renders are included separately.',19,muted)
label(67,1163,'Blender 4.3.2    /    Orthographic lenses    /    Square pixels    /    No change to model proportions',16,green)
pieces.append('</svg>')
(D/'Maple-Profile-Guide.svg').write_text('\n'.join(pieces))
