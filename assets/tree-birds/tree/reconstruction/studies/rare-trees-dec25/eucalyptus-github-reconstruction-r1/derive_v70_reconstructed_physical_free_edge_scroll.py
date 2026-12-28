"""Fresh physical source candidate after previous temporary V69 loss.

Use only verified V61 + V631 actual source data. Roll the existing torn
paper's detached outer band around its actual attached-side tangent. The
same mid-surface transform is applied to both paired thickness vertices;
no new sheet, no new clock, no new topology, no camera-driven geometry.
This generator deliberately does NOT certify host clearance, other paper
clearance, all-age/weather support, or native optics. Its output may not
be installed until those independent checks pass.

The original V61/V631 bytes are not modified. A return to zero roll is
identity on the original raised sheet, not an artificial flat state.
"""
from pathlib import Path
import argparse, hashlib, json, math
import numpy as np

N,W=17,7; M=N*W

def sha(data): return hashlib.sha256(data).hexdigest()
def enc(obj): return (json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):
    n=np.linalg.norm(v,axis=-1,keepdims=True)
    assert np.all(n>1e-12)
    return v/n
def smooth(x):
    x=np.clip(x,0.,1.)
    return x*x*(3.-2.*x)

def arc(start,T,N,s,total,angle):
    """T and N are orthonormal; arclength s retained exactly on circle."""
    if angle<=1e-12:return start+T*s,N
    theta=float(s/total*angle); r=total/angle
    return start+T*(r*math.sin(theta))+N*(r*(1.-math.cos(theta))),N*math.cos(theta)-T*math.sin(theta)

def row_frame(mid,normal,j,k,side):
    # Linear interpolate actual adjacent original stem-age paper rows.
    j0=min(int(j),N-2); w=j-j0
    points=(1-w)*mid[j0]+w*mid[j0+1]
    normals=(1-w)*normal[j0]+w*normal[j0+1]
    # Start at the existing proximal lip-band grid point, not an invented
    # host point or new branch/actor. Integer start leaves attached half exact.
    anchor=4 if side>0 else 2
    cols=list(range(anchor,W)) if side>0 else list(range(anchor,-1,-1))
    Q=points[cols]
    seg=np.linalg.norm(np.diff(Q,axis=0),axis=1)
    assert np.all(seg>1e-9)
    A=Q[0]; T=unit(Q[1]-A); n=normals[anchor]; n=unit(n-T*np.dot(n,T))
    d=(k-anchor)*side
    if d<=1e-9:return None
    t=min(d,len(seg)); i=min(int(t),len(seg)-1); s=float(seg[:i].sum()+(t-i)*seg[i])
    total=float(seg.sum())
    return A,T,n,s,total,Q

def candidate(old,refined):
    i=np.asarray(refined['actual_original_source_indices'],'i4')
    w=np.asarray(refined['actual_convex_source_weights'],'f8')
    p=np.asarray(refined['actual_preview_lift_refined'],'f8')
    f=np.asarray([x for x in refined['actual_refined_closed_faces'] if len(x)==3],'i4')
    n=len(p)//2
    assert len(i)==len(w)==len(p)==2*n and np.array_equal(i[n:]-M,i[:n])
    assert np.array_equal(w[:n],w[n:]) and np.all(w>=0) and np.allclose(w.sum(1),1,atol=1e-12,rtol=0)
    v=np.asarray(old['actual_preview_lifted'],'f8')
    full=np.asarray(old['actual_preview_full'],'f8')
    assert np.max(np.linalg.norm(np.einsum('ijk,ij->ik',v[i],w)-p,axis=1))<1e-10
    mid=(v[:M]+v[M:])*.5; norm=unit(v[M:]-v[:M]); old_mid=(p[:n]+p[n:])*.5
    thickness=np.linalg.norm(p[n:]-p[:n],axis=1); old_normal=unit(p[n:]-p[:n])
    chart=np.column_stack((i[:n]//W,i[:n]%W))
    j=np.einsum('ij,ij->i',i[:n]//W,w[:n]); k=np.einsum('ij,ij->i',i[:n]%W,w[:n])
    side=1 if int(old['patch_id'])%2 else -1
    # The actual V61 lift budget governs available roll height, using
    # physical old full-to-lift displacement rather than decorative RNG.
    lift=np.linalg.norm(v[:M]-full[:M],axis=1).reshape(N,W)
    mid=mid.reshape(N,W,3); norm=norm.reshape(N,W,3)
    out=p.copy(); angle_rows=[]; active=[]
    for m,(aj,ak) in enumerate(zip(j,k)):
        frame=row_frame(mid,norm,float(aj),float(ak),side)
        if frame is None:continue
        A,T,Nr,s,total,Q=frame
        q=min(int(aj),N-2); u=aj-q; l=(1-u)*lift[q]+u*lift[q+1]
        budget=float(max(l)-l[4 if side>0 else 2])
        # A full 180deg roll rises 2*length/pi. Short free margins
        # need less roll; do not force the same silhouette across sheets.
        if total<.0015 or budget<.0012:continue
        target=min(math.pi,2.0*budget/total)
        # Monotone angular capacity increases only within the archived
        # physical lift range. Keep attachment's axial endpoints exact.
        gate=float(smooth(aj/2.5)*smooth((N-1-aj)/2.5))
        angle=gate*target
        if angle<.10:continue
        new_mid,new_n=arc(A,T,Nr,s,total,angle)
        # Preserve actual longitudinal residual arising from non-planar
        # paper and irregular torn rim. Old normal residual is already
        # represented by true source arclength; don't duplicate lift.
        d=old_mid[m]-A
        residual=d-T*np.dot(d,T)-Nr*np.dot(d,Nr)
        new_mid+=residual
        # Smoothly turn from actual lifted baseline, avoiding a crease
        # at the attached boundary and between axial growth rows.
        blend=float(smooth(min(1.,s/max(total*.28,1e-9)))*smooth(angle/.65))
        if blend<=1e-12:continue
        new_mid=old_mid[m]+blend*(new_mid-old_mid[m])
        new_n=unit((1.-blend)*old_normal[m]+blend*new_n)
        out[m]=new_mid-new_n*(thickness[m]/2.)
        out[m+n]=new_mid+new_n*(thickness[m]/2.)
        angle_rows.append(angle);active.append(m)
    if not active:return None,{'patch_id':old['patch_id'],'status':'adherent_or_insufficient_physical_lift'}
    assert np.array_equal(p[[m for m in range(n) if m not in set(active)]],out[[m for m in range(n) if m not in set(active)]])
    # Actual paired thickness remains exact; no old faces or timestamps
    # change. Surface orientation is evaluated relative to the local
    # rotated top-bottom vector, not world normal (a curl will reverse
    # the world-facing normal at its edge). Any mismatch is held.
    err=float(np.max(np.abs(np.linalg.norm(out[n:]-out[:n],axis=1)-thickness)))
    assert err<1e-11
    face_dots=[]; area_ratio=[]; flips=0
    for tri in f:
        a,b,c=tri
        if np.any(tri>=n): continue
        old_c=np.cross(p[b]-p[a],p[c]-p[a])
        new_c=np.cross(out[b]-out[a],out[c]-out[a])
        orig_pair=np.mean(p[tri+n]-p[tri],axis=0)
        next_pair=np.mean(out[tri+n]-out[tri],axis=0)
        if min(np.linalg.norm(old_c),np.linalg.norm(new_c),np.linalg.norm(next_pair))<1e-14:flips+=1;continue
        before=float(np.dot(unit(old_c),unit(orig_pair)));after=float(np.dot(unit(new_c),unit(next_pair)))
        face_dots.append(abs(after)); area_ratio.append(float(np.linalg.norm(new_c)/np.linalg.norm(old_c)))
        if before*after<=0 or abs(after)<.12 or area_ratio[-1]<.15:flips+=1
    assert face_dots
    # Also reject substantial stretching: this source is thin physical
    # bark, not rubber. This is a local surface plausibility diagnostic;
    # it is intentionally not claimed as a sufficient host contact proof.
    active=set(active); lengths=[]
    for tri in f:
        if np.any(tri>=n):continue
        for a,b in zip(tri,np.roll(tri,-1)):
            if a not in active and b not in active:continue
            l0=np.linalg.norm(p[a]-p[b]);l1=np.linalg.norm(out[a]-out[b])
            if l0>1e-8:lengths.append(float(l1/l0))
    violations=sum(not .65<=x<=1.35 for x in lengths)
    receipt={'patch_id':old['patch_id'],'status':'held_local_geometry' if flips or violations else 'local_geometry_candidate_only',
             'physical_roll_max_deg':float(math.degrees(max(angle_rows))),'changed_pairs':len(active),'thickness_error_m':err,
             'paired_orientation_failures':int(flips),'min_projected_pair_dot':min(face_dots),
             'min_triangle_area_ratio':min(area_ratio),'max_triangle_area_ratio':max(area_ratio),
             'edge_length_ratio_min':min(lengths),'edge_length_ratio_max':max(lengths),'edge_length_violations':int(violations),
             'max_source_vertex_displacement_m':float(np.max(np.linalg.norm(out-p,axis=1)))}
    if flips or violations:return None,receipt
    result={'patch_id':old['patch_id'],'actual_original_phase':refined['actual_original_phase'],
            'actual_original_intervals':refined['actual_original_intervals'],'actual_refined_closed_faces':refined['actual_refined_closed_faces'],
            'actual_face_roles':refined['actual_face_roles'],'actual_preview_lift_refined_candidate':out.tolist()}
    return result,receipt

def main(src,ref,out):
    assert not out.exists()
    a=(src/'new-host-bound-cortical-shell-source.json').read_bytes()
    b=(ref/'actual-refined-real-shell-source.json').read_bytes()
    s=json.loads((src/'source-proof.json').read_bytes()); r=json.loads((ref/'source-proof.json').read_bytes())
    assert sha(a)==s['actual_geometry_source_sha256']==r['actual_parent_source_sha256']
    assert sha(b)==r['actual_refined_source_sha256']
    x,y=json.loads(a),json.loads(b);assert len(x)==len(y)==45
    accepted=[];detail=[]
    for old,cut in zip(x,y):
        assert old['patch_id']==cut['patch_id'];q,readback=candidate(old,cut);detail.append(readback)
        if q is not None:accepted.append(q)
    out.mkdir(mode=0o700);data=enc(accepted)
    (out/'existing-paper-current-lift-roll-candidate.json').write_bytes(data)
    proof={'scope':'Fresh V70 local actual existing-sheet geometric candidate only; no historical V69 recovery, no contact/swept/native/optical acceptance.',
           'actual_v61_source_sha256':sha(a),'actual_v631_source_sha256':sha(b),'candidate_payload_sha256':sha(data),
           'actual_original_actor_count':45,'actual_candidate_count':len(accepted),'actual_held_count':45-len(accepted),
           'native_eligible':False,'future_required':['actual host both-diagonal contact','self and other actual visible paper','continuous age/weather/wind clearance','actual native reopen and optics'],
           'actual_local_geometry_results':detail}
    (out/'source-proof.json').write_bytes(enc(proof))
    print(json.dumps({k:v for k,v in proof.items() if k!='actual_local_geometry_results'},sort_keys=True))
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ('src','ref','out'):parser.add_argument(key,type=Path)
    a=parser.parse_args();main(a.src,a.ref,a.out)
