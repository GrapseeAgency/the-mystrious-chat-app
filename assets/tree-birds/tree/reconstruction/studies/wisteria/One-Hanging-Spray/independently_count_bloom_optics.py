import numpy as np,json
from pathlib import Path
R=135;C=175;ASPECT=620/820
A=np.array([(-.65,-1.25,.11),(-1.1,-.65,.14),(-1.25,.65,.09),(-.63,1.12,.12),
            (.53,-1.22,.16),(.98,-.70,.15),(1.14,.55,.11),(.57,1.21,.12)])
doc=json.loads(Path("f726-bloom-native.json").read_bytes())
rows=doc["actors"]
fs=[];owners=[];pts=[]; off=0
for i,r in enumerate(rows):
    n=len(r["xyz"]); t=[tuple(x+off for x in (q[0],q[j],q[j+1])) for q in r["faces"] for j in range(1,len(q)-1)]
    pts+=r["xyz"];fs+=t;owners.extend([i+1]*len(t));off+=n
verts=np.array(pts,np.float32);faces=np.array(fs,np.int32);owner=np.array(owners,np.int8)
flow=[i+1 for i,r in enumerate(rows) if r["role"]=="native original floret"]
fnames=[r["name"] for r in rows]
leaf=fnames.index(doc["preferred_same_node_leaf"])+1
wood=[i+1 for i,r in enumerate(rows) if r["role"] in ("native upstream branch","native same-shoot woody host")]
axis=fnames.index(doc["actor"])+1
bloom=np.array([p for r in rows if r["role"]=="native original floret" for p in r["xyz"]])
vaxis=np.array(rows[axis-1]["xyz"])
pos=(bloom.min(axis=0)+bloom.max(axis=0))*.5
offset=np.array([-.015,-.023,.035]);target=pos+offset
def screen(f,camera,k):
  direction=target-camera;direction/=np.linalg.norm(direction);r=np.cross(direction,(0,0,1));r/=np.linalg.norm(r);u=np.cross(r,direction)
  p=(f-camera)@np.array([r,u]).T/(k*np.array([ASPECT,1.])) +.5
  return np.concatenate((p.min(axis=0),p.max(axis=0)))
def pixels(camera,scale,offset):
    f=pos+offset-camera;f=f/np.linalg.norm(f);rt=np.cross(f,[0,0,1]);rt/=np.linalg.norm(rt)
    up=np.cross(rt,f)
    v=(verts-camera)@np.array([rt,up,f]).T
    v[:,0]=((v[:,0]/(scale*ASPECT))+.5)*R-.5
    v[:,1]=((v[:,1]/scale)+.5)*C-.5
    t=v[faces];lo=t.min(axis=1);hi=t.max(axis=1);keep=(hi[:,0]>=0)&(lo[:,0]<=R-1)&(hi[:,1]>=0)&(lo[:,1]<=C-1)&(hi[:,2]>=.035)&(lo[:,2]<=12)
    zz=np.full((C,R),np.inf);keys=np.zeros((C,R),np.int8)
    for u in np.flatnonzero(keep):
        x0=max(0,int(np.ceil(lo[u,0])));x1=min(R-1,int(np.floor(hi[u,0])));y0=max(0,int(np.ceil(lo[u,1])));y1=min(C-1,int(np.floor(hi[u,1])))
        if x0>x1 or y0>y1:continue
        a,b,c=t[u]
        ba=b-a;ca=c-a;den=ba[0]*ca[1]-ba[1]*ca[0]
        if abs(den)<1.e-10:continue
        xx=np.arange(x0,x1+1)[None,:]-a[0];yy=np.arange(y0,y1+1)[:,None]-a[1]
        k=(xx*ca[1]-yy*ca[0])/den;m=(ba[0]*yy-ba[1]*xx)/den;z=a[2]+ba[2]*k+ca[2]*m
        Z=zz[y0:y1+1,x0:x1+1];K=keys[y0:y1+1,x0:x1+1];mask=(k>=-1.e-12)&(m>=-1.e-12)&(k+m<=1+1.e-12)&(z<Z)&(z>=.035)&(z<=12)
        Z[mask]=z[mask];K[mask]=owner[u]
    return keys
for k in (.528,.550,.575,.60):
 for i,a in enumerate(A):
  cam=target+a
  g=pixels(cam,k,offset)
  p=np.bincount(g.ravel(),minlength=len(rows)+1)
  ids=len([j for j in flow if p[j]>=5])
  crop=screen(bloom,cam,k);caxis=screen(vaxis,cam,k)
  margin=min(crop[0],crop[1],1-crop[2],1-crop[3]); maxis=min(caxis[0],caxis[1],1-caxis[2],1-caxis[3])
  print(k,i,int(p[flow].sum()),int(p[leaf]),int(p[wood].sum()),ids,round(margin,4),round(maxis,4),flush=True)
