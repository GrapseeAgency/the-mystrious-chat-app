"""New growth-aware Spruce root shape on exactly regenerated D6 source.
No D9/D10 native ancestry, local cache or historic art is claimed recovered.
Keep all seven original axes/roots, same individual geometry IDs, parent
socket and original radial/extension clocks. Mature pose is exactly D6;
young root curves gradually sink into actual triangulated ground, with
cross sections kept rigid. Pure rest-axis source diagnostics only.
"""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'eucalyptus-github-reconstruction-r1'))
from positive_root_chart_from_replayed_e5 import actual_grade

def H(x):return hashlib.sha256(x).hexdigest()
def js(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def smooth(x):x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def unit(v):return v/max(1e-15,float(np.linalg.norm(v)))
def rotation(a,b):
    a,b=unit(a),unit(b);c=float(np.clip(a@b,-1,1));v=np.cross(a,b);s=float(np.linalg.norm(v));assert c>-.98
    if s<1e-12:return np.eye(3)
    x,y,z=v;K=np.array([[0,-z,y],[z,0,-x],[-y,x,0.]]);return np.eye(3)+K+K@K*((1-c)/(s*s))
def faces(Q):
    a=[]
    for f in Q['faces']:
        if len(f)==4:
            i,j,k,l=f;a.extend(((i,j,k),(i,k,l),(i,j,l),(j,k,l)))
        else:
            for j in range(1,len(f)-1):a.append((f[0],f[j],f[j+1]))
    return np.asarray(a,dtype=np.int32)
def evaluate(V,F,grade,o):
    q=V[F];sample=np.concatenate((q,q.mean(1)[:,None,:],.5*(q+np.roll(q,1,axis=1))),axis=1);h=sample[:,:,2]-grade(sample[:,:,:2])[1];r=np.linalg.norm(sample[:,:,:2]-o[:2],axis=2);above=h>.004;N=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);length=np.linalg.norm(N,axis=1)
    return dict(above=int(np.count_nonzero(above)),total=int(above.size),above_far=int(np.count_nonzero(above&(r>.08))),visible_radius_m=float(r[above].max())if above.any()else 0.,max_crest_m=float(h.max()),cross_min=float(length.min()))
def pose(Q,root,age,grade,axis0):
    nr,ns=Q['rings'],Q['sides'];T=np.asarray(Q['thin'],'f8').reshape(nr,ns,3);F=np.asarray(Q['full'],'f8').reshape(nr,ns,3);a=float(np.clip(age/34.2,0,1));g=a*(.6+.4*a);V=T+(F-T)*g;parent=max(.000035,float(smooth((age-axis0['birth'])/axis0['extension'])));s=parent*max(.000035,float(smooth((age-root['birth'])/root['extension'])));origin=np.asarray(root['origin'],'f8')*parent
    old=V*s+origin;C=V.mean(1);new=C.copy();young=float(smooth((age-.73)/.42)*(1-smooth((age-4.7)/14.8)))
    if young==0:return V.reshape(-1,3),old.reshape(-1,3),s,origin,young
    for j in range(1,nr):
        u=j/(nr-1);center=origin+s*C[j];rr=float(np.linalg.norm(V[j]-C[j],axis=1).max())*s
        # Use actual same original terrain surface lower of both diagonals.
        X=np.array([center[:2]+np.array([i,k])*rr for i,k in ((0,0),(1,0),(-1,0),(0,1),(0,-1))]);soil=float(grade(X)[0].min())
        # Thin exposed juvenile proximal root collar narrows naturally,
        # deeper local drop only after actual root emergence. Preserve seat.
        fade=float(smooth((u-.045)/.20));target=soil-rr-(.004+.004*fade)
        need=max(0.,center[2]-target);new[j,2]-=min(need/s,.24)*young*fade
    # Preserve true original radial profiles by rotating the complete
    # actual 14-sided cross-section tangent; no pinching/stretching noise.
    X=V.copy()
    for j in range(1,nr):
        j0=max(0,j-1);j1=min(nr-1,j+1);R=rotation(C[j1]-C[j0],new[j1]-new[j0]);X[j]=new[j]+(V[j]-C[j])@R.T
    assert np.array_equal(X[0],V[0]);assert np.max(np.abs(np.linalg.norm(X-new[:,None,:],axis=2)-np.linalg.norm(V-C[:,None,:],axis=2)))<1e-10
    assert np.all(np.linalg.norm(np.diff(new,axis=0),axis=1)>1e-8)
    return X.reshape(-1,3),(X*s+origin).reshape(-1,3),s,origin,young

def interp_axis(a,t):
    q=np.asarray(a['points'],'f8');v=min(.999999999,max(0.,float(t)))*(len(q)-1);i=int(v);return q[i]*(1-v+i)+q[i+1]*(v-i)
def main(cache,out):
    assert not out.exists();raw=(cache/'source-expectations.json').read_bytes();proof=json.loads((cache/'replay-proof.json').read_bytes());assert H(raw)==proof['local_cache_sha256'];S=json.loads(raw);A=S['source_ledger']['genome_axes'];rid=list(range(32,39));grade=actual_grade(S['terrain']);axis0=A[0];R={i:dict(A[i],origin=interp_axis(axis0,A[i]['socket']).tolist())for i in rid};times=sorted(set([.73,.80,.85,1.2,1.8,2.8,3.33,4.5,6.2,13.2,19.5,23.2,34.2]+list(np.linspace(.73,19.5,185))))
    report=[];packed=[];held=[];new_total=0;old_total=0
    for i in rid:
        Q=S['branches'][str(i)];N=len(Q['thin']);f=faces(Q);T=np.asarray(Q['thin'],'f8');F=np.asarray(Q['full'],'f8');best=[];local=[]
        for age in times:
            rawnew,new,s,o,weight=pose(Q,R[i],age,grade,axis0);g=float(np.clip(age/34.2,0,1));g=g*(.6+.4*g);old=T+(F-T)*g;world=old*s+o
            x=evaluate(world,f,grade,o);y=evaluate(new,f,grade,o);tip=new[-Q['sides']:];new_tip=float(np.max(tip[:,2]-grade(tip[:,:2])[0]));old_tip=float(np.max(world[-Q['sides']:,2]-grade(world[-Q['sides']:,:2])[0]));
            # No new distant exposure or worse root-tip burial. Compare exact
            # old inherited early source, don't promise inactive source stock.
            if age>.73 and (y['above_far']>x['above_far'] or new_tip>old_tip+.0001 or y['cross_min']<x['cross_min']*.03):held.append(dict(root=i,age=float(age),before=x,after=y,old_tip=old_tip,new_tip=new_tip))
            if age in (2.8,):old_total+=x['above_far'];new_total+=y['above_far'];best.append(dict(age=float(age),before=x,after=y,old_tip=old_tip,new_tip=new_tip))
            delta=(rawnew-old).astype('<f4');assert np.all(delta[:Q['sides']]==0)
            if age>=19.5:assert np.array_equal(delta,np.zeros_like(delta))
            local.append(delta)
        packed.append(np.stack(local));report.append(dict(root_axis=i,actual_source_vertex_count=N,actual_original_first_ring_preserved=True,all_mature_ages_exact=True,actual_young_design_witnesses=best))
    out.mkdir(mode=0o700)
    status=dict(scope='Actual restored D6 pure rest-source root pose over dense ages. No native, historical D9, art or actual device claim.',source_cache_sha256=H(raw),source_replay_sha256=H((cache/'replay-proof.json').read_bytes()),actual_age_date_count=len(times),actual_source_roots=report,actual_replayed_root_axis_count=7,actual_old_young_far_exposure_witnesses=old_total,actual_new_young_far_exposure_witnesses=new_total,actual_held_age_count=len(held),actual_held_source_rows=held[:50],actual_candidate_ready=not held and new_total<old_total*.50)
    if status['actual_candidate_ready']:
        data=b''.join(x.astype('<f4').tobytes()for x in packed);(out/'root-delta-pose-cache.f32').write_bytes(data);status.update(actual_candidate_local_bytes=len(data),actual_candidate_local_sha256=H(data),actual_key_age_years=times)
    (out/('source-proof.json'if status['actual_candidate_ready']else'held-proof.json')).write_bytes(js(status));print(json.dumps({k:v for k,v in status.items()if k not in ('actual_held_source_rows','actual_source_roots','actual_key_age_years')},indent=2),flush=True)
if __name__=='__main__':
    arg=argparse.ArgumentParser();arg.add_argument('cache',type=Path);arg.add_argument('out',type=Path);q=arg.parse_args();main(q.cache,q.out)
