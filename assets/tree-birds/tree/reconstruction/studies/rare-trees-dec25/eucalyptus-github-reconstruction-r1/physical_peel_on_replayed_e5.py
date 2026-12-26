"""Rebuild visible irregular *rolled paper bark* on the regenerated E5 source.
Do not require or impersonate unavailable historical E8/E9 native assets.
The original 48 exact E5 phase clocks, attached roots/full/thin skin, polygon
indices, old donor and source atlas bytes remain unchanged. Only a new curl
pose is proposed on actual source skin; physical grade and source clearance
strictly hold a sheet if this proposal makes it unsafe. No native/art claim.
"""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree

N,W=41,11
M=N*W

def H(x):return hashlib.sha256(x).hexdigest()
def js(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-12)
def smooth(a):a=np.clip(a,0,1);return a*a*(3-2*a)

def exact_host_faces(B):
    # Original continuously shared actual bole surface; E5 old paper sheets
    # explicitly sit above root join ring3. Check *actual triangles*, not
    # an invented analytic cylinder. Both quad diagonals are included.
    F=[]
    for fc in B['faces']:
        if len(fc)!=4 or max(fc)>=len(B['rings'])*64:continue
        a,b,c,d=fc;F.extend(((a,b,c),(a,c,d),(a,b,d),(b,c,d)))
    T=np.array(B['root_full'],dtype=np.float64)[np.array(F,dtype=np.int32)]
    center=T.mean(1); normals=unit(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]));tree=cKDTree(center)
    return T,normals,tree

def signs(points,T,normal,tree):
    """Conservative triangle interpolation witness over 24 nearest surface
    centroids. Only witnesses actually projection-covered by a face count.
    No nearest-vertex/analytic-cylinder claim; this is pure mature rest skin.
    """
    p=np.asarray(points,dtype=np.float64);_,ix=tree.query(p,k=24);a=T[ix,0];b=T[ix,1];c=T[ix,2];n=normal[ix]
    delta=p[:,None,:]-a;h=np.sum(delta*n,axis=-1);g=delta-h[:,:,None]*n
    u=b-a;v=c-a;uu=np.sum(u*u,axis=-1);uv=np.sum(u*v,axis=-1);vv=np.sum(v*v,axis=-1);gu=np.sum(g*u,axis=-1);gv=np.sum(g*v,axis=-1);den=uu*vv-uv*uv
    x=(vv*gu-uv*gv)/np.maximum(1e-18,den);y=(uu*gv-uv*gu)/np.maximum(1e-18,den)
    ok=(x>=-1e-8)&(y>=-1e-8)&(x+y<=1.+1e-8)&(den>1e-18)
    dist=np.where(ok,np.abs(h),np.inf);j=np.argmin(dist,axis=1);valid=np.isfinite(dist[np.arange(len(p)),j]);signed=h[np.arange(len(p)),j]
    return signed,valid

def position(row,theta,sgn,scale):
    # Preserve all attached material points. Generate a genuine arc-length
    # neutral paper roll at each actual cross section of old outer source.
    # Fold a narrow free margin outward around true longitudinal axis, not
    # a random normal displacement or tapered leaf-shaped extrusion.
    full=np.asarray(row['full'],dtype=np.float64).reshape(2,N,W,3)
    original=np.asarray(row['curl'],dtype=np.float64).reshape(2,N,W,3)
    lip=np.asarray(row['lip'],dtype=np.float64).reshape(2,N,W)
    F=full[:, :, ::sgn, :];C=original[:,:,::sgn,:];L=lip[:,:,::sgn]
    mids=F.mean(0);R=C.copy();hinge=6
    tangent=np.empty((N,3));tangent[1:-1]=mids[2:,hinge]-mids[:-2,hinge];tangent[0]=mids[1,hinge]-mids[0,hinge];tangent[-1]=mids[-1,hinge]-mids[-2,hinge];tangent=unit(tangent)
    # Some old E5 sheets have the actual live free edge at the reversed
    # side; determine from original material-distance field, not index ID.
    assert float(np.mean(L[:,:,hinge+1:]))>float(np.mean(L[:,:,:hinge]))
    for j in range(N):
        q=j/(N-1);base=C[:,j,hinge];n0=unit(base[1]-base[0]);outer=mids[j];H0=outer[hinge];direction=unit(outer[-1]-H0);direction=unit(direction-tangent[j]*float(direction@tangent[j]));normal=unit(n0-tangent[j]*float(n0@tangent[j])-direction*float(n0@direction))
        # Smooth biologically uneven tear length with actual living old lip.
        # Taper angle to zero at ends; retain old attached substrate.
        lift=theta*scale*(float(smooth((q-.06)/.22))*float(smooth((.97-q)/.21)))*(.82+.18*math.sin(12*q+row['patch_id']+.6))
        lengths=np.linalg.norm(np.diff(outer[hinge:],axis=0),axis=1);length=float(lengths.sum())
        if length<.001 or lift<1e-4:continue
        # Curl neutral centerline arc, cap opening to modest papery free
        # edges; arc orientation preserves exact source centerline measure.
        lift=min(lift,length/.006);radius=length/lift;steps=np.r_[0.,np.cumsum(lengths)]
        mid=base.mean(0);thick=float(np.linalg.norm(base[1]-base[0]))
        for k,d in enumerate(steps[1:],hinge+1):
            a=d/radius;curve=direction*radius*math.sin(a)+normal*radius*(1-math.cos(a));nr=normal*math.cos(a)-direction*math.sin(a)
            target=mid+curve;keep=float(smooth((q-.04)/.15))*float(smooth((.98-q)/.15))
            R[:,j,k]=C[:,j,k]*(1-keep)+np.stack((target-.5*thick*nr,target+.5*thick*nr))*keep
    out=R[:,:,::sgn,:].reshape(2*M,3);return out

def metrics(A,B,T,n,tree):
    # Interior vertices + actual face edge midpoints and triangle barycenter
    # samples, against both genuine host triangle diagonals. Original E5
    # source is compared on exact triangle set and used as baseline for
    # preserving inherited close contact, not blanket claim all is safe.
    f=[]
    for r in B['faces']:
        if len(r)==4:
            a,b,c,d=r;f.extend(((a,b,c),(a,c,d),(a,b,d),(b,c,d)))
    f=np.array(f,dtype=np.int32);z=A[f];p=np.concatenate((A,z.mean(1),.5*(z[:,0]+z[:,1]),.5*(z[:,1]+z[:,2]),.5*(z[:,2]+z[:,0])),axis=0)
    h,valid=signs(p,T,n,tree);m=h[valid];return dict(projected_witness_count=int(valid.sum()),all_witnesses=len(p),min_signed_host_clearance_m=float(m.min()),penetration_count=int(np.sum(m<-.0008)),min_double_layer_thickness_m=float(np.min(np.linalg.norm(A[M:]-A[:M],axis=1))),max_layer_thickness_m=float(np.max(np.linalg.norm(A[M:]-A[:M],axis=1))))

def derive(src,out):
    assert not out.exists();p=Path(src);proof=json.loads((p/'replay-proof.json').read_bytes());raw=(p/'source-expectations.json').read_bytes();assert H(raw)==proof['actual_cache_sha256'];z=json.loads(raw);B=z['blueprint'];T,n,tr=exact_host_faces(B);accepted=[];held=[];poses=[]
    for row in B['ribbons']:
        O=np.array(row['curl'],dtype=np.float64);F=np.array(row['full'],dtype=np.float64);assert O.shape==(2*M,3);lip=np.array(row['lip']).reshape(2,N,W);sign=1 if lip[:,:,-1].mean()>lip[:,:,0].mean() else -1
        base=metrics(O,row,T,n,tr);winner=None
        # Restrict to physically substantial but small rolled paper geometry,
        # independent of local original color clocks and fixed sheet ID.
        for strength in (1.,.83,.66,.48):
            A=position(row,1.92+(.43*math.sin(row['patch_id']*1.79)),sign,strength)
            assert np.array_equal(A.reshape(2,N,W,3)[:,:,::sign,:][:,:,:7],O.reshape(2,N,W,3)[:,:,::sign,:][:,:,:7])
            cur=metrics(A,row,T,n,tr);diff=float(np.max(np.linalg.norm(A-O,axis=1)))
            if cur['projected_witness_count']<base['projected_witness_count']*.975 or cur['penetration_count']>base['penetration_count'] or cur['min_signed_host_clearance_m']<base['min_signed_host_clearance_m']-.00025 or cur['min_double_layer_thickness_m']<.00019 or cur['max_layer_thickness_m']>.0013 or diff<.007:continue
            winner=(A,cur,diff,strength);break
        if winner is None:
            held.append(dict(patch_id=row['patch_id'],old_clearance=base));poses.append(O.astype('<f4'));continue
        A,cur,diff,strength=winner;poses.append(A.astype('<f4'));accepted.append(dict(patch_id=row['patch_id'],old_clearance=base,new_clearance=cur,actual_max_native_source_candidate_displacement_m=diff,angle_scale=strength))
    assert len(poses)==48 and len(accepted)+len(held)==48
    out.mkdir(mode=0o700);cache=np.stack(poses).astype('<f4').tobytes();(out/'new-curl-pose.f32').write_bytes(cache)
    q=dict(scope='New source-only mature rest host clearance on regenerated E5; physical rolled curl target only, full developmental Hook/native verification remains required; prior exact original 48 layer IDs and phases unchanged.',source_replay_sha256=H((p/'replay-proof.json').read_bytes()),source_cache_sha256=H(raw),accepted=accepted,held=held,source_actual_sheet_count=48,source_actual_selected_count=len(accepted),source_actual_retained_original_count=len(held),actual_new_pose_bytes=len(cache),actual_new_pose_sha256=H(cache),original_thin_full_skin_faces_and_clocks_unchanged=True,no_native_claim=True)
    (out/'source-proof.json').write_bytes(js(q));print(json.dumps({k:v for k,v in q.items()if k not in ('accepted','held')},indent=2),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('source_cache',type=Path);a.add_argument('out',type=Path);v=a.parse_args();derive(v.source_cache,v.out)
