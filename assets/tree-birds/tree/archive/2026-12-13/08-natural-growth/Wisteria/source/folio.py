"""Print an inspection sheet from the master’s own unaltered Cycles stills."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pathlib import Path
from PIL import Image
import json,os,csv,sys
d=json.loads(Path('verified.json').read_text())
readings=list(csv.DictReader(Path('primary-growth.csv').open()))
mm=[float(r['primary_wood_diameter_mm_at_z084']) for r in readings]
fontdir=Path(os.environ.get('FONT_ROOT','/usr/share/fonts/truetype'))
for k,f in [('T','artifacts/playfair-display/PlayfairDisplay_400Regular.ttf'),('I','artifacts/playfair-display/PlayfairDisplay_400Regular_Italic.ttf'),('R','open-sans/OpenSans-Regular.ttf'),('B','open-sans/OpenSans-Bold.ttf')]:
 pdfmetrics.registerFont(TTFont(k,str(fontdir/f)))
W,H=1104,850
c=Canvas('Kasane-Field-Study.pdf',pagesize=(W,H),pageCompression=1)
c.setTitle('Anuxeve | Kasane, the making of a wisteria standard');c.setAuthor('Anuxeve')
ink='#243a2d';accent='#684d8e';pale='#faf9f4';muted='#526559';line='#cbd3c7'
def text(x,y,t,style='R',sz=15,col=ink,align='L'):
 c.setFillColor(HexColor(col));c.setFont(style,sz)
 {'L':c.drawString,'C':c.drawCentredString,'R':c.drawRightString}[align](x,H-y,t)
def stroke(x1,y1,x2,y2,col=line,w=.75):
 c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.line(x1,H-y1,x2,H-y2)
def pic(name,x,y,w):
 path='Kasane-'+name+'.png'
 with Image.open(path) as im:width,height=im.size
 h=w*height/width
 c.drawImage(path,x,H-y-h,width=w,height=h,mask='auto')
 return h
def start(n,title,sub):
 c.setFillColor(HexColor(pale));c.rect(0,0,W,H,stroke=0,fill=1)
 text(46,40,'ANUXEVE     /     PROFILE BOTANY     /     KASANE','B',12.5,accent)
 text(W-46,40,'WISTERIA FLORIBUNDA      /      %02d'%n,'B',12.5,muted,'R')
 stroke(46,58,W-46,58)
 text(46,111,title,'T',42)
 text(W-46,108,sub,'I',23,accent,'R')
def end(note):
 stroke(46,785,W-46,785)
 text(46,815,note,'R',13.4,muted);c.showPage()
start(1,'How a climbing stem thickens','Camera 26   /   fixed scale')
for i,(f,label) in enumerate([(1,'Rooted cutting'),(93,'Four laterals'),(219,'Renewed growth'),(401,'Six main arms'),(527,'Trained base')]):
 x=46+i*205
 pic('Wood-%03d'%f,x,148,192)
 text(x,436,label,'B',15)
 text(x,459,'Frame %d'%f,'R',13.5,muted)
 text(x,502,'%.1f mm'%mm[f-1],'T',25,accent)
text(46,562,'Primary stem diameter','B',15)
text(46,589,'The same ring of wood widens','R',15)
text(46,611,'as the leader grows. The extra','R',15)
text(46,633,'stems that wrap around it are','R',15)
text(46,655,'not part of the measurement.','R',15)
text(46,728,'527 poses  /  core only','B',13,accent)
x0,x1=389,1045;yb,yt=722,555
def xy(f,v):return x0+(x1-x0)*(f-1)/526,yb-(yb-yt)*v/160
for v in [0,50,100,150]:
 x,y=xy(1,v)
 stroke(x,y,x1,y)
 text(x-12,y+4,'%d'%v,'R',12,muted,'R')
for f in [1,93,219,401,527]:
 x,y=xy(f,mm[f-1]);text(x,747,str(f),'R',12,muted,'C')
 stroke(x,y,x,yb,line,.6)
 c.setFillColor(HexColor(accent));c.circle(x,H-y,4.1,stroke=0,fill=1)
for f in range(1,527):stroke(*xy(f,mm[f-1]),*xy(f+1,mm[f]),accent,2.35)
text(x0,544,'mm','B',12,muted);text(x1,766,'Blender frame','B',12,muted,'R')
end('Measured at the 84 mm station on the primary stem, not breast height. These are authored growth stages, not observed annual measurements.')
start(2,'The first winter','Camera 25   /   gradual pullback')
for i,(n,label,desc,fr) in enumerate([
 ('Cutting','Rooted cutting','Four compound leaves',1),
 ('Young','Side shoots','Four young laterals',96),
 ('FirstWinter','Leaf fall','Two laterals retained',155),
 ('Regrowth','A fresh flush','New leaves on old wood',215)]):
 x=46+255*i
 pic(n,x,145,244)
 text(x,616,label,'T',23);text(x,647,desc,'R',14.5);text(x,673,'Frame %d'%fr,'B',13,accent)
text(46,729,'A young climbing vine sends out temporary shoots. Some are cut back as the leader is trained upwards.','R',16)
text(46,752,'The permanent branches only begin after the young vine has dropped its first leaves and grown a new flush.','R',16)
end('The camera pulls back as the vine grows. Use the first page for a constant-scale view of the widening stem.')
start(3,'Six arms, one climbing vine','Camera 20   /   fixed scale')
for i,(n,label,fr,desc) in enumerate([
 ('Training','Establishing the crown',409,'The last arm has just emerged.'),
 ('Bloom','Hanging racemes',726,'179 flowering axes under the canopy.'),
 ('Autumn','Autumn release',903,'Leaves change colour and separate.')]):
 x=46+i*343
 pic(n,x,138,293)
 text(x,695,label,'T',22);text(x,724,'Frame %d'%fr,'B',13,accent);text(x,748,desc,'R',14.5)
end('The original trained canopy and fixed specimen camera are preserved. Six arm starts: 269, 295, 319, 341.4, 369.1 and 399.')
if Path('Kasane-Profile.png').exists():
 start(4,'In the profile','Camera 21   /   approved ground')
 pic('Profile',46,138,315)
 pic('Small',401,138,162)
 text(401,449,'162 × 288','B',14.5)
 text(401,471,'Small preview','R',13,muted)
 text(624,170,'At full flower','T',25)
 for k,t in enumerate(['The lead cane starts on the right, leaving the profile','information on the left. Flower clusters hang over','the name without crossing it in this pose.']):
  text(624,208+23*k,t,'R',16)
 text(624,329,'What was checked','T',25)
 for k,t in enumerate(['Visible geometry stayed inside the profile at all','98 sampled frames. The narrowest side clearance','was 1.64% of the profile width, about 12 pixels.']):
  text(624,367+23*k,t,'R',16)
 text(624,488,'What still matters','T',25)
 for k,t in enumerate(['Falling leaves, pods and loose petals can pass','behind the text. Keep the interface above the plant','during integration. This is a Blender mockup,','not a live device test.']):
  text(624,526+23*k,t,'R',16)
 text(401,731,'752 × 1483 px     /     Frame 726     /     Original Verge ground','B',14,accent)
 end('The profile and grass were appended only for this render. Neither the ground file nor the app was modified.')
c.save()
