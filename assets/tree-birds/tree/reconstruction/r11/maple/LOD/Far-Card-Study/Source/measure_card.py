"""Measured front-plane far-only card sensitivity. Image metrics, not app draws."""
from hashlib import file_digest
import itertools,json,math
from pathlib import Path

import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import map_coordinates

ROOT=Path(__file__).resolve().parent
R=ROOT/"native-views"
OUT=ROOT/"card-proof"
PIX=16
SUB=16
SIZE_COUNTS=(2,4,8)
PHASE=list(itertools.product((0.,.25,.5,.75),repeat=2))
BACKDROPS={"forest":(24,44,44),"ground":(41,73,62)}
MINS=dict(weighted_alpha_iou=.90, max_abs_alpha_pixel=.18,max_abs_coverage_fraction=.08,
          max_abs_composited_srgb_code=30.0)

def to_linear(v):
    return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
def to_srgb(v):
    v=np.clip(v,0.,1.)
    return np.where(v<=.0031308,12.92*v,1.055*v**(1./2.4)-.055)
def sha(path):
    with path.open("rb") as f:return file_digest(f,"sha256").hexdigest()

def read(p):
    pix=np.asarray(Image.open(p).convert("RGBA"),np.float64)/255.
    return np.concatenate((to_linear(pix[:,:,:3])*pix[:,:,3:],pix[:,:,3:]),axis=2)

def grid(nominal_px,phase,chord):
    sub=(np.arange(PIX*SUB,dtype=float)+.5)/SUB
    qx=(sub-PIX/2.-phase[0])*chord/nominal_px
    qy=(-sub+PIX/2.-phase[1])*chord/nominal_px
    return np.stack(np.meshgrid(qx,qy),axis=0)

def pixels(src,xy,span):
    size=src.shape[0]
    coords=((.5-xy[1]/span)*size-.5,(.5+xy[0]/span)*size-.5)
    calibrated=np.stack([map_coordinates(src[:,:,j],coords,order=1,mode="constant",cval=0.,prefilter=False)
                         for j in range(4)],axis=2)
    return calibrated.reshape(PIX,SUB,PIX,SUB,4).mean(axis=(1,3))

def onto(a,bkg):
    behind=to_linear(np.array(bkg)/255.)
    return to_srgb(a[:,:,:3]+behind*(1-a[:,:,3:]))*255.

def metrics(native,can):
    a,b=native[:,:,3],can[:,:,3];total=float(a.sum());assert total>0.
    iou=float(np.minimum(a,b).sum()/np.maximum(a,b).sum())
    cov=float((b.sum()-total)/total)
    md={}
    for key,back in BACKDROPS.items():
        delta=np.max(np.abs(onto(native,back)-onto(can,back)),axis=2)
        md[key]=dict(max_code=float(delta.max()),mean_visible_code=float(delta[(a>.01)|(b>.01)].mean()))
    return dict(weighted_alpha_iou=iou, relative_coverage_delta=cov,max_alpha_pixel=float(np.max(np.abs(a-b))),rgb_composite_srgb=md)

def run():
    data=json.loads((R/"views.json").read_text())
    N=np.array(data["front_plane"]["N"]);H=np.array(data["front_plane"]["H"]);U=np.array(data["front_plane"]["U"])
    assert np.isclose(np.dot(U,H),0,atol=1e-6) and np.isclose(np.dot(N,H),0,atol=1e-6)
    assert data["views"][0]["tilt_deg"]==0
    orig_path=R/data["views"][0]["basename"];assert sha(orig_path)==data["views"][0]["sha256"]
    front=read(orig_path)
    alpha=front[:,:,3];valid=alpha>.75
    assert .02<valid.mean()<.6,"native front not visibly rendered"
    assert len(np.unique((front[valid,:3]*255).astype(np.uint8),axis=0))>20,"native front lacking expected variation"
    OUT.mkdir(exist_ok=False)
    board=Image.new("RGB",(852,980),(21,31,32));draw=ImageDraw.Draw(board)
    fontpath=Path("/usr/share/fonts/truetype/dejavu")
    big=ImageFont.truetype(str(fontpath/"DejaVuSans-Bold.ttf"),22)
    label=ImageFont.truetype(str(fontpath/"DejaVuSans.ttf"),13)
    small=ImageFont.truetype(str(fontpath/"DejaVuSans.ttf"),11)
    def text(x,y,s,white=True,font=label):draw.text((x,y),s,font=font,fill=(235,240,231) if white else (188,211,207))
    text(18,13,"Maple R11, far-card test for one exact summer leaf",font=big)
    text(18,45,"Native mesh vs single front-plane card. 2 / 4 / 8 actual-pixel chord at x8 preview. Scratch diagnosis only.")
    text(18,64,"Tiles show a fixed subpixel phase (0.25, 0.25); pass labels summarize all sixteen phases and two backgrounds.")
    for j,px in enumerate(SIZE_COUNTS):
        text(182+223*j,92,f"{px}px native   |   card",font=label)
    results={}
    tests=[0,1,3,5,6,9,11,12]
    for v in data["views"]:
        key=f"tilt{v['tilt_deg']:03d}-az{v['azimuth_deg']:03d}"
        path=R/v["basename"];assert sha(path)==v["sha256"]
        real=read(path)
        assert real[:,:,3].max()>=.5 and real[:,:,3].sum()>100,"missing native view "+key
        if v["index"]==0:assert np.array_equal(real,front)
        right,up,look=(np.array(v["relative_basis"][s]) for s in ("right","up","toward_camera"))
        ortho=float(data["ortho_span"]);chord=float(data["source_major_chord"])
        P=np.array([[np.dot(right,H),np.dot(right,U)],[np.dot(up,H),np.dot(up,U)]])
        facedot=float(np.dot(look,N))
        allowed=bool(facedot>1e-6 and np.linalg.det(P)>1e-6)
        if allowed:inverse=np.linalg.inv(P)
        records={}
        for j,px in enumerate(SIZE_COUNTS):
            all_ph={}
            hero=None
            for f in PHASE:
                q=grid(px,f,chord)
                a=pixels(real,q,ortho)
                if allowed:
                    q1=np.einsum("ij,jxy->ixy",inverse,q)
                    b=pixels(front,q1,ortho)
                else:b=np.zeros_like(a)
                mt=metrics(a,b)
                all_ph[str(f)]=mt
                if f==(.25,.25):
                    if v["index"]==0:
                        assert np.max(np.abs(a-b))<1e-8
                    hero=(a,b)
            alpha_min=min(z["weighted_alpha_iou"] for z in all_ph.values())
            max_cov=max(abs(z["relative_coverage_delta"]) for z in all_ph.values())
            max_alpha=max(z["max_alpha_pixel"] for z in all_ph.values())
            max_rgb=max(y["max_code"] for z in all_ph.values() for y in z["rgb_composite_srgb"].values())
            gate=dict(weighted_alpha_iou=alpha_min>=MINS["weighted_alpha_iou"],
                 max_coverage_delta=max_cov<=MINS["max_abs_coverage_fraction"],
                 max_alpha_pixel=max_alpha<=MINS["max_abs_alpha_pixel"],
                 max_composite_rgb=max_rgb<=MINS["max_abs_composited_srgb_code"])
            records[str(px)]=dict(worst_weighted_alpha_iou=alpha_min,worst_abs_coverage_fraction=max_cov,
                worst_abs_alpha_pixel=max_alpha,worst_abs_srgb_code=max_rgb,gates=gate,pass_all=all(gate.values()),
                per_phase=all_ph)
            if v["index"] in tests:
                row=tests.index(v["index"]); yy=120+row*105; xx=166+j*223
                if j==0:
                    text(17,yy+14,f"{v['tilt_deg']}° tilt / {v['azimuth_deg']}° az.")
                    text(17,yy+34,"Backface culled" if not allowed else "Front-plane projection",False,small)
                for idx,art in enumerate(hero):
                    im=np.rint(onto(art,BACKDROPS["forest"])).astype(np.uint8)
                    tile=Image.fromarray(im[3:13,3:13],"RGB").resize((72,72),Image.Resampling.NEAREST)
                    board.paste(tile,(xx+idx*82,yy))
                text(xx,yy+78,("PASS " if all(gate.values()) else "FAIL ")+f"α IoU {alpha_min:.3f}  RGB Δ {max_rgb:.1f}",False,small)
        results[key]=dict(tilt_deg=v["tilt_deg"],azimuth_deg=v["azimuth_deg"],front_card_drawn=allowed,
                           orthographic_plane_cosine=facedot,source_image_sha256=v["sha256"],sizes=records)
    contiguous={}
    # Each envelope includes only tested directions, not all continuous azimuths.
    for px in SIZE_COUNTS:
        s=str(px);r={int(y["tilt_deg"]) for y in results.values()};selected=None
        for theta in sorted(r):
            check=[y["sizes"][s]["pass_all"] for y in results.values() if y["tilt_deg"]<=theta]
            if all(check):selected=theta
            else:break
        contiguous[s]=selected
    boardpath=OUT/"native-vs-front-card-ab.png";board.save(boardpath,optimize=True)
    recipe=dict(schema="maple-r11-far-card-one-prototype-sensitivity/1",native_reference_manifest_sha256=sha(R/"views.json"),
        exact_master_archive_sha256=data["master_archive_sha256"],actual_source_morph=data["morph"],
        scene_state="summer frame 2897, detached exact evaluation; fix lighting, do not infer other scenes or clock states",
        comparison="Unlit single-sided planar color/alpha card derived solely from native face-on image, physically reprojected with cosine foreshortening. Not camera-facing billboard. Native RGB was converted from sRGB to linear premultiplied, area sampled, then composited on two existing Canvas tonal references.",
        aspect_data_numerically_verified=dict(sizes_px=SIZE_COUNTS,subpixel_phase_centers=PHASE,
            per_pixel_area_samples=SUB*SUB,backdrops_srgb8=BACKDROPS,acceptance=MINS),
        result_at_common_nominal_angular_bands_degrees=contiguous,
        passing_fixed_direction_count={str(px):sum(row["sizes"][str(px)]["pass_all"] for row in results.values()) for px in SIZE_COUNTS},
        stage_results=results,ab_image_sha256=sha(boardpath),
        usage="Only tested native-derived detached scratch reference. Never use for close/untested views, automatic orientation, scene lighting changes, backend, season interpolation, occlusion, banking or app defaults; no renderer or app edits.")
    (OUT/"card-comparison.receipt.json").write_text(json.dumps(recipe,indent=2,sort_keys=True)+"\n")
    print(json.dumps(dict(common_band_degrees=contiguous,passes=recipe["passing_fixed_direction_count"],
       views={k:[(px,round(v["sizes"][str(px)]["worst_weighted_alpha_iou"],4),round(v["sizes"][str(px)]["worst_abs_srgb_code"],2),
                  v["sizes"][str(px)]["pass_all"]) for px in SIZE_COUNTS] for k,v in results.items()}),indent=2))
if __name__=="__main__":run()
