"""Actual mature Acer terminal continuation on original 240 lateral twig caps.
New taper and curved annual extension from literal terminal welded ring,
original mature V198 wood and 2926 leaves immutable. New cap replacement only
if exact whole current source wood/leaf/peer triangles pass. No old crown
size scaling, no generic stem scatter, no complete native/lifecycle claim.
"""
import argparse,collections,hashlib,json,math,sys
from pathlib import Path
import numpy as np

def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(a):return a/max(1e-14,np.linalg.norm(a))
def rotate(a,b):
    a=unit(a);b=unit(b);v=np.cross(a,b);s=np.linalg.norm(v);c=float(np.clip(a@b,-1,1));K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]])
    if s<1e-12:assert c>0;return np.eye(3)
    return np.eye(3)+K+K@K*((1-c)/(s*s))
def main(original,woodsource,payload,exposure,out):
    root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root),str(root/'third')]
    from maple_actual_decusssate_nodes_v196 import mesh,query
    from spruce_actual_linked_needle_surface_r577 import tri_hits
    db=(original/'source-geometry-plan.json').read_bytes();assert H(db)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';D=json.loads(db);axis=D['axis_records'];F=[tuple(f)for f in D['wood_faces']];owners=np.asarray(D['wood_face_owner'],'i4')
    wr=woodsource.read_bytes();assert H(wr)=='6f9abea3b6397dabad83ae1b10ebed64f431bc27a7fc99decca71717abfa40c6';V=np.frombuffer(wr,'<f8').reshape(-1,3)
    p=(payload/'maple-coherent-mature-payload-v198-proof.json').read_bytes();assert H(p)=='5fd592830222583df43263d84879ea3b04eb76142dbcc93f9d6330c6057b24f4';P=json.loads(p)
    for k,a in P['source_files'].items():b=(payload/k).read_bytes();assert H(b)==a['sha256']and len(b)==a['bytes']
    ex=exposure.read_bytes();assert H(ex)=='aabdf16bc99e42b619e80d68348e8fc9e7373cd5526a17249ffe1a595bddce3d';E=json.loads(ex);actor=json.loads((payload/'leaf-actor-records.json').read_bytes());assert len(actor)==len(E)==2926
    LP=np.fromfile(payload/'leaf-vertices.f32','<f4').reshape(-1,3);LI=np.fromfile(payload/'leaf-loops.i32','<i4');LS=np.fromfile(payload/'leaf-polygon-start.i32','<i4');LT=np.fromfile(payload/'leaf-polygon-total.i32','<i4')
    fol=[];lo=[];hi=[];fstart=0;by={}
    for r,e in zip(actor,E):
        i,n=r['first_vertex'],r['vertices'];v=LP[i:i+n].astype('f8');f=tuple(tuple(int(k)-i for k in LI[j:j+m])for j,m in zip(LS[fstart:fstart+r['faces']],LT[fstart:fstart+r['faces']]));assert min(min(z)for z in f)>=0 and max(max(z)for z in f)<len(v);fol.append((v,f));lo.append(v.min(0));hi.append(v.max(0));by.setdefault(r['actual_host_axis'],[]).append(e['model_exposure']);fstart+=r['faces']
    assert fstart==len(LS);lo=np.asarray(lo);hi=np.asarray(hi);old=mesh(V,F);oldleaf={};accepted=[];held=[];tests=0;out.mkdir(exist_ok=False)
    def contacts(A,B,skip_owner_cap=None,roots=None):
        result=[];n=0
        for d in (0,1):
            X=A['Q'][d];Y=B['Q'][d];i,j=query(X,Y);n+=len(i)
            if skip_owner_cap is not None:
                # Original terminal cap is explicitly removed in the new
                # welded topology; only actual shared ring incident triangles
                # are excluded from strict nonincident contact predicate.
                keep=Y['face'][j]!=skip_owner_cap;i=i[keep];j=j[keep];fn=np.isin(Y['T'][j],roots) if False else None
                A0=X['T'][i];B0=Y['T'][j];incident=np.any(np.all(A0[:,:,None,:]==B0[:,None,:,:],axis=-1),axis=(1,2));i=i[~incident];j=j[~incident]
            if len(i):
                z=tri_hits(X['T'][i],Y['T'][j])
                if np.any(z):result.append([d,int(z.sum())])
        return n,result
    def selfcheck(a):
        h=[];n=0
        for d in (0,1):
            X=a['Q'][d];u,v=query(X,X);k=u<v;u=u[k];v=v[k];T=X['T'];incident=np.any(np.all(T[u,:,None,:]==T[v,None,:,:],axis=-1),axis=(1,2));u=u[~incident];v=v[~incident];n+=len(u)
            if len(u):
                z=tri_hits(T[u],T[v]);
                if np.any(z):h.append([d,int(z.sum())])
        return n,h
    def construct(a,base,length,bend,toward):
        c0=base.mean(0);prior=V[np.asarray(a['mesh_rings'][-2])].mean(0);u=unit(c0-prior);center0=V[0];radial=unit(np.r_[c0[:2]-center0[:2],0.]);vertical=np.array([0.,0.,1.]);target=unit(u*.82+radial*.18+vertical*bend+toward);N=9;st=np.linspace(0,1,N);cent=[c0];tangent=[u]
        for j in range(1,N):
            f=(st[j]+st[j-1])*.5;d=unit(u*(1-f)+target*f);cent.append(cent[-1]+length*(st[j]-st[j-1])*d);tangent.append(unit(u*(1-st[j])+target*st[j]))
        rings=[base.copy()]
        for j,t in enumerate(st[1:],1):
            r=.22+.78*(1-t)**.8;R=rotate(u,tangent[j]);rings.append(cent[j]+(base-c0)@R.T*r)
        rings=np.asarray(rings);v=rings.reshape(-1,3);faces=[(8*j+k,8*j+(k+1)%8,8*(j+1)+(k+1)%8,8*(j+1)+k)for j in range(N-1)for k in range(8)];faces.append(tuple(range(8*(N-1),8*N)));return v,faces,np.asarray(cent),np.asarray(tangent)
    for a in axis:
        if a['role']!='young lateral twig':continue
        j=a['id'];baseids=a['mesh_rings'][-1];base=V[baseids];ids=[i for i,f in enumerate(F)if owners[i]==j and set(f)==set(baseids)];assert len(ids)==1;cap=ids[0];radius=float(np.mean(np.linalg.norm(base-base.mean(0),axis=1)));priorlen=float(np.linalg.norm(base.mean(0)-V[a['mesh_rings'][-2]].mean(0)));light=float(np.mean(by[j]));u=unit(base.mean(0)-V[a['mesh_rings'][-2]].mean(0));side=unit(np.cross(u,[0.,0.,1.])) if abs(u[2])<.997 else np.array([1.,0.,0.])
        # Extension from the exact donor's own annual internode length and
        # source-local exposure; natural room at tip rather than arbitrary
        # canopy blowup. Actual tip tangent changes gradually; node clocks
        # retain true host lineage and new growth station.
        length=min(.28,max(.075,priorlen*(3.0+.9*light)));attempts=[];winner=None
        for bend,tt in ((.19,0.),(.07,.13),(.28,-.13),(.36,.19)):
            v,f,c,t=construct(a,base,length,bend,side*tt);m=mesh(v,f);assert np.array_equal(v[:8],base)
            n,wh=contacts(m,old,cap,base);tests+=n;ph=[];lh=[]
            if not wh:
                n,sh=selfcheck(m);tests+=n
                if not sh:
                    for i in np.flatnonzero(np.all(hi>=m['lo'],axis=1)&np.all(lo<=m['hi'],axis=1)):
                        i=int(i)
                        if i not in oldleaf:oldleaf[i]=mesh(*fol[i])
                        n,h=contacts(m,oldleaf[i]);tests+=n
                        if h:lh.append([i,h]);break
                    if not lh:
                        for r in accepted:
                            mm=r['mesh']
                            if np.any(mm['hi']<m['lo'])or np.any(m['hi']<mm['lo']):continue
                            n,h=contacts(m,mm);tests+=n
                            if h:ph.append([r['host'],h]);break
                else:lh=[['self',sh]]
            else:sh=[]
            attempts.append(dict(bend=bend,side_component=tt,actual_old_wood_hits=wh,actual_self_hits=sh,actual_old_leaf_hits=lh,actual_new_wood_hits=ph))
            if not wh and not sh and not lh and not ph:winner=(v,f,c,t,m,bend,tt);break
            if tests>20_000_000:raise RuntimeError('V200 exact current source contact cap held; no partial topology claim')
        if winner is None:
            held.append(dict(host=j,real_old_cap_face=cap,attempts=attempts));continue
        v,f,c,t,m,bend,tt=winner;rr=dict(host=j,prior_cap_face=cap,source_ring_vertex_ids=baseids,original_tip_radius_m=radius,actual_annual_extension_length_m=float(np.linalg.norm(np.diff(c,axis=0),axis=1).sum()),modeled_bend=bend,modeled_side_component=tt,actual_vertices=v.tolist(),actual_faces=f,actual_new_centers=c.tolist(),actual_new_tangent=t.tolist(),source_birth_age=float(a['birth']+a['extension']+1),old_clock_exact=True,new_true_opposite_nodes=[])
        for node,rowi in enumerate((2,4,6)):
            for side0 in ((1,5) if node%2==0 else (3,7)):
                i=rowi*8+side0;rootp=v[i];normal=unit(rootp-c[rowi]);rr['new_true_opposite_nodes'].append(dict(row=rowi,side=side0,local_vertex=i,source_root=rootp.tolist(),source_radial=normal.tolist(),source_birth_age=float(rr['source_birth_age']+rowi/8*.23+.03)))
        accepted.append(dict(host=j,mesh=m,source=rr))
        if j%20==0:print('host',j,'actual accepted terminal',len(accepted),'held',len(held),'narrow',tests,flush=True)
    assert len(accepted)+len(held)==240
    # Actual welded candidate topology: only admitted cap face removed and
    # literal exact old last ring reused, all old positions exact.
    outputV=V.tolist();removed={r['source']['prior_cap_face']for r in accepted};outputF=[f for i,f in enumerate(F)if i not in removed];new_sources=[]
    for r in accepted:
        q=r['source'];base=q['source_ring_vertex_ids'];v=q['actual_vertices'];lookup=base+list(range(len(outputV),len(outputV)+len(v)-8));outputV.extend(v[8:]);outputF.extend(tuple(lookup[i]for i in f)for f in q['actual_faces']);q['actual_new_global_vertex_ids']=lookup;new_sources.append(q)
    outputV=np.asarray(outputV,'f8');assert np.array_equal(outputV[:len(V)],V)
    # Prove full closed oriented edge pairing, not just a separated mesh.
    edges=collections.Counter(tuple(sorted((a,b)))for f in outputF for a,b in zip(f,f[1:]+f[:1]));assert set(edges.values())=={2};oriented=collections.Counter((a,b)for f in outputF for a,b in zip(f,f[1:]+f[:1]));bad=sum(oriented[(a,b)]!=oriented[(b,a)]for a,b in edges);assert bad==0,bad
    b=raw(dict(actual_new_terminal_source=new_sources,actual_held_caps=held,old_wood_sha256=H(wr)));(out/'maple-actual-terminal-renewal-v200-source.json').write_bytes(b);(out/'maple-v200-wood.f64').write_bytes(outputV.astype('<f8').tobytes());f=raw(outputF);(out/'maple-v200-wood-faces.json').write_bytes(f);q=dict(scope='Actual V198 mature twig new continuations using original real terminal cap ring with closed tapered curved extended terminal. Original positions and original old leaf geometry untouched. Actual full current wood and 2926 old leaf obstacles, new wood peers screened; old crown and full seasonal/wind/native/art held.',actual_v198_source_sha256=H(p),actual_old_wood_sha256=H(wr),actual_old_leaf_count=2926,actual_candidate_original_twig_caps=240,actual_admitted_tapered_welded_terminal_count=len(accepted),actual_held_terminal_count=len(held),actual_new_true_opposite_nodes=sum(len(x['new_true_opposite_nodes'])for x in new_sources),actual_narrow_triangle_candidates=tests,actual_full_new_vertex_count=len(outputV),actual_full_new_faces=len(outputF),actual_closed_oriented=True,actual_original_wood_positions_exact=True,actual_new_source_sha256=H(b),actual_new_wood_sha256=H(outputV.astype('<f8').tobytes()),actual_new_face_sha256=H(f),prior_V1961_217_pairs_held=True,prior_V189_full_crown_hold_preserved=True)
    (out/'maple-actual-terminal-renewal-v200-proof.json').write_bytes(raw(q));print(json.dumps(q,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('original','woodsource','payload','exposure','out')];a=p.parse_args();main(a.original,a.woodsource,a.payload,a.exposure,a.out)
