
"""Fixed-scale proof plate for original pinned Maple f075/f121 GLB specimens; writes PNG to stdout."""
import hashlib, io, json, math, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

S=2
WIDTH, HEIGHT=1060,738
PX_PER_M=1450.
AZ,EL=math.radians(12),math.radians(32)
X0=(278,782)
Y0=535
PANEL_LEFT=(46,550)
PANEL_RIGHT=(510,1014)
PLOT=(157,671)
PANEL_COL=(249,247,241)
BACK=(244,240,230)
INK=(41,44,36)
BODY=(62,65,54)
VERT_SOURCE=np.array([[1,0,0],[0,0,1],[0,-1,0]],dtype=float)
RIGHT=np.array([math.cos(AZ),math.sin(AZ),0.])
FACING=np.array([math.sin(AZ)*math.cos(EL),-math.cos(AZ)*math.cos(EL),math.sin(EL)])
UP=np.cross(FACING,RIGHT)
assert abs(np.linalg.det(np.stack((RIGHT,UP,FACING),axis=0))-1)<1e-12
PINS=(
    ("b88208afb4c22ce157e5393fdf673f9b29e2f3a63ae9b5a178c923b075ae0bc2",32140,75),
    ("7e909fceb820df95c3b8ef8864eb6e7e454ce180ffe3957fc1c8842486af28f1",35212,121)
)
ROLE=((3,1,4,5),(1,2,2,2))
# Role color is explanatory, not reconstructed native bark or leaf material.
rgb={1:(132,87,54),2:(88,97,80),3:(103,97,82),4:(80,116,66),5:(80,116,66)}
KEY=np.array([-.38,-.61,.84],float); KEY/=np.linalg.norm(KEY)
font_root=Path("/usr/share/fonts/truetype/dejavu")
SHA=lambda b:hashlib.sha256(b).hexdigest()
PINNED_FONTS={"DejaVuSans.ttf":"57f73e11f51999432bf7ab22ce55b6f945d5eca1bf824404cfa9ec2e3718c84e","DejaVuSans-Bold.ttf":"a4c5bc453ca281d90ea079e596da7ae0dfeb5777497c29ec254e76d97ff6f890","DejaVuSerif.ttf":"8cb29f7db250ebb2551a6ce2c1e0bfd5a0eb520e9e233370db0493e82e1f36f7"}
if not __debug__:
    raise RuntimeError("Do not disable the validation gates with python -O.")
def font(name,px):
    path=font_root/name
    if SHA(path.read_bytes())!=PINNED_FONTS[name]:
        raise RuntimeError("Unverified DejaVu font bytes: "+name)
    return ImageFont.truetype(str(path),int(px*S))
SERIF=font("DejaVuSerif.ttf",34)
SMALL=font("DejaVuSans.ttf",13)
BODYF=font("DejaVuSans.ttf",15)
CAPS=font("DejaVuSans-Bold.ttf",13)
def px(c):return tuple(round(x*S) for x in c)
def text(canvas, xy, label, ft=BODYF, color=BODY, anchor=None):
    canvas.text(px(xy),label,font=ft,fill=color,anchor=anchor)
def stroke(canvas,coords,c,w=1):
    canvas.line(px(coords),fill=c,width=round(w*S))
def get_glb(path,which):
    source=Path(path).read_bytes(); sha,n,frame=PINS[which]
    assert (SHA(source),len(source))==(sha,n)
    h,version,number=struct.unpack_from("<4sII",source)
    assert (h,version,number)==(b"glTF",2,len(source))
    njson,ty=struct.unpack_from("<I4s",source,12)
    assert ty==b"JSON"
    art=json.loads(source[20:20+njson]); source=source[20+njson:]
    nbin,ty=struct.unpack_from("<I4s",source)
    assert ty==b"BIN\0" and nbin+8==len(source)
    data=source[8:]
    scene=art["scenes"][0]; assert art["scene"]==0 and scene["extras"]["frame"]==frame
    expected=[[184,144,144,144],[144,192,192,192]][which]
    expected_faces=[[364,284,240,240],[284,380,380,380]][which]
    def array(i):
        p=art["accessors"][i]; b=art["bufferViews"][p["bufferView"]]
        n=3 if p["type"]=="VEC3" else 1
        assert not b.get("byteStride") and b["buffer"]==0 and p.get("byteOffset",0)==0
        data_slice=data[b["byteOffset"]:b["byteOffset"]+b["byteLength"]]
        a=np.frombuffer(data_slice,dtype={5126:"<f4",5123:"<u2"}[p["componentType"]])
        assert len(a)==p["count"]*n
        return a.reshape(-1,n)
    shapes=[]; labels=[]
    for j,index in enumerate(scene["nodes"]):
        node=art["nodes"][index]
        assert not any(k in node for k in ("matrix","translation","rotation","scale","children"))
        prim,=art["meshes"][node["mesh"]]["primitives"]; assert prim["mode"]==4
        p=array(prim["attributes"]["POSITION"]).astype(float) @ VERT_SOURCE
        n=array(prim["attributes"]["NORMAL"]).astype(float) @ VERT_SOURCE
        t=array(prim["indices"]).reshape(-1,3)
        assert len(p)==expected[j] and len(t)==expected_faces[j] and len(n)==len(p) and t.max()<len(p)
        assert np.isfinite(p).all() and np.isfinite(n).all()
        if which==0 and j==1:assert node["extras"]["source_nonempty_properties"]["source_object"]=="Wood 1c73bbb2b483902c68e1709e"
        if which==1 and j==0:assert node["extras"]["id"]=="1c73bbb2b483902c68e1709e"
        shapes.append((p,n,t,ROLE[which][j]))
        labels.append(node['name'])
    assert len(shapes)==4
    return shapes,labels
def project(p,which):
    return np.c_[X0[which]+PX_PER_M*(p@RIGHT),Y0-PX_PER_M*(p@UP),p@FACING]
def layout():
    im=Image.new("RGB",(S*WIDTH,S*HEIGHT),BACK)
    dr=ImageDraw.Draw(im)
    text(dr,(45,34),"Japanese maple: two original growth stages",SERIF,INK)
    text(dr,(46,87),"Same scale and viewing angle. Separate authored snapshots, not one animation.",BODYF)
    for k,(left,right) in enumerate(zip(PANEL_LEFT,PANEL_RIGHT)):
        dr.rectangle(px((left,122,right,671)),fill=PANEL_COL)
        text(dr,(left+18,136),("01  COTYLEDON SEEDLING  ·  f075","02  YOUNG LOWER FORK  ·  f121")[k],CAPS,INK)
        stroke(dr,(left+18,162,right-18,162),(216,214,202))
        for mm in (-50,0,50,100,150,200,250):
            y=Y0-PX_PER_M*.001*mm*UP[2]
            if mm==0:
                for a in range(left+77,right-18,9):
                    stroke(dr,(a,y,min(a+4,right-18),y),(177,174,158))
                legend="0 mm"
            else:
                stroke(dr,(left+62,y,left+71,y),(189,186,170))
                legend=f"{mm:+d}"
            text(dr,(left+56,y),legend,SMALL,(109,111,95),"rm")
        stroke(dr,(left+71,178,left+71,649),(219,216,204))
    for l,txt in [((46,691),"Warm brown marks the same original shaft."),((46,714),"The zero line marks the source origin, not ground.")]:
        text(dr,l,txt,SMALL)
    text(dr,(1014,691),"Geometry-only study",SMALL,BODY,"ra")
    text(dr,(1014,714),"Neutral colors; no wind or terrain",SMALL,BODY,"ra")
    return im
def draw_geom(bg,shapes,which):
    Z=np.full((S*HEIGHT,S*WIDTH),-np.inf,dtype=np.float64)
    ID=np.zeros(Z.shape,dtype=np.uint8)
    for j,(P,N,T,C) in enumerate(shapes):
        pr=project(P,which)
        assert (pr[:,0].min()>=PANEL_LEFT[which]+80
                and pr[:,0].max()<=PANEL_RIGHT[which]-20
                and pr[:,1].min()>=PLOT[0] and pr[:,1].max()<=PLOT[1]), (which,j,pr.min(0),pr.max(0))
        # No geometry modifications: raster at projected world coordinates.
        for tri in T:
            a,b,c=pr[tri]
            aa,bb,cc=(a[:2]*S,b[:2]*S,c[:2]*S)
            minx,miny=np.floor(np.minimum(np.minimum(aa,bb),cc)).astype(int)
            maxx,maxy=np.ceil(np.maximum(np.maximum(aa,bb),cc)).astype(int)
            if not (maxx>minx and maxy>miny):continue
            q=bb-aa;r=cc-aa;det=q[0]*r[1]-q[1]*r[0]
            if abs(det)<1e-10:continue
            u,v=np.meshgrid(np.arange(minx,maxx)+.5-aa[0],np.arange(miny,maxy)+.5-aa[1])
            B=(u*r[1]-v*r[0])/det; C2=(q[0]*v-q[1]*u)/det
            A=1.-B-C2
            dep=A*a[2]+B*b[2]+C2*c[2]
            ZW=Z[miny:maxy,minx:maxx]
            eligible=(np.minimum(np.minimum(A,B),C2)>=-1e-10)&(dep>ZW)
            if not np.any(eligible):continue
            ZW[eligible]=dep[eligible]
            nm=A[eligible,None]*N[tri[0]]+B[eligible,None]*N[tri[1]]+C2[eligible,None]*N[tri[2]]
            nm/=np.maximum(1e-15,np.linalg.norm(nm,axis=1))[:,None]
            if C in (4,5):
                nm[np.einsum("ij,j->i",nm,FACING)<0]*=-1
            light=np.clip(.55+.48*np.maximum(0.,nm@KEY)+.08*np.maximum(0.,nm[:,2]),.40,1.13)
            swatch=np.array(rgb[C])
            outcome=np.minimum(255,np.floor(light[:,None]*swatch + .5)).astype(np.uint8)
            bg[miny:maxy,minx:maxx][eligible]=outcome
            ID[miny:maxy,minx:maxx][eligible]=j+1
    return ID
def chart(rows,imgs):
    assert len(rows)==2
    bg=np.array(layout())
    masks=[draw_geom(bg,stage,which) for which,stage in enumerate(imgs)]
    receipt={"scope":"Fixed-scale neutral CPU illustration from unchanged source geometry, no native render or scene interpolation.",
             "raster_supersampling":S,"screen_pixels_per_projection_m":PX_PER_M,
             "azimuth_deg":math.degrees(AZ),"elevation_deg":math.degrees(EL),
             "world_origin_canvas_px":[[x,Y0] for x in X0],
             "shape_pixel_counts_after_occlusion_equivalent_px":[],
             "actors":rows,
             "source_bytes_sha256":[a[0] for a in PINS],
             "font_sha256":{f:SHA((font_root/f).read_bytes()) for f in ("DejaVuSans.ttf","DejaVuSans-Bold.ttf","DejaVuSerif.ttf")},
             "requirements":"Python, numpy 2.3.5 and Pillow 13.0.0; standalone glTF CPU raster, no Blender."}
    for which,mask in enumerate(masks):
        counts=[np.count_nonzero(mask==j)/float(S*S) for j in (1,2,3,4)]
        receipt["shape_pixel_counts_after_occlusion_equivalent_px"].append(counts)
        assert all(q>=20 for q in counts),(which,counts)
        if which==0:
            assert counts[2]>=80 and counts[3]>=80
            y2,x2=np.where(mask==3);y3,x3=np.where(mask==4)
            receipt["cotyledon_projected_centroid_separation_px"]=float(np.hypot(x2.mean()-x3.mean(),y2.mean()-y3.mean())/S)
            assert receipt["cotyledon_projected_centroid_separation_px"]>=20
        else:
            y2,x2=np.where(mask==3);y3,x3=np.where(mask==4)
            receipt["fork_arm_projected_centroid_separation_px"]=float(np.hypot(x2.mean()-x3.mean(),y2.mean()-y3.mean())/S)
            assert receipt["fork_arm_projected_centroid_separation_px"]>=26
    im=Image.fromarray(bg).resize((WIDTH,HEIGHT),Image.Resampling.LANCZOS)
    data=io.BytesIO();im.save(data,format="PNG",compress_level=9,optimize=False);raw=data.getvalue()
    receipt["png_bytes"]=len(raw);receipt["png_sha256"]=SHA(raw)
    print(json.dumps(receipt,ensure_ascii=False),file=sys.stderr)
    sys.stdout.buffer.write(raw)
if __name__=="__main__":
    a,l=get_glb(sys.argv[1],0); b,m=get_glb(sys.argv[2],1)
    chart([l,m],[a,b])
