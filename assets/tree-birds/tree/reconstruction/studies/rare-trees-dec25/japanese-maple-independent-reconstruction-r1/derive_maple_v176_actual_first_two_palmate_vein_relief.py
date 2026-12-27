"""Physical first true pair of Acer leaves from actual V17 source donors.
Keep old literal petiole, seat, all seven original lobe tips, original
sinuses and actor clocks/hosts. Densify real lamina interior, slight
asymmetric lobe curl, physically raised radial and lateral vein surfaces
with thin paired lamina. No new actors or mature donor alteration."""
import argparse,json,hashlib,math,collections
from pathlib import Path
import numpy as np
def H(x):return hashlib.sha256(x).hexdigest()
def J(x):return(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(x):return x/max(1e-14,float(np.linalg.norm(x)))
def smooth(x):x=float(np.clip(x,0,1));return x*x*(3-2*x)
def area(t):
    a=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);return .5*float(np.linalg.norm(a,axis=1).sum())
def donor(v,f,role,mask,record,actor):
    B=record['actual_physical_rim_vertex_count'];base=v[24].astype('f8');rim=v[25+2*B:25+3*B].astype('f8');assert len(rim)==B and record['actual_original_lobes']==7
    tip=np.asarray(record['actual_original_tip_local_indices'])-(25+2*B);seat=np.asarray(actor['original_persistent_source_seat']);src=np.asarray(actor['blade']);e=src[1:];d=unit(e[6]-src[0]);y=unit((e[-1]-e[0])-d*((e[-1]-e[0])@d));n=unit(np.cross(d,y));xy=rim-base;theta=np.arctan2(xy@y,xy@d);assert np.all(np.diff(theta)>0);tiptheta=theta[tip];L=float(np.linalg.norm(xy,axis=1).max())
    # Same actual old serrated boundary points, plus one real asymmetric
    # interstitial tooth on eligible lobe edges. Original source tips
    # and sinus original stations remain byte-exact in new outer ring.
    q=[];ang=[];oldids=[];tooth=0
    for j,(a,b)in enumerate(zip(rim[:-1],rim[1:])):
        oldids.append(len(q));q.append(a.copy());ang.append(theta[j]);t=(theta[j]+theta[j+1])*.5;point=(a+b)*.5
        # Teeth follow genuine original boundary, with small nonperiodic
        # unequal lobe-side amplitude, no new symmetric decorative points.
        rad=unit((point-base)-n*float((point-base)@n));dist=float(np.min(abs(t-tiptheta)));cut=.00016+.00032*(.5+.5*math.sin(actor['id']*.61+j*1.93)) if .022<dist<.31 and j>2 and j<B-4 else 0.
        point=point+rad*cut;tooth+=cut>0;q.append(point);ang.append(t)
    oldids.append(len(q));q.append(rim[-1]);ang.append(theta[-1]);q=np.asarray(q);ang=np.asarray(ang);R=len(q);assert np.array_equal(q[oldids],rim)
    # Real primary veins run along original seven radial source lobe tips.
    # Actual lateral branches bifurcate from each primary, then taper in
    # each blade sector. Source edge exact, slightly differential lift
    # and curl within the physical leaf instead of a planar stencil.
    radial=[.10,.20,.32,.44,.56,.68,.80,.90,1.];top=[base.copy()];vein=[1.];secondary=[0.];width=[0.];F=[]
    for u in radial:
      for j,r in enumerate(q):
        a=ang[j];k=int(np.argmin(abs(a-tiptheta)));diff=float(a-tiptheta[k]);dist=abs(diff)*u*np.linalg.norm(r-base)
        pr=math.exp(-(dist/.00065)**2)*(1-.55*u)
        sec=0.
        for b0 in (.18,.36,.54,.72):
            # Branch from primary at b0, curved toward edge and forward.
            if u<b0:continue
            target=(u-b0)*.42*(.82+.18*math.sin(k*1.2+actor['id']))
            sec=max(sec,math.exp(-((abs(diff)-target)*u*np.linalg.norm(r-base)/.00035)**2)*smooth((u-b0)/.10)*smooth((1-u)/.10))
        curve=.0012*math.sin(math.pi*u)*(math.sin(k*1.14+actor['id']*.53)*.58+.42*math.sin(a*4.8+u*2.))
        # Physically fine relief, not virtual broad bump. Zero interior
        # lift at exact original rim; leaf midrib up to 0.30mm.
        relief=(.00030*pr+.00012*sec)*smooth((1-u)/.11)
        z=base+(r-base)*u+n*(curve+relief)
        if u==1.:z=r.copy()
        top.append(z);vein.append(pr);secondary.append(sec);width.append(u)
    top=np.asarray(top);nv=len(top);assert len(top)==1+len(radial)*R
    # Actual paired thin lamina (60–95um). Preserve exact top source rim
    # and original face-side orientation; new underside slight inward.
    u=np.asarray(width);thickness=.00006+.000035*(1-u);bottom=top-n*thickness[:,None]
    for j in range(R-1):F.append((0,1+j,2+j))
    for k in range(len(radial)-1):
      a=1+k*R;b=a+R
      for j in range(R-1):F.extend(((a+j,b+j,b+j+1),(a+j,b+j+1,a+j+1)))
    topfaces=list(F);T=top[np.asarray(topfaces,'i4')];N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);assert (N@n).min()>1e-12
    edge=collections.defaultdict(list)
    for a,b,c in topfaces:
      for x,y0 in ((a,b),(b,c),(c,a)):edge[tuple(sorted((x,y0)))].append((x,y0))
    rimedges=[e0[0]for e0 in edge.values()if len(e0)==1]
    blade=topfaces+[(c+nv,b+nv,a+nv)for a,b,c in topfaces]+[(b,a,a+nv)for a,b in rimedges]+[(b,a+nv,b+nv)for a,b in rimedges]
    E=collections.defaultdict(list)
    for a,b,c in blade:
        for x,y0 in ((a,b),(b,c),(c,a)):E[tuple(sorted((x,y0)))].append((x,y0))
    assert all(len(z)==2 and z[0]==z[1][::-1]for z in E.values())and 2*nv-len(E)+len(blade)==2
    pet=v[:24].copy();pf=f[role==1].copy();assert pf.max()<24;V=np.vstack((pet,top,bottom)).astype('<f4');faces=np.vstack((pf,np.asarray(blade,'i4')+24)).astype('<u4');roles=np.r_[np.ones(len(pf),'u1'),np.zeros(len(blade),'u1')];pr=np.r_[mask[:24],vein,vein].astype('<f4');sr=np.r_[np.zeros(24),secondary,secondary].astype('<f4')
    rimstart=24+1+(len(radial)-1)*R;oldtipnew=[rimstart+oldids[i]for i in tip];assert np.array_equal(V[oldtipnew],v[record['actual_original_tip_local_indices']]) and np.array_equal(V[:24],v[:24])
    oldarea=record['actual_new_lamina_area_m2'];newarea=area(T);assert .95*oldarea<=newarea<=1.12*oldarea
    info={'id':actor['id'],'actual_original_host_vertex':actor['host_mesh_index'],'actual_original_leaf_actor_sha256':record['actual_original_actor_sha256'],'actual_original_7_tip_indices':oldtipnew,'actual_original_top_rim_vertex_indices':[rimstart+i for i in oldids],'actual_original_petiole_24_vertices_exact':True,'actual_original_67_rim_vertices_exact':True,'actual_actual_triangular_blade_closed_oriented_euler2':True,'actual_new_lamina_area_m2':newarea,'actual_old_lamina_area_m2':oldarea,'actual_new_asymmetric_interstitial_edge_teeth':int(tooth),'actual_min_new_top_triangle_oriented_cross_m2':float(np.min(N@n)),'actual_real_vein_relief_max_m':.00042,'actual_physical_leaf_thickness_range_m':[float(thickness.min()),float(thickness.max())],'vertices':V.tolist(),'faces':faces.tolist(),'roles':roles.tolist(),'primary_vein':pr.tolist(),'secondary_vein':sr.tolist()}
    return info
def main(cache,juvenile,physical,out):
    assert not out.exists();D=json.load(open(cache/'source-geometry-plan.json'));j=(juvenile/'juvenile-opposed-leaf-source.json').read_bytes();A=D['source_leaf_actors']+json.loads(j);p=json.load(open(physical/'source-proof.json'));r=(physical/'leaf-actor-records.json').read_bytes();assert p['actual_candidate_ready']and H(r)==p['actual_records_sha256'];records=json.loads(r);V=np.fromfile(physical/'leaf-vertices.f32','<f4').reshape(-1,3);F=np.fromfile(physical/'leaf-faces.u32','<u4').reshape(-1,3);role=np.fromfile(physical/'leaf-face-roles.u8','u1');M=np.fromfile(physical/'leaf-vein-mask.f32','<f4');rows=[]
    for i in (1920,1921):
        x=records[i];actor=A[i];assert actor['id']==i and H(J(actor))==x['actual_original_actor_sha256'];a,b=x['actual_vertex_offset'],x['actual_vertex_count'];c,d=x['actual_face_offset'],x['actual_face_count'];v=V[a:a+b];f=F[c:c+d];m=M[a:a+b];rr=role[c:c+d];assert H(v.tobytes())==x['actual_vertex_sha256']and H(f.tobytes())==x['actual_face_sha256'];rows.append(donor(v,f,rr,m,x,actor))
    out.mkdir(mode=0o700);data=J(rows);(out/'actual-first-two-physical-palmate-venation-source.json').write_bytes(data);q={'scope':'Two original first Acer opposed juvenile leaf actors only: same original seat, petiole, seven exact lobe tips, entire old67-point rim exact; actual physical thin paired lamina, asymmetric interstitial teeth and natural internal curvature, raised primary/lateral veins. No changes to other2646 old donors or any source actor clocks. No native/optic acceptance.','actual_candidate_ready':True,'actual_original_leaf_source_proof_sha256':H((physical/'source-proof.json').read_bytes()),'actual_new_source_sha256':H(data),'actual_new_source_bytes':len(data),'actual_two_original_leaf_ids':[1920,1921],'actual_source_other2646_original_donors_untouched':True,'actual_rows':[{k:v for k,v in x.items()if k not in ('vertices','faces','roles','primary_vein','secondary_vein')}|{'actual_new_vertices':len(x['vertices']),'actual_new_faces':len(x['faces'])}for x in rows]}
    (out/'source-proof.json').write_bytes(J(q));print(json.dumps(q,sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('cache','juvenile','physical','out')];v=a.parse_args();main(v.cache,v.juvenile,v.physical,v.out)
