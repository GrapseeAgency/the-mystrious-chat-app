"""V740 true physical E. deglupta annual successor leaves on V736 living roots.
Original same-stem adult donor leaf dimensions preserved, new closed curved
petiole and ovate-lanceolate lamina. Actual V739 local new wood contact and
finite possible concurrent successor leaf checks. Old source fan V7291 remains
separate, external V733/direct-linked/wind/native/art still held.
"""
import argparse,hashlib,json,math,sys,collections
from pathlib import Path
import numpy as np

def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(x):return x/max(1.e-14,np.linalg.norm(x))
def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def rotation(u,t):
    x,y,z=unit(u);K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);return np.eye(3)+math.sin(t)*K+(1-math.cos(t))*(K@K)
def basis(d):
    v=unit(np.cross(d,[0,0,1]if abs(d[2])<.9 else[0,1,0]));return v,unit(np.cross(d,v))

def leaf_shape(root,n,d,L,width,roll,host_radius):
    """Physical V7282-derived botanical donor recipe for *new* terminal leaves,
    not claimed historical V7291 reconstruction. Welded lamina and petiole.
    """
    root=np.asarray(root);n=unit(n);d=unit(d);theta=math.acos(np.clip(n@d,-1,1));u=unit(d-n*(n@d));axis=unit(np.cross(n,d));assert 0<theta<math.pi/2
    seat=root-n*min(.00004,.08*host_radius);pet=min(.016,.115*L);blade=L-pet
    v,w=basis(d);v=v*math.cos(roll)+w*math.sin(roll);Y=unit(np.cross(d,v));X=unit(np.cross(Y,d));vv=[]
    def path(z):
        q=z/pet;center=pet*(math.sin(theta*q)/theta*n+(1-math.cos(theta*q))/theta*u);R=rotation(axis,-theta*(1-q));return center,R@X,R@Y
    for q in (0.,.22,.55,1.):
        z=q*pet;rad=.00085*(1-q)+.00040*q;center,P,Q=path(z)
        for k in range(12):
            a=math.tau*k/12;vv.append(seat+center+rad*math.cos(a)*P+rad*math.sin(a)*Q)
    cen=pet*(math.sin(theta)/theta*n+(1-math.cos(theta))/theta*u)
    for q in (.035,.10,.20,.34,.49,.64,.78,.88,.95,1.):
        z=blade*q;half=max(.000045,.5*width*math.sin(math.pi*q)**.80);height=.000085+.00004*math.sin(math.pi*q)+.00022*math.exp(-q/.05)
        for k in range(12):
            a=math.tau*k/12;x=half*math.cos(a);y=height*math.sin(a);x*=1+.035*math.sin(5*q)*math.cos(a);y+=.0015*math.sin(math.pi*q)*(1-math.cos(a)**2)-.002*q*q+math.copysign(.00012*math.exp(-(x/.00060)**2)*float(sm(q/.08))*float(sm((1-q)/.10)),math.sin(a));vv.append(seat+cen+d*z+x*X+y*Y)
    V=np.asarray(vv,'f8');F=[(12*j+k,12*j+(k+1)%12,12*(j+1)+(k+1)%12,12*(j+1)+k)for j in range(13)for k in range(12)];F.extend((tuple(range(11,-1,-1)),tuple(156+k for k in range(12))));assert V.shape==(168,3) and len(F)==158
    edges=collections.Counter(tuple(sorted((a,b)))for f in F for a,b in zip(f,f[1:]+f[:1]));assert set(edges.values())=={2}and len(V)-len(edges)+len(F)==2
    return V,F,seat

def main(source,woodproof,out):
    here=Path(__file__).resolve().parent;sys.path.insert(0,str(here.parent));from spruce_actual_linked_needle_surface_r577 import tri_hits
    from maple_actual_decusssate_nodes_v196 import mesh,query,overlap
    from eucalyptus_linked_wood_prefix_v735 import faces_for_rings
    B=source.read_bytes();D=json.loads(B);q=json.loads(woodproof.read_bytes());assert H(B)==q['actual_source_sha256']=='133969f467c6534bad62e3e9d1237c28662235a0d2914fb20a177603811cc67e' and not q['actual_new_root_orientation_holds']and all(not r['actual_wood_cross_contact_holds']and not r['actual_wood_self_contact_holds']for r in q['templates'])
    templates=[];results=[]
    for var,temp in enumerate(D['templates']):
        W=[];Wfaces=[];owners=[];offset=0
        for s in temp:
            v=np.asarray(s['ring_vertices'],'f8');f=faces_for_rings(len(v)//6);W.extend(v.tolist());Wfaces.extend(tuple(offset+j for j in x)for x in f);owners.extend([s['wood_id']]*len(f));offset+=len(v)
        wood=mesh(np.asarray(W),Wfaces);owners=np.asarray(owners);rows=[];cand=[];tests=0;wh=[];ph=[]
        for s in temp:
            v=np.asarray(s['ring_vertices'],'f8').reshape(-1,6,3)
            for r in s['new_nodes']:
                j=r['root_ring'];f=r['edge_fraction'];rr=v[j]*(1-f)+v[j+1]*f;center=rr.mean(0);radius=float(np.linalg.norm(np.asarray(r['seat'])-center));assert radius>1e-5
                V,F,seat=leaf_shape(r['seat'],r['normal'],r['axis'],r['donor_length'],r['donor_width'],r['donor_roll'],radius);M=mesh(V,F);idx=len(rows);row=dict(id=idx,generation=r['generation'],host_stem=r['host_stem'],node=r['node'],opposed_side=r['opposed_side'],original_donor_id=r['donor_id'],original_leaf_length=r['donor_length'],original_blade_width=r['donor_width'],root_edge=r['seat'],actual_petiole_root_center=seat.tolist(),vertices=V.tolist(),faces=F);rows.append(row);cand.append(M)
                rr=[]
                for d in (0,1):
                    a=M['Q'][d];b=wood['Q'][d];i,j=query(a,b);tests+=len(i);own=owners[b['face'][j]]==r['host_stem'];root=np.isin(a['face'][i],list(range(12))+[156]);ok=~(own&root);i=i[ok];j=j[ok]
                    if len(i):
                        hit=tri_hits(a['T'][i],b['T'][j]);
                        if np.any(hit):rr.append([d,int(hit.sum())])
                if rr:wh.append([idx,rr])
        lo=np.asarray([x['lo']for x in cand]);hi=np.asarray([x['hi']for x in cand]);gen=np.asarray([x['generation']for x in rows]);assert len(rows)==1100
        # Full-size possible overlapping lifespan cohort: a conservative 3
        # generation span includes any modeled 1.8–2.4-year concurrent leaf.
        for i,a in enumerate(cand):
            ids=np.flatnonzero((np.arange(len(cand))>i)&(np.abs(gen-gen[i])<=3)&np.all(hi>=a['lo'],axis=1)&np.all(lo<=a['hi'],axis=1))
            for j in ids:
                b=cand[j];rr=[]
                for d in (0,1):
                    X=a['Q'][d];Y=b['Q'][d];p,q=query(X,Y);tests+=len(p)
                    if len(p):
                        z=tri_hits(X['T'][p],Y['T'][q]);
                        if np.any(z):rr.append([d,int(z.sum())])
                if rr:ph.append([i,int(j),rr])
        templates.append(rows);results.append(dict(variant=var,actual_new_leaf_actor_count=len(rows),actual_new_wood_hold_rows=wh,actual_possible_concurrent_peer_hold_rows=ph,actual_narrow_triangle_candidates=tests,actual_source_vertex_sha256=H(np.concatenate([x['vertices']for x in cand]).astype('<f8').tobytes())));print('variant',var,'wood holds',len(wh),'peer holds',len(ph),'tests',tests,flush=True)
    source0=raw(dict(scope='actual new terminal physical leaf donors; contact scopes explicitly recorded',prior_wood_source_sha256=H(B),templates=templates));out.mkdir(exist_ok=False);(out/'eucalyptus-actual-successor-leaf-donors-v740-source.json').write_bytes(source0);q=dict(scope='actual 2200 closed new leaf donors from true V736 source roots. New local full-size woody and possible concurrent peer checks only, old original fan V7291 and external V733 holds unchanged. No native/full lifecycle/art acceptance.',actual_prior_source_sha256=H(B),actual_V739_root_wood_proof_sha256=H(woodproof.read_bytes()),actual_new_source_sha256=H(source0),actual_new_source_bytes=len(source0),templates=results,old_V733_unchanged=True);(out/'eucalyptus-actual-successor-leaf-donors-v740-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='templates'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('source','woodproof','out')];a=p.parse_args();main(a.source,a.woodproof,a.out)
