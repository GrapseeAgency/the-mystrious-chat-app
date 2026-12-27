"""Independent R53 actual young rooted mesh and closed parent tube volume
witnesses. Real source age interpolation; only early critical source ages.
No artistic/native claim. Holds every true newly unseated branch or support
normal inversion, and exposed far roots at actual frame-43 age."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from derive_d6_actual_juvenile_cambium_r5 import build,world_scales,radial_gain,child_gain,root_pose,interp_axis,actual_grade,faces
def H(r):return hashlib.sha256(r).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False,default=lambda x:x.item() if isinstance(x,np.generic)else (_ for _ in ()).throw(TypeError(type(x))))+'\n').encode()
def tube(R):
    n,s=R.shape[:2];x=[]
    for j in range(n-1):
        for k in range(s):
            k1=(k+1)%s;a=R[j,k];b=R[j,k1];c=R[j+1,k1];d=R[j+1,k];x.extend([(a,b,c),(a,c,d)])
    for k in range(1,s-1):x.extend([(R[0,0],R[0,k+1],R[0,k]),(R[-1,0],R[-1,k],R[-1,k+1])])
    return np.asarray(x)
def inside(points,tri):
    # Two fixed generic ray directions, exact triangle crossings away from
    # edge degeneracies; disagreement explicitly held as ambiguous.
    v0=tri[:,0];e1=tri[:,1]-v0;e2=tri[:,2]-v0;answers=[]
    for direction in (np.array([.8347,.4123,.3651]),np.array([-.3821,.815,.455])):
        h=np.cross(direction,e2);det=np.sum(e1*h,axis=1);valid=np.abs(det)>1e-18;inv=np.zeros_like(det);inv[valid]=1/det[valid];s=points[:,None]-v0;u=np.sum(s*h,axis=2)*inv;q=np.cross(s,e1);v=np.sum(q*direction,axis=2)*inv;t=np.sum(q*e2,axis=2)*inv
        hit=valid&(u>=0)&(v>=0)&(u+v<=1)&(t>1e-9);answers.append(np.count_nonzero(hit,axis=1)%2==1)
    return answers[0]&answers[1],np.count_nonzero(answers[0]!=answers[1])
def main(cache,root,src,out):
    assert not out.exists();D=json.loads((cache/'source-expectations.json').read_bytes());z=json.loads((src/'derived-only-proof.json').read_bytes());assert H((cache/'source-expectations.json').read_bytes())==z['actual_original_d6_source_sha256'];P=build('spruce');B=D['blueprint'];Q=D['branches'];A=D['source_ledger']['genome_axes'];grade=actual_grade(D['terrain']);rootids=list(range(32,39));rt={i:dict(A[i],origin=interp_axis(A[0],A[i]['socket']).tolist())for i in rootids}
    tt=(src/'trunk-cambial-targets.f32').read_bytes();bt=(src/'support-cambial-targets.f32').read_bytes();assert H(tt)==z['actual_trunk_key_data_sha256']and H(bt)==z['actual_support_key_data_sha256'];ages=np.array(z['actual_age_rows']);T=np.asarray(B['thin'],'f8');F=np.asarray(B['full'],'f8');K=np.frombuffer(tt,'<f4').reshape(len(ages),-1,3);ids={r['axis']:r for r in z['actual_support_records']};R={i:np.frombuffer(bt[q['offset']:q['offset']+q['bytes']],'<f4').reshape(len(ages),-1,3)for i,q in ids.items()};base={int(i):np.asarray(q['thin'],'f8')for i,q in Q.items()};full={int(i):np.asarray(q['full'],'f8')for i,q in Q.items()};owners=np.array([r['owner']for r in B['rings']]);p0={i:np.asarray(P.xyz(i))for i in P.main};tri={i:faces(Q[str(i)])for i in ids}
    def interp(k,a):
        j=min(len(ages)-2,max(0,int(np.searchsorted(ages,a,'right')-1)));u=(a-ages[j])/(ages[j+1]-ages[j]);return k[j].astype('f8')*(1-u)+k[j+1].astype('f8')*u
    def old(i,a):
        b=P.axes[i];q=Q[str(i)];t=base[i];f=full[i];n=q['sides'];g=child_gain(b,a)
        if i in rootids:return root_pose(q,rt[i],a,grade,A[0])[0]
        if str(b.parent)in Q:
            x=t.copy();x[n:]=f[n:];v=t.copy();v[:n]=f[:n];return t+(x-t)*g+(v-t)*child_gain(P.axes[b.parent],a)
        return t+(f-t)*g
    ds=8;weights=np.asarray([(u/ds,v/ds,1-(u+v)/ds)for u in range(ds+1)for v in range(ds+1-u)]);held=[];reports=[]
    socket={x['axis']:x for x in z['actual_source_root_socket_rows']};assert set(socket)==set(rootids)
    samples=sorted(set([.85,1.2,1.4,1.8,2.1,2.8,3.33,4.5,6.2,8.,13.2,19.5,34.2]+[a for a in ages if .73<a<4.5]+[(a+b)/2 for a,b in zip(ages[:-1],ages[1:])if .73<a<b<4.5]))
    for a in samples:
        sc=world_scales(P,a);o={}
        for i,b in enumerate(P.axes):o[i]=np.zeros(3)if b.parent<0 else o[b.parent]+sc[b.parent]*np.asarray(P.axes[b.parent].at(b.socket))
        original={i:x.copy()for i,x in o.items()}
        for i,x in socket.items():
            u=np.clip((a-5.)/14.5,0,1);release=1-u*u*(3-2*u);v=np.clip((a-1.1)/1.7,0,1);crest=.0025*v*v*(3-2*v);dz=(x['actual_early_target_root_socket_z']+crest-x['actual_original_root_socket_xyz'][2])*release
            o[i]=o[i]+np.array([0.,0.,dz*sc[0]])
            h=float(o[i][2]-grade(np.asarray([o[i][:2]]))[0][0])
            if .85<=a<=4.5 and abs(h-(.00075+crest))>.00008:held.append(dict(age=a,axis=i,reason='actual_root_socket_grade_error',height=h))
        v=T+(F-T)*radial_gain(a);new=v+interp(K,a)-T
        B0=v.reshape(-1,32,3);B1=new.reshape(-1,32,3);W0=np.array([o[int(i)]+sc[int(i)]*(B0[j]-p0[int(i)])for j,i in enumerate(owners)]);W1=np.array([o[int(i)]+sc[int(i)]*(B1[j]-p0[int(i)])for j,i in enumerate(owners)]);w0={};w1={};trn=0;normal=1.;rootrows=[];measures=[];source_excess=0.
        for i in ids:
            b=P.axes[i]
            if not b.birth<a<b.retirement:continue
            ov=old(i,a);nv=ov+interp(R[i],a)-base[i];s=Q[str(i)]['sides'];w0[i]=original[i]+sc[i]*ov.reshape(-1,s,3);w1[i]=o[i]+sc[i]*nv.reshape(-1,s,3)
            q=ov[tri[i]];r=nv[tri[i]];x=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);y=np.cross(r[:,1]-r[:,0],r[:,2]-r[:,0]);n=np.sum(x*y,axis=1)/np.maximum(1e-24,np.linalg.norm(x,axis=1)*np.linalg.norm(y,axis=1));normal=min(normal,float(n.min()));trn+=len(n)
            if n.min()<=0:held.append(dict(age=a,axis=i,reason='actual_support_triangle_flip',dot=float(n.min())))
            source_excess=max(source_excess,float(np.max(np.linalg.norm(nv-ov,axis=1))))
            if i in rootids:
                m=w1[i].reshape(-1,3)[tri[i]];m=np.einsum('ijk,lj->ilk',m,weights);h=m[:,:,2]-grade(m[:,:,:2])[0];r=np.linalg.norm(m[:,:,:2],axis=2);visible=h>.002;vr=float(r[visible].max())if visible.any()else 0.;tip=float(np.max(w1[i][-1,:,2]-grade(w1[i][-1,:,:2])[0]));rootrows.append(dict(axis=i,actual_visible_radius_m=vr,actual_max_grade_tip_m=tip,actual_root_grade_triangle_samples=h.size))
                if a==2.8 and (vr>.0351 or tip>-.002):held.append(dict(age=a,axis=i,reason='actual_f43_root_visible_far_or_tip',visible_radius=vr,tip=tip))
                if .85<=a<=4.5 and tip>.001:held.append(dict(age=a,axis=i,reason='actual_early_tip_above_grade',tip=tip))
        for i,r in w1.items():
            b=P.axes[i];p=b.parent
            if p in P.main:
                k=P.main.index(p);sel=np.isin(owners,P.main[max(0,k-1):k+2]);p0x,p1x=W0[sel],W1[sel]
            elif p in w1:p0x,p1x=w0[p],w1[p]
            else:continue
            if len(p1x)<2:continue
            # Test actual root/branch proximal ring vertices and centroid +
            # representative finite face-edge points. At real parent surface
            # seat, at least one actual child boundary or centre inside.
            def proximal(q):
                r=q[:min(3,len(q))];return np.concatenate((r.reshape(-1,3),r.mean(1),.5*(r+np.roll(r,1,axis=1)).reshape(-1,3)))
            inside0,amb0=inside(proximal(w0[i]),tube(p0x));inside1,amb1=inside(proximal(w1[i]),tube(p1x));b0=int(inside0.sum());b1=int(inside1.sum())
            if a<7 and b0>0 and b1==0:held.append(dict(age=a,axis=i,reason='actual_parent_volume_seat_lost',old=b0,new=b1,ambiguous=amb1))
            measures.append(dict(axis=i,old=b0,new=b1,ambiguous=amb1))
        if source_excess>.35:held.append(dict(age=a,reason="actual_local_shape_correction_exceeds_bounded_limit",meters=source_excess))
        if a==2.8 and not any(r["actual_visible_radius_m"]>.004 for r in rootrows):held.append(dict(age=a,reason="all_actual_juvenile_root_crests_buried"))
        reports.append(dict(age=a,actual_support_triangle_count=trn,actual_min_support_triangle_dot=normal,actual_root_grade_rows=rootrows,actual_parent_volume_rows=measures,actual_max_absolute_local_source_delta_m=source_excess))
        print('actual R53 exact young source',a,'holds',len(held),flush=True)
    out.mkdir(mode=0o700);q=dict(scope='Actual source parent closed proximal section ray parity, finite actual root triangle grade plus actual support normals. Juvenile critical dates only; native and full interstage source contact proof pending.',actual_source_r53_derivation_sha256=H((src/'derived-only-proof.json').read_bytes()),actual_sampled_ages=len(samples),actual_held_rows=held,actual_reports=reports,actual_candidate_ready=not held)
    (out/('source-proof.json'if not held else'held-proof.json')).write_bytes(J(q));print(json.dumps({k:v for k,v in q.items()if k not in ('actual_reports','actual_held_rows')},sort_keys=True),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('cache','root','src','out')];q=p.parse_args();main(q.cache,q.root,q.src,q.out)
