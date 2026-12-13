"""Typeset original Blender frames and evaluated diameters on a portable SVG page."""
from pathlib import Path
from html import escape
import json,subprocess
p=Path(__file__).resolve().parent.parent
r=json.loads((p/'checks/growth.json').read_bytes())['frames']
parts=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1664" height="3096" viewBox="0 0 1664 3096"><title>Maple | The turning edge</title>']
paper='#f8f5ee';ink='#202d23';green='#495640';rust='#9b3820';grey='#627161';line='#c8cbb9'
def rect(x,y,w,h,c):parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
def txt(x,y,msg,sz,fill=ink,font='DejaVu Sans',weight='normal',track=0,anchor='start'):
    parts.append(f'<text x="{x}" y="{y}" font-size="{sz}" fill="{fill}" font-family="{font}" font-weight="{weight}" letter-spacing="{track}" text-anchor="{anchor}">{escape(msg)}</text>')
def photo(frame,x,y,w):
    file='proof/Maple-%04d.png'%frame;assert (p/file).is_file()
    parts.append(f'<image x="{x}" y="{y}" width="{w}" height="{w*.75}" preserveAspectRatio="xMidYMid meet" xlink:href="{file}"/>')
rect(0,0,1664,3096,paper)
txt(64,68,'ANUXEVE    /    JAPANESE MAPLE',21,rust,weight='bold',track=2.1)
txt(1600,68,'Acer palmatum',25,green,anchor='end')
txt(60,168,'The turning edge',78,ink,'DejaVu Serif')
txt(64,229,'The leaves open as their shoots extend. When they fall, the same branches lift again.',30,green)
rect(64,264,1536,2,line)
views=[
    (1,'First shoots'),(760,'Expanding leaves'),(1260,'Sheltering arms'),(2552,'Summer shade'),
    (2596,'The outer fans turn'),(2612,'Leaves in descent'),(2645,'Winter branches'),(2670,'Spring returns')]
for j,(f,title) in enumerate(views):
    x=64+780*(j%2);y=304+677*(j//2)
    photo(f,x,y,756)
    txt(x,y+614,title,28,ink,weight='bold')
    txt(x+756,y+614,'F %04d'%f,19,rust,weight='bold',anchor='end',track=.8)
    if j<4:
        desc='Basal wood  ·  %.2f mm across'%r[str(f)]['root_wood_mm']
    elif f==2596:desc='Amber in the lower branches, red on the rim'
    elif f==2612:desc='Falling blades rotate toward the ground'
    elif f==2645:desc='Unloaded branches lift into the light'
    else:desc='New leaves on the same framework'
    txt(x,y+650,desc,23,green)
rect(64,3021,1536,2,line)
txt(64,3068,'Blender Cycles  /  Camera F follows the tree. Measurements refer to the same inner wood ring.',23,green)
parts.append('</svg>')
src=p/'Maple-Turning-Edge.svg';src.write_text('\n'.join(parts))
subprocess.run(['inkscape',str(src),'--export-filename='+str(p/'Maple-Turning-Edge.png')],check=True)

