"""Paired Buds' two younger profiles beside two new ones. All four share the same B registration."""
from pathlib import Path
import sys,subprocess,hashlib,json,shutil,struct
from html import escape
root=Path(__file__).resolve().parent.parent
parent=Path(sys.argv[1])
manifest={row[66:]:row[:64]for row in (parent/'SHA256SUMS').read_text().splitlines()}
identity=json.loads((root/'checks/identity.json').read_text())
assert identity['current']['profile_registration']==identity['previous']['profile_registration']
first=json.loads((parent/'checks/profile.json').read_text())
second=json.loads((root/'checks/profile.json').read_text())
for k in ('layout','unchanged_template','grass'):assert first[k]==second[k]
panes=[]
doc=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1740" height="1152" viewBox="0 0 1740 1152"><title>The same maple over time</title><rect width="1740" height="1152" fill="#f5f3ea"/>']
def label(x,y,msg,size=20,c='#29382c',face='DejaVu Sans',weight='normal',anchor='start',spacing=0):
    doc.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" font-family="{face}" font-weight="{weight}" letter-spacing="{spacing}" text-anchor="{anchor}">{escape(msg)}</text>')
label(50,50,'ANUXEVE    /    JAPANESE MAPLE',18,'#983a21',weight='bold',spacing=2.)
label(48,119,'A growing profile',53,face='DejaVu Serif')
label(1690,52,'390 × 844',21,anchor='end')
label(1690,108,'One root position, one fixed camera',24,anchor='end')
for j,(t,name)in enumerate([(760,'Young leader'),(1260,'The first fork'),(2779,'Autumn'),(2897,'After the thaw')]):
    path='proof/Profile-%04d.png'%t
    if j<2:
        recorded=manifest[path]
        src=parent/path
        path=path.replace('/Profile-','/Parent-Profile-')
        shutil.copyfile(src,root/path)
    else:recorded=next(x['proof']for x in second['shots']if x['frame']==t)
    raw=(root/path).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==recorded and struct.unpack('>II',raw[16:24])==(390,844)
    x=51+j*416
    doc.append(f'<rect x="{x-1}" y="156" width="392" height="846" fill="#c9c9b8"/><image x="{x}" y="157" width="390" height="844" xlink:href="{path}"/>')
    label(x,1048,name,23,weight='bold');label(x+390,1048,'B %04d'%t,18,'#983a21',anchor='end')
    panes.append(dict(frame=t,source='Paired Buds'if j<2 else 'After the Rain',path=path,sha256=recorded))
label(51,1114,'The two younger views are from Paired Buds, the two mature views from After the Rain. Blender placement studies, not app captures.',21,'#4d5d4c')
doc.append('</svg>')
svg=root/'Maple-Ages-in-Profile.svg';svg.write_text('\n'.join(doc))
subprocess.run(['inkscape',str(svg),'--export-filename='+str(svg.with_suffix('.png'))],check=True)
(root/'checks/profile_ages.json').write_text(json.dumps(dict(template=first['unchanged_template'],grass=first['grass'],profiles=panes),indent=2))
