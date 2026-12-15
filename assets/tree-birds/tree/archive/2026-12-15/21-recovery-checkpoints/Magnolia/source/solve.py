"""Seasonal field-crown spacing from deformed surface observations.
Read Blender output from orient.py at all seven dates before running.
No photo, camera location, or viewing direction enters the objective.
"""
import ctypes as ct,hashlib,json,sys,time
import numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation
from scipy.spatial import cKDTree
ROOT=Path(sys.argv[1]);TARGET=Path(sys.argv[2]);begin=time.time()
DATES=[9693,9721,9738,9795,9826,9830,9850]
n0=23643;hero=10577
def length(x):return np.linalg.norm(x,axis=-1)
def matrices(a,s):return Rotation.from_euler('xyz',a).as_matrix()*s[:,None,:]
class Observation:
    def __init__(self,k,fr):
        self.fr=fr;obs=np.load(ROOT/'reference'/('frame-%s.npz'%fr))
        self.vertices=np.ascontiguousarray(obs['skin'],np.float64)
        self.tri=np.ascontiguousarray(obs['tri'],np.int32)
        self.sha=str(obs['sha256'])
        assert int(obs['firstCount'])==n0 and int(obs['frame'])==fr
        self.active=(obs['silkStation']>.5)&(obs['silkFalling']<1.e-4)
        self.fixed=obs['saved path']>.5
        self.o=obs['base'].astype(float)
        self.turn=obs['silkEuler'].astype(float)
        self.s=obs['silkSize'].astype(float)
        self.pose=matrices(self.turn,self.s)
        self.mesh=obs['silkForm'].astype(np.int32)+16*k
        self.tree=cKDTree(self.o)
    def spheres(self):
        self.radius=np.max(self.s,axis=1)*rr[self.mesh]
        self.center=self.o+(self.pose@mid[self.mesh,:,None]).reshape(-1,3)
        self.reach=np.max(self.s,axis=1)*extent[self.mesh]
        self.maxr=np.max(self.reach)
    def linked(self,i):
        # Use a broad sphere about the stalk socket for the moving
        # candidate. It contains every legal angle in the search.
        nb=np.asarray(self.tree.query_ball_point(self.o[i],self.reach[i]+self.maxr))
        nb=nb[(nb!=i)&self.active[nb]]
        nb=nb[length(self.center[nb]-self.o[i])<=self.radius[nb]+self.reach[i]+.0005]
        return np.r_[i,nb]
    def scores(self,idx,D):
        i=idx[0]
        test=matrices((self.turn[i]+D).astype('f'),np.repeat(self.s[i:i+1],len(D),axis=0))
        test=np.ascontiguousarray(test)
        buf=np.empty((len(test),len(idx)-1),np.int8)
        if buf.size:
            near=[np.ascontiguousarray(a[idx]) for a in (self.mesh,self.o,self.pose)]
            lib.evaluate(len(idx),len(test),*[x.ctypes.data for x in [*near,test,buf]])
        return buf
    def move(self,i,delta):
        self.pose[i]=matrices((self.turn[i:i+1]+delta).astype('f'),self.s[i:i+1])[0]
        self.center[i]=self.o[i]+self.pose[i]@mid[self.mesh[i]]
H=[Observation(k,fr) for k,fr in enumerate(DATES)]
summer=H[1]
assert all(q.sha==summer.sha and np.array_equal(q.tri,summer.tri)for q in H)
V=np.concatenate([q.vertices for q in H],axis=0)
tri=summer.tri
lib=ct.CDLL(str((ROOT/'pairs.so').resolve()))
lib.prepare.argtypes=[ct.c_int]*3+[ct.c_void_p]*2
lib.prepare.restype=None
lib.prepare(*V.shape[:2],len(tri),V.ctypes.data,tri.ctypes.data)
lib.evaluate.argtypes=[ct.c_int]*2+[ct.c_void_p]*5
lib.evaluate.restype=None
mid=(np.min(V,axis=1)+np.max(V,axis=1))*.5
rr=np.max(length(V-mid[:,None,:]),axis=1)
extent=np.max(length(V),axis=1)
for sc in H:sc.spheres()
def options(focus):
    A=[np.zeros(3)]
    for j in ([7,12,17,22,26,29,32,35,39] if focus else [5,10,15,19,23]):
        parts=53 if focus else 14
        for k in range(parts):
            c=k*2*np.pi/parts+.041*j
            r=.29*np.cos(2*c+.32*j)
            y=np.sin(c)*np.sqrt(1.-r*r)
            z=np.cos(c)*np.sqrt(1.-r*r)
            A.append(np.deg2rad(np.array([r,y,z])*j))
    return np.asarray(A)
def hero_pairs():
    if not summer.active[hero]:raise ValueError('Dormant subject')
    ix=summer.linked(hero)
    return ix[1:][summer.scores(ix,np.zeros((1,3)))[0]>0].tolist()
applied={}
def choose(i,focus=False):
    A=options(focus);scores=np.zeros(len(A));active=np.arange(len(A));changes=np.zeros(len(A))
    for scene in [summer,H[5],H[4],H[0],H[2],H[3],H[6]]:
        if not scene.active[i]:continue
        idx=scene.linked(i)
        if len(idx)<2:continue
        X=scene.scores(idx,A[active])
        old=X[0]
        assert active[0]==0
        valid=~np.any((X>0)&(old[None,:]==0),axis=1)
        scores[active]+=X.sum(1)
        changes[active]+=old.sum()-X.sum(1)
        if focus:scores[active]+=30*X[:,idx[1:]==hero].sum(1)
        active=active[valid]
        if len(active)<=1:return
    # A pose never earns credit by trading away a different contact.
    scores+=.84*length(A)
    k=active[np.argmin(scores[active])]
    if k==0 or changes[k]<1:return
    d=A[k]
    for scene in H:
        if scene.active[i]:scene.move(i,d)
    applied[int(i)]=np.round(d,9).tolist()
    return dict(station=int(i),observations_cleared=int(changes[k]),angle_degrees=np.round(np.rad2deg(d),5).tolist())
first=hero_pairs()
assert set(first)=={10582,10584}
near=[]
for j in sorted(first):
    proposal=choose(j,True)
    if proposal:near.append(proposal)
print('NEIGHBOURS',first,near,hero_pairs(),flush=True)
subjects=np.flatnonzero((summer.mesh[:n0]%16==11)&summer.active[:n0]&(length(summer.o[:n0,:2])>3.25)&~summer.fixed[:n0])
assert len(subjects)==336 and hero in subjects and not (set(subjects)&set(first))
for k,i in enumerate(subjects):
    if i!=hero:choose(i)
    if (k+1)%84==0:print('SWEEP',k+1,len(applied),round(time.time()-begin,2),flush=True)
assert hero not in applied
out=dict(provenance='Seven live GN point observations on both adult foliage carriers of scene 01. The study leaf itself keeps its original transform; surrounding petioles are allowed a small change of pitch, yaw and roll. Other candidate stations are of the same source shape on the outer scaffold, horizontal radius above 3.25 m in midsummer.',
  scope='Bounded search with a no-new-blade-pair constraint at the sampled instants. Uses overlap of the two trial lamina skins. Not a guarantee about other frames or clearance from non-leaf parts.',
  fitted_frames=DATES,frame=9721,calendar_count=n0,donor=11,source=summer.sha,examined=len(subjects),hero=hero,
  first_pairs=first,fitted_neighbours=near,after_pairs=hero_pairs(),visible_sites=subjects.tolist(),selected=len(applied),
  applied_radians_xyz=applied)
assert not out['after_pairs']
(TARGET/'pitch.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
print('Selected',len(applied),round(time.time()-begin,2),flush=True)

