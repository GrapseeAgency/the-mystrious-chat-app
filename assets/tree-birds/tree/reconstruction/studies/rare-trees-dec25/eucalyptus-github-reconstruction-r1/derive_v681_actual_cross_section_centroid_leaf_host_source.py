"""Actual V61 saved physical wood key and exact original mesh polygon data,
ray-proof of living host surface seats for V68 early direct Eucalyptus
leaves. No native run. Sample ages only; preserves original field clocks.
"""
import argparse,json,hashlib,math,struct,sys
from pathlib import Path
import numpy as np,zstandard
from audit_v68_actual_juvenile_leaf_attachment_and_branch_architecture import H,J,sha,unit
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def main(master,factory,audit,roots,cache,out):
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
        q=K[0][2].copy();g=.26+.74*np.clip((age-b.birth)/8,0,1);q+=(K[1][2]-K[K[1][1]][2])*g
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
    results=[];held=[]
    actor_meta={(x['owner'],x['station']):x for x in A['actual_actor_rows']}
    for i,rows in sorted(by.items()):
        for x in rows:
            n=x['station'];m=actor_meta[i,n];origin=np.array(x['source_original_center']);side=np.array(x['source_actual_radial_side']);direct=np.array(x['source_proposed_true_radial_direction_same_pitch']);birth=m['actual_birth'];end=m['actual_retire'];ages=sorted(set([birth+.001,min(end-.001,birth+.29),end-.001]+[float(a)for a in np.arange(math.ceil(birth*4)/4,end,.25)]));records=[]
            for a in ages:
                if not birth<a<end:continue
                if P.axes[i].role=='leader':
                    z=[ray(pose(i,a,alt),origin,side)for alt in (False,True)];direct_now=direct;side_now=side;center_now=origin
                else:
                    Q,center_now,tangent=pose(i,a,False,m['source_t']);Q2,c2,u2=pose(i,a,True,m['source_t']);assert np.array_equal(center_now,c2)and np.array_equal(tangent,u2);side_now=unit(side-tangent*np.dot(side,tangent));pitch=m['old_axis_pitch_dot'];direct_now=side_now*math.sqrt(1-pitch*pitch)+tangent*pitch;assert abs(np.dot(direct_now,tangent)-pitch)<1e-10
                    z=[ray(Q,center_now,side_now),ray(Q2,center_now,side_now)]
                if any(t is None for t in z):held.append((i,n,a,'no own host ray'));continue
                distances=[t[0]for t in z];dot=[float(np.dot(side_now,t[1]))for t in z];outward=[float(np.dot(direct_now,t[1]))for t in z]
                if min(dot)<=.1 or min(outward)<=.05:held.append((i,n,a,'not forward outward',dot,outward))
                records.append((a,min(distances),max(distances),min(dot),min(outward),float(np.linalg.norm(center_now-origin))))
            if not records:held.append((i,n,'zero records'));continue
            result=dict(owner=i,station=n,actual_host=hosts[i],actual_sampled_age_count=len(records),actual_host_key_sha256=[k[3]for k in M[hosts[i]][0]],actual_native_poly_offset_sha256=M[hosts[i]][2],actual_native_corner_vertices_sha256=M[hosts[i]][3],actual_source_radial_hit_distance_m=[min(z[1]for z in records),max(z[2]for z in records)],actual_min_real_outward_side_dot=min(z[3]for z in records),actual_min_proposed_blade_outward_normal_dot=min(z[4]for z in records),actual_max_two_triangulation_radius_difference_m=max(z[2]-z[1]for z in records),actual_old_radial_seat_distance_m=m['old_radial_seat_distance_m'],actual_max_real_cross_section_center_adjustment_m=max(z[5]for z in records))
            results.append(result)
    fact={'scope':'Actual V61 saved physical branch and bole shape key bytes and exact native polygon fields; V62 young root source add; actual curved physical cross-section centroid owner ray witnesses on early active leaf actors at quarter-years/first opening/last age, both quad diagonal choices. This does not certify continuous moving surface, other branch or leaf collisions, nor native evaluation. No native change.','actual_master_sha256':sha(master),'actual_actor_audit_sha256':sha(audit),'actual_exact_source_cache_sha256':cacheproof['actual_cache_sha256'],'actual_v62_source_target_sha256':H(rr),'actual_host_mesh_count':len(M),'actual_source_actor_rows':results,'actual_hold_rows':held,'actual_all_sampled_owner_rays_pass':not held,'actual_total_source_rays':sum(r['actual_sampled_age_count']*2 for r in results)}
    out.write_bytes(J(fact));print({k:v for k,v in fact.items()if k not in ('actual_source_actor_rows','actual_hold_rows')},'held',len(held),held[:8],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('master','factory','audit','roots','cache','out')];q=p.parse_args();main(q.master,q.factory,q.audit,q.roots,q.cache,q.out)

