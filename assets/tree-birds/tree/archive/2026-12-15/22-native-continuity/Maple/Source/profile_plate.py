"""Place Blender RGBA renders under the previous snapshot's exact 390x844 profile mask.
Only the tree's embedded data URI is changed in the template.
python3 source/profile_plate.py /path/to/07-species-realism/Maple/Profiles/Maple-390x844.svg
"""
from pathlib import Path
import sys,subprocess,re,base64,json,hashlib,struct,tempfile
from html import escape
p=Path(__file__).resolve().parent.parent
layout=Path(sys.argv[1]);svg=layout.read_bytes()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(svg)=='38889d4a658498a5b3b641e8b82bf34180ca48e6bff817dc4cc267d46f0b9501'
imgs=re.findall(rb'data:image/png;base64,([a-zA-Z0-9+/=]+)',svg)
assert len(imgs)==3 and imgs[0]==imgs[2]
tmpl=svg.replace(imgs[1],b'@FRESH_TREE@')
proof=dict(layout=sha(svg),unchanged_template=sha(tmpl),grass=sha(base64.b64decode(imgs[0])),shots=[])
parts=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1740" height="1152" viewBox="0 0 1740 1152"><title>Japanese maple at a constant profile scale</title><rect width="1740" height="1152" fill="#f5f3ea"/>']
def label(x,y,msg,size=20,c='#29382c',face='DejaVu Sans',weight='normal',anchor='start',spacing=0):
    parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" font-family="{face}" font-weight="{weight}" letter-spacing="{spacing}" text-anchor="{anchor}">{escape(msg)}</text>')
label(50,50,'ANUXEVE    /    JAPANESE MAPLE',18,'#983a21',weight='bold',spacing=2.)
label(48,119,'After the Rain',53,face='DejaVu Serif')
label(1690,52,'390 × 844',21,anchor='end')
label(1690,108,'The original 390 × 844 camera',24,anchor='end')
with tempfile.TemporaryDirectory() as d:
    for j,(t,txt) in enumerate([(2779,'A crown turns'),(2824,'Winter tracing'),(2848,'The first wave'),(2897,'New summer')]):
        name='Registered-%04d.png'%t
        raw=(p/'proof'/name).read_bytes()
        assert struct.unpack('>II',raw[16:24])==(390,844)and raw[25]==6
        tmp=Path(d)/'scene.svg';dst=p/'proof'/('Profile-%04d.png'%t)
        encoded=base64.b64encode(raw)
        tmp.write_bytes(tmpl.replace(b'@FRESH_TREE@',encoded))
        assert tmp.read_bytes().replace(encoded,b'@FRESH_TREE@')==tmpl
        subprocess.run(['inkscape',str(tmp),'--export-width=390','--export-height=844','--export-filename='+str(dst)],check=True)
        proof['shots'].append(dict(frame=t,alpha=sha(raw),proof=sha(dst.read_bytes())))
        x=51+j*416
        parts.append(f'<rect x="{x-1}" y="156" width="392" height="846" fill="#c9c9b8"/><image x="{x}" y="157" width="390" height="844" xlink:href="proof/{dst.name}"/>')
        label(x,1048,txt,23,weight='bold');label(x+390,1048,'B %04d'%t,18,'#983a21',anchor='end')
label(51,1114,'Same camera and original grass, labels and masks. These are Blender placement studies, not live app captures.',22,'#4d5d4c')
parts.append('</svg>')
out=p/'Maple-Profile-After-the-Rain.svg';out.write_text('\n'.join(parts))
subprocess.run(['inkscape',str(out),'--export-filename='+str(p/'Maple-Profile-After-the-Rain.png')],check=True)
(p/'checks/profile.json').write_text(json.dumps(proof,indent=2))







