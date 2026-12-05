"""Package the actual Three-rendered reaction geometry and a motion review."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont, ImageChops
out = Path(sys.argv[1])
cols, rows, tile = 12, 6, 160
images={}
for key in ('prism','ember','drift'):
    seq=sorted(Path(key).glob('*.png'))
    if len(seq)!=cols*rows: raise ValueError((key,len(seq)))
    sheet=Image.new('RGBA',(tile*cols,tile*rows))
    frames=[]
    for i,p in enumerate(seq):
        image=Image.open(p).convert('RGBA')
        bbox=image.getchannel('A').getbbox()
        if not bbox or min(bbox[0],bbox[1],image.width-bbox[2],image.height-bbox[3])<5:
            raise ValueError((key,i,bbox))
        frames.append(image)
        resized=image.resize((tile,tile),Image.Resampling.LANCZOS)
        sheet.paste(resized, ((i%cols)*tile,(i//cols)*tile))
        if i==0: resized.save(out/f'reaction-{key}-still.png',optimize=True)
    if ImageChops.difference(frames[0],frames[-1]).convert('RGB').getbbox():
        raise ValueError((key,'end differs from poster'))
    if ImageChops.difference(frames[0],frames[36]).convert('RGB').getbbox() is None:
        raise ValueError((key,'no visible motion'))
    sheet.save(out/f'reaction-{key}.png',optimize=True)
    images[key]=frames

if len(sys.argv)>2:
    preview=Path(sys.argv[2]); preview.mkdir(parents=True,exist_ok=True)
    fonts='/usr/share/fonts/truetype/dejavu'
    small=ImageFont.truetype(fonts+'/DejaVuSans.ttf',13)
    title=ImageFont.truetype(fonts+'/DejaVuSans.ttf',35)
    mid=ImageFont.truetype(fonts+'/DejaVuSans.ttf',18)
    swatches=('#a8aaf7','#deb3a1','#a4cbc5')
    for i in range(156):
        pic=Image.new('RGBA',(900,420),'#111218')
        d=ImageDraw.Draw(pic)
        d.text((34,23),'ANUXEVE  /  MOTION LAB',font=small,fill='#a7aabd')
        d.text((34,45),'Reaction objects',font=title,fill='#f2f0f3')
        d.text((36,95),'Fracture and re-form',font=mid,fill='#b9bac7')
        for j,key in enumerate(images):
            x=34+j*282
            d.rounded_rectangle((x,137,x+266,369),20,fill='#191b26',outline='#2a2c3c')
            slot=i-34-j*5
            time=min(71,max(0,slot))
            fx=images[key][time].resize((244,244),Image.Resampling.LANCZOS)
            pic.alpha_composite(fx,(x+11,127))
            d.text((x+18,335),f'{j+1:02}   {key.upper()}',font=small,fill=swatches[j])
        d.text((35,386),'THREE.JS  /  RENDERED GEOMETRY  /  60 FPS STUDY',font=small,fill='#999eb0')
        pic.convert('RGB').save(preview/f'{i:03d}.png')
