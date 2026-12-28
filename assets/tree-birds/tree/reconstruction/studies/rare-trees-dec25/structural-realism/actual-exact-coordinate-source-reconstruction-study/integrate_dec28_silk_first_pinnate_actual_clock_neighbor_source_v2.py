"""Distinct V2 first true leaf fold source integration; native identity held.

Prior V1 held f2: inherited V4 compact pitch and V3 local rising pitch
were applied together, turning tiny new growth inward. V2 subtracts only
the duplicate local pitch during V3 existing early opening fraction
(q<.30), retaining original actor Euler/scale/gates and donor clock.
Local correction reaches zero continuously before original full opening.
Legacy neighboring leaf geometry is regenerated from exact historical source
with explicitly non-native float32 vector adapter, not claimed old mesh bytes.
All old actor keys and source vertices retained, no clocks rewritten.
"""
from pathlib import Path
import ast,json,math,random,sys
from math import sin,cos,pi,sqrt,atan2,exp
import numpy as np
from scipy.spatial.transform import Rotation
from derive_dec28_silk_actual_070_cambial_fan_reseat_v1 import load_inputs,split,candidate,faces2tris,need,sha,D,R,unit,hits,sample
from verify_dec28_silk_first_pinnate_original_clock_source_support_v1 import smooth,ramp,window
from derive_silk_epigeal_juvenile_donor_reconstruction_dec28_v3 import build_epigeal_candidate
class V(np.ndarray):
    """Explicit float32 source adapter; not Blender mathutils byte witness."""
    def __new__(cls,x):return np.asarray(x,dtype='f4').view(cls)
    @property
    def x(self):return float(self[0])
    @property
    def y(self):return float(self[1])
    @property
    def z(self):return float(self[2])
    @property
    def length(self):return float(np.linalg.norm(self))
    def normalized(self):return V(self/self.length)
    def cross(self,y):return V(np.cross(self,y))
class Q0:
    def __init__(self,axis,theta):assert theta==0.
    def __matmul__(self,x):return x
def legacy_donor(src,spec,variant,traits):
    source=ast.parse(src.read_bytes());nodes=[x for x in source.body if isinstance(x,(ast.ClassDef,ast.FunctionDef))and x.name in ('G','leaf_shape')]
    assert [x.name for x in nodes]==['G','leaf_shape']
    # Never execute old Blender author, only exact pure G/leaf_shape defs.
    ns=dict(V=V,Z=V((0,0,1)),Q=spec,H=spec['habit'],A=True,W=2*pi,Quaternion=Q0,sin=sin,cos=cos,pi=pi,random=random)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(src),'exec'),ns)
    g,r=ns['leaf_shape'](variant,True,0)
    assert r==traits[variant],(r,traits[variant]);v=np.asarray(g.p,dtype='f4')
    # V3 geometry correction: same donor and daylit shape, unchanged topology.
    sy=min(1.10,.27/max(.001,float(v[:,1].max())));v[:,0]*=1.10;v[:,1]*=sy
    return v.astype('f8'),[list(x)for x in g.f],r
def clocks(A,K,actor):
    seed=A['seed'];F=np.asarray(A['physical_pose_frames'],dtype='f8');ordinal=int(actor['name'][5:9]);first=actor['first'];station=actor['station']
    ageframes=[1,48,108,175,245,315,380,451,840];agevals=[.032,.077,.147,.245,.431,.632,.867,1.,1.]
    def elong(f):return min(1.,max(0.,float(np.interp(f,ageframes,agevals))/.46))**.79
    assert next(f for f in range(1,480)if elong(f)>station-.009)==first
    phase=random.Random(seed).uniform(0,2*pi);r=random.Random(seed*23+ordinal*197);phi=r.uniform(-.75,.75);r.uniform(-.28,.27);factor=r.uniform(.74,1.19);orient=ordinal*2.39+r.uniform(-.14,.14);variant=r.randrange(2)
    old=[];rot=[]
    for f in F:
        vis=.005+.995*ramp(f,first-2,first+31)
        if f>=452:vis*=1-.999*window(f,637.+r.random()*12,673.+r.random()*14,752.,791.+r.random()*14)
        vis*=1-.999*ramp(f,261,335)
        old.append(factor*vis)
        hinge=sin(.138*f+phase+ordinal*.071)
        rot.append((.11+.21*sin(phi)+.072*sin(.162*f+phi),.23*sin(phi*2.7)+.072*hinge,orient+.033*sin(.127*f+ordinal*.181)))
    old=np.asarray(old,dtype='f4');rot=np.asarray(rot,dtype='f4').astype('f8')
    if first<=55:
        for i,f in enumerate(F):
            if first+2<=f<=102 and elong(f)>=station-.009:old[i]=max(old[i],min(.95,.32+.55*ramp(f,first,first+20)))
    sc=K['organ_scales']('leaf',True,F,np.repeat(old[:,None],3,axis=1),np.ones(len(F),dtype=bool),first,ordinal).astype('f4')
    if first<75:
        growth=K['ramp'](F,first-1,first+30);fade=1-K['ramp'](F,110,175);sign=-1 if ordinal%2 else 1
        rot[:,0]+=fade*(.31*(1-growth)+.12)*sign;rot[:,1]+=fade*.15*(1-growth)*sin(ordinal*1.618)
    rot=rot.astype('f4');live=np.max(sc,axis=1)>0;on=live|np.r_[live[1:],False]
    gates=[(int(F[0]),not bool(on[0]))]+[(int(F[i]),not bool(on[i]))for i in range(1,len(F))if on[i]!=on[i-1]]
    return F,sc,rot,gates,variant
def at(F,x,f):return np.array([np.interp(f,F,x[:,i])for i in range(3)])
def world_neighbor(actor,clock,mesh,raw,d,f,g,plane):
    F,sc,rot,gates,variant=clock;scale=at(F,sc,f);ang=at(F,rot,f)
    if not max(scale)>0 or next(v for t,v in reversed(gates)if t<=f):return None
    j=min(11,int(actor['station']*12));u=actor['station']*12-j
    # Original V4 action station at native action keys, float32 write then
    # linear interpolation, not a new re-seat for the neighbors.
    centers=np.asarray([sample(d,raw,fr).astype('f4').mean(1)for fr in F],dtype='f8')
    loc=((1-u)*centers[:,j]+u*centers[:,j+1]).astype('f4');pos=at(F,loc,f)
    p=(mesh[0]*scale)@Rotation.from_euler('xyz',ang).as_matrix().T+pos
    p[:,2]=np.where(p[:,2]>plane,plane+(p[:,2]-plane)*g,p[:,2]);return p
def pairs(A,B,K):
    alo=A.min(1);ahi=A.max(1);blo=B.min(1);bhi=B.max(1);tol=K['TOL']
    # Small local AABB selection before chunked triangle checks.
    if not len(A)or not len(B):return 0,np.empty((0,2),dtype='i4')
    ai=np.flatnonzero(np.all((ahi>=blo.min(0)-tol)&(alo<=bhi.max(0)+tol),axis=1))
    bi=np.flatnonzero(np.all((bhi>=alo.min(0)-tol)&(blo<=ahi.max(0)+tol),axis=1))
    n=0;found=[]
    for z in range(0,len(ai),192):
        ix=ai[z:z+192];i,j=np.nonzero(np.all((alo[ix,None]<=bhi[bi][None]+tol)&(ahi[ix,None]>=blo[bi][None]-tol),axis=2));i=ix[i];j=bi[j];n+=len(i)
        h=K['sat'](A[i],B[j]);found.extend(zip(i[h],j[h]))
    return n,np.asarray(found,dtype='i4').reshape(-1,2)
def main(out):
    assert not out.exists()
    src=need(R/'author_native_tree.py','7fa6aea85a77d03c1e3a31a2ee1fb62489fa7381c3a58ddd4e65281a4c747837')
    specp=need(R/'persian-silk-tree/specimen.json','33ab9d24ab8fcbfc092c5dd90f73427e82f6cca03d02cd85b7dd24c75d473b67')
    ap=need(R/'persian-silk-tree/v4-structural-clean-native-source/persian-silk-tree-native-v4-living-junctions.author.json','0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe')
    kern=need(D.parent/'persian-jacaranda-reviewed-v4-v3/living_structural_axes.py','3912406d2b2e5060c4e4bcabcfcb1d62c250b9c3e0981550eadf49f021a8c2c4')
    prior=need(D/'DEC28-SILK-FIRST-PINNATE-ACTUAL-CLOCK-NEIGHBOR-SOURCE-v1.json','63a86ef13cb83a2663eb24d7bac012ca3608d011e685aef9c92a7605d6eaa737')
    cp=need(D/'DEC28-SILK-FIRST-PINNATE-ORIGINAL-CLOCK-SOURCE-SUPPORT-v1.json','d4415c6a835b61e56a72bb1df38d074356051fed72acb4c9b0ca8659c89e482a')
    rp=need(R/'structural-realism/persian-jacaranda-reviewed-v4-v3/persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz','2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a')
    K={};exec(compile(kern.read_bytes(),kern.name,'exec'),K);collision={};cpath=need(D.parent/'native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py','17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8');exec(compile(cpath.read_bytes(),cpath.name,'exec'),collision)
    A=json.loads(ap.read_bytes());spec=json.loads(specp.read_bytes());C=json.loads(cp.read_bytes());actors=[a for a in A['leaf_anchor_witnesses']if a['axis']==0][:4];cl=[clocks(A,K,x)for x in actors]
    assert cl[0][1].tolist()==[a['scale_xyz']for a in C['source_replayed_keyframes']]and cl[0][2].tolist()==[a['rotation_xyz_rad']for a in C['source_replayed_keyframes']]
    meshes={v:legacy_donor(src,spec,v,A['real_leaf_traits'])for v in {x[4]for x in cl[1:]}}
    with np.load(rp,allow_pickle=False)as z:d=z['axis_0000_dates'];raw=z['axis_0000_rings']
    E=load_inputs();Fs,edges,_=split(E.F,len(E.V[0]));fan=[faces2tris(Fs,i)for i in (0,1)];rows=[]
    oldF,oldscale,oldrot,gate,_=cl[0];peak=float(oldscale[:,1].max())
    for f in (1.,1.5,2.,2.5,3.,4.,5.,6.,8.,10.,12.,15.,22.,43.5,115.,221.):
        _,host,c,ax,g,fade,alpha=candidate(E,f,edges);plane=E.field['actual_fixed_initial_original_ground_plane_m']
        sc=at(oldF,oldscale,f);rt=at(oldF,oldrot,f);q=min(1.,float(sc[1])/peak)
        if not q>0 or next(v for t,v in reversed(gate)if t<=f):
            rows.append(dict(frame=f,source_original_zero_size=True,source_original_clock_q=q));continue
        # Normalize internal geometry size to avoid applying the original
        # actor growth twice; retain the donor opening q from that same clock.
        M=build_epigeal_candidate('first_pinnate',q);v=np.asarray(M.vertices,dtype='f8')/smooth(q);t=np.asarray(M.triangles,dtype='i4')
        local_hinge=-float(rt[0])*(1.-smooth(min(q/.30,1.)))
        v=v@Rotation.from_euler('x',local_hinge).as_matrix().T
        P=(v*sc)@Rotation.from_euler('xyz',rt).as_matrix().T;P[:,2]*=g
        root=M.groups[0];assert root[0]=='petiole'
        # Actual petiole distal ring center gives the physical projected
        # direction while preserving source rotation and anisotropic scale.
        a=P[root[1]+18];b=P[root[1]+19];dr=unit(b-a);radial=unit(dr-ax*(dr@ax))
        radius=.00072*float(max(sc));rayrows=[]
        for ft in fan:
            tri=host[ft];dd=(tri-c)@ax;tri=tri[(dd.min(1)<=1e-10)&(dd.max(1)>=-1e-10)]
            rr=hits(tri,c,radial);rayrows.append(rr)
        assert all(len(x)%2 for x in rayrows)
        exit=min(x[0]for x in rayrows);assert exit>1.8*radius
        pivot=c+radial*(exit-.72*radius);P+=pivot
        # All host contact outside the original finite petiole component
        # is held, no other root/lamina contacts ignored.
        hostrow=[]
        for k,ft in enumerate(fan):
            count,h=pairs(P[t],host[ft],collision)
            allowed=h[(h[:,0]>=root[3])&(h[:,0]<root[4])] if len(h)else h
            held=h[~((h[:,0]>=root[3])&(h[:,0]<root[4]))]if len(h)else h
            hostrow.append(dict(fan=k,narrow_pairs=count,finite_petiole_contact_pairs=len(allowed),distal_contact_pairs=len(held),distal_witnesses=held[:5].tolist()))
        nbr=[]
        for actor,clock in zip(actors[1:],cl[1:]):
            mesh=meshes[clock[4]];p=world_neighbor(actor,clock,mesh,raw,d,f,g,plane)
            if p is None:nbr.append(dict(actor=actor['name'],source_original_inactive=True));continue
            tests=[]
            for k in (0,1):
                ft=faces2tris(mesh[1],k);n,h=pairs(P[t],p[ft],collision)
                tests.append(dict(fan=k,narrow_pairs=n,contact_pairs=len(h),witnesses=h[:5].tolist()))
            nbr.append(dict(actor=actor['name'],source_station=actor['station'],original_variant=clock[4],source_neighbor_donor_vertices=len(mesh[0]),tests=tests))
        rows.append(dict(frame=f,source_original_clock_q=q,source_original_scale_xyz=sc.tolist(),source_original_euler_rad=rt.tolist(),actual_local_duplicate_pitch_relief_rad=local_hinge,source_actual_donor_vertices=len(P),candidate_actual_socket_m=pivot.tolist(),candidate_finite_radius_m=radius,actual_host_radial_exit_m=exit,host=hostrow,neighbors=nbr))
        print(f,[x['distal_contact_pairs']for x in hostrow],[(a['actor'],[x['contact_pairs']for x in a.get('tests',[])])for a in nbr],flush=True)
    held=[r['frame']for r in rows if any(x['distal_contact_pairs']for x in r.get('host',[]))or any(t['contact_pairs']for n in r.get('neighbors',[])for t in n.get('tests',[]))]
    out.write_text(json.dumps(dict(scope='Distinct V2 local duplicate early pitch relief, original clock, yaw, Euler action, anisotropic scale and corrected actual .070 host unchanged. Original neighboring leaf shapes from exact author source through float32 non-native adapter, scalar traits verified; old native byte identity unavailable. Sixteen dates with dense early opening, only existing immediate leaf neighbors0001–0003, two host/neighbor triangulations. Any contact outside finite petiole host seat or with a neighbor held. No real actor edits, cotyledon, native or full-life claim.',input_hashes={str(x.relative_to(R)):sha(x)for x in(src,specp,ap,kern,cp,rp,cpath,prior)},actual_original_actor=actors[0],source_legacy_morphologies={str(k):v[2]for k,v in meshes.items()},source_sampled_contact_held_frames=held,source_sampled_contact_pass=not held,rows=rows),indent=2)+'\n')
    print(sha(out),held)
if __name__=='__main__':main(Path(sys.argv[1]))
