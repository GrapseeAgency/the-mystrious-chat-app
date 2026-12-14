"""Small local growth-angle trials on measured nursery tissue.

Reads only the sidecar NPZ from blades.py, without loading a second Blender.
Predicts a live fully unfolded lamina; the reopened master's evaluated mesh
and BVHs, not these approximate angle trials, are the contact evidence.
"""
import hashlib,itertools,sys,json,time
import numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation
src=Path(__file__).resolve().parent
root=Path(sys.argv[1]);data=json.loads((root/'input-blades.json').read_text())
assert data['sha256']=='e658cf400605f18546de90fc144ef4a512cf9b5317e5294588203b9b1eb7e734'
cache=np.load(root/'input.npz');out={};tracked={}
angles=[(0,0,0)]
for yaw in range(3,70,3):
    for sign in [-1,1]:angles.append((0,0,sign*yaw))
for pitch in [-14,14,-27,27,-8,8]:
    for yaw in range(-64,65,8):angles.append((0,pitch,yaw))
for tilt in [-24,24,-11,11]:
    for pitch in [-19,0,19]:
        for yaw in range(-54,55,9):angles.append((tilt,pitch,yaw))
angles.sort(key=lambda v:sum(z*z for z in v))
def bounds(x):
    lo=x.min(1);hi=x.max(1)
    return .5*(lo+hi),.5*(hi-lo)
tol=.00082
class Branch:
    def __init__(self,X,T):
        self.X=X[T];self.P,self.R=bounds(self.X)
        self.lo=self.P-self.R-tol;self.hi=self.P+self.R+tol
    def hits(self,X):
        # Compare only potentially overlapping face pairs. Candidate boxes
        # are expanded by tol. A nonzero result may include near-misses.
        lo=X.min(axis=1);hi=X.max(axis=1)
        lower,upper=lo.min(0),hi.max(0);a,b=self.lo,self.hi
        valid=(a[:,0]<=upper[0])&(b[:,0]>=lower[0])
        for ax in [1,2]:valid&=(a[:,ax]<=upper[ax])&(b[:,ax]>=lower[ax])
        I=np.flatnonzero(valid)
        if not len(I):return 0
        L,H=a[I],b[I]
        test=lo[:,0,None]<=H[None,:,0]
        test&=hi[:,0,None]>=L[None,:,0]
        for ax in [1,2]:
            test&=(lo[:,ax,None]<=H[None,:,ax])&(hi[:,ax,None]>=L[None,:,ax])
        j,i=np.nonzero(test)
        if not len(i):return 0
        a,b=X[j],self.X[I[i]]
        E=a-np.roll(a,1,axis=1);F=b-np.roll(b,1,axis=1)
        na=np.cross(E[:,0],E[:,1]);nb=np.cross(F[:,0],F[:,1])
        axes=np.concatenate([na[:,None,:],nb[:,None,:],np.cross(E[:,:,None],F[:,None,:]).reshape(-1,9,3)],axis=1)
        U=np.einsum('ijk,ilk->ijl',axes,a)
        V=np.einsum('ijk,ilk->ijl',axes,b)
        gap=np.maximum(U.min(2)-V.max(2),V.min(2)-U.max(2))
        return int(np.sum(np.all(gap<=tol*np.linalg.norm(axes,axis=-1),axis=1)))
for pose in ('01','04'):
    docs=data['poses'][pose];params=data['stations'][pose]
    wood={};leaves={};targets=set();out[pose]={};tracked[pose]={}
    for doc in docs:
        f=doc['frame'];key=pose+'_'+str(f)+'_'
        wood[f]=Branch(cache[key+'wood'],cache[key+'woodTris'])
        # The instance ordinal also counts the protective sheaths. Find
        # the pore's original point index by the emitted donor sequence,
        # restricted to active nursery sites. Winds move the live petiole
        # away from its pre-wind pivot on the uninstanced point carrier.
        selected=iter(np.flatnonzero((np.array(params['born'])<2)&(np.array(params['start'])<f-1144)))
        for row in doc['leaves']:
            q=key+str(row['station'])+'_';name=int(row['source'][6:8])
            i=int(next(j for j in selected if params['form'][j]==name))
            assert i==row['closest_node'] or row['error_mm']<9.0 or f>=1420
            if f<1144+params['start'][i]+9 or f>=1144+params['end'][i]:continue
            x=cache[q+'xyz'].copy();faces=cache[q+'tri'];mat=cache[q+'world']
            # Keep tiny and emerging blades below 10 percent of the donor out of the angle search.
            if np.linalg.norm(mat[:3,0])<.10:continue
            if row['trunk'] or row['shoot']:targets.add(i)
            # Predict the deterministic edge ripples. The final check opens
            # the saved file instead and reads the true post-modifier vertices.
            def sm(u): c=np.clip(u,0.,1.);return c*c*(3-2*c)
            phase=name*1.724+.12
            a=x[:,0]*185+x[:,1]*48.5+phase
            x[:,2]+=sm((abs(x[:,1])-.005)/.035)*sm((x[:,0]-.027)/.044)*(.00117*np.sin(a)+.00051*np.sin(1.673*a))
            leaves.setdefault(i,[]).append((f,x@np.diag(np.linalg.norm(mat[:3,:3],axis=0)),faces,mat[:3,:3]/np.maximum(1e-10,np.linalg.norm(mat[:3,:3],axis=0)),mat[:3,3]))
    for i in sorted(targets):
        def hits(turn,quit_early=False):
            r=Rotation.from_euler('xyz',turn,degrees=True).as_matrix();counts=[]
            for f,x,tri,t,b in leaves[i]:
                moved=x@(t@r).T+b
                counts.append(wood[f].hits(moved[tri]))
                if quit_early and counts[-1]:return None
            return counts
        records=[]
        for a in angles:
            count=hits(a,quit_early=any(a))
            if count is None:continue
            score=np.linalg.norm(a)+91*np.count_nonzero(count)+.47*sum(count)
            records.append([float(score),a,count])
            # Take the smallest clear turn; full readback determines final adequacy.
            if not sum(count):break
        if len(records)==1 and sum(records[0][2]):
            for a in angles[1::4]:
                count=hits(a);records.append([float(np.linalg.norm(a)+91*np.count_nonzero(count)+.47*sum(count)),a,count])
        first=records[0];best=min(records)
        if sum(best[2])>=sum(first[2]):best=first
        tracked[pose][str(i)]=dict(dates=[v[0] for v in leaves[i]],before=first,after=best,scored=len(records))
        if any(best[1]):out[pose][str(i)]=best[1]
        print(pose,'station',i,'before',first,'after',best,len(records),flush=True)
assert not (src/'openings.json').exists()
(src/'openings.json').write_text(json.dumps(out,indent=2)+'\n')
(root/'predictions.json').write_text(json.dumps(tracked,indent=2)+'\n')

