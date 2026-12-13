"""Vector layout proof. The foliage and trunk are one unmodified RGBA Cycles image.
Usage: python3 source/layout.py figures /path/to/Verge-Front/Profiles Profiles
The optional fourth argument selects one portrait for a trial."""
from base64 import b64encode
from pathlib import Path
import sys,subprocess,os,hashlib,json
from html import escape
a,b,d=map(Path,sys.argv[1:4]);d.mkdir(exist_ok=True,parents=True)
def encoded(path):return 'data:image/png;base64,'+b64encode(path.read_bytes()).decode()
def raster(path):
    subprocess.run(['inkscape',str(path),'--export-filename='+str(path.with_suffix('.png'))],check=True)
def plate(w,h,stem,tree):
    ink='#181b17';fw=w/390;fh=h/844;mul=min(fw,fh*1.21)
    paper='#fffcf7'
    sky='#eef2df' if 'Summer' in stem else '#fff0ce'
    edge='#c7d6ab' if 'Summer' in stem else '#f1c48c'
    picture=encoded(tree);ground=b/('752x1482.png' if w==376 else f'{w}x{h}.png');grass=encoded(ground)
    x=lambda a: a*fw;y=lambda a:a*fh
    base=h-.164*w;groundshift=w*.0068
    z=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{2*w}" height="{2*h}" viewBox="0 0 {w} {h}"><title>Maple | Anuxeve profile placement study</title>']
    z.append(f'''<defs>
    <radialGradient id="sky" cx="35%" cy="98%" r="92%"><stop stop-color="{sky}"/><stop offset="1" stop-color="{edge}"/></radialGradient>
    <linearGradient id="edge"><stop stop-color="{paper}"/><stop offset="1" stop-color="{paper}" stop-opacity="0"/></linearGradient>
    <radialGradient id="tab"><stop offset="0" stop-color="{paper}"/><stop offset=".56" stop-color="{paper}"/><stop offset="1" stop-color="{paper}" stop-opacity="0"/></radialGradient>
    <clipPath id="bank"><path d="M0 {base-4} Q{x(180)} {base-12} {x(241)} {base+3} T{x(300)} {base+8} Q{x(337)} {base+13} {x(390)} {base+6} V{h} H0Z"/></clipPath>
    <clipPath id="window"><rect y="{y(32)}" width="{w}" height="{h-y(32)}"/></clipPath>
    </defs>''')
    def box(X,Y,W,H,c):
        z.append(f'<rect x="{X}" y="{Y}" width="{W}" height="{H}" fill="{c}"/>')
    def circle(X,Y,rr,c):
        z.append(f'<circle cx="{X}" cy="{Y}" r="{rr}" fill="{c}"/>')
    def note(X,Y,text,size=14,colour=ink,bold=False,anchor='start'):
        z.append(f'<text x="{x(X)}" y="{y(Y)}" text-anchor="{anchor}" font-family="Liberation Sans" font-weight="{700 if bold else 400}" fill="{colour}" font-size="{size*mul}">{escape(text)}</text>')
    def art(data,shift=0,clip=''):
        z.append(f'<image x="0" y="{shift}" width="{w}" height="{h}" xlink:href="{data}" {clip}/>')
    box(0,0,w,h,paper);box(0,0,w,y(257),'url(#sky)')
    art(grass)
    z.append(f'<ellipse cx="{.862*w}" cy="{base+5}" rx="{w*.138}" ry="{w*.016}" opacity=".31" fill="#232312"/>')
    art(picture,groundshift,'clip-path="url(#window)"')
    art(grass,.067*w)
    # The body has an opaque paper backing up to the end of the text column.
    # Its trailing gradient reveals the lower fork and trunk. The alpha source
    # is kept separately so the composition can be edited without re-rendering.
    box(0,y(257),x(205),y(488),paper)
    box(x(204.8),y(257),x(78),y(488),'url(#edge)')
    z.append(f'<ellipse cx="{x(239)}" cy="{y(344)}" rx="{x(75)}" ry="{y(63)}" fill="url(#tab)"/>')
    box(0,0,w,y(32),'#ffffff')
    note(17,22,'9:16',13.0,ink,True)
    for i in range(4):
        bar=3.2+2.3*i;box(x(339+4.2*i),y(22-bar),x(2.7),y(bar),ink)
    z.append(f'<rect x="{x(361)}" y="{y(12)}" width="{x(16)}" height="{y(9)}" rx="{x(2)}" fill="none" stroke="{ink}" stroke-width="{fw}"/>')
    box(x(363),y(14),x(11.8),y(5),ink);box(x(378),y(15),x(1.4),y(3),ink)
    X=x(59);Y=y(257);rad=44*mul
    circle(X,Y,rad+1.1*mul,'#e6ded0');circle(X,Y,rad,'white');circle(X,Y,rad-4.4*mul,'#ede4d4')
    circle(X,Y-9*mul,13.6*mul,'#cebaa2')
    z.append(f'<path fill="#cebaa2" d="M{X-26*mul} {Y+25*mul} Q{X} {Y-17*mul} {X+26*mul} {Y+25*mul} Q{X} {Y+50*mul} {X-26*mul} {Y+25*mul}"/>')
    note(59,263,'Avatar',14,ink,True,'middle')
    note(111,284,'User Name',17,ink,True);note(111,302,'Name',13,'#575952')
    for xx,title in [(20,'Info'),(66,'Posts'),(119,'Collection'),(201,'Achievements')]:
        note(xx,349,title,12.1,'#14764a' if title=='Info' else ink,title=='Info')
    box(x(16),y(355),x(31),y(1.65),'#14764a')
    note(31,390,'Profile Info',16,ink,True);note(31,409,'User Profile Stuff',13.4,'#535a52')
    for i,name in enumerate(['Profile Details','Bio','User Stats','Posts/activity','Social Links','Profile Widgets','Saved Items','Achievements','Settings','Notifications','Privacy']):
        note(31,440+29.3*i,name,13.7)
    z.append(f'<rect x="{x(139)}" y="{h-10*mul}" width="{x(112)}" height="{4.15*mul}" rx="{2.1*mul}" fill="#ffffff"/></svg>')
    path=d/(stem+'.svg');path.write_text('\n'.join(z));raster(path)
    return dict(name=stem,viewport=[w,h],tree_sha256=hashlib.sha256(tree.read_bytes()).hexdigest(),verge_sha256=hashlib.sha256(ground.read_bytes()).hexdigest(),root_screen_xy=[round(.866*w,2),round(base+groundshift,2)],source_layers='Maple RGBA plus Verge-Front RGBA; the profile labels and paper backing are editable SVG objects, not a live app screen.')
proofs=[]
for w,h in [(390,844),(360,640),(430,932)]:
    stem=f'{w}x{h}'
    if len(sys.argv)>4 and stem!=sys.argv[4]:continue
    proofs.append(plate(w,h,'Maple-'+stem,a/('Tree-'+stem+'.png')))
if len(sys.argv)<=4:
    proofs.append(plate(376,741,'Maple-Reference',a/'Tree-Reference.png'))
    proofs.append(plate(390,844,'Maple-Summer',a/'Tree-Summer.png'))
(d/'layout-checks.json').write_text(json.dumps(proofs,indent=2))
