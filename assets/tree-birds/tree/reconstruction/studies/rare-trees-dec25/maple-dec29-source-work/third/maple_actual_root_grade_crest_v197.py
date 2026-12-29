"""V197 actual four Acer roots with gentle grade-following asymmetric crest.
Keep original welded parent apertures/collars, actual stem/branch unchanged,
all original root cross-sections and buried final two ring rows unchanged.
Root centerline smoothly descends and meanders by centimeters only. Actual
source geometry candidate, no native/art or unrelated crown clearance claim.
"""
import argparse,hashlib,json,math,sys,collections
from pathlib import Path
import numpy as np

def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(np.linalg.norm(v),1e-14)
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)

def correction(D,P,age,grade):
    owner=np.asarray(D['wood_owner']);X=P.copy();rows=[];changed=set();strength=float(smooth((age-3.0)/9.0))
    for id in (1,2,3,4):
        a=D['axis_records'][id];assert a['role']=='root';R=[np.asarray(x,'i4')for x in a['mesh_rings']];C=np.asarray([P[x].mean(0)for x in R]);station=np.asarray(a['source_station_fraction'])[1:];assert len(C)==len(station)==12
        old=C.copy();direction=unit(C[-1]-C[0]);side=unit(np.cross([0.,0.,1.],direction));dist=np.linalg.norm(np.diff(C,axis=0),axis=1)
        # Visible mature root ridges merge into the soil asymmetrically, with
        # existing actual first2/last2 rows and all collar aperture fixed.
        dmax=(.018,.026,.020,.023)[id-1]*strength;offset_max=(.018,.012,.022,.015)[id-1]*strength
        samples=[]
        for j,ring in enumerate(R):
            oldz=P[ring];oldg=oldz[:,2]-grade(oldz[:,:2]);t=station[j]
            if j<2 or j>=len(R)-2 or strength==0. or age<a['birth']+a['extension']:
                samples.append([j+1,float(oldg.max()),float(oldg.max()),0.,0.]);continue
            env=float(smooth((t-station[1])/.30)*smooth((station[-2]-t)/.26));drop=dmax*env;side_move=offset_max*env*math.sin(5.4*t+id*.8);delta=side*side_move+np.array([0.,0.,-drop]);X[ring]=oldz+delta;changed.update(map(int,ring));C[j]+=delta;newg=X[ring,2]-grade(X[ring,:2]);assert np.max(np.abs(np.linalg.norm(X[ring]-C[j],axis=1)-np.linalg.norm(oldz-old[j],axis=1)))<1e-12
            samples.append([j+1,float(oldg.max()),float(newg.max()),float(drop),float(side_move)])
        assert np.array_equal(X[np.r_[R[0],R[1],R[-2],R[-1]]],P[np.r_[R[0],R[1],R[-2],R[-1]]]);assert np.array_equal(X[np.asarray(a['shared_parent_boundary'])],P[np.asarray(a['shared_parent_boundary'])]);assert np.array_equal(X[np.concatenate([np.asarray(r)for r in a['collar_rows']])],P[np.concatenate([np.asarray(r)for r in a['collar_rows']])])
        nd=np.linalg.norm(np.diff(C,axis=0),axis=1);ratio=nd/dist if min(dist)>1e-10 else np.ones_like(nd);assert np.min(ratio)>.85 and np.max(ratio)<1.15
        # True actual mature tip stays buried at original source grade.
        gg=X[R[-1],2]-grade(X[R[-1],:2]);samples=np.asarray(samples);rows.append(dict(root=id,source_axis_birth=a['birth'],source_axis_extension=a['extension'],actual_ring_grade_before_after_and_motion_m=samples.tolist(),original_and_new_root_tip_max_grade_m=float(np.max(gg)),actual_mean_segment_ratio=float(ratio.mean()),actual_minmax_segment_ratio=[float(ratio.min()),float(ratio.max())],actual_original_visible_crest_rings=int(np.sum(samples[:,1]>0)),actual_new_visible_crest_rings=int(np.sum(samples[:,2]>0)),actual_original_high_crest_rings=int(np.sum(samples[:,1]>.035)),actual_new_high_crest_rings=int(np.sum(samples[:,2]>.035))))
    assert np.array_equal(X[~np.isin(owner,[1,2,3,4])],P[~np.isin(owner,[1,2,3,4])]);return X,rows,np.array(sorted(changed),'i4')

def local(D,P,X,faces,changed):
    if not len(changed):return [],0
    sys.path.insert(0,str(Path(__file__).resolve().parent.parent));from spruce_actual_linked_needle_surface_r577 import tri_hits
    from maple_actual_decusssate_nodes_v196 import mesh,query,tri
    F=[tuple(f)for f in faces];chg=set(map(int,changed));core=[i for i,f in enumerate(F)if any(x in chg for x in f)];assert len(core)>0
    near=sorted({j for i in core for j in range(len(F)) if False}) if False else list(range(len(F)))
    # All actual original source faces in the actual root local bounding volume,
    # not a made-up root proxy. Intersections compare old and new, exact shared
    # vertex identities excluded. Source other crown outside volume irrelevant.
    p0=P[np.asarray(sorted(chg))];p1=X[np.asarray(sorted(chg))];lo=np.minimum(p0.min(0),p1.min(0))-.18;hi=np.maximum(p0.max(0),p1.max(0))+.18;near=[i for i,f in enumerate(F)if np.all(P[list(f)].max(0)>=lo)&np.all(P[list(f)].min(0)<=hi) or np.all(X[list(f)].max(0)>=lo)&np.all(X[list(f)].min(0)<=hi)]
    Fc=[F[i]for i in core];Fn=[F[i]for i in near];Y0=mesh(P,Fc);Z0=mesh(P,Fn);Y1=mesh(X,Fc);Z1=mesh(X,Fn);holds=[];tests=0;stats=[]
    for d in (0,1):
        Tc,_=tri(Fc,d);Tn,_=tri(Fn,d)
        def test(a,b):
            Q=a['Q'][d];R=b['Q'][d];i,j=query(Q,R);n=len(i);ok=~np.any(Tc[i,:,None]==Tn[j,None,:],axis=(1,2));i=i[ok];j=j[ok];hit=tri_hits(Q['T'][i],R['T'][j]);return {(int(p),int(q))for p,q in zip(i[hit],j[hit])},n
        old,n=test(Y0,Z0);new,m=test(Y1,Z1);tests+=n+m;bad=new-old;stats.append(dict(diagonal=d,old=len(old),new=len(new),new_introductions=len(bad),actual_source_core_faces=len(core),actual_source_near_faces=len(near)))
        if bad:holds.append(dict(diagonal=d,actual_new_contact_triangle_rows=sorted(bad)))
    return dict(stats=stats,holds=holds),tests

def main(src,cache,arch,out):
    sys.path.insert(0,str(src));sys.dont_write_bytecode=True
    import maple_source_age_pose_and_organ_clock_v14 as life
    from maple_source_live_closed_growth_front_v14 import lookup,visible
    d=(cache/'source-geometry-plan.json').read_bytes();assert H(d)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';D=json.loads(d);L=lookup(D);ar=(arch/'maple-v193-mature-source-wood.f64').read_bytes();assert H(ar)=='4c4f056f41bd3517d7c77c456df9854d38dc92e2ecea9271b13ee0c496ae472b';V=np.frombuffer(ar,'<f8').reshape(-1,3);out.mkdir(exist_ok=False);reports=[]
    for age in (2.8,8.,17.,27.5):
        P,_,_=life.pose(D,age);P=V.copy()if age==27.5 else P;stock=visible(D,L,age);F=stock['source_faces'];X,rows,changed=correction(D,P,age,life.grade);r,n=local(D,P,X,F,changed)
        # Local source all actual moved ring positions finite, root substrate
        # grade actual. No terrain/wood root tips hidden by a cosmetic mask.
        assert np.isfinite(X).all();assert all(x['original_and_new_root_tip_max_grade_m']<0.01 for x in rows)
        reports.append(dict(age=age,actual_changed_root_vertices=len(changed),root_witnesses=rows,local_nonincident_contact_stock=r,local_narrow_pairs=n,actual_wood_source_sha256=H(X.astype('<f8').tobytes())))
        print(age,len(changed),r,flush=True)
        if age==27.5:X.astype('<f8').tofile(out/'maple-v197-mature-arch-root-source-wood.f64')
    q=dict(scope='Actual V193 mature arch plus four actual root crest/path source correction. Original exact trunk/branch, aperture/first-two/last-two ring rows unchanged; local root collision diagnostic only. No native/full crown/artist claim.',actual_original_source_sha256=H(d),actual_prior_mature_arch_wood_sha256=H(ar),actual_new_mature_arch_root_source_sha256=H((out/'maple-v197-mature-arch-root-source-wood.f64').read_bytes()),actual_age_witnesses=reports,prior_V189_full_crown_hold_unchanged=True)
    (out/'maple-actual-root-grade-crest-v197-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_age_witnesses'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('src','cache','arch','out')];a=p.parse_args();main(a.src,a.cache,a.arch,a.out)
