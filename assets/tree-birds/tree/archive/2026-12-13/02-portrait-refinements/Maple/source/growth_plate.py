"""Six unmodified Cycles stills, fit into equal 390:844 windows."""
from pathlib import Path
from base64 import b64encode
from html import escape
D=Path(__file__).resolve().parent.parent
out=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1920" height="1020" viewBox="0 0 1920 1020">', '<title>Maple | six moments with a fixed portrait camera</title>']
def rect(x,y,w,h,fill):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>')
def note(x,y,value,size,color,face='DejaVu Sans',weight='normal',align='start',spacing=0):
    out.append(f'<text x="{x}" y="{y}" font-family="{face}" font-size="{size}" fill="{color}" text-anchor="{align}" font-weight="{weight}" letter-spacing="{spacing}">{escape(value)}</text>')
paper='#f5f3eb';fg='#272e24';green='#365144';rust='#9f3d22';muted='#565d51'
rect(0,0,1920,1020,paper)
note(55,52,'ANUXEVE   /   LIVING MAPLE',17,rust,weight='bold',spacing=2)
note(53,121,'From a young crown to the next spring',55,fg,'DejaVu Serif')
note(1865,52,'FIXED CAMERA   /   390 × 844',16,muted,align='end',spacing=1.4)
note(55,167,'Watch the low fork on the left. New wood thickens around it, and the same branch is still there after the leaves fall.',23,muted)
items=[(1,'Young crown'),(390,'Second summer'),(752,'Full canopy'),(803,'Autumn'),(837,'Bare branches'),(869,'New leaves')]
for i,(f,label) in enumerate(items):
    x=55+305*i; w=285; h=w*844/390; y=205
    png='390x844' if f==803 else f'{f:03d}'
    img=b64encode((D/'figures'/('Maple-'+png+'.png')).read_bytes()).decode()
    out.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" xlink:href="data:image/png;base64,{img}" preserveAspectRatio="xMidYMid meet"/>')
    note(x,y+h+36,label,23,fg,weight='bold')
    note(x,y+h+68,f'FRAME  {f:03d}',15,rust,spacing=1.6)
rect(55,927,1810,1,'#c9c9b9')
note(55,973,'Same lens, root position and scale in every frame. The intervals vary to show growth and seasonal changes.',20,green)
out.append('</svg>')
(D/'Maple-Growth.svg').write_text('\n'.join(out))
