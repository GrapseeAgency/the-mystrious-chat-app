"""R579 actual local needle/branch-collar source relief.
Remaining R578 contacts are with distinct woody daughter stems, not own host.
Preserve every needle's original identity, length, four-angled blade, radius
and original source clock. Move only the affected true living host seats along
nearby actual ring chart around occupied daughter-branch root. No deleted donors.
"""
import argparse,json,math,sys
from pathlib import Path
import numpy as np
from spruce_actual_linked_needle_surface_r577 import D6,H,raw,unit,triangles,geom,clashes,capture,ray_tri
from spruce_actual_linked_needle_posture_r578 import act,rodr,around

def chart(host,t,side=None):
    points=host['v'].reshape(4,6,3);cent=points.mean(1);q=t*3;j=min(2,int(q));f=q-j;c=cent[j]*(1-f)+cent[j+1]*f;tan=unit(cent[j+1]-cent[j]);return c,tan

def true_seat(host,t,side):
    c,tan=chart(host,t);side=unit(side-tan*(side@tan));r=[]
    for d in (0,1):
        vals=[x for tri in host['t'][d]if (x:=ray_tri(c,side,tri)) is not None];assert vals;r.append(min(vals))
    radius=min(r);return c+side*(radius-min(.000035,.06*radius)),side,tan

def main(src,up,proof,out):
    sys.path.insert(0,str(src));sys.dont_write_bytecode=True
    import crown_modules as C
    raw0=up.read_bytes();u=json.loads(raw0);p=json.loads(proof.read_bytes());assert H(raw0)==p['source_sha256']=='76fc66d56d71daaef243aade1371867237c2ccf164ec6ff292cbe6d060cb9379'
    results=[];alltemplates=[]
    for var in (0,1):
        original,w,a=capture(C,var);r=u['templates'][var];old=r['donors'];prior=p['templates'][var];assert len(old)==len(a)
        wood=[];V=np.asarray(original.vertices,'<f8')
        for h in w:
            i,j=h['vertex'];k,l=h['face'];wood.append(act(V[i:j],[tuple(x-i for x in q)for q in original.faces[k:l]]))
        d=[act(np.asarray(x['vertices'],'<f8'),[tuple(q)for q in x['faces']])for x in old];before=[x['v'].copy()for x in d]
        def hits(i,candidate,allpeers=True):
            who=[];peers=[];narrow=0
            def overlap(a,b):return np.all(a['hi']>=b['lo'])and np.all(a['lo']<=b['hi'])
            for j,h in enumerate(wood):
                if not overlap(candidate,h):continue
                rr=[]
                for fan in (0,1):
                    x,y,n=clashes(candidate['t'][fan],h['t'][fan]);narrow+=n;f=candidate['face'][fan][x]
                    if j==old[i]['host']:f=f[~np.isin(f,[0,1,2,3,13])]
                    if len(f):rr.append([fan,len(f)])
                if rr:who.append([j,rr])
            if who and not allpeers:return who,peers,narrow
            lo=np.stack([x['lo']for x in d]);hi=np.stack([x['hi']for x in d]);js=np.flatnonzero(np.all(hi>=candidate['lo'],axis=1)&np.all(lo<=candidate['hi'],axis=1)&(np.arange(len(d))!=i))
            for j in js:
                h=d[j];rr=[]
                for fan in (0,1):
                    x,y,n=clashes(candidate['t'][fan],h['t'][fan]);narrow+=n
                    if len(x):rr.append([fan,len(x)])
                if rr:peers.append([int(j),rr])
            return who,peers,narrow
        target=set(x[0]for x in prior['actual_wood_hold_rows'])|{i for x in prior['actual_peer_hold_rows']for i in x[:2]};changes=[];attempts=0;narrow=0
        # First address the real woody daughter conflicts; a paired nearby
        # needle need not move if the actual occupying actor moves out.
        priority=sorted(target,key=lambda i:(i not in {x[0]for x in prior['actual_wood_hold_rows']},i))
        for i in priority:
            wh,ph,n=hits(i,d[i]);narrow+=n
            if not wh and not ph:continue
            leaf=old[i];h=wood[leaf['host']];t0=leaf['station'];c,tan=chart(h,t0);root=np.asarray(leaf['new_seat']);side=unit(root-c);side=unit(side-tan*(side@tan));local=before[i]-root;L=C.path_length(w[leaf['host']]['path']);station_step=.0027/L;best=None
            # Use calibrated millimetre-scale local root displacement, no arbitrary
            # change in branch length or needle size. A whole needle is rigid.
            candidates=[]
            for step in (0.,.5,-.5,1.,-1.,1.5,-1.5,2.,-2.,3.,-3.,4.,-4.):
                t=t0+step*station_step
                if not .05<t<.965:continue
                c1,tan1=chart(h,t);side1=rodr(tan,tan1,side[None,:])[0];v1=rodr(tan,tan1,local)
                for az in (0.,15.,-15.,30.,-30.,45.,-45.,60.,-60.,90.,-90.,120.,-120.):
                    if step==0 and az==0:continue
                    ang=math.radians(az);sn=around(tan1,ang,side1[None,:])[0];seat,rd,tan1=true_seat(h,t,sn);stretch=seat+around(tan1,ang,v1)
                    score=np.linalg.norm(seat-root)+.000015*abs(az)+.00020*abs(step)
                    candidates.append((score,t,az,step,seat,rd,stretch))
            for score,t,az,step,seat,rd,vv in sorted(candidates,key=lambda z:z[0]):
                can=act(vv,d[i]['f']);attempts+=1;wh,ph,n=hits(i,can,False);narrow+=n
                if wh or ph:continue
                best=(score,t,az,step,seat,rd,can);break
            if best is None:continue
            score,t,az,step,seat,rd,can=best;err=np.max(np.abs(np.linalg.norm(before[i][:,None,:]-before[i][None,:,:],axis=2)-np.linalg.norm(can['v'][:,None,:]-can['v'][None,:,:],axis=2)));assert err<1e-12;geom(can['v'],can['f']);assert np.linalg.norm(can['v'][:4].mean(0)-seat)<1e-12;d[i]=can;changes.append(dict(id=i,host=leaf['host'],old_station=t0,new_station=t,new_seat=seat.tolist(),old_seat=root.tolist(),actual_root_displacement_m=float(np.linalg.norm(seat-root)),circumferential_rotation_degrees=az,original_internode_steps=step,rigid_distance_error_m=float(err)))
        ww=[];pp=[]
        for i,x in enumerate(d):
            wh,ph,n=hits(i,x);narrow+=n;ww.extend([i,j,r]for j,r in wh);pp.extend([i,j,r]for j,r in ph if j>i)
        changed={x['id']:x for x in changes};assert all(np.array_equal(d[i]['v'],before[i])for i in range(len(d))if i not in changed);assert not any(x[0]in changed for x in ww)and not any(x[0]in changed or x[1]in changed for x in pp)
        new=[]
        for oldrow,x in zip(old,d):
            q=dict(oldrow);q['vertices']=x['v'].tolist()
            if q['id']in changed:
                z=changed[q['id']];q['prior_station']=q['station'];q['prior_seat']=q['new_seat'];q['station']=z['new_station'];q['new_seat']=z['new_seat']
            new.append(q)
        verts=np.concatenate([x['v']for x in wood]+[x['v']for x in d]);alltemplates.append(dict(variant=var,vertices=verts.tolist(),faces=r['faces'],roles=r['roles'],donors=new));results.append(dict(variant=var,total_original_donors=len(d),actual_reseated_needles=changes,prior_wood_hold_count=len(prior['actual_wood_hold_rows']),prior_peer_hold_count=len(prior['actual_peer_hold_rows']),actual_wood_hold_rows=ww,actual_peer_hold_rows=pp,unchanged_needle_donors=len(d)-len(changes),narrow_triangle_pair_checks=narrow,actual_candidate_attempts=attempts,geometry_sha256=H(verts.astype('<f8').tobytes())))
        print('variant',var,'actual local seats',len(changes),'wood holds',len(ww),'peer holds',len(pp),flush=True)
    out.mkdir(exist_ok=False);b=raw(dict(scope='actual local source re-seat around literal daughter collar; no wider contact/native/optics',upstream=p['source_sha256'],templates=alltemplates));(out/'spruce-actual-linked-needle-collar-seat-r579-source.json').write_bytes(b);f=dict(scope='actual local source re-seat around literal daughter collar; no wider contact/native/optics',source_sha256=H(b),source_bytes=len(b),upstream=p['source_sha256'],templates=results,full_native_or_art=False,old_R5734_juvenile_unchanged=True);(out/'spruce-actual-linked-needle-collar-seat-r579-proof.json').write_bytes(raw(f));print(json.dumps({k:v for k,v in f.items()if k!='templates'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=D6);p.add_argument('up',type=Path);p.add_argument('proof',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.source,a.up,a.proof,a.out)
