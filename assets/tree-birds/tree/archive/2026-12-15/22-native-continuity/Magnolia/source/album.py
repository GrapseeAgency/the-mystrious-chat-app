"""Make a captioned hold film and proof sheets from the native PNGs."""
import json,subprocess,sys,hashlib
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFont
D=Path(__file__).resolve().parents[1]
R=D/'renders'
seq=json.loads((D/'storyboard.json').read_text())
def font(fontname,pixels):
 path=subprocess.check_output(['fc-match','-f','%{file}',fontname]).decode()
 return ImageFont.truetype(path,pixels)
def panel(size,title,strap):
 canvas=Image.new('RGB',size,'#f6f4ec');d=ImageDraw.Draw(canvas)
 d.text((36,24),title,font=font('Cormorant Garamond',57),fill='#243627')
 d.text((38,95),strap,font=font('Inter',20),fill='#6a715e')
 return canvas
def board(out,title,strap,items,columns=3,side=412):
 rows=(len(items)+columns-1)//columns
 w=columns*side+(columns-1)*18+72
 canvas=panel((w,150+rows*(side+68)),title,strap);draw=ImageDraw.Draw(canvas)
 for i,(filename,label) in enumerate(items):
  jpg=Image.open(R/(filename+'.png')).convert('RGB')
  assert jpg.width==jpg.height and jpg.width>=side
  x=(side+18)*(i%columns)+36;y=(side+68)*(i//columns)+144
  canvas.paste(jpg.resize((side,side),Image.Resampling.LANCZOS),(x,y))
  draw.text((x,y+side+10),label,font=font('Inter',20),fill='#243627')
 canvas.save(D/(out+'.png'))
def stills():
 board('First-Wood','The first branch','MAGNOLIA × SOULANGEANA     /     The same young stem, from new growth to winter.',[
 ('First-962','01   First shoot'),('First-986','02   New leaves'),('First-1018','03   Lengthening stem'),
 ('First-1050','04   The first lateral'),('First-1107','05   Leaves in flight'),('First-1136','06   At rest')])
 board('Crown','From sapling to crown','ONE PLANT     /     Camera steps back with the crown. Views are not to a common scale.',[
 ('Years-1326','02    Second summer'),('Years-2056','04    Nursery crown'),('Years-3151','07    Young tree'),
 ('Years-4976','12    Main framework'),('Years-7166','18    Lower arms'),('Years-9356','24    Mature crown')])
 board('Four-Seasons','Year twenty-five','ORCHARD FORM     /     Flower before leaf. Original forks stay on the tree.',[
 ('Years-9617','01   Spring cups'),('Years-9721','02   Midsummer'),('Years-9826','03   Colour change'),('Years-9904','04   Winter buds')],2,575)
 board('The-Smallest-Changes','At the tip','TWO SCALES     /     The leaf belongs to year two. The flower is from the mature survey.',[
 ('Sprig-1285','Spring    /   New leaf'),('Underside-1319','Summer    /   Fine veins'),('Underside-1434','Autumn    /   Bronze'),
 ('Silk-458','Winter    /   Flower bud'),('April-482','Spring    /   Opening'),('April-489','Spring    /   Tepal loss')])
def film():
 jobs=[x for g in seq.values()for x in g]
 width=560;height=644
 fp=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{width}x{height}','-framerate','12','-i','-','-an','-c:v','libx264','-threads','2','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(D/'Magnolia-First-Wood.mp4')],stdin=subprocess.PIPE)
 t=font('Inter',15);f=font('Cormorant Garamond',30)
 n=0
 for j,a in enumerate(jobs):
  image=Image.open(R/(a['name']+'.png')).convert('RGB');assert image.size==(a['width'],a['width'])
  canvas=Image.new('RGB',(width,height),'#f6f4ec')
  canvas.paste(image.resize((width,width),Image.Resampling.LANCZOS),(0,0))
  d=ImageDraw.Draw(canvas)
  d.text((20,568),a['caption'],font=f,fill='#203629')
  d.text((22,609),'MAGNOLIA  ×  SOULANGEANA',font=t,fill='#697765')
  d.text((536,609),f'{j+1:02d}  /  {len(jobs):02d}',anchor='ra',font=t,fill='#697765')
  raw=canvas.tobytes()
  for _ in range(a['hold']):fp.stdin.write(raw);n+=1
 fp.stdin.close();assert fp.wait()==0
 print('sources',len(jobs),'frames',n)
 assert len({hashlib.sha256((R/(a['name']+'.png')).read_bytes()).hexdigest()for a in jobs})==len(jobs)
if __name__=='__main__':stills();film()
