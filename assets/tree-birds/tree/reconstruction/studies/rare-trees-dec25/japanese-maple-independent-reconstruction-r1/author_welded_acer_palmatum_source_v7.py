"""Distinct 11th Japanese maple procedural recovery fallback.
Fresh independently authored topology after source custody reset. NOT a
recovery of unavailable historical V15/V16 native donor; does not alter the
original four Maple master or historical V16 readable source. Species-model
choices: small asymmetric understory tree, opposite paired branching/buds,
5–7-lobed palmate leaves with gradual deciduous season, low spreading roots.
Pure source (no Blender or native/art acceptance claim).
"""
import argparse,collections,hashlib,json,math,random
from pathlib import Path
import numpy as np
TAU=2*math.pi
SEED=561903
SIDES=8
# Actual V4 strict nonshared triangle crossings identified these 5 young
# terminal axes and six real wood pairs, not generic random resculpting.
AVOID={116:(6,),140:(7,),127:(9,),177:(12,),225:(13,64)}

def H(a):return hashlib.sha256(a).hexdigest()
def js(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def smooth(a):a=np.clip(a,0.,1.);return a*a*(3.-2.*a)
def unit(x):return x/max(float(np.linalg.norm(x)),1e-12)
def inv_smooth(v):
    lo,hi=0.,1.
    for _ in range(44):
        m=(lo+hi)*.5
        if smooth(m)<v:lo=m
        else:hi=m
    return hi
def grade(x,y):
    d=math.hypot(x,y);return -.026+float(smooth(d/.42))*(.025*math.sin(1.47*x+.78*y)*math.cos(.9*y)+.009*math.sin(4.4*x-2.3*y))
def curve(a,b,c,d,N,ts=None):
    t=(np.linspace(0.,1.,N)if ts is None else np.asarray(ts,dtype="f8"))[:,None];return (1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d

def frames(P):
    U=[];V=[];W=[];prev=None
    for j in range(len(P)):
        a=unit(P[min(j+1,len(P)-1)]-P[max(j-1,0)]);v=unit(np.cross(a,[0.,1.,0.] if abs(a[2])>.85 else [0.,0.,1.]))if prev is None else unit(prev-a*(prev@a));w=unit(np.cross(a,v));U.append(a);V.append(v);W.append(w);prev=v
    return np.asarray(U),np.asarray(V),np.asarray(W)

class Tree:
    def __init__(self):self.rng=random.Random(SEED);self.axes=[];self.P=[];self.ids=[];self.F=[];self.face_axis=[];self.actor=[]
    def axis(self,parent,seat,C,r0,r1,birth,extension,order,role):
        C=np.asarray(C,'f8');assert C.ndim==2 and C.shape[1]==3 and len(C)>=7;U,V,W=frames(C);ds=np.r_[0.,np.linalg.norm(np.diff(C,axis=0),axis=1)];t=np.clip(np.cumsum(ds)/float(ds.sum()),0.,1.);rad=r1+(r0-r1)*(1-t)**(1.42 if role=="root" else 1.24 if order>0 else .92)
        # Small physical radial irregularity, no artificial vertical uniform tube.
        index=len(self.axes);tags=[];rings=[];bounds={}
        N=16 if parent is None else SIDES
        for j,z in enumerate(C):
            rr=[]
            for k in range(N):
                a=k*TAU/N;dr=rad[j]*(1+.029*math.sin(3*a+.71*index+.74*t[j])+.013*math.cos(5*a-.63*t[j]));p=z+dr*(math.cos(a)*V[j]+math.sin(a)*W[j]);rr.append(p)
            rings.append(rr)
        stamp=dict(id=index,parent=parent,seat=seat,source_centerline=C,source_radii=rad,source_station_fraction=t,source_U=U,source_V=V,source_W=W,source_rings=np.asarray(rings),sides=N,birth=float(birth),extension=float(extension),order=order,role=role,children=[])
        self.axes.append(stamp)
        if parent is not None:self.axes[parent]['children'].append(index)
        return index
    def add_child(self,parent,j,k,length,radius,birth,extension,up,turn,role):
        p=self.axes[parent];N=p['sides'];assert 1<=j<len(p['source_centerline'])-3 and 0<=k<N
        blocked={(a,b%N)for i in p['children']for a,b in self.axes[i]['seat']['removed_parent_cells']};cells=[(a,b%N)for a in (j,j+1)for b in (k,k+1)];assert not any(q in blocked for q in cells)
        R=p['source_rings'];base_indices=[(j,k),(j,(k+1)%N),(j,(k+2)%N),(j+1,(k+2)%N),(j+2,(k+2)%N),(j+2,(k+1)%N),(j+2,k),(j+1,k)];B=np.asarray([R[a,b]for a,b in base_indices]);origin=B.mean(0);radial=unit(origin-p['source_centerline'][j+1]);A=unit(radial+np.array([0.,0.,up]));rot=turn;A=unit(np.array([math.cos(rot)*A[0]-math.sin(rot)*A[1],math.sin(rot)*A[0]+math.cos(rot)*A[1],A[2]]));count=13 if role=='root'else (22 if p['order']==0 else 14 if p['order']==1 else 9)
        # Root path physically curves below grade; living branches ascend
        # and spread natural asymmetrical forks, not identical linear arms.
        if role=='root':
            A=unit(np.array([A[0],A[1],-.17]));end=origin+A*length;end[2]=grade(end[0],end[1])-.075;ctrl1=origin+A*length*.20;ctrl1[2]=grade(ctrl1[0],ctrl1[1])+.035;ctrl2=origin+A*length*.65;ctrl2[2]=grade(ctrl2[0],ctrl2[1])-.03;C=curve(origin,ctrl1,ctrl2,end,count)
        else:
            bend=unit(np.array([A[0]*.8,A[1]*.8,max(.24,A[2]+.16)]));end=origin+bend*length;ctrl1=origin+A*length*.22;ctrl2=origin+(A*.5+bend*.19)*length+np.array([0.,0.,.04*length]);C=curve(origin,ctrl1,ctrl2,end,count)
        # Actual mature V4 collision source correction: only five distal
        # twig centerline shapes change. Exact socket and first 2 stations
        # preserved; redirect the distal twig gradually away from the real
        # intersecting mature wood centerline (no branch ID or clock change).
        idx=len(self.axes)
        if idx in AVOID:
            assert role=='young lateral twig';away=[]
            for collider in AVOID[idx]:
                P=self.axes[collider]['source_centerline'];a0=P[:-1];e0=P[1:]-a0;q=C[2:];v0=q[:,None,:]-a0[None,:,:];u0=np.clip(np.sum(v0*e0[None,:,:],axis=-1)/np.sum(e0*e0,axis=1)[None,:],0.,1.);delta=v0-e0[None,:,:]*u0[:,:,None];n0=np.linalg.norm(delta,axis=-1);i0,j0=np.unravel_index(np.argmin(n0),n0.shape);v=delta[i0,j0].copy();v[2]*=.62;away.append(unit(v))
            direction=unit(np.sum(away,axis=0));amp=min(.132,length*.46);u=np.linspace(0.,1.,count)
            if idx==225:
                # V5 left one real collision: the distal twig passed through
                # the primary branch despite nearest-point avoidance. Preserve
                # the *original source sitting side* of that real parent wood.
                sides=[]
                for collider in AVOID[idx]:
                    P=self.axes[collider]["source_centerline"];a=P[:-1];d=P[1:]-a;v=origin[None,:]-a;f=np.clip(np.sum(v*d,axis=1)/np.sum(d*d,axis=1),0.,1.);delta=v-d*f[:,None];z=delta[np.argmin(np.linalg.norm(delta,axis=1))].copy();z[2]*=.30;sides.append(unit(z))
                direction=unit(np.sum(sides,axis=0));amp=min(.17,length*.68)
            C=C+amp*smooth((u-.18)/.82)[:,None]*direction;assert np.array_equal(C[0],origin)
        # Parent arclength station must exist before child begins.
        seat_frac=float(p['source_station_fraction'][j+2]);reach=p['birth']+p['extension']*inv_smooth(seat_frac);birth=max(birth,reach+.065);assert float(smooth((birth-p['birth'])/p['extension']))>=seat_frac
        assert radius<float(p['source_radii'][j+1])*.62
        seat=dict(parent_axis=parent,removed_parent_cells=cells,boundary_coordinates=base_indices,parent_station_fraction=seat_frac,source_point=origin.tolist())
        return self.axis(parent,seat,C,radius,max(.0009,radius*(.18 if role!='root'else .11)),birth,extension,-1 if role=='root'else p['order']+1,role)
    def graph(self):
        # Tree is relatively low and spreading, with a wandering upright
        # leader and asymmetric opposed branch pairs. No duplicate original.
        a=np.array([0.,0.,-.055]);b=np.array([-.15,.06,1.28]);c=np.array([.37,-.14,2.72]);d=np.array([.12,.03,4.15]);C=curve(a,b,c,d,39,np.r_[0.,.007,.016,.026,.052,np.linspace(.081,1.,34)])
        self.axis(None,None,C,.182,.012,.04,7.7,0,'persistent leader')
        roots=[(0,1.18,.064),(4,.94,.052),(8,1.19,.067),(12,.77,.051)]
        for k,l,r in roots:self.add_child(0,1,k,l,r,.80,3.0,-.14,.06*math.sin(k), 'root')
        primary=[]
        # Source nodes are pairs, not random detached branches; alternating
        # azimuths are similar but not mechanically symmetrical.
        for pair,(j,k,L) in enumerate(((8,1,2.02),(14,4,2.42),(20,7,1.92),(26,2,1.48),(31,5,1.07))):
            for side in (0,1):
                n=(k+side*8)%16;r=min(.061,float(self.axes[0]['source_radii'][j+1])*.53)*(1-.16*side);length=L*(.83+.20*self.rng.random());birth=self.axes[0]['birth']+self.axes[0]['extension']*((j+2)/38)+.18+.10*side
                primary.append(self.add_child(0,j,n,length,r,birth,3.1+(.17*pair),.55+.19*pair,.18*(self.rng.random()-.5),'primary branch'))
        secondary=[]
        for i in primary:
            p=self.axes[i];l=float(norm(p['source_centerline'][-1]-p['source_centerline'][0]));
            for pair,(j,k,fr) in enumerate(((5,0,.54),(11,3,.40),(16,1,.28))):
                for side in (0,1):
                    n=(k+side*4)%8;r=float(p['source_radii'][j+1])*(.48+.04*(side==0));birth=p['birth']+p['extension']*((j+2)/(len(p['source_centerline'])-1))+.32+.13*side
                    secondary.append(self.add_child(i,j,n,l*fr*(.78+.27*self.rng.random()),r,birth,2.05,.58+.18*self.rng.random(),.12*math.sin(i+side),'secondary branch'))
        for i in secondary:
            p=self.axes[i];l=float(norm(p['source_centerline'][-1]-p['source_centerline'][0]))
            for j,k,fr in ((4,1,.47),(9,3,.34)):
                for side in (0,1):
                    r=max(.0014,float(p['source_radii'][j+1])*.44);r=min(r,float(p['source_radii'][j+1])*.60);birth=p['birth']+p['extension']*((j+2)/(len(p['source_centerline'])-1))+.26+.1*side
                    self.add_child(i,j,(k+side*4)%8,l*fr*(.82+.28*self.rng.random()),r,birth,.86,.73+.2*self.rng.random(),.22*(self.rng.random()-.5),'young lateral twig')
    def vert(self,x,axis):self.P.append([float(a)for a in x]);self.ids.append(axis);return len(self.P)-1
    def face(self,t,axis):self.F.append(tuple(int(x)for x in t));self.face_axis.append(axis)
    def mesh(self):
        for a in self.axes:
            i=a['id'];nr=len(a['source_rings']);ns=a['sides'];a['mesh_rings']=[]
            # The first true child ring (not the parent aperture) is seated
            # 1.2 authored stations outward, with a rounded Hermite collar.
            if i==0:start=0
            else:start=1
            for j in range(start,nr):a['mesh_rings'].append([self.vert(v,i)for v in a['source_rings'][j]])
            if i==0:self.face(a['mesh_rings'][0][::-1],i)
            else:
                p=self.axes[a['parent']];seat=a['seat'];B=[p['source_mesh_ring_lookup'][tuple(x)]for x in seat['boundary_coordinates']];first=a['mesh_rings'][0];p0=np.array([self.P[k]for k in B]);p1=np.array([self.P[k]for k in first]);
                # Choose cyclic correspondence only, preserve outward
                # orientation. Source is physically welded, never sleeve.
                b=min(range(ns),key=lambda k:float(np.sum((p0-np.roll(p1,k,axis=0))**2)));first=[int(x)for x in np.roll(first,b)];p1=np.roll(p1,b,axis=0);a['mesh_rings'][0]=first
                # Apply the same cyclic seam ordering to all later rows.
                for q in range(1,len(a['mesh_rings'])):a['mesh_rings'][q]=[int(x)for x in np.roll(a['mesh_rings'][q],b)]
                t0=unit(a['source_centerline'][1]-a['source_centerline'][0]);D=np.linalg.norm(p1-p0,axis=1)[:,None];M1=t0*D*.64;M0=(p1-p0)*.48;a['collar_controls']=[.48,.0,.64]
                # Strict full source identity screen detected actual
                # five same-axis collar strip crossings, child/parent seats
                # untouched. Reduce actual Hermite pull through its own strip.
                if i in (118,218,241,265,310):
                    M0=(p1-p0)*.86;M1=(p1-p0)*.78+t0*D*.15;a['collar_controls']=[.86,.78,.15]
                rows=[B]
                for t in (.24,.50,.76):
                    X=(2*t**3-3*t*t+1)*p0+(t**3-2*t*t+t)*M0+(-2*t**3+3*t*t)*p1+(t**3-t*t)*M1;rows.append([self.vert(x,i)for x in X])
                rows.append(first)
                for u,v in zip(rows[:-1],rows[1:]):
                    for k in range(ns):self.face((u[k],u[(k+1)%ns],v[(k+1)%ns],v[k]),i)
                a['shared_parent_boundary']=B;a['collar_rows']=rows
            # Map geometry source station and original angular index after
            # the cyclic seam ordering so children's true apertures are exact.
            a['source_mesh_ring_lookup']={}
            shift=0 if i==0 else b
            for j,row in enumerate(a['mesh_rings'],start):
                for k in range(ns):a['source_mesh_ring_lookup'][j,(k-shift)%ns]=row[k]
            remove={tuple(x)for ch in a['children']for x in self.axes[ch]['seat']['removed_parent_cells']}
            for j in range(start,nr-1):
                for k in range(ns):
                    if (j,k)in remove:continue
                    u=a['source_mesh_ring_lookup'];self.face((u[j,k],u[j,(k+1)%ns],u[j+1,(k+1)%ns],u[j+1,k]),i)
            self.face(a['mesh_rings'][-1],i)
        # True closed edge incidence and opposite directed edges everywhere.
        counts=collections.Counter();direct=collections.Counter()
        for f in self.F:
            assert len(set(f))==len(f)
            for x,y in zip(f,f[1:]+f[:1]):counts[tuple(sorted((x,y)))]+=1;direct[x,y]+=1
        assert all(n==2 for n in counts.values()) and all(direct[x,y]==direct[y,x]==1 for x,y in counts)
        return counts
    def leaves(self):
        # Actual source petiole bases from corresponding living twig sleeve
        # stations, opposed seats and locally staggered age/date offsets.
        for a in self.axes:
            if a['role']!='young lateral twig':continue
            nr=len(a['source_centerline']);ns=a['sides'];
            for j in (2,4,6,8):
                if j>=nr:continue
                for k in (1,(1+ns//2)%ns):
                    p=a['source_rings'][j,k];U=a['source_U'][j];radial=unit(p-a['source_centerline'][j]);age=a['birth']+a['extension']*inv_smooth(float(a['source_station_fraction'][j]))+.12;az=self.rng.uniform(-.25,.25);L=self.rng.uniform(.045,.083);pet=self.rng.uniform(.024,.044);base=p+radial*pet;d=unit(radial+.13*U+np.array([0.,0.,.18]));side=unit(np.cross(d,U if abs(d@U)<.93 else np.array([0.,0.,1.])));normal=unit(np.cross(d,side));n=7 if self.rng.random()<.62 else 5;edge=[]
                    # Botanical palmate outline: opposing deep sinuses and
                    # pointed lobes with a longer central distal blade.
                    angles=np.linspace(-1.35,1.35,n)
                    for h,angle in enumerate(angles):
                        t=h/(n-1);length=L*(.61+.39*math.sin(math.pi*t));ve=d*math.cos(angle)+side*math.sin(angle);edge.append(base+ve*length+normal*.0035*math.sin(h*1.73))
                        if h<n-1:
                            mid=(angle+angles[h+1])*.5;edge.append(base+(d*math.cos(mid)+side*math.sin(mid))*L*.34)
                    # Mesh fan to base; petiole is real source path, native
                    # author may build vascular midribs from same points.
                    self.actor.append(dict(id=len(self.actor),host_axis=a['id'],host_station=j,host_source_side=k,host_mesh_index=a['source_mesh_ring_lookup'][j,k],original_persistent_source_seat=p.tolist(),petiole_tip=base.tolist(),blade=[base.tolist()]+[q.tolist()for q in edge],lobes=n,source_birth_age=age,day_offset=self.rng.uniform(-12,12),blade_length_m=L,petiole_length_m=pet))

def norm(x):return np.linalg.norm(x,axis=-1)
def phenotype(leaf,a,d):
    offset=leaf['day_offset'];entry=float(smooth((a-leaf['source_birth_age'])/.27));day=d+offset;bud=float(smooth((day-55)/28));open0=float(smooth((day-82)/32));autumn=float(smooth((day-245)/40));release=float(smooth((day-288)/35));return dict(bud_swelling=bud,leaf_open=entry*open0*(1-release),autumn=autumn,release=release)

def main(out):
    assert not out.exists();t=Tree();t.graph();E=t.mesh();t.leaves();P=np.asarray(t.P,'f8');areas=[]
    for f in t.F:
        q=P[list(f)];A=np.linalg.norm(np.sum(np.cross(q,np.roll(q,-1,axis=0)),axis=0))*.5;areas.append(float(A))
    assert min(areas)>1e-13 and t.actor
    by={a['id']:a for a in t.axes};roots=[a for a in t.axes if a['role']=='root'];root_tips=[]
    for a in roots:
        geo=P[a['mesh_rings'][-1]];gap=max(float(z-grade(x,y))for x,y,z in geo);assert gap<-.03;root_tips.append(dict(axis=a['id'],max_tip_above_ground_m=gap))
    assert all(np.array_equal(P[x['host_mesh_index']],np.asarray(x['original_persistent_source_seat']))for x in t.actor)
    assert all(float(smooth((x['source_birth_age']-by[x['host_axis']]['birth'])/by[x['host_axis']]['extension']))>=float(by[x['host_axis']]['source_station_fraction'][x['host_station']]) for x in t.actor)
    assert all(a['parent'] is None or float(smooth((a['birth']-by[a['parent']]['birth'])/by[a['parent']]['extension']))>=a['seat']['parent_station_fraction']for a in t.axes)
    obs=[]
    for age in (1.,2.8,5.,8.,12.,19.):
        for day in (12.,75.,110.,180.,265.,307.,351.):
            visible=[phenotype(x,age,day)['leaf_open']for x in t.actor]
            # Whole-source rolling ages/date controls; no 1-frame seasons.
            obs.append(dict(age_years=age,local_day=day,actual_produced_axes=sum(a['birth']<age for a in t.axes),actual_fully_extending_axes=sum(a['birth']+a['extension']<=age for a in t.axes),actual_visible_leaf_actors=sum(v>.1 for v in visible),mean_open_fraction=float(np.mean(visible))))
    edges=list(E);val=sum(len(a.get('shared_parent_boundary',[]))for a in t.axes);assert val==(len(t.axes)-1)*8
    doc=dict(scope='New independent additive study, no historical V15/V16 native recovery. Exact original four Maple preserved. Source only.',wood_vertices=t.P,wood_faces=t.F,wood_owner=t.ids,wood_face_owner=t.face_axis,axis_records=[{k:(v.tolist()if isinstance(v,np.ndarray)else v)for k,v in a.items()if k not in ('source_mesh_ring_lookup',)}for a in t.axes],source_leaf_actors=t.actor)
    raw=js(doc);out.mkdir(mode=0o700);(out/'source-geometry-plan.json').write_bytes(raw)
    proof=dict(scope=doc['scope'],source_seed=SEED,actual_axes=len(t.axes),actual_closed_welded_vertices=len(t.P),actual_faces=len(t.F),actual_edges=len(E),actual_all_edge_incidence_exact_two=True,actual_boundary_edges=0,actual_shared_welded_connections=len(t.axes)-1,actual_parent_boundary_vertices=val,actual_min_face_area_m2=min(areas),actual_real_v4_intersection_avoidance_twigs=sorted(AVOID),actual_real_v6_collar_self_contact_revisions=[118,218,241,265,310],actual_root_tip_witnesses=root_tips,actual_all_wood_parent_seat_after_physical_smoothed_parent_arclength_reach=True,actual_all_leaf_birth_after_physical_smoothed_host_arclength_reach=True,actual_anchored_opposed_leaf_actors=len(t.actor),actual_local_date_and_age_source_observations=obs,actual_local_source_geometry_bytes=len(raw),actual_local_source_geometry_sha256=H(raw),limitations='Mature source topology verified; actual continuous native growth skin, intersections, wind, flowers/samara, stock and art not yet accepted.')
    (out/'source-proof.json').write_bytes(js(proof));print(json.dumps({k:v for k,v in proof.items()if k!='actual_local_date_and_age_source_observations'},indent=2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);main(p.parse_args().out)
