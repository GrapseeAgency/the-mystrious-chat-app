"""Make a reproducible 4× nearest-neighbor detail at one fixed native crop."""
import hashlib
import json
from pathlib import Path
import statistics
import sys
from PIL import Image, ImageDraw, ImageFont


def main(p):
    q={key:json.loads((p/key/"native-review.json").read_text()) for key in ("r10","r11")}
    checks=json.loads((p/"maple-r11-visual-evidence.json").read_text())
    assert checks["visually_accepted"] and set(checks["independently_perceptible_stages"])=={"emergence","later"}
    mask=[]
    for v in q["r10"]["records"]:
        raw=Image.open(p/"r10"/v["masks"]["target"]).convert("L")
        mask.extend((i%raw.width,i//raw.width) for i,x in enumerate(raw.get_flattened_data()) if x>=245)
    mn=min(x for x,y in mask);mx=max(x for x,y in mask)
    cx=round(mn+.42*(mx-mn));cy=round(statistics.mean(y for x,y in mask if abs(x-cx)<20))
    crop=(cx-65,cy-45,cx+65,cy+45);scale=4
    assert crop[0]>0 and crop[1]>0 and crop[2]<=640 and crop[3]<=440
    w=(crop[2]-crop[0])*scale;h=(crop[3]-crop[1])*scale
    warm=(229,225,214,255);paper=(247,243,232);ink=(26,36,33);muted=(66,78,69)
    gap=18;m=24;top=151;row=65;foot=69
    board=Image.new("RGB",(2*w+2*m+gap,top+2*h+row+foot),paper)
    drawing=ImageDraw.Draw(board)
    def font(name,size):
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/"+name,size)
    title=font("DejaVuSerif.ttf",38);heads=font("DejaVuSans-Bold.ttf",18);body=font("DejaVuSans.ttf",16)
    drawing.text((m,24),"A closer look at the maple shoot",font=title,fill=ink)
    drawing.text((m,78),"Same fixed crop across the four native renders. 4× pixels, no color enhancement.",font=body,fill=muted)
    drawing.text((m,117),"R10  /  Before",font=heads,fill=ink)
    drawing.text((m+w+gap,117),"R11  /  Repaired",font=heads,fill=ink)
    for i,key in enumerate(("emergence","later")):
        y=top+i*(h+row)
        for j,v in enumerate(("r10","r11")):
            raw=Image.open(p/v/q[v]["records"][i]["beauty"]).convert("RGBA").crop(crop)
            tile=Image.alpha_composite(Image.new("RGBA",raw.size,warm),raw).convert("RGB")
            tile=tile.resize((w,h),Image.Resampling.NEAREST)
            x=m+j*(w+gap);board.paste(tile,(x,y))
            drawing.rectangle((x-1,y-1,x+w,y+h),outline=(156,166,151),width=1)
        message="Newly extended" if i==0 else "41.5 authored frames later"
        drawing.text((m,y+h+11),message,font=heads,fill=ink)
        t=checks["frames"][key]["target"]
        drawing.text((m+w+gap,y+h+12),f"90th percentile RGB difference: {t['p90_max_rgb_delta']}/255",font=body,fill=muted)
    drawing.text((m,top+2*h+row+38),"An isolated bark diagnostic, not the full tree or the live Profile.",font=body,fill=muted)
    image=p/"Maple-R11-matched-bark-detail.png";board.save(image,compress_level=8)
    receipt={"crop_xyxy_exact_native_pixels":crop,"enlargement":scale,
             "method":"nearest-neighbor with no color transform; same crop all four raw renders",
             "native_signal_receipt_sha256":hashlib.sha256((p/"maple-r11-visual-evidence.json").read_bytes()).hexdigest(),
             "sha256":hashlib.sha256(image.read_bytes()).hexdigest()}
    (p/"maple-r11-visual-detail.receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")


if __name__=="__main__":
    main(Path(sys.argv[1]))
