"""Typeset original Blender frames and evaluated diameters on a portable SVG page."""
from pathlib import Path
from html import escape
import json,subprocess,hashlib,sys,shutil
p=Path(__file__).resolve().parent.parent
r=json.loads((p/'checks/growth.json').read_bytes())['frames']
prior=Path(sys.argv[1]);old=json.loads((prior/'checks/growth.json').read_bytes())['frames']
parts=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1664" height="2332" viewBox="0 0 1664 2332"><title>Maple | Change in the same tree</title>']
paper='#f8f5ee';ink='#202d23';green='#495640';rust='#9b3820';grey='#627161';line='#c8cbb9'
def rect(x,y,w,h,c):parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
def txt(x,y,msg,sz,fill=ink,font='DejaVu Sans',weight='normal',track=0,anchor='start'):
    parts.append(f'<text x="{x}" y="{y}" font-size="{sz}" fill="{fill}" font-family="{font}" font-weight="{weight}" letter-spacing="{track}" text-anchor="{anchor}">{escape(msg)}</text>')
def proof(file,x,y,w):
    assert (p/file).is_file()
    parts.append(f'<image x="{x}" y="{y}" width="{w}" height="{w*.75}" preserveAspectRatio="xMidYMid meet" xlink:href="{file}"/>')
rect(0,0,1664,2332,paper)
txt(64,68,'ANUXEVE    /    JAPANESE MAPLE',21,rust,weight='bold',track=2.1)
txt(1600,68,'Acer palmatum',25,green,anchor='end')
txt(60,158,'One tree, two edits',73,ink,'DejaVu Serif')
txt(64,221,'The same camera and frame numbers, from the first tall shoot to the autumn crown.',30,green)
rect(64,253,1536,2,line)
txt(64,307,'09    /    The turning edge',28,green,weight='bold')
txt(844,307,'New    /    Summer wood',28,rust,weight='bold')
sources=[]
for j,(f,caption) in enumerate([(760,'Long shoots and new side buds'),(1260,'The widening fork'),(2596,'A higher, layered crown')]):
    name='Maple-%04d.png'%f
    src=prior/'proof'/name;target=p/'proof'/('Earlier-%04d.png'%f)
    digest=hashlib.sha256(src.read_bytes()).hexdigest()
    assert digest+'  proof/'+name in (prior/'SHA256SUMS').read_text()
    shutil.copyfile(src,target)
    sources.append(dict(frame=f,prior_file='proof/'+name,old_sha256=digest,new_sha256=hashlib.sha256((p/'proof'/name).read_bytes()).hexdigest()))
    top=332+640*j
    for col in (0,1):
        left=64+780*col
        proof('proof/'+(target.name if col==0 else name),left,top,756)
        if col==0:
            txt(left,top+605,'F %04d'%f,22,rust,weight='bold')
            txt(left+111,top+605,caption,25,ink,weight='bold')
        else:
            before=old[str(f)];after=r[str(f)]
            if j==2:desc='New side shoots visible   ·   '+str(json.loads((p/'checks/growth.json').read_bytes())['shoot_checks'][str(f)]['visible'])
            else:desc='Basal wood   ·   %.2f mm to %.2f mm'%(before['root_wood_mm'],after['root_wood_mm'])
            txt(left,top+605,desc,25,green)
rect(64,2265,1536,2,line)
txt(64,2309,'Direct Blender Cycles renders. Diameter is measured on the same ring, inside the outer bark.',23,green)
parts.append('</svg>')
src=p/'Maple-Comparison.svg';src.write_text('\n'.join(parts))
subprocess.run(['inkscape',str(src),'--export-filename='+str(p/'Maple-Comparison.png')],check=True)
(p/'checks/comparison.json').write_text(json.dumps(sources,indent=2))

