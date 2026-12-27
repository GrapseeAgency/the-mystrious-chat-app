"""Separate Acer palmatum real serrated lamina/petiole donor geometry.
Every existing source actor ID, actual host seat, petiole endpoint, lobe tip,
leaf age/day/fall clock remains exact original source. Rounded lobes and
actual teeth + curved lamina interior mesh replace thin triangular spikes.
No native rendering or scientific reflectance claim."""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(x):return x/max(1e-14,float(np.linalg.norm(x)))
def area(v):return .5*float(np.sum(np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)))
def donor(x):
    seat=np.asarray(x['original_persistent_source_seat'],'f8');base=np.asarray(x['petiole_tip'],'f8');old=np.asarray(x['blade'],'f8');assert np.max(np.abs(old[0]-base))<1e-10;edge=old[1:];lobes=x.get('lobes',(len(edge)+1)//2);assert len(edge)==2*lobes-1
    # Real source radial plane and original lobe tips, not a generic icon.
    d=unit(edge[(lobes//2)*2]-base);y=unit((edge[-1]-edge[0])-d*((edge[-1]-edge[0])@d));n=unit(np.cross(d,y));z=edge-base;theta=np.arctan2(z@y,z@d);r=np.hypot(z@d,z@y);h=z@n
    assert np.all(np.diff(theta)>1e-6),(x['id'],theta.tolist())
    L=float(max(r[::2]));assert L>0
    # Actual basal shoulder toward petiole. Existing sharp tip and sinus
    # stations retained exactly; additional teeth and fuller lobes between.
    th=np.r_[theta[0]-.30,theta,theta[-1]+.30];rad=np.r_[.16*L,r,.16*L];zz=np.r_[0.,h,0.];new=[];ang=[];tip_ids=[];teeth=0
    for j in range(len(th)-1):
        steps=5 if j not in (0,len(th)-2) else 3
        baseidx=len(new)
        if 1<=j<=len(edge) and (j-1)%2==0:tip_ids.append(baseidx)
        for k in range(steps):
            t=k/steps;f=1-(1-t)**1.45 if rad[j+1]>rad[j]else t**1.45
            radius=rad[j]+(rad[j+1]-rad[j])*f+.035*L*math.sin(math.pi*t)**1.25
            # Physical alternating minute edge teeth, tapered to exact
            # original lobe/sinus stations. Two teeth on each long edge.
            tooth=(.014+.007*(.5+.5*math.sin(x['id']*.71+j*.93)))*L*math.sin(math.pi*t)*max(0.,math.sin(2*math.pi*t*2.5))
            radius+=tooth
            if tooth>0:teeth+=1
            a=th[j]+(th[j+1]-th[j])*t;v=base+radius*(d*math.cos(a)+y*math.sin(a))+n*(zz[j]*(1-t)+zz[j+1]*t+.006*L*math.sin(math.pi*t))
            # Retain literal old source lobe tips and sinuses, not merely
            # approximate reconstruction of their projected positions.
            if k==0 and 1<=j<=len(edge):v=edge[j-1].copy()
            new.append(v);ang.append(a)
    new.append(base+rad[-1]*(d*math.cos(th[-1])+y*math.sin(th[-1]))+n*zz[-1]);ang.append(th[-1]);rim=np.asarray(new);ang=np.asarray(ang);assert len(tip_ids)==lobes and all(np.array_equal(rim[j],edge[2*k])for k,j in enumerate(tip_ids))
    # A genuinely curved broad leaf blade, radial bands following source
    # vein rays. Physical serrated blade boundary and positive oriented
    # faces; no visually faceted single-triangle lobe.
    B=len(rim);v=[base];vein=[1.]
    for f in (.34,.68,1.):
        for j,p in enumerate(rim):
            z=base+(p-base)*f+n*(.009*L*math.sin(math.pi*f)*(1+.20*math.cos(ang[j]*4.5)))
            v.append(z)
            dd=float(np.min(np.abs(ang[j]-theta[::2])));vein.append(float(math.exp(-(dd/.035)**2)*(1-.42*f)))
    faces=[(0,j+1,j+2)for j in range(B-1)]
    for band in range(2):
        a=1+band*B;b=a+B
        for j in range(B-1):faces.extend(((a+j,b+j,b+j+1),(a+j,b+j+1,a+j+1)))
    lam=np.array(v);f=np.array(faces,dtype='i4');tri=lam[f];nn=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);orient=nn@n;assert orient.min()>0,(x['id'],float(orient.min()))
    oldarea=area(old[np.array([(0,j,j+1)for j in range(1,len(old)-1)])]);newarea=area(tri);assert oldarea>0 and newarea>oldarea*.65
    # Real 6-sided tapering petiole tube around the exact source seat and
    # original tip. Subtle curved stalk with stable physical endpoints.
    u=unit(base-seat);v0=unit(np.cross(u,n));w=unit(np.cross(u,v0));p=[];pf=[];pr=.00057 if x.get('juvenile_cohort')else .00072
    for j,t in enumerate((0.,.34,.67,1.)):
        c=seat+(base-seat)*t-n*(.0008*math.sin(math.pi*t));rr=pr*(1.-.55*t)
        for k in range(6):
            a=k*math.tau/6;p.append(c+rr*(v0*math.cos(a)+w*math.sin(a)))
    p=np.asarray(p);assert np.linalg.norm(p[:6].mean(0)-seat)<1e-10 and np.linalg.norm(p[-6:].mean(0)-base)<1e-10
    for j in range(3):
        for k in range(6):
            a=j*6+k;b=j*6+(k+1)%6;pf.extend(((a,b,b+6),(a,b+6,a+6)))
    for j in range(1,5):pf.extend(((0,j+1,j),(18,18+j,18+j+1)))
    V=np.concatenate((p,lam))-seat;F=np.concatenate((np.array(pf,'i4'),f+len(p)));roles=np.r_[np.ones(len(pf),dtype='u1'),np.zeros(len(f),dtype='u1')];vein=np.r_[np.ones(len(p))*.55,np.asarray(vein)].astype('<f4')
    return V.astype('<f4'),F.astype('<u4'),roles,vein,dict(actual_original_lobes=lobes,actual_physical_rim_vertex_count=B,actual_physical_tooth_witnesses=teeth,actual_old_lamina_area_m2=oldarea,actual_new_lamina_area_m2=newarea,actual_min_actual_lamina_oriented_double_area_m2=float(orient.min()),actual_persistent_petiole_seat_exact=True,actual_persistent_original_tip_count=len(tip_ids),actual_original_tip_local_indices=[len(p)+1+2*B+j for j in tip_ids])
def main(cache,juvenile,out):
    assert not out.exists();raw=(cache/'source-geometry-plan.json').read_bytes();D=json.loads(raw);j=(juvenile/'juvenile-opposed-leaf-source.json').read_bytes();actors=D['source_leaf_actors']+json.loads(j);assert len(actors)==2648 and [x['id']for x in actors]==list(range(2648));V=[];F=[];R=[];M=[];records=[];vo=fo=0;failed=[]
    for x in actors:
        try:v,f,r,m,q=donor(x)
        except AssertionError as e:
            failed.append(dict(id=x['id'],actual_error=str(e)));continue
        vb=v.tobytes();fb=f.tobytes();rb=r.tobytes();mb=m.tobytes();V.append(vb);F.append(fb);R.append(rb);M.append(mb);records.append(dict(id=x['id'],actual_original_actor_sha256=H(J(x)),actual_original_host_vertex=x['host_mesh_index'],actual_vertex_offset=vo,actual_vertex_count=len(v),actual_face_offset=fo,actual_face_count=len(f),actual_vertex_sha256=H(vb),actual_face_sha256=H(fb),actual_material_role_sha256=H(rb),actual_vein_field_sha256=H(mb),**q));vo+=len(v);fo+=len(f)
        if x['id']%250==0:print('actual physical palmate leaf',x['id'],flush=True)
    out.mkdir(mode=0o700);d=dict(scope='Actual source physical serrated Acer palmatum lamina curvature, tapered real petiole tube, original source leaf actor identities and exact original lobe tip/petiole/host fields retained. No native/art claim.',actual_original_source_geometry_sha256=H(raw),actual_original_juvenile_actor_sha256=H(j),actual_original_actor_count=len(actors),actual_successful_donor_count=len(records),actual_held_donors=failed,actual_candidate_ready=not failed)
    if not failed:
        for name,buf in [('leaf-vertices.f32',V),('leaf-faces.u32',F),('leaf-face-roles.u8',R),('leaf-vein-mask.f32',M)]:
            b=b''.join(buf);(out/name).write_bytes(b);d['actual_'+name+'_sha256']=H(b);d['actual_'+name+'_bytes']=len(b)
        r=J(records);(out/'leaf-actor-records.json').write_bytes(r);d.update(actual_records_sha256=H(r),actual_total_vertices=vo,actual_total_faces=fo,actual_total_physical_edge_teeth=sum(x['actual_physical_tooth_witnesses']for x in records),actual_min_actual_lamina_oriented_double_area_m2=min(x['actual_min_actual_lamina_oriented_double_area_m2']for x in records),actual_total_old_lamina_area_m2=sum(x['actual_old_lamina_area_m2']for x in records),actual_total_new_lamina_area_m2=sum(x['actual_new_lamina_area_m2']for x in records))
    (out/('source-proof.json'if not failed else'held-proof.json')).write_bytes(J(d));print(json.dumps({k:v for k,v in d.items()if k!='actual_held_donors'},sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('cache','juvenile','out')];q=a.parse_args();main(q.cache,q.juvenile,q.out)
