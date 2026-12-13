"""A 1:1 view of the same release, with the preceding landing for comparison.
Usage: python3 source/tracking.py frames "$PREVIOUS" 50 59 69 71 80
"""
from pathlib import Path
import hashlib,json,shutil,sys,subprocess
from html import escape
frames=Path(sys.argv[1]);prior=Path(sys.argv[2]);pick=[int(q)for q in sys.argv[3:]]
assert len(pick)==5 and sorted(set(pick))==pick
out=Path(__file__).resolve().parent.parent
proof=out/'proof';notes=out/'checks'
manifest=json.loads((notes/'movie.json').read_bytes())
receipt=json.loads((notes/'flight.json').read_bytes())
ink='#212b23';paper='#faf8f2';muted='#4b5c4d';accent='#8c3924'
parts=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1144" height="1626" viewBox="0 0 1144 1626"><title>Japanese maple | One wing to the grass</title><rect width="1144" height="1626" fill="'+paper+'"/>']
def txt(x,y,msg,size=19,col=ink,face='DejaVu Sans',wt='normal',anchor='start',space=0.):
    parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-family="{face}" font-weight="{wt}" fill="{col}" text-anchor="{anchor}" letter-spacing="{space}">{escape(msg)}</text>')
txt(48,44,'ANUXEVE    /    JAPANESE MAPLE',15,accent,wt='bold',space=1.5)
txt(1096,44,'Acer palmatum   /   Camera Q',17,muted,anchor='end')
txt(45,108,'One wing to the grass',49,ink,'DejaVu Serif')
txt(48,151,'The camera follows a single winged seed from the branch to the moss.',22,muted)
parts.append('<path d="M48 176H1096" stroke="#c5c9bb" stroke-width="2"/>')
record=[]
stamp=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
saved=json.loads((prior/'checks/tracking.json').read_bytes())
assert saved['object']==receipt['tracked_wing']
pick.insert(2,-1)
for j,i in enumerate(pick):
    if i<0:
        previous=saved['frames'][-1]
        assert previous['blender_frame']==manifest['frames'][pick[3]]['blender_frame']==2619.0261
        assert previous['camera']=='Q'
        raw=prior/previous['file']
        assert stamp(raw)+'  '+previous['file'] in (prior/'SHA256SUMS').read_text()
        item={k:v for k,v in previous.items()if k!='file'}
        name='Turn-earlier.png'
    else:
        item=manifest['frames'][i]
        assert item['camera']=='Q' and item['index']==i
        raw=frames/('maple-%03d.png'%i)
        name='Turn-%03d.png'%i
    assert stamp(raw)==item['source_png_sha256']
    shutil.copyfile(raw,proof/name)
    assert stamp(proof/name)==stamp(raw)
    x=48+(j%2)*536;y=198+(j//2)*450
    parts.append(f'<image x="{x}" y="{y}" width="512" height="384" preserveAspectRatio="xMidYMid meet" xlink:href="proof/{name}"/>')
    txt(x,y+416,['At release','Below the leaves','Earlier landing','New landing','First bounce','Under a leaf'][j],19,ink,wt='bold')
    txt(x+512,y+416,'FRAME   %09.4f'%item['blender_frame'],15,accent,wt='bold',anchor='end',space=.9)
    record.append(dict(file='proof/'+name,edition='Rootward' if i>=0 else 'Keys in the wind',**item))
parts.append('<path d="M48 1555H1096" stroke="#c5c9bb" stroke-width="2"/>')
txt(48,1597,'Blender Cycles   /   The middle row compares the same seed at the same instant in the two editions.',18,muted)
parts.append('</svg>')
src=out/'Maple-One-Wing.svg';src.write_text('\n'.join(parts))
subprocess.run(['inkscape',str(src),'--export-filename='+str(src.with_suffix('.png'))],check=True)
(notes/'tracking.json').write_text(json.dumps(dict(object=receipt['tracked_wing'],frames=record),indent=2))


