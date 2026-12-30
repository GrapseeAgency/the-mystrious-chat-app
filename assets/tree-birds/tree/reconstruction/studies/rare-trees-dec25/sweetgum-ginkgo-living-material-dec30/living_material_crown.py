"""Additive living material-frame source for exact recovered Sweetgum V4/Ginkgo V5.

The original cambial engine, axis IDs, leaf/reproductive roster, donor type,
weight, birth and annual phase are immutable. The old global Euler angle is
used once as a source preference, not as the attachment frame. Current bark
vertices on the same literal source ring establish a dynamic outward axis;
longitudinal references on the same twig transport the orientation as it grows.
Ground seats are solved from complete original leaf geometry and the existing
analytic terrain. No native import, no previous local binary claim.
"""
import math, hashlib, json
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parent.parent
SOURCE_DIR={"sweetgum":"american-sweetgum-v4-cambial-crown","ginkgo":"autumn-gold-ginkgo-v5-cambial-crown"}
KEYAGES=(0.,.038,.083,.13,.18,.236,.29,.345,.404,.46,.516,.576,.635,.691,.748,.807,.86,.906,.955,1.)

def norm(x):
    a=np.asarray(x,dtype=np.float64);n=np.linalg.norm(a,axis=-1,keepdims=True)
    return np.divide(a,n,out=np.zeros_like(a),where=n>1.e-14)

def field_digest(a,dtype='<f8'):
    return hashlib.sha256(np.ascontiguousarray(a,dtype=dtype).tobytes()).hexdigest()

def source_hashes(kind):
    d=ROOT/SOURCE_DIR[kind]
    return {n:hashlib.sha256((d/n).read_bytes()).hexdigest() for n in ('botanical_geometry.py','botanical_presets.py','cambial_geometry.py','botanical_nodes.py','author_rare_tree.py')}

def source_direction(roll_tilt_spin):
    """Exact old XYZ native Euler direction of the original +Y petiole."""
    x,y,z=roll_tilt_spin.T
    return np.stack((np.cos(z)*np.sin(y)*np.sin(x)-np.sin(z)*np.cos(x),
                     np.sin(z)*np.sin(y)*np.sin(x)+np.cos(z)*np.cos(x),
                     np.cos(y)*np.sin(x)),axis=1)

def _ring_addresses(p,b,k,j):
    # nearest actual surviving ring vertices on the same source axis, no invented anchors
    ids=p._dense[p.offset[b.id]+k*b.sides:p.offset[b.id]+(k+1)*b.sides]
    good=np.flatnonzero(ids>=0)
    if not len(good):return ()
    ang=np.abs(((good-j+b.sides/2)%b.sides)-b.sides/2)
    return tuple((int(g),int(ids[g]),float(a)) for g,a in zip(good,ang))

def _support(p,host,branch):
    b=p.axes[branch];raw=int(p._keep[host]);k,j=divmod(raw-p.offset[branch],b.sides)
    assert 0<=k<b.rings and 0<=j<b.sides
    row=[r for r in _ring_addresses(p,b,k,j) if r[1]!=host]
    if not row:raise RuntimeError(f'No actual radial reference {branch}/{k}/{j}')
    # Two vertices nearest the true opposite source direction. When only one
    # survives the exact same ref is used twice and scope remains explicit.
    row=sorted(row,key=lambda r:(-r[2],r[0]));o0=row[0][1];o1=row[min(1,len(row)-1)][1]
    # Prefer immediately adjacent surviving material stations and original side.
    def at(ks):
        for kk in ks:
            pool=_ring_addresses(p,b,kk,j)
            if pool:return min(pool,key=lambda r:(r[2],r[0]))[1]
        return host
    a0=at(range(k-1,-1,-1));a1=at(range(k+1,b.rings))
    if a0==a1:raise RuntimeError(f'No distinct actual axial reference {branch}/{k}/{j}')
    return o0,o1,a0,a1

def actual_frame(wood,hosts,refs):
    seat=wood[hosts];a,b,c,d=(wood[refs[:,i]] for i in range(4))
    radial=norm(seat-(a+b)*.5)
    along=d-c;along-=np.sum(along*radial,axis=1)[:,None]*radial
    axial=norm(along);side=norm(np.cross(axial,radial));axial=norm(np.cross(radial,side))
    valid=(np.linalg.norm(radial,axis=1)>.999)&(np.linalg.norm(axial,axis=1)>.999)&(np.linalg.norm(side,axis=1)>.999)
    return seat,radial,axial,side,valid

def material_direction(wood,hosts,refs,bias,flutter_phase=None):
    seat,radial,axis,side,valid=actual_frame(wood,hosts,refs)
    ca=bias[:,0];cb=bias[:,1]
    if flutter_phase is not None:
        ca=ca+.065*np.sin(flutter_phase);cb=cb+.085*np.sin(flutter_phase+.71)
    d=norm(radial+ca[:,None]*axis+cb[:,None]*side)
    return seat,d,radial,valid

def land_z(x,y):
    return .008*np.cos(.71*x+.48*y)-.008+.026*np.sin(.14*x)*np.sin(.12*y)-.016*(1-np.exp(-.22*(x*x+y*y)))

def ground_transform(positions,phase,spin,scale,variant,nursery,lamina,kind):
    """Original authored scatter destination, exact individual leaf-ground support.
    Uses original full donor points and physical terrain, never clips their size.
    The largest standard pose just grazes the terrain at at least one vertex.
    """
    xy=positions[:,:2].copy();xy[:,0]+=.87+.68*np.sin(17.2*phase)+.25*positions[:,2];xy[:,1]+=.56*np.cos(16.3*phase)
    x,y=xy.T;h=.003
    gx=(land_z(x+h,y)-land_z(x-h,y))/(2*h);gy=(land_z(x,y+h)-land_z(x,y-h))/(2*h)
    theta=(phase*2*math.pi+.29*spin)%(2*math.pi)
    Y=norm(np.column_stack((np.sin(theta),np.cos(theta),gx*np.sin(theta)+gy*np.cos(theta))))
    normal=norm(np.column_stack((-gx,-gy,np.ones_like(gx))))
    X=norm(np.cross(Y,normal));Z=norm(np.cross(X,Y));M=np.stack((X,Y,Z),axis=-1)
    # XYZ euler from measured physical tangent-plane pose; no random upturned winter leaves.
    ex=np.arctan2(Y[:,2],Z[:,2]);ey=np.arctan2(-X[:,2],np.sqrt(X[:,0]**2+X[:,1]**2));ez=np.arctan2(X[:,1],X[:,0]);angles=np.column_stack((ex,ey,ez))
    z=np.empty(len(x));minimum=np.empty(len(x));donors={}
    for v in range(4):
        for young in (False,True):
            chosen=np.flatnonzero((variant==v)&(nursery==young))
            if not len(chosen):continue
            P=np.asarray(lamina(kind,v,young)[0],dtype=np.float64);donors[(v,young)]=field_digest(P)
            for m in range(0,len(chosen),256):
                q=chosen[m:m+256];V=np.einsum('pij,vj->pvi',M[q],P)*scale[q,None,None]
                X0=V[:,:,0]+x[q,None];Y0=V[:,:,1]+y[q,None]
                z[q]=np.max(land_z(X0,Y0)-V[:,:,2],axis=1)+.0006
                minimum[q]=np.min(z[q,None]+V[:,:,2]-land_z(X0,Y0),axis=1)
    assert np.all(np.isfinite(z)) and np.min(minimum)>=.00059999999
    return np.column_stack((xy,z)),angles,minimum,donors

class MaterialFrameCrown:
    def __init__(self,p,kind,lamina):
        self.p=p;self.kind=kind;self.lamina=lamina
        original,rep=p.organs();self.original=original;self.rep=rep
        self.hosts=np.asarray([q['host'] for q in original],dtype=np.int32)
        self.ids=np.asarray([q['index'] for q in original],dtype=np.int32)
        self.branch=np.asarray([q['branch'] for q in original],dtype=np.int32)
        assert len(np.unique(self.ids))==len(self.ids)
        cache={};refs=[]
        for h,b in zip(self.hosts,self.branch):
            k=(int(h),int(b))
            if k not in cache:cache[k]=_support(p,*k)
            refs.append(cache[k])
        self.refs=np.asarray(refs,dtype=np.int32)
        assert 0<=self.refs.min() and self.refs.max()<p.n_verts
        mature=np.asarray(p.wood(1.),dtype=np.float64)
        old=np.asarray([(r['tilt'],r['roll'],r['spin']) for r in original],dtype=np.float64)
        old_dir=source_direction(old);pos,rad,axis,side,valid=actual_frame(mature,self.hosts,self.refs)
        assert np.all(valid),f'{np.count_nonzero(~valid)} mature degenerate actual material frames'
        axial=np.sum(old_dir*axis,axis=1);tangential=np.sum(old_dir*side,axis=1)
        self.phase=np.asarray([r['phase'] for r in original]);self.birth=np.asarray([r['age'] for r in original]);self.scale=np.asarray([r['scale'] for r in original]);self.nursery=np.asarray([r['spur']==-1 for r in original]);variant=np.asarray([r['variant'] for r in original])
        # Real source's light-seeking/shoot spread preference, now bounded around
        # its actual material radial plane. Short-spur fans retain individual
        # rest-phase spread; never aimed at camera or universally enlarged.
        spread=.70 if kind=='ginkgo' else .58
        self.bias=np.column_stack((np.clip(.62*axial+.13*np.sin(13.7*self.phase),-.74,.74),
                                    np.clip(spread*tangential+.12*np.cos(17.1*self.phase),-.80,.80),
                                    np.clip(old[:,1]*.47,-.32,.32)))
        self.original_radial_dot=np.sum(old_dir*rad,axis=1)
        self.landing,self.ground_euler,self.clearance,self.donor_hashes=ground_transform(pos,self.phase,old[:,2],self.scale,variant,self.nursery,lamina,kind)
        self.rows=[]
        for i,r in enumerate(original):
            q=dict(r);q['material_radial_refs']=self.refs[i,:2].tolist();q['material_axial_refs']=self.refs[i,2:].tolist();q['material_bias']=self.bias[i].tolist();q['supported_ground_seat']=self.landing[i].tolist();q['supported_ground_euler']=self.ground_euler[i].tolist();self.rows.append(q)
        # Exact original field retention, including native host and source clocks.
        assert all({k:v for k,v in n.items() if k in o}==o for n,o in zip(self.rows,original))

    def audit(self,ages=(.13,.345,.635,1.)):
        stages=[]
        def smooth(a,b,x):t=np.clip((x-a)/(b-a),0.,1.);return t*t*(3-2*t)
        for age in ages:
            w=np.asarray(self.p.wood(age),dtype=np.float64);s,d,rad,valid=material_direction(w,self.hosts,self.refs,self.bias)
            active=np.where(self.nursery,1-smooth(.30,.50,age),smooth(self.birth,self.birth+.071,age)*smooth(.055,.175,s[:,2]))*self.scale>.018
            dots=np.sum(d*rad,axis=1);good=active&valid
            # Check full currently enabled cohort, not a hand-picked local region.
            # Hidden degenerate source frames before branch birth don't count as live.
            stages.append({'age':age,'all_leaf_actors':len(active),'visible_source_actors':int(active.sum()),'visible_valid_frame_count':int(good.sum()),'visible_invalid_frame_count':int((active&~valid).sum()),'actual_outward_dot_min':float(dots[good].min()) if good.any() else None,'actual_outward_dot_median':float(np.median(dots[good])) if good.any() else None,'frame_sha256':field_digest(np.column_stack((s,d)))})
        return {'kind':self.kind,'scope':'Whole original recovered source roster transported against actual physical cambial ring samples. Attached frame and individual ground clearance only; no whole body contact or native/artistic claim. Prior Dec29 local-generated native assets not claimed recovered. Distinct additive lifecycle source.',
                'source_hashes':source_hashes(self.kind),'witness':self.p.witness(),'original_leaf_actor_count':len(self.ids),'original_reproductive_actor_count':len(self.rep),
                'original_ids_and_clocks_retained':True,'ids_sha256':field_digest(self.ids,'<i4'),'birth_phase_scale_sha256':field_digest(np.column_stack((self.birth,self.phase,self.scale))),
                'source_refs_sha256':field_digest(self.refs,'<i4'),'bias_sha256':field_digest(self.bias),'actual_original_inward_or_tangent_actor_count':int(np.count_nonzero(self.original_radial_dot<=0)),
                'ground_individual_all_original_donor_vertices_supported':True,'ground_min_clearance_m':float(self.clearance.min()),'ground_max_individual_clearance_m':float(self.clearance.max()),'ground_seat_euler_sha256':field_digest(np.column_stack((self.landing,self.ground_euler))),
                'donor_source_sha256':{f'{v}-{young}':h for (v,young),h in self.donor_hashes.items()},'stages':stages,'whole_tree_contact_or_artistic_acceptance':False}
