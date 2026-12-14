"""Typeset original Blender frames and evaluated diameters on a portable SVG page."""
from pathlib import Path
from html import escape
import json,subprocess
p=Path(__file__).resolve().parent.parent
r=json.loads((p/'checks/growth.json').read_bytes())['frames']
parts=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1664" height="2428" viewBox="0 0 1664 2428"><title>Maple | At a constant scale</title>']
paper='#f8f5ee';ink='#202d23';green='#495640';rust='#9b3820';grey='#627161';line='#c8cbb9'
def rect(x,y,w,h,c):parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
def txt(x,y,msg,sz,fill=ink,font='DejaVu Sans',weight='normal',track=0,anchor='start'):
    parts.append(f'<text x="{x}" y="{y}" font-size="{sz}" fill="{fill}" font-family="{font}" font-weight="{weight}" letter-spacing="{track}" text-anchor="{anchor}">{escape(msg)}</text>')
lock=json.loads((p/'checks/fixed.json').read_bytes())
assert lock['unchanged'] and not lock['unloaded_objects']
rect(0,0,1664,2428,paper)
txt(64,68,'ANUXEVE    /    JAPANESE MAPLE',21,rust,weight='bold',track=2.1)
txt(1600,68,'Acer palmatum',25,green,anchor='end')
txt(60,158,'From first forks to autumn',70,ink,'DejaVu Serif')
txt(64,223,'One fixed camera. The tree grows into the frame, starting just above the grass.',30,green)
rect(64,262,1536,2,line)
titles=['The first forks','A new leader','Branches fill the gaps','The middle years','Reaching the light','Mature autumn']
for j,f in enumerate(lock['frames']):
    x=64+780*(j%2);y=304+681*(j//2)
    file='proof/Fixed-%04d.png'%f;assert (p/file).is_file()
    parts.append(f'<image x="{x}" y="{y}" width="756" height="573" preserveAspectRatio="xMidYMid meet" xlink:href="{file}"/>')
    txt(x,y+616,titles[j],28,ink,weight='bold')
    txt(x+756,y+616,'A   %04d'%f,19,rust,weight='bold',anchor='end',track=.8)
    txt(x,y+651,'Basal wood   ·   %.2f mm across'%r[str(f)]['root_wood_mm'],23,green)
rect(64,2355,1536,2,line)
txt(64,2400,'Blender Cycles    /    Camera A locked to a %.2f m field. All six views use the original frame geometry.'%lock['lock']['span'],23,green)
parts.append('</svg>')
src=p/'Maple-At-One-Scale.svg';src.write_text('\n'.join(parts))
subprocess.run(['inkscape',str(src),'--export-filename='+str(p/'Maple-At-One-Scale.png')],check=True)






