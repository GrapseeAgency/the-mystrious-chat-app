"""Independent Japanese Maple early real short opposite axillary shoots,
source-only on literal existing juvenile host vertices. Later 315 welded
axes/2648 original leaf actors untouched. Attach a formed woody collar and
gently outward/upturned tapered twig; own early opposite leaf nodes.
Actual sampled source intersection/collar evidence, native pending."""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
from maple_source_age_pose_and_organ_clock_v172 import pose,smooth,unit,grade
from maple_source_live_closed_growth_front_v14 import lookup,visible
from screen_actual_mature_wood_intersections import intersections
def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def frame(d):
    d=unit(d);u=unit(np.cross(d,[0,0,1]if abs(d[2])<.9 else [0,1,0]));v=unit(np.cross(d,u));return u,v
def tris(f):return np.asarray([(p[0],p[j],p[j+1])for p in f for j in range(1,len(p)-1)],dtype=np.int32)
def contact(T,Q):
    a0=T.min(1);a1=T.max(1);b0=Q.min(1);b1=Q.max(1);I,J0=np.where(np.all(a0[:,None,:]<=b1[None,:,:],axis=2)&np.all(a1[:,None,:]>=b0[None,:,:],axis=2))
    if not len(I):return set(),0
    hit=intersections(T[I],Q[J0])|intersections(Q[J0],T[I]);return set(zip(I[hit].tolist(),J0[hit].tolist())),len(I)
def main(cache,juvenile,out):
    assert not out.exists();b=(cache/'source-geometry-plan.json').read_bytes();D=json.loads(b);p=json.loads((juvenile/'source-proof.json').read_bytes());j=(juvenile/'juvenile-opposed-leaf-source.json').read_bytes();assert H(j)==p['actual_new_cohort_sha256'] and H(b)==p['actual_parent_geometry_sha256'];L=json.loads(j);A=D['axis_records'];mature=np.asarray(D['wood_vertices']);lookup0=lookup(D)
    # Early actual formed nodes on persistent leader: two opposite genuine
    # source axils at station4,6,7, not invented camera-facing branches.
    options=[x for x in L if x['host_axis']==0 and x['host_station']in(4,6,7)]
    assert len(options)==6;rows=[]
    for k,x in enumerate(options):
        ring=A[0]['mesh_rings'][x['host_station']];seat=mature[x['host_mesh_index']];center=mature[ring].mean(0);rad=unit(seat-center);d=unit(rad*.93+np.array([0,0,.43]));u,v=frame(d);birth=x['source_birth_age']+.28+.018*(k%2);duration=.84+.13*(k%2);retire=6.15+.45*k;length=.080+.024*(k//2)+.008*(k%2);radius=.00062+.00018*(k//2)
        V=[];F=[];C=[];N=9;S=8
        for a in range(N):
            t=a/(N-1);c=d*(length*t-radius*.60*(1-float(smooth(t/.15))))+np.array([0,0,.012*t*t])+u*(.007*math.sin(math.pi*t)*(1 if k%2 else -1));r=radius*(.12+.88*(1-t)**.80)*(1+.35*math.exp(-((t-.05)/.15)**2));C.append(c)
            for side in range(S):
                a0=side*math.tau/S;V.append(c+r*(u*math.cos(a0)+v*math.sin(a0)))
            if a:
                for side in range(S):F.append((S*(a-1)+side,S*(a-1)+(side+1)%S,S*a+(side+1)%S,S*a+side))
        F.extend((tuple(range(S-1,-1,-1)),tuple(S*(N-1)+a for a in range(S))))
        # Six real opposite palmate laminae on three twig nodes. Reuse own
        # original juvenile leaf source blade shape only as metric donor,
        # orient each blade about a distinct actual twig ring seat.
        leaves=[];donor=np.asarray(x['blade'])-np.asarray(x['petiole_tip']);donor_norm=unit(np.cross(donor[1],donor[3]));donor_dir=unit(donor[np.argmax(np.linalg.norm(donor,axis=1))]);donor_side=unit(np.cross(donor_norm,donor_dir));donor_norm=unit(np.cross(donor_dir,donor_side));basis=np.array([donor_dir,donor_side,donor_norm]);template=donor@basis.T
        for n,node in enumerate((3,5,7)):
            axis=(u if n%2==0 else v)
            for side in (-1,1):
                index=0 if n%2==0 and side==1 else 4 if n%2==0 else 2 if side==1 else 6
                st=V[node*S+index];outward=unit((u if n%2==0 else v)*side+np.array([0,0,.25]));dd=unit(outward*.95+d*.18+np.array([0,0,.15]));sidevec=unit(np.cross(dd,[0,0,1.]));normal=unit(np.cross(dd,sidevec));petiole=st+outward*(.012+.003*n);blade=petiole+template@np.array([dd,sidevec,normal])*(.67+.08*n)
                leaves.append(dict(actual_twig_host_vertex_index=node*S+index,actual_birth_year=birth+.18+.19*n,actual_retire_year=retire-.35,actual_petiole_tip=petiole.tolist(),actual_palmate_blade=blade.tolist(),actual_opposite_node=n,actual_opposite_side=side))
        rows.append(dict(id=k,actual_host_original_leaf_id=x['id'],actual_host_vertex=x['host_mesh_index'],actual_host_axis=0,actual_source_host_ring=x['host_station'],actual_birth=birth,actual_extension_duration=duration,actual_woody_retirement=retire,actual_metric_length_m=length,actual_base_radius_m=radius,actual_mature_local_vertices=[np.asarray(t).tolist()for t in V],actual_faces=F,actual_local_own_leaf_rows=leaves,actual_collar_root_face_triangle_count=16,actual_tube_ring_count=N,actual_tube_ring_sides=S))
    dates=sorted(set([.85,1.4,1.7,2.1,2.42,2.8,3.15,3.4,3.75,4.2,4.7,5.2,6.2,7.2,8.,9.]+[r['actual_birth']+.2 for r in rows]+[r['actual_birth']+.55 for r in rows]));held=set();witness=[]
    for age in dates:
        V,_,_=pose(D,age);vis=visible(D,lookup0,age);Tf=[];owners=[]
        for f,o in zip(vis['source_faces'],vis['source_face_owners']):
            for t in tris([f]):Tf.append(t);owners.append(o)
        Tf=np.asarray(Tf);owners=np.asarray(owners);W=V[Tf];active=[]
        for r in rows:
            if not r['actual_birth']<age<r['actual_woody_retirement']:continue
            g=float(smooth((age-r['actual_birth'])/r['actual_extension_duration']));idx=r['actual_host_vertex'];assert idx in vis['verts'];seat=V[idx];local=np.asarray(r['actual_mature_local_vertices']);X=seat+local*g;tri=tris(r['actual_faces']);P=X[tri];lo=P.min((0,1));hi=P.max((0,1));near=np.where(np.all(W.max(1)>=lo,axis=1)&np.all(W.min(1)<=hi,axis=1))[0];hits,count=contact(P,W[near]);wrong=[]
            # Only faces from first collar ring can meet existing host 0.
            for a,jj in hits:
                f0=tri[a];owner=owners[near[jj]]
                if not (np.max(f0)<16 and owner==0):wrong.append([int(a),int(owner)])
            # Require actual collar crossing when fully visible; host
            # geometry must remain connected not floating.
            collar=len(hits)-len(wrong);float_hold=g>.15 and collar==0
            if wrong or float_hold:held.add(r['id'])
            witness.append(dict(age=age,id=r['id'],actual_collar_contact_count=collar,actual_other_source_strict_crossing_count=len(wrong),actual_other_source_crossings=wrong,actual_float_hold=bool(float_hold),actual_actual_triangle_pairs=count))
            active.append((r,P))
        for i,(a,P) in enumerate(active):
            for b0,Q in active[i+1:]:
                hit,count=contact(P,Q)
                if hit:held.add(a['id']);held.add(b0['id']);witness.append(dict(age=age,pair=[a['id'],b0['id']],actual_sibling_strict_crossing_count=len(hit),actual_pairs=count))
    good=[r for r in rows if r['id']not in held];out.mkdir(mode=0o700);raw=J(good);fact=dict(scope='Independent Japanese Maple true early opposite axillary short woody shoots. Actual pose and real host collar contact vs strict non-collar wood intersections at sampled dates, old 315 welded axes/2648 leaf actors untouched. Native/art acceptance pending.',actual_source_parent_geometry_sha256=H(b),actual_juvenile_source_sha256=H(j),actual_tested_new_shoot_count=len(rows),actual_accepted_new_shoot_count=len(good),actual_held_shoot_ids=sorted(held),actual_new_leaf_source_count=sum(len(r['actual_local_own_leaf_rows'])for r in good),actual_source_witness_rows=witness,actual_new_shoot_source_sha256=H(raw),actual_new_shoot_source_bytes=len(raw),actual_candidate_ready=len(good)>=4)
    if fact['actual_candidate_ready']:(out/'new-juvenile-axillary-shoots.json').write_bytes(raw)
    (out/('source-proof.json'if fact['actual_candidate_ready']else'held-proof.json')).write_bytes(J(fact));print(json.dumps({k:v for k,v in fact.items()if k!='actual_source_witness_rows'},sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('cache','juvenile','out')];q=a.parse_args();main(q.cache,q.juvenile,q.out)
