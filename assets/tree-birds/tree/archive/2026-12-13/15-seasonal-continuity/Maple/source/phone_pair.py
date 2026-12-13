"""A vertical card comparing camera Y in the same light on two separate native masters."""
from pathlib import Path
import json,hashlib,shutil,sys,subprocess
from html import escape
p=Path(__file__).resolve().parent.parent
prior=Path(sys.argv[1])
src=prior/'proof/Maple-2645.png'
target=p/'proof/One-Bark-Y-2645.png'
new=p/'proof/Windrow-2645.png'
digest=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
assert digest(src)+'  proof/Maple-2645.png' in (prior/'SHA256SUMS').read_text()
assert target.is_file()
assert digest(new)!=digest(target)
ink='#1c3027';paper='#f8f6ee';accent='#983e27';muted='#465745'
els=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1028" height="1828" viewBox="0 0 1028 1828"><title>Acer palmatum: the first frost, frame 2645</title><rect width="1028" height="1828" fill="#f8f6ee"/>']
def label(x,y,msg,size,c=ink,face='DejaVu Sans',weight='normal',anchor='start',spacing=0):
    els.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" font-family="{face}" font-weight="{weight}" letter-spacing="{spacing}" text-anchor="{anchor}">{escape(msg)}</text>')
label(48,55,'JAPANESE MAPLE',22,accent,weight='bold',spacing=2.1)
label(980,55,'CAMERA Y     /     FRAME 2645',21,muted,anchor='end',spacing=1.2)
label(45,143,'After the last leaf',70,ink,'DejaVu Serif')
for j,(pic,title,caption)in enumerate(((target,'Before','The old season clears away'),(new,'After','Fallen leaves gather in the grass'))):
    yy=176+783*j
    els.append(f'<path d="M48 {yy}H980" stroke="#b5bcae" stroke-width="2"/>')
    label(48,yy+46,title,31,ink,weight='bold')
    label(980,yy+44,caption,28,muted,anchor='end')
    els.append(f'<image x="48" y="{yy+64}" width="932" height="699" xlink:href="proof/{pic.name}"/>')
label(48,1789,'One Bark    /    Windrows',24,accent,weight='bold')
label(980,1789,'Same tree, frame and lighting',24,muted,anchor='end')
els.append('</svg>')
page=p/'Maple-After-the-Last-Leaf.svg';page.write_text('\n'.join(els))
subprocess.run(['inkscape',str(page),'--export-filename='+str(page.with_suffix('.png'))],check=True)


