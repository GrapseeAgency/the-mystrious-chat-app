"""Compare the exact native PNG renders and build a simple, unenhanced proof board."""
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

STAGES=("emergence","later")
BKG=(229,225,214,255)
INK=(26,36,33)
MUTED=(66,78,69)
PAPER=(247,243,232)
KEY=(36,118,89)

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def mask(p):
    all_pixels=Image.open(p).convert("L")
    return all_pixels.point(lambda v:255 if v>=245 else 0)

def pixels(a,b):
    return [x>0 and y>0 for x,y in zip(a.getdata(),b.getdata())]

def counts(a,b):
    x=list(a.getdata());y=list(b.getdata())
    total=sum(bool(i or j) for i,j in zip(x,y))
    return sum(bool(i and j) for i,j in zip(x,y)),total

def quant(vals,q):
    vals=sorted(vals)
    return vals[min(len(vals)-1,int(q*len(vals)))]

def report(a,b,m,n):
    inter,union=counts(m,n)
    assert union
    erode_m=m.filter(ImageFilter.MinFilter(3));erode_n=n.filter(ImageFilter.MinFilter(3))
    interior=pixels(erode_m,erode_n)
    A=list(a.convert('RGBA').getdata());B=list(b.convert('RGBA').getdata())
    good=[i for i,v in enumerate(interior) if v and A[i][3]>249 and B[i][3]>249]
    assert len(good)>50,("not enough genuine interior shader samples",len(good),inter,union)
    ds=[max(abs(A[i][j]-B[i][j]) for j in range(3)) for i in good]
    ar=[sum(A[i][0:3])/3. for i in good];br=[sum(B[i][0:3])/3. for i in good]
    return dict(interior_pixels=len(good),mask_intersection=inter,mask_union=union,mask_iou=inter/union,
                mean_max_rgb_delta=statistics.fmean(ds),median_max_rgb_delta=statistics.median(ds),
                p90_max_rgb_delta=quant(ds,.9),pixels_over_4=sum(x>4 for x in ds),
                before_median_rgb_mean=statistics.median(ar),after_median_rgb_mean=statistics.median(br),
                before_median_rgb=[round(statistics.median(A[i][j] for i in good),1) for j in range(3)],
                after_median_rgb=[round(statistics.median(B[i][j] for i in good),1) for j in range(3)])

def stage_center(m):
    w,h=m.size
    pts=[(i%w,i//w) for i,v in enumerate(m.getdata()) if v]
    box=m.getbbox()
    # Point to the larger-x side of the actually tagged twig, not the parent.
    point_pool=[(x,y) for x,y in pts if box[0]+.56*(box[2]-box[0])<=x<=box[0]+.78*(box[2]-box[0])]
    if len(point_pool)<15:point_pool=pts
    return round(statistics.mean(q[0] for q in point_pool)),round(statistics.mean(q[1] for q in point_pool))

def font(family,length):
    p=Path("/usr/share/fonts/truetype/dejavu")/family
    if p.is_file():return ImageFont.truetype(str(p),length)
    return ImageFont.load_default(size=length)

def main():
    raw=Path(sys.argv[1])
    manifest=json.loads((raw/"match.json").read_text())
    A=json.loads((raw/"r10/native-review.json").read_text());B=json.loads((raw/"r11/native-review.json").read_text())
    assert A["camera_light_manifest_sha256"]==B["camera_light_manifest_sha256"]==sha(raw/"match.json")
    w,h=manifest["resolution"]
    imgs={};targets={};checks={}
    for i,k in enumerate(STAGES):
        a0=A["records"][i];b0=B["records"][i]
        assert a0["stage"]==b0["stage"]==k and a0["frame"]==b0["frame"]
        assert a0["geometry_and_fields"]["parent"]==b0["geometry_and_fields"]["parent"]
        assert a0["evaluated_camera_matrix"]==b0["evaluated_camera_matrix"]
        imgs[k]=[Image.open(raw/d/q["beauty"]).convert("RGBA") for d,q in (("r10",a0),("r11",b0))]
        assert all(im.size==(w,h) for im in imgs[k])
        masks={kind:[mask(raw/d/q["masks"][kind]) for d,q in (("r10",a0),("r11",b0))] for kind in ("target","parent")}
        targets[k]=masks["target"][0]
        checks[k]={kind:report(*imgs[k],*pair) for kind,pair in masks.items()}
        assert all(x["mask_iou"]>=.995 for x in checks[k].values()),(k,"before/after silhouette mismatch",checks[k])
        assert all(.0<q["before_median_rgb_mean"]<249. and .0<q["after_median_rgb_mean"]<249.
                   for q in checks[k].values()),(k,"unusable fully unlit or clipped source pixels",checks[k])
        assert checks[k]["parent"]["mean_max_rgb_delta"]<=2.5,(k,"control branch differed materially",checks[k])
    interesting=[k for k in STAGES if checks[k]["target"]["pixels_over_4"]>=70 and 
                 checks[k]["target"]["p90_max_rgb_delta"]>=7 and
                 checks[k]["target"]["mean_max_rgb_delta"]>=max(1.25,1.8*checks[k]["parent"]["mean_max_rgb_delta"])]
    evidence=dict(schema="maple-native-scratch-visual-acceptance-v1",camera_light_manifest_sha256=sha(raw/"match.json"),
                  exact_original_geometry_and_parent_fields_preserved=True,frames=checks,
                  independently_perceptible_stages=interesting,visually_accepted=bool(interesting),
                  scope="Isolated real native lateral and unchanged parent under fixed scratch diagnostic optics. Straight PNG compositing only; not the normal outdoor scene, whole-tree artistic sign-off, or Profile.")
    (raw/"maple-r11-visual-evidence.json").write_text(json.dumps(evidence,indent=2)+"\n")
    if not interesting:
        print("MAPLE_VISUAL_INCONCLUSIVE",json.dumps(evidence),flush=True);return
    margin=26;g=20; top=152; row_gap=72; foot=94
    board=Image.new("RGB",(2*w+2*margin+g,top+2*h+row_gap+foot),PAPER)
    draw=ImageDraw.Draw(board)
    serif=font("DejaVuSerif.ttf",41); semi=font("DejaVuSans-Bold.ttf",19)
    note=font("DejaVuSans.ttf",17); small=font("DejaVuSans.ttf",15)
    draw.text((margin,25),"Maple bark, before and after",font=serif,fill=INK)
    draw.text((margin,83),"Same native shoot, camera and lights. The crossing parent stem is the control.",font=note,fill=MUTED)
    draw.text((margin,119),"R10  /  Before",font=semi,fill=INK)
    draw.text((margin+w+g,119),"R11  /  Repaired",font=semi,fill=INK)
    for i,k in enumerate(STAGES):
        y=top+(h+row_gap)*i
        for j,img in enumerate(imgs[k]):
            x=margin+(w+g)*j
            compound=Image.alpha_composite(Image.new("RGBA",(w,h),BKG),img).convert("RGB")
            board.paste(compound,(x,y));draw.rectangle((x-1,y-1,x+w,y+h),outline=(159,170,152),width=1)
            sx,sy=stage_center(targets[k])
            # A small matching locator in the identical position points at the true shoot.
            draw.ellipse((x+sx-8,y+sy-8,x+sx+8,y+sy+8),outline=(252,251,233),width=2)
            draw.ellipse((x+sx-9,y+sy-9,x+sx+9,y+sy+9),outline=KEY,width=1)
        line=("Newly extended shoot" if i==0 else "Same shoot, 41.5 authored frames later")
        draw.text((margin,y+h+12),line,font=semi,fill=INK)
        q=checks[k]
        note_text=("Subtle native bark change" if k in interesting else "Only a subtle difference at this angle")
        draw.text((margin+w+g,y+h+14),note_text,font=small,fill=MUTED)
    footer_y=top+2*h+row_gap+55
    draw.text((margin,footer_y),"Fixed scratch diagnostic lighting. Circles mark the repaired lateral; native bark colors are not enhanced.",font=small,fill=MUTED)
    board.save(raw/"Maple-R11-matched-native-bark.png",compress_level=8)
    print("MAPLE_VISUAL_WITNESSED",json.dumps(evidence),flush=True)

if __name__=="__main__":
    main()
