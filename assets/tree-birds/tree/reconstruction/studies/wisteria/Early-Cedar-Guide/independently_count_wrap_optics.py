"""Independent software z-buffer for both original trial and near-field exact mesh cameras."""
import numpy as np,json
from pathlib import Path

R=142;C=176;ASPECT=570/720
A=np.array([(1.9,-2.7,1.45),(-1.9,-2.7,1.45),(1.9,2.7,1.45),(-1.9,2.7,1.45),
            (1.9,-2.7,-1.0),(-1.9,-2.7,-1.0),(1.9,2.7,-1.0),(-1.9,2.7,-1.0)])
doc=json.loads(Path("f420-native.json").read_bytes())
route=json.loads(Path("safe-loose-wrap-f420.geometry.json").read_bytes())
wanted=["new wrap",route["wood"],route["rail"]]
def gather():
    points=[];fs=[];ids=[];off=0
    for q in doc["native_actors"]+[{"name":"new wrap",**route["mesh"]}]:
        # The exact original non-planar n-gons do not occur in target strap, rail, arm, or selected silhouette.
        # This independent software diagnostic uses fan triangulation and reports its own visibility, not the native gate.
        faces=[(p[0]+off,p[i]+off,p[i+1]+off) for p in q["faces"] for i in range(1,len(p)-1)]
        points.extend(q["xyz"]);fs.extend(faces);off+=len(q["xyz"])
        ids.extend(([wanted.index(q["name"])+1] if q["name"] in wanted else [4])*len(faces))
    return np.float32(points),np.int32(fs),np.int8(ids)
verts,faces,owner=gather()
p=np.array(route["mesh"]["xyz"])
pos=np.float64([p[:,0].mean(),route["y_centre_m"],p[:,2].mean()])
def pixels(camera,scale,offset):
    f=pos+offset-camera;f=f/np.linalg.norm(f);rt=np.cross(f,[0,0,1]);rt/=np.linalg.norm(rt)
    up=np.cross(rt,f)
    v=(verts-camera)@np.array([rt,up,f]).T
    v[:,0]=((v[:,0]/(scale*ASPECT))+.5)*R-.5
    v[:,1]=((v[:,1]/scale)+.5)*C-.5
    t=v[faces];lo=t.min(axis=1);hi=t.max(axis=1);keep=(hi[:,0]>=0)&(lo[:,0]<=R-1)&(hi[:,1]>=0)&(lo[:,1]<=C-1)&(hi[:,2]>=.05)&(lo[:,2]<=22)
    zz=np.full((C,R),np.inf);keys=np.zeros((C,R),np.int8)
    for u in np.flatnonzero(keep):
        x0=max(0,int(np.ceil(lo[u,0])));x1=min(R-1,int(np.floor(hi[u,0])));y0=max(0,int(np.ceil(lo[u,1])));y1=min(C-1,int(np.floor(hi[u,1])))
        if x0>x1 or y0>y1:continue
        a,b,c=t[u]
        ba=b-a;ca=c-a;den=ba[0]*ca[1]-ba[1]*ca[0]
        if abs(den)<1.e-10:continue
        xx=np.arange(x0,x1+1)[None,:]-a[0];yy=np.arange(y0,y1+1)[:,None]-a[1]
        k=(xx*ca[1]-yy*ca[0])/den;m=(ba[0]*yy-ba[1]*xx)/den;z=a[2]+ba[2]*k+ca[2]*m
        Z=zz[y0:y1+1,x0:x1+1];K=keys[y0:y1+1,x0:x1+1];mask=(k>=-1.e-12)&(m>=-1.e-12)&(k+m<=1+1.e-12)&(z<Z)&(z>=.05)&(z<=22)
        Z[mask]=z[mask];K[mask]=owner[u]
    return list(map(int,np.bincount(keys.ravel(),minlength=5)[1:4]))
for variant, scales, fac, target in [("far",(1.02,.84,.69),1,[-.032,.015,.025]),
                                      ("near",(.49,.42,.34),.25,[-.023,.008,.012])]:
    found=[]
    for k in scales:
        for i,offset in enumerate(A):
            ct=pixels(pos+offset*fac,k,np.array(target))
            ok=all(a>=b for a,b in zip(ct,(8,270,327)))
            print(variant,k,i,*ct,ok,flush=True)
            if ok:found.append((k,i,ct))
    print("Passing",variant,found,flush=True)

