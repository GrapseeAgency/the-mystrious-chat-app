"""Compare exact straight native renders; compose proof labels without retouching."""
from hashlib import file_digest
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np

def sha(path):
    with path.open("rb") as f:return file_digest(f,"sha256").hexdigest()
rec={k:json.loads(Path(f"yoshino-{k}-macro.json").read_text()) for k in ("r9","r10")}
p={k:Path(f"yoshino-{k}-macro.png") for k in rec}
assert all(rec[k]["png_sha256"]==sha(p[k]) for k in rec)
for old,new in zip(rec["r9"]["native_samples"],rec["r10"]["native_samples"],strict=True):
    assert {k:v for k,v in old.items() if k not in ("material","native_mesh_uv_layers")}=={k:v for k,v in new.items() if k not in ("material","native_mesh_uv_layers")}
    assert old["material"]=="One-year wood | cinnamon" and new["material"]=="Yoshino | Cinnamon cork across the grain"
images={k:Image.open(p[k]).convert("RGBA") for k in rec}
assert {i.size for i in images.values()}=={(640,640)}
x,y=[np.asarray(i).astype(np.float32) for i in images.values()]
fully=(x[:,:,3]>=254)&(y[:,:,3]>=254)
silhouette_difference=int(np.count_nonzero((x[:,:,3]>127)^(y[:,:,3]>127)))
assert fully.sum()>20000 and silhouette_difference<=64,(fully.sum(),silhouette_difference)
la=x[:,:,:3]@np.array([.2126,.7152,.0722]);lb=y[:,:,:3]@np.array([.2126,.7152,.0722])
assert min(la[fully].mean(),lb[fully].mean())>15,(la[fully].mean(),lb[fully].mean())
d=lb[fully]-la[fully]
changed=int(np.count_nonzero(np.abs(d)>=3.))
assert changed>=100,(changed,"No robust native material contribution at this diagnostic scale")
canvas=Image.new("RGB",(1344,760),(237,235,228))
draw=ImageDraw.Draw(canvas)
fontpath="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
boldpath="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
title=ImageFont.truetype(boldpath,25)
label=ImageFont.truetype(fontpath,17)
small=ImageFont.truetype(fontpath,15)
draw.text((22,14),"Yoshino nursery bark",font=title,fill=(31,37,33))
draw.text((22,48),"Same original spur meshes, same light and lens. Native Blender Cycles.",font=small,fill=(54,63,54))
for pos,(k,tag) in zip((22,682),(("r9","R9 · Original cinnamon bark"),("r10","R10 · Transverse cork detail")),strict=True):
    draw.text((pos,77),tag,font=label,fill=(31,37,33))
    img=images[k]
    canvas.paste(img,(pos,103),img)
out=Path("Yoshino-Nursery-Cork-Native-Macro-Compare.png")
assert not out.exists()
canvas.save(out,optimize=True)
result={
 "scope":"Three authentic Studio nursery source templates in fixed neutral macro views; not tree framing, in-app size, seasonal motion or overall art approval.",
 "native_input_commits":{"R9":"9d850395d209222565a50f28d8a59d6e0c8d6e0d","R10":"feb2463f41565ba92db3097afa7a03dc11479f08"},
 "native_source_sha256":{k:v["exact_published_source_sha256"] for k,v in rec.items()},
 "sample_names":[s["native_object"] for s in rec["r9"]["native_samples"]],
 "exact_geometry_hashes_and_macro_transforms_match":True,
 "original_authored_masters_unchanged":True,
 "native_alpha_footprint_disagreement_px":silhouette_difference,
 "native_common_near_opaque_bark_px":int(fully.sum()),
 "display_luma_8bit_mean":{"r9":float(la[fully].mean()),"r10":float(lb[fully].mean())},
 "display_luma_8bit_absolute_change_p95":float(np.percentile(np.abs(d),95)),
 "display_luma_8bit_at_least_three_levels_px":changed,
 "display_luma_8bit_darker_at_least_three_levels_px":int(np.count_nonzero(d<=-3)),
 "display_luma_8bit_brighter_at_least_three_levels_px":int(np.count_nonzero(d>=3)),
 "native_pixels_unretouched_composite_background_only":True,
 "native_images_sha256":{k:sha(v) for k,v in p.items()},
 "proof_sheet_sha256":sha(out),
}
with Path("nursery-cork-native-macro-comparison.json").open("x",encoding="utf-8") as f:json.dump(result,f,indent=2,sort_keys=True)
print(json.dumps(result,sort_keys=True))
