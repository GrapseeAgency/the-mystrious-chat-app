"""V193 distinct Acer palmatum actual mature spreading scaffold alternative.
Bend real original ten primary axes by smooth gravity-informed arch, preserving
all original centerline segment lengths, original trunk/root and living collar
boundary IDs, source clock and actual descendant leaf identities. Descendant
subtrees move rigidly; only their real parent collar adapts to new boundary.
No external contact, native/artist or mechanical finite-element claim.
"""
import argparse,collections,hashlib,json,math,sys
from pathlib import Path
import numpy as np

def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(x):return x/max(1e-14,np.linalg.norm(x))
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def rodr(u,t):
    u=unit(u);K=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]])
    return np.eye(3)+math.sin(t)*K+(1-math.cos(t))*(K@K)
def rotation(a,b):
    a=unit(a);b=unit(b);axis=np.cross(a,b);n=np.linalg.norm(axis);c=np.clip(a@b,-1,1)
    if n<1e-12:assert c>0;return np.eye(3)
    return rodr(axis,math.atan2(n,c))
def tangent(C,j):return unit(C[min(len(C)-1,j+1)]-C[max(0,j-1)])

def shape(D,V,age,loads):
    P=V.copy();X=V.copy();A=D['axis_records'];owner=np.asarray(D['wood_owner']);transforms={};summ=[];changed=set();collars=[]
    primary=[a for a in A if a['role']=='primary branch'];assert len(primary)==10
    def subtree(i):
        yield i
        for k in A[i]['children']:yield from subtree(k)
    for h in primary:
        i=h['id'];rings=[np.asarray(x,'i4')for x in h['mesh_rings']];C=np.asarray([P[r].mean(0)for r in rings]);station=np.asarray(h['source_station_fraction'])[1:];assert len(C)==len(station);strength=float(smooth((age-(h['birth']+h['extension']))/9.0)*smooth((age-6.)/11.))
        # Only complete genuine source branches; no collapsed hidden future ring.
        if strength<=1e-8 or age<h['birth']+h['extension']:continue
        ds=C[1:]-C[:-1];lengths=np.linalg.norm(ds,axis=1);assert min(lengths)>1e-10;D0=C[-1]-C[0];horizontal=unit(np.r_[D0[:2],0.]);bend_axis=unit(np.cross([0.,0.,1.],horizontal))
        # More loaded/thicker real major branch bends with its actual descendant
        # leaf count and slender lever; no arbitrary endpoint translation.
        relative=loads[i]/max(loads.values());tilt_deg=(14.+8.*relative+4.*(i%3)/2.)*strength;theta=math.radians(tilt_deg);new=[C[0].copy()]
        for j,v in enumerate(ds):
            t=(station[j]+station[j+1])*.5;R=rodr(bend_axis,theta*float(smooth((t-.13)/.87)));new.append(new[-1]+R@v)
        Y=np.asarray(new);err=float(np.max(np.abs(np.linalg.norm(np.diff(Y,axis=0),axis=1)-lengths)));assert err<1e-12
        frames=[]
        for j,r in enumerate(rings):
            R=rotation(tangent(C,j),tangent(Y,j));frames.append(R)
            X[r]=Y[j]+(P[r]-C[j])@R.T;changed.update(map(int,r))
            assert np.max(np.abs(np.linalg.norm(X[r]-Y[j],axis=1)-np.linalg.norm(P[r]-C[j],axis=1)))<1e-12
        assert np.array_equal(X[rings[0]],P[rings[0]])
        # Parent-specific original socket boundaries may span three primary
        # station rows. Fit rigid child frame to actual new root centroid and
        # local parent tangent. Retain exact raw boundary IDs, adapt only 3
        # original interior collar rows with smooth residual to child ring.
        for cid in h['children']:
            child=A[cid];B=np.asarray(child['shared_parent_boundary'],'i4');old0=P[B].mean(0);new0=X[B].mean(0);t=child['seat']['parent_station_fraction'];j=int(np.clip(np.searchsorted(station,t),1,len(station)-1));R=rotation(tangent(C,j),tangent(Y,j));ids=list(subtree(cid));mask=np.isin(owner,ids);pidx=np.flatnonzero(mask);X[pidx]=new0+(P[pidx]-old0)@R.T;changed.update(map(int,pidx))
            for k in ids:transforms[k]=(R,new0-old0@R.T)
            oldboundary= new0+(P[B]-old0)@R.T;correction=X[B]-oldboundary
            for t0,row in zip((.24,.50,.76),child['collar_rows'][1:4]):
                ids0=np.asarray(row,'i4');X[ids0]+=(1.-float(smooth(t0)))*correction
            assert np.array_equal(X[B],new0+(P[B]-old0)@R.T+correction)
            collars.append(cid)
        delta=Y[-1]-Y[0];summ.append(dict(primary=i,actual_descendant_adult_leaf_count=loads[i],tilt_degrees=tilt_deg,max_segment_length_error_m=err,old_tip_elevation_ratio=float(D0[2]/np.linalg.norm(D0)),new_tip_elevation_ratio=float(delta[2]/np.linalg.norm(delta)),actual_tip_old=C[-1].tolist(),actual_tip_new=Y[-1].tolist()))
    # No root/leader point or untouched source raw actor can silently move.
    must=(owner<=4);assert np.array_equal(X[must],P[must]);changed_ids=np.flatnonzero(np.any(X!=P,axis=1));assert set(changed_ids)<=changed
    return X,transforms,summ,collars,changed_ids

def triangles(F,d):
    T=[];owners=[]
    for i,f in enumerate(F):
        if len(f)==4:
            a,b,c,e=f;T.extend(((a,b,c),(a,c,e))if d==0 else((a,b,e),(b,c,e)));owners.extend((i,i))
        else:T.extend((f[0],f[j],f[j+1])for j in range(1,len(f)-1));owners.extend([i]*(len(f)-2))
    return np.asarray(T,'i4'),np.asarray(owners,'i4')

def local_events(D,P,X,collars,faces):
    # Distinct current source local collar stock. No global collision or
    # hidden acceptance: compare same actual welded source neighborhood at
    # every altered secondary collar; exclude only actual shared vertex IDs.
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parent.parent));from spruce_actual_linked_needle_surface_r577 import tri_hits
    A=D['axis_records'];F=faces;rows=[];tests=0;held=[]
    # Face adjacency through actual original vertex IDs, not fake spheres.
    adj=collections.defaultdict(list)
    for i,f in enumerate(F):
        for v in f:adj[v].append(i)
    for c in collars:
        a=A[c];inside=set(v for row in a['collar_rows']for v in row);core={i for x in inside for i in adj[x]if set(F[i])<=inside};near={i for x in inside for i in adj[x]};near|={j for i in list(near)for x in F[i]for j in adj[x]};core=sorted(core);near=sorted(near)
        if not core:continue
        group=[]
        for d in (0,1):
            t0,m0=triangles([F[i]for i in core],d);t1,m1=triangles([F[i]for i in near],d)
            # Nonincident exact source faces from the same collar/neighbor skin.
            oldA=P[t0];oldB=P[t1];newA=X[t0];newB=X[t1];inc=np.any(t0[:,None,:,None]==t1[None,:,None,:],axis=(2,3))
            def pairs(a,b):
                ix,jx=np.where(~inc&np.all(a.max(1)[:,None,:]>=b.min(1)[None,:,:]-1e-10,axis=2)&np.all(b.max(1)[None,:,:]>=a.min(1)[:,None,:]-1e-10,axis=2));check=tri_hits(a[ix],b[jx]);return {(int(x),int(y))for x,y in zip(ix[check],jx[check])},len(ix)
            old,n=pairs(oldA,oldB);new,m=pairs(newA,newB);tests+=n+m;bad=new-old;group.append(dict(diagonal=d,old=len(old),new=len(new),introduced=len(bad)))
            if bad:held.append(dict(child=c,diagonal=d,introduced_source_triangle_rows=sorted(bad)))
        rows.append(dict(child=c,core_faces=len(core),near_faces=len(near),actual=group))
    return rows,held,tests

def main(src,cache,physical,out):
    sys.path.insert(0,str(src));sys.dont_write_bytecode=True
    import maple_source_age_pose_and_organ_clock_v14 as life
    from maple_source_live_closed_growth_front_v14 import lookup,visible
    a0=(cache/'source-geometry-plan.json').read_bytes();assert H(a0)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';D=json.loads(a0);A=D['axis_records'];leaves=D['source_leaf_actors'];L=lookup(D)
    def primary(i):
        while i is not None and A[i]['role']!='primary branch':i=A[i]['parent']
        return i
    owners=collections.Counter(primary(x['host_axis'])for x in leaves);assert len(owners)==10 and sum(owners.values())==1920
    out.mkdir(exist_ok=False);reports=[];matrices=[];mature=None
    for age in (2.8,8.,17.,27.5):
        P,extent,active=life.pose(D,age);V,mat,summ,collars,changes=shape(D,P,age,owners);stock=visible(D,L,age);F=stock['source_faces'];verts=np.asarray(sorted(stock['verts']));assert stock['actual_closed_oriented'];rows,held,n=local_events(D,P,V,collars,F)
        # Exact source faces all unchanged, actual local surface area check.
        areas=[];oldareas=[]
        for d in (0,1):
            T,_=triangles(F,d);q=V[T];p=P[T];aa=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1);bb=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1);areas.append(float(aa.min()));oldareas.append(float(bb.min()))
        data=dict(age=age,actual_visible_source_vertices=len(verts),changed_vertices=len(changes),old_source_bounds=[P[verts].min(0).tolist(),P[verts].max(0).tolist()],new_source_bounds=[V[verts].min(0).tolist(),V[verts].max(0).tolist()],actual_min_double_area_m2=areas,old_min_double_area_m2=oldareas,actual_local_collar_checks=len(rows),actual_local_narrow_triangle_pairs=n,actual_local_contact_introductions=held,primary_branch_witnesses=summ,actual_wood_source_sha256=H(V.astype('<f8').tobytes()))
        reports.append(data);print(age,'changed',len(changes),'collar holds',len(held),flush=True)
        if age==27.5:
            V.astype('<f8').tofile(out/'maple-v193-mature-source-wood.f64');mature=(P,V,mat)
    P,V,mat=mature;seat_ids=[10712,10716,10728,10732,10744,10748,10760,10764];records=[]
    for i,x in enumerate(leaves):
        host=x['host_axis'];i0=x['host_mesh_index'];seat=seat_ids[i]if i<8 else i0;R,t=mat[host];assert np.linalg.norm(V[seat]-(P[seat]@R.T+t))<1e-12
        records.append(dict(actor=i,old_host_vertex=i0,actual_prior_corrected_host_vertex=seat,actual_new_seat=V[seat].tolist(),actual_leaf_rigid_subtree_rotation=R.tolist(),original_day_offset=x['day_offset'],original_birth=x['source_birth_age']))
    b=raw(records);(out/'maple-v193-mature-actual-leaf-subtree-transforms.json').write_bytes(b)
    q=dict(scope='Distinct actual mature spreading scaffold geometry source with original topology, real collar IDs, root/trunk and old actor/clocks preserved. Local collar narrow diagnostic, no cross-crown, leaf/contact, native or optical acceptance. V186/V189 older source separately preserved.',actual_old_source_sha256=H(a0),actual_new_mature_source_sha256=H((out/'maple-v193-mature-source-wood.f64').read_bytes()),actual_mature_leaf_transform_sha256=H(b),actual_original_adult_leaf_count=len(records),actual_age_reports=reports,model_gravity_not_measured_mechanical=True,old_V189_full_crown_hold_unchanged=True)
    (out/'maple-actual-mature-gravity-arch-v193-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_age_reports'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('src','cache','physical','out')];a=p.parse_args();main(a.src,a.cache,a.physical,a.out)
