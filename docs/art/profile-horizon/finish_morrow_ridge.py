"""Convert original Blender RGBA to four native alpha masks, with evidence.
python3 finish_morrow_ridge.py path/to/Blender/exports outputDirectory
Requires Pillow and NumPy. No camera/pixel positions are hallucinated:
cutout alpha comes from the renderer; relief comes from its actual luma.
"""
from pathlib import Path
import sys,json,hashlib
from io import BytesIO
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

base,out = map(Path,sys.argv[1:3])
out.mkdir(parents=True,exist_ok=True)
plates={}
metrics={}
MOBILE=(1152,420)
for name in ("far","near"):
    source=base/f"morrow_ridge_{name}_rgba.png"
    im=Image.open(source).convert("RGBA")
    pix=np.asarray(im,dtype=np.float32)
    alpha=pix[:,:,3]/255.
    opaque=alpha>.99
    gray=(pix[:,:,:3]@[.2126,.7152,.0722])
    # Tame 32-sample grain, leaving spatial slope and canopy features.
    smooth=np.asarray(Image.fromarray(np.uint8(np.clip(gray+.5,0,255))).filter(ImageFilter.GaussianBlur(.68)),dtype=np.float32)
    body=smooth[opaque]
    lo,hi=np.percentile(body,[14,89])
    assert hi-lo>10 and np.any(opaque)
    tone=np.clip((smooth-lo)/(hi-lo),0.,1.)
    contour=np.argmax(opaque,axis=0)
    contours=(contour / im.height)
    y=np.linspace(0,1,im.height,dtype=np.float32)[:,None]
    near_edge=np.clip((y-contours[None,:])/.013,0.,1.)
    local_keep=(.94-.54*np.clip((y-.55)/.44,0.,1.))*near_edge
    # These are soft, lightweight light masks. The solid terrain comes from
    # the separate silhouette; erosion and shadow from mask absence, not
    # pinholes into the sky. The native civil-time palette grades all four.
    gain=.70 if name=="far" else .68
    relief=np.around(255.*alpha*tone**1.20*local_keep*gain).astype(np.uint8)
    def save(suffix,alpha_img):
        art=Image.new("RGBA",im.size,(255,255,255,255))
        art.putalpha(alpha_img)
        dest=out/f"profile_ridge_{name}_{suffix}.png"
        art.resize(MOBILE,Image.Resampling.LANCZOS).save(dest,optimize=True)
        return dest
    sil=save("silhouette",im.getchannel("A"))
    lit=save("light",Image.fromarray(relief))
    plates[name]=[Image.open(sil).convert("RGBA"), Image.open(lit).convert("RGBA")]
    metrics[name]={
      "render_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
      "blender_image_pixels":list(im.size),"native_mask_pixels":list(MOBILE),"opaque_bottom_row_pixels":int(opaque[-1].sum()),
      "visible_apex_low_high":list(map(float,np.percentile(contours,[0,100]))),
      "render_luminance_p14_p89":[float(lo),float(hi)],
      "opaque_relief_peak":int(max(relief[opaque])),
      "alpha_exact_to_resampled_blender":bool(np.array_equal(np.asarray(plates[name][0].getchannel("A")),np.asarray(im.getchannel("A").resize(MOBILE,Image.Resampling.LANCZOS)))),
      "shipped_files":{f.name:{"bytes":f.stat().st_size,"sha256":hashlib.sha256(f.read_bytes()).hexdigest()} for f in (sil,lit)}}
    assert metrics[name]["opaque_bottom_row_pixels"]==im.width
    assert 0.46<float(np.min(contours))<.79 and float(np.max(contours))<.94
    assert metrics[name]["alpha_exact_to_resampled_blender"]
(out/"morrow-ridge-asset-proof.json").write_text(json.dumps(metrics,indent=2)+"\n")

# An explicit art-only comparison using the same horizon coordinates and
# color ordering as the native artwork. These views are not phone captures.
def hx(s): return tuple(bytes.fromhex(s))
def mix(a,b,t): return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
PAL=[
 ("dawn",["41496b","a46868","f4bd86","786574","685b67"]),
 ("day",["548bb6","9fc4d1","d5e4d6","8ca7a0","516e69"]),
 ("dusk",["253653","805572","b9887c","5c516e","3a4259"]),
 ("night",["121d37","222f4c","3e4a65","2b3954","202a43"]),
]
w,h=560,205
comparison=Image.new("RGB",(w*2+24,h*len(PAL)+len(PAL)*25+12),(15,19,29))
draw=ImageDraw.Draw(comparison)
def shade(field,mask,ink,opacity=1):
    m=mask.getchannel("A").resize(field.size,Image.Resampling.LANCZOS)
    if opacity!=1:m=m.point(lambda i:round(i*opacity))
    layer=Image.new("RGBA",field.size,ink+(255,))
    layer.putalpha(m)
    field.alpha_composite(layer)

def old_contour(field, coords, ink):
    # Old Compose/SwiftUI quadratic control points.
    x0,y0=coords[0]; points=[(x0*w,y0*h)]
    for cx,cy,ex,ey in coords[1:]:
        for i in range(1,33):
            t=i/32;s=1-t
            points.append(((s*s*x0+2*t*s*cx+t*t*ex)*w,(s*s*y0+2*t*s*cy+t*t*ey)*h))
        x0,y0=ex,ey
    aa=4
    mask=Image.new("L",(w*aa,h*aa),0)
    ImageDraw.Draw(mask).polygon([(x*aa,y*aa) for x,y in points+[(w,h),(0,h)]],fill=255)
    layer=Image.new("RGBA",(w,h),ink+(255,))
    layer.putalpha(mask.resize((w,h),Image.Resampling.LANCZOS))
    field.alpha_composite(layer)
for i,(name,p) in enumerate(PAL):
    p=list(map(hx,p))
    f=Image.new("RGBA",(w,h))
    pen=ImageDraw.Draw(f)
    for y in range(h):
        q=y/(h-1)
        c=mix(p[0],p[1],q/.49) if q<.49 else mix(p[1],p[2],min(1.,(q-.49)/.37))
        pen.line((0,y,w,y),fill=c)
    a=f.copy(); b=f.copy()
    old_contour(a,[(0,.795),(.13,.50,.283,.697),(.43,.88,.583,.659),(.78,.49,1,.674)],p[3])
    old_contour(a,[(0,.879),(.18,.67,.347,.833),(.51,.98,.678,.795),(.84,.65,1,.818)],p[4])
    shade(b,plates["far"][0],p[3]);shade(b,plates["far"][1],mix(p[3],p[2],.54),.58)
    shade(b,plates["near"][0],p[4]);shade(b,plates["near"][1],mix(p[4],p[3],.65),.64)
    pos=i*(h+25)
    comparison.paste(a.convert('RGB'),(8,pos+22));comparison.paste(b.convert('RGB'),(w+16,pos+22))
    draw.text((8,pos+5),f"{name} / before: quadratic silhouettes",fill=(223,225,228))
    draw.text((w+16,pos+5),f"{name} / after: Blender relief plus civil-time colors",fill=(223,225,228))
comparison.save(out/"morrow-ridge-before-after-art-only.png")
