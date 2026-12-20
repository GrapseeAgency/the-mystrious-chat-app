
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

source, target = map(Path, sys.argv[1:])
work=np.load(source)
w=324
h=round(w*1482/752)
margin=26
out=Image.new("RGB",(3*w+4*margin,h+140),"#f8f6f0")
draw=ImageDraw.Draw(out)
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",17)
head=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",25)
draw.text((margin,18),"Magnolia | Lower bough succession",fill="#292b23",font=head)
draw.text((margin,54),"Geometry witness • Grove full-profile camera • frame 6250 • marked points are the same lower scaffold junctions",fill="#4a4c43",font=font)
for i,(name,label) in enumerate([("r9","R9 published"),("staggered","Previous staggered study"),("r10","R10 Profile-specific timing")]):
    raw=work[name]
    image=Image.new("L",(w*2,h*2),0)
    layer=ImageDraw.Draw(image)
    raw = np.rint((raw * np.array([.5,-.5])+.5) * np.array([w*2-1,h*2-1])).astype(np.int32)
    for row in raw.tolist():
        layer.polygon([tuple(p) for p in row],fill=255)
    canvas=Image.new("RGB",(w,h),"#eeeae0")
    canvas.paste("#34392e",(0,0,w,h),image.resize((w,h),Image.Resampling.LANCZOS))
    x=margin+(w+margin)*i
    out.paste(canvas,(x,84))
    for ax,ay in work[name+'_scaffolds']:
        mx=x+(ax+1.)*(w-1)/2.
        my=84+(1.-ay)*(h-1)/2.
        draw.ellipse((mx-4,my-4,mx+4,my+4),fill='#b76d46',outline='#f7efe2',width=1)
    draw.text((x,84+h+11),label,fill="#292b23",font=font)
out.save(target,optimize=True)
