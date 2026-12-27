"""Bounded actual V681 young leaf contact source witness, exact V61 wood keys, V62 young root and V67 solid leaf donor. Two original age landmarks; no Blender or continuous collision certification.
"""
import argparse,json,hashlib,math,struct,sys
from pathlib import Path
import numpy as np,zstandard
from audit_v68_actual_juvenile_leaf_attachment_and_branch_architecture import H,J,sha,unit
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def main(master,factory,audit,roots,cache,donor,proof,out):
    assert not out.exists()and sha(master)=='bb91aa852331a356f2d78c11b53b8c0590ee4e08639518a6b31f18bcce11d8af'
    A=json.load(open(audit));assert A['actual_master_sha256']==sha(master)and A['actual_original_actor_count']==258 and sha(factory)==A['actual_factory_sha256'];sys.path.insert(0,str(factory.parent));from architecture import build
    P=build('eucalyptus');by={}
    for r in A['actual_correction_direction_source_rows']:by.setdefault(r['owner'],[]).append(r)
    wanted={};hosts={}
    for i in by:
        b=P.axes[i]
        if b.role=='leader':name='Wood continuous bole · shared annual rings'
        elif b.role=='lateral scaffold'and (P.axes[b.parent].role=='leader'or(P.axes[b.parent].role==b.role and P.axes[P.axes[b.parent].parent].role=='leader')):name=f'Wood seamless proximal support {i:04d}'
        else:name=f'Wood {i:04d} · {b.role}'
        hosts[i]=name;wanted['ME'+name]=None
    for b in P.axes:
        if b.role=='root':
            name=f'Wood seamless proximal support {b.id:04d}';hosts[b.id]=name;wanted['ME'+name]=None
    keys={};layers={};data={};keyblocks={};dna=None
    with master.open('rb')as f:
        r=zstandard.ZstdDecompressor().stream_reader(f,read_across_frames=True);assert r.read(12)==b'BLENDER-v403'
        while(h:=r.read(24)):
            c,n,a,s,num=struct.unpack('<4siQii',h)
            if c==b'ENDB':break
            if c==b'DNA1'or s in (328,249,250,160)or a in data:
                x=r.read(n);assert len(x)==n
                if c==b'DNA1':dna=x
                elif s==328:
                    name=x[40:106].split(b'\0')[0].decode()
                    if name in wanted:
                        v,e,f,l=struct.unpack_from('<iiii',x,240);kp=struct.unpack_from('<Q',x,224)[0];off=struct.unpack_from('<Q',x,256)[0];lp=struct.unpack_from('<Q',x,1008)[0];assert name not in keys and min(v,e,f,l)>0
                        wanted[name]=(v,f,l,kp,off,lp);keys[kp]=None;layers[lp]=None;data[off]=None
                elif s==250 and a in keys:
                    first,last=struct.unpack_from('<QQ',x,264);count=struct.unpack_from('<i',x,296)[0];keys[a]=(first,last,count);keyblocks[first]=None
                elif s==249 and a in keyblocks:
                    nxt=struct.unpack_from('<Q',x,0)[0];rel=struct.unpack_from('<h',x,28)[0];ptr=struct.unpack_from('<Q',x,40)[0];name=x[48:112].split(b'\0')[0].decode();keyblocks[a]=(nxt,rel,ptr,name);data[ptr]=None
                    if nxt:keyblocks[nxt]=None
                elif s==160 and a in layers:
                    for k in range(num):
                        y=x[k*120:(k+1)*120];name=y[32:100].split(b'\0')[0]
                        if name==b'.corner_vert':
                            ptr=struct.unpack_from('<Q',y,104)[0];layers[a]=ptr;data[ptr]=None
                elif a in data:assert data[a] is None;data[a]=x
            else:
                while n:k=min(n,2**20);assert len(r.read(k))==k;n-=k
    assert dna is not None and all(x is not None for x in wanted.values())and all(x is not None for x in data.values())
    M={}
    for name,(v,f,l,kp,off,lp) in wanted.items():
        first,last,count=keys[kp];r=[];a=first
        while a:
            nxt,rel,ptr,nm=keyblocks[a];raw=data[ptr];assert len(raw)==12*v;r.append((nm,rel,np.frombuffer(raw,'<f4').reshape(v,3).astype('f8'),H(raw)));a=nxt
        assert len(r)==count and all(0<=x[1]<count for x in r);O=np.frombuffer(data[off],'<i4');C=np.frombuffer(data[layers[lp]],'<i4');assert len(O)==f+1 and len(C)==l and O[0]==0 and O[-1]==l and C.min()==(192 if name.startswith('MEWood continuous bole')else 0) and C.max()==v-1,(name,v,f,l,len(O),len(C), O[0],O[-1],C.min(),C.max())
        F=[C[a:b]for a,b in zip(O,O[1:])];T=np.array([(x[0],x[j],x[j+1])for x in F for j in range(1,len(x)-1)]);T2=np.array([(x[1],x[2],x[3])for x in F if len(x)==4]+[(x[1],x[3],x[0])for x in F if len(x)==4]+[(x[0],x[j],x[j+1])for x in F if len(x)!=4 for j in range(1,len(x)-1)]);M[name[2:]]=(r,T,H(data[off]),H(data[layers[lp]]),T2)
    root=json.load(open(roots/'source-proof.json'));rr=(roots/'young-root-foot-target.f32').read_bytes();assert H(rr)==root['actual_target_sha256'];R=np.frombuffer(rr,'<f4').reshape(-1,3).astype('f8')
    # Exact saved V61 relative key geometry; V62 root target adds only its proven isolated source key. Early dates (<12): later radial/weather relief is exactly zero.
    def pose(i,age,alt=False,t=None):
        b=P.axes[i];K,T,_,_,T2=M[hosts[i]];T=T2 if alt else T
        if b.role=='leader':
            g=age/27.5*(.6+.4*age/27.5);u=smooth((age-.8)/3.6);l=smooth((age-1.65)/1.15);r=K[0][2]+(K[1][2]-K[0][2])*g+(K[2][2]-K[1][2])*g*u+(K[3][2]-K[2][2])*g*u*l
            assert K[3][3]==root['actual_relative_key_sha256'];r+=(R-K[3][2])*smooth((age-.78)/2.02)*(1-smooth((age-4.4)/7.6));origin=np.array(P.xyz(i))
            # Only owner ring triangles can be proven exact in each leaf object's local
            # frame. All selected node rays are away from annual boundary hooks.
            mask=np.all(owners[T]==i,axis=1);return r[T[mask]]-origin
        q=K[0][2].copy();g=age/27.5*(.6+.4*age/27.5) if b.role=='root'else .26+.74*np.clip((age-b.birth)/8,0,1);q+=(K[1][2]-K[K[1][1]][2])*g
        if len(K)==3:
            parent=P.axes[b.parent];q+=(K[2][2]-K[K[2][1]][2])*(.26+.74*np.clip((age-parent.birth)/8,0,1))
        assert len(K)in (2,3);    # Source tube ring index exact: integrated support 16 sides; ordinary square
        # shoots 4 sides and ordinary lateral 8. Both sources have equal axial
        # sampling in t; evaluate actual current centroid between literal rings.
        sides=16 if hosts[i].startswith('Wood seamless')else (4 if 'shoot'in b.role else 8);ring=q.reshape(-1,sides,3).mean(1);z=t*(len(ring)-1);j=min(len(ring)-2,int(z));center=ring[j]*(1-(z-j))+ring[j+1]*(z-j);tangent=unit(ring[j+1]-ring[j])
        return q[T],center,tangent
    # Per source owner exact continuous bole vertex hook ownership: ring owner
    # is known from literal source source-expectations, validated separately.
    cacheproof=json.load(open(cache/'replay-proof.json'));assert sha(cache/'source-expectations.json')==cacheproof['actual_cache_sha256'];B=json.load(open(cache/'source-expectations.json'))['blueprint'];owners=np.asarray(B['owner']);assert len(owners)==len(R)
    # Positive distance and outward normal from actual physical host triangles.
    def ray(tri,origin,direction):
        p=tri[:,0];a=tri[:,1]-p;b=tri[:,2]-p;h=np.cross(direction,b);k=np.einsum('ij,ij->i',a,h);valid=np.abs(k)>1e-15;iv=np.zeros(len(k));iv[valid]=1/k[valid];s=origin-p;u=iv*np.einsum('ij,ij->i',s,h);q=np.cross(s,a);v=iv*(q@direction);t=iv*np.einsum('ij,ij->i',b,q);m=valid&(u>=-1e-9)&(v>=-1e-9)&(u+v<=1+1e-9)&(t>1e-7)
        if not np.any(m):return None
        ids=np.flatnonzero(m);ix=ids[np.argmin(t[ids])];return float(t[ix]),unit(np.cross(a[ix],b[ix]))
    from scipy.spatial import cKDTree
    from scipy.spatial.transform import Rotation
    V7=json.load(open(donor));assert sha(donor)=='e6fcc95153809ca2f1dde7a29d4627f458a275ffb71bd0b07d42fe0fab413227'
    Q=json.load(open(proof));assert sha(proof)=='ba091bd2f9f6433786dd485da6eb00c2f87b5a82a2d2cdbbdccf84f93fa358bd' and Q['actual_all_sampled_owner_rays_pass'] and len(Q['actual_source_actor_rows'])==258
    V=np.asarray(V7['actual_new_physical_juvenile_vertices'],'f8');TT=[];role=[]
    for face,r in zip(V7['actual_new_physical_juvenile_faces'],V7['actual_source_face_roles']):
        for j in range(1,len(face)-1):TT.append((face[0],face[j],face[j+1]));role.append(r)
    TT=np.array(TT);role=np.array(role);assert len(V)==1080
    meta={(x['owner'],x['station']):x for x in A['actual_actor_rows']}
    def sk(age):
        O={};G={}
        for b in P.axes:
            g=max(.000035,float(smooth((age-b.birth)/b.extension)))
            if b.parent<0:O[b.id]=np.zeros(3);G[b.id]=g
            else:O[b.id]=O[b.parent]+G[b.parent]*np.array(P.axes[b.parent].at(b.socket));G[b.id]=G[b.parent]*g
        return O,G
    def whole_bole(age,O,G,alt):
        K,T,_,_,T2=M['Wood continuous bole · shared annual rings'];T=T2 if alt else T;g=age/27.5*(.6+.4*age/27.5);u=smooth((age-.8)/3.6);l=smooth((age-1.65)/1.15);r=K[0][2]+(K[1][2]-K[0][2])*g+(K[2][2]-K[1][2])*g*u+(K[3][2]-K[2][2])*g*u*l;r+=(R-K[3][2])*smooth((age-.78)/2.02)*(1-smooth((age-4.4)/7.6));w=np.empty_like(r)
        for i in np.unique(owners):
            ix=owners==i;w[ix]=(r[ix]-np.array(P.xyz(int(i))))*G[int(i)]+O[int(i)]
        return w[T]
    def world_wood(age,O,G,alt):
        z={'bole':whole_bole(age,O,G,alt)}
        for i in hosts:
            b=P.axes[i]
            if b.role=='leader'or not b.birth<age<b.retirement:continue
            tri,_,_=pose(i,age,alt,.5);z[i]=tri*G[i]+O[i]
        return z
    # Closed solid triangle-pair transverse crossing, broad AABB candidates
    # first; report near-degenerate/coplanar separately as held. Bounded exact
    # neutral source witness, not Blender's native evaluated ray or rotation.
    def shape(tri):
        lo=tri.min(1);hi=tri.max(1);c=tri.mean(1);rad=np.linalg.norm(tri-c[:,None,:],axis=2).max(1)
        return tri,lo,hi,c,rad,cKDTree(c),lo.min(0),hi.max(0)
    def intersect(A,B):
        ta,la,ha,ca,ra,ka,aa,ab=A;tb,lb,hb,cb,rb,kb,ba,bb=B
        if np.any(ab<ba-1e-10)or np.any(bb<aa-1e-10):return None
        # Query only target face centres in overlapping aggregate bounds.
        # Mesh-scale bound avoids scanning the full future bole for each leaf.
        cand=np.flatnonzero(np.all(hb>=aa-1e-10,axis=1)&np.all(lb<=ab+1e-10,axis=1))
        if not len(cand):return None
        tree=cKDTree(cb[cand]);pairs=tree.query_ball_point(ca,ra+rb[cand].max()+1e-10);i=np.repeat(np.arange(len(ta)),[len(x)for x in pairs]);j=np.array([cand[y]for x in pairs for y in x],dtype=int)
        if not len(i):return None
        m=np.all(ha[i]>=lb[j]-1e-10,axis=1)&np.all(hb[j]>=la[i]-1e-10,axis=1);i=i[m];j=j[m]
        if not len(i):return None
        X=ta[i];Y=tb[j];hit=np.zeros(len(i),bool);near=np.zeros(len(i),bool)
        def edges(x,y):
            p=y[:,0];e1=y[:,1]-p;e2=y[:,2]-p
            for z in range(3):
                o=x[:,z];d=x[:,(z+1)%3]-o;h=np.cross(d,e2);k=np.einsum('ij,ij->i',e1,h)
                valid=np.abs(k)>1e-18;iv=np.zeros(len(k));iv[valid]=1/k[valid];s=o-p;u=np.einsum('ij,ij->i',s,h)*iv;w=np.cross(s,e1);v=np.einsum('ij,ij->i',d,w)*iv;t=np.einsum('ij,ij->i',e2,w)*iv
                # Include all edge hits within finite numerical threshold.
                hit[:]|=valid&(u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8)&(t>=-1e-8)&(t<=1+1e-8)
                normal=np.cross(e1,e2);nn=np.linalg.norm(normal,axis=1);nz=nn>1e-20
                # AABB-contact near a common plane only; do not call this a definite intersection.
                dist=np.zeros(len(nn));dist[nz]=np.abs(np.einsum('ij,ij->i',s,normal)[nz]/nn[nz]);near[:]|=(~valid)&nz&(dist<1e-9)
        edges(X,Y);edges(Y,X);return i[hit],j[hit],int(len(i)),int(np.sum(near&~hit))
    def leaf(age,O,G,i,x,alt):
        m=meta[i,x['station']];birth=m['actual_birth'];end=m['actual_retire']
        if not birth<age<end:return None
        origin=np.array(x['source_original_center']);side=np.array(x['source_actual_radial_side']);d=np.array(x['source_proposed_true_radial_direction_same_pitch'])
        if P.axes[i].role=='leader':tri=pose(i,age,alt);center=origin
        else:
            tri,center,tangent=pose(i,age,alt,m['source_t']);side=unit(side-tangent*np.dot(side,tangent));pitch=m['old_axis_pitch_dot'];d=side*math.sqrt(1-pitch*pitch)+tangent*pitch
        t,n=ray(tri,center,side);f=np.clip((age-birth)/.29,0,1);length=m['actual_leaf_length_m']*(f**3*(10+f*(-15+6*f)));seat=center+side*(t-min(.00005,length*.01))
        old=Rotation.from_euler('xyz',x['source_original_rotation']);z=old.as_matrix()[:,2];cross=np.cross(z,d);dd=np.clip(np.dot(z,d),-1,1)
        if np.linalg.norm(cross)<1e-12:
            # Exact opposite would need explicit stable roll; must not substitute silently.
            assert dd>0;rot=old
        else:rot=Rotation.from_rotvec(unit(cross)*math.acos(dd))*old
        assert np.linalg.norm(rot.as_matrix()[:,2]-d)<1e-10
        w=(rot.apply(V*length)+seat)*G[i]+O[i]
        return shape(w[TT]),{'owner':i,'station':x['station'],'actual_world_length_m':length*G[i],'actual_world_seat':(seat*G[i]+O[i]).tolist()}
    allrows=[]
    for age in (.85,2.8):
        O,G=sk(age)
        for alt in (False,True):
            woods={i:shape(t)for i,t in world_wood(age,O,G,alt).items()};leaves={}
            for i,rows in sorted(by.items()):
                for x in rows:
                    z=leaf(age,O,G,i,x,alt)
                    if z:leaves[(i,x['station'])]=z[0]
            held=[];petiole=0;tests=0;near=0;adj=0
            for id,l in leaves.items():
                own='bole'if P.axes[id[0]].role=='leader'else id[0]
                for wid,w in woods.items():
                    r=intersect(l,w)
                    if r is None:continue
                    ia,ib,n,amb=r;tests+=n;near+=amb
                    if len(ia):
                        lm=int(np.sum(role[ia]==0));pm=int(np.sum(role[ia]==1))
                        if wid==own and lm==0:petiole+=pm
                        else:held.append({'leaf':list(id),'wood':wid,'lamina_triangle_crosses':lm,'petiole_triangle_crosses':pm})
                for jd,l2 in leaves.items():
                    if jd<=id:continue
                    r=intersect(l,l2)
                    if r is None:continue
                    ia,ib,n,amb=r;tests+=n;near+=amb
                    if len(ia):adj+=1;held.append({'leaf':list(id),'other_leaf':list(jd),'triangle_crosses':len(ia),'lamina_lamina_crosses':int(np.sum((role[ia]==0)&(role[ib]==0)))})
            allrows.append({'age':age,'alternate_quad_diagonal':alt,'actual_live_selected_leaf_actors':len(leaves),'actual_live_wood_hosts_including_bole':len(woods),'actual_candidate_triangle_pairs':tests,'actual_own_petiole_only_crossing_triangle_pairs':petiole,'actual_near_coplanar_ambiguities':near,'actual_adjacent_leaf_contact_pairs':adj,'actual_held_contacts':held})
            print('V681 original source neutral date',age,alt,'leaves',len(leaves),'tested',tests,'held',len(held),'ambiguous',near,flush=True)
    fact={'scope':'Two original growth landmarks .85/2.8 years, neutral wind, exact V61 wood/V62 root/V67 leaf source, V681 actual dynamic host seat and minimum-turn old-roll-preserving rotation; both wood quad diagonals. Actual surface crossings only, no closed-mesh containment or continuous age/wind guarantee. Strict holds on lamina or other-wood or adjacent leaf contact. Native rotation and GN evaluation still unverified.','actual_master_sha256':sha(master),'actual_v681_source_proof_sha256':sha(proof),'actual_v67_physical_donor_sha256':sha(donor),'actual_original_actor_clocks_and_lengths_preserved':True,'actual_rows':allrows,'actual_bounded_surface_crossing_candidate_ready':all(not r['actual_held_contacts']and not r['actual_near_coplanar_ambiguities']for r in allrows)}
    out.write_bytes(J(fact));print('V681 bounded result',fact['actual_bounded_surface_crossing_candidate_ready'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('master','factory','audit','roots','cache','donor','proof','out')];q=p.parse_args();main(q.master,q.factory,q.audit,q.roots,q.cache,q.donor,q.proof,q.out)
