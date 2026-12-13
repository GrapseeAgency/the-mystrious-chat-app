"""Present the whole crown and original-proportion profile together. SVG layout only."""
import subprocess
from pathlib import Path
from html import escape
p=Path(__file__).resolve().parent.parent
body=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1880" height="1410" viewBox="0 0 1880 1410"><title>Maple | Two views of the mature tree</title>']
def rect(x,y,w,h,c,r=0):body.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')
def note(x,y,t,size,color='#222d24',family='DejaVu Sans',weight='normal',spacing=0,align='start'):
    body.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-family="{family}" font-weight="{weight}" letter-spacing="{spacing}" text-anchor="{align}">{escape(t)}</text>')
def render(x,y,w,h,path):
    assert (p/path).is_file()
    body.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet" xlink:href="{path}"/>')
fg='#242c24';rust='#933c25';muted='#525d51';paper='#f7f5ed'
rect(0,0,1880,1410,paper)
note(64,54,'ANUXEVE   /   MAPLE',18,rust,weight='bold',spacing=2.3)
note(62,127,'In the clearing',62,fg,'DejaVu Serif')
note(1814,61,'FRAME   796',16,rust,weight='bold',spacing=1.9,align='end')
note(1814,119,'Acer palmatum',23,muted,align='end')
rect(64,160,1752,1,'#cdcabc')
note(64,204,'The whole crown',23,weight='bold')
note(1232,204,'Profile study',23,weight='bold')
note(1802,204,'752 × 1482',19,muted,align='end')
w=1095;h=w*1152/1520
render(64,227,w,h,'figures/Maple-Garden.png')
x=1232;y=227;w2=570;h2=w2*1482/752
rect(x-2,y-2,w2+4,h2+4,'#d4d1c8',3)
render(x,y,w2,h2,'Profiles/Maple-Reference.png')
for j,(which,label) in enumerate([('001','Young crown'),('752','Summer'),('845','Dormancy'),('869','New leaves')]):
    x=64+j*277
    render(x,1085,264,201,'figures/Maple-'+which+'.png')
    note(x,1325,label,19,fg,weight='bold');note(x+263,1325,which,16,muted,align='end')
note(64,1373,'Anuxeve profile placement study. The tree and phone views use the same Blender scene.',18,muted)
body.append('</svg>')
src=p/'Maple-In-Context.svg';src.write_text('\n'.join(body))
subprocess.run(['inkscape',str(src),'--export-filename='+str(p/'Maple-In-Context.png')],check=True)
