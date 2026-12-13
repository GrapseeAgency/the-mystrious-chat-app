"""Typeset original Blender frames and evaluated diameters on a portable SVG page."""
from pathlib import Path
from html import escape
import json,subprocess
p=Path(__file__).resolve().parent.parent
r=json.loads((p/'checks/growth.json').read_bytes())['frames']
parts=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1600" height="2048" viewBox="0 0 1600 2048"><title>Maple | The first forks</title>']
paper='#f5f3ea';ink='#202d23';green='#495640';rust='#9b3820';grey='#627161';line='#c8cbb9'
def rect(x,y,w,h,c):parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
def txt(x,y,msg,sz,fill=ink,font='DejaVu Sans',weight='normal',track=0,anchor='start'):
    parts.append(f'<text x="{x}" y="{y}" font-size="{sz}" fill="{fill}" font-family="{font}" font-weight="{weight}" letter-spacing="{track}" text-anchor="{anchor}">{escape(msg)}</text>')
def photo(frame,x,y,w):
    file='proof/Maple-%04d.png'%frame;assert (p/file).is_file()
    parts.append(f'<image x="{x}" y="{y}" width="{w}" height="{w*.75}" preserveAspectRatio="xMidYMid meet" xlink:href="{file}"/>')
def note(f,x,y,w,tag,star=False):
    txt(x,y,tag,30 if star else 25,ink,weight='bold')
    txt(x+w,y,'F %04d'%f,20 if star else 17,rust,weight='bold',anchor='end',track=.8)
    txt(x,y+38,'Stem at base  ·  %.2f mm'%r[str(f)]['root_wood_mm'],22,green)
rect(0,0,1600,2048,paper)
txt(62,62,'ANUXEVE    /    JAPANESE MAPLE',20,rust,weight='bold',track=2.1)
txt(1538,62,'Acer palmatum',23,green,anchor='end')
txt(59,155,'The first forks',73,ink,'DejaVu Serif')
txt(62,213,'Two side shoots on a slender stem become the lower branches of the same tree.',28,green)
rect(62,244,1476,2,line)
for j,(f,label) in enumerate([(1,'The first side shoots'),(82,'The first autumn')]):
    x=62+746*j;photo(f,x,277,730);note(f,x,871,730,label,True)
rect(62,948,1476,2,line)
for j,(f,label) in enumerate([(365,'A taller leader'),(760,'Extending outwards'),(1260,'A branching crown'),(2190,'The trunk broadens'),(2596,'Full colour'),(2645,'Winter structure')]):
    x=62+498*(j%3);y=979+474*(j//3);photo(f,x,y,480);note(f,x,y+398,480,label)
rect(62,1928,1476,2,line)
txt(62,1971,'The lens pulls back as the tree grows. Stem diameters come from the same inner wood ring,',23,green)
txt(62,2005,'not the outer bark. Each view is a Cycles render of the editable Blender scene.',23,green)
parts.append('</svg>')
src=p/'Maple-First-Forks.svg';src.write_text('\n'.join(parts))
subprocess.run(['inkscape',str(src),'--export-filename='+str(p/'Maple-First-Forks.png')],check=True)
