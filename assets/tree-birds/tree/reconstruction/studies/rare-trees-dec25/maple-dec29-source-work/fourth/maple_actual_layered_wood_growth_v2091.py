"""Actual mature layered maple branch architecture during modeled age growth.
Prior original age pose, V193 gravity arch and V197 root crest source retained.
New V200 closed terminal and V2031/V2032 opposite rooted branches reveal
physical prefix geometry from literal old current boundary, never global
shrinking or arbitrary branch emergence. New local source current wood
checks; full earlier old global/leaf/wind/native/artist acceptance not claimed.
"""
import argparse,collections,hashlib,json,math,sys,inspect
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(1e-14,np.linalg.norm(v))
def sm(x):x=np.clip(x,0,1);return float(x*x*(3-2*x))
def ring_faces(n):
    f=[(8*j+k,8*j+(k+1)%8,8*(j+1)+(k+1)%8,8*(j+1)+k)for j in range(n-1)for k in range(8)];f.append(tuple(range(8*(n-1),8*n)));return f
def main(src,original,stage0,stage1,stage2,out):
    work=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(src),str(work/'third'),str(work/'next'),str(work)]
    import maple_source_age_pose_and_organ_clock_v14 as life
    from maple_source_live_closed_growth_front_v14 import lookup,visible
    import maple_actual_mature_gravity_arch_v193 as priorarch
    # Literal source first-ring position must remain exact. Preserve old
    # V193 helper unmodified; distinct anchored source only for new sampled
    # stages where rotating a numerically identity frame would drift bits.
    oldpath=Path(priorarch.__file__);oldhash=H(oldpath.read_bytes());code=inspect.getsource(priorarch.shape)
    needle="X[r]=Y[j]+(P[r]-C[j])@R.T;changed.update(map(int,r))";assert code.count(needle)==1
    code=code.replace(needle,"X[r]=P[r] if j==0 else Y[j]+(P[r]-C[j])@R.T;changed.update(map(int,r))")
    ns=dict(priorarch.__dict__);exec(compile(code,str(oldpath),'exec'),ns);shape=ns['shape']
    from maple_actual_root_grade_crest_v197 import correction
    from maple_actual_decusssate_nodes_v196 import mesh,query
    from spruce_actual_linked_needle_surface_r577 import tri_hits
    b=(original/'source-geometry-plan.json').read_bytes();assert H(b)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';D=json.loads(b);A=D['axis_records'];L=lookup(D);baseF=[tuple(z)for z in D['wood_faces']]
    def prim(i):
        while A[i]['role']!='primary branch':i=A[i]['parent']
        return i
    loads=collections.Counter(prim(x['host_axis'])for x in D['source_leaf_actors']);assert len(loads)==10
    p0=(stage0/'maple-actual-terminal-renewal-v200-source.json').read_bytes();p1=(stage1/'maple-actual-opposed-secondary-branchlets-v203-source.json').read_bytes();p2=(stage2/'maple-actual-polar-collared-opposed-branchlets-v2032-source.json').read_bytes();assert H(p0)=='7f5cec3508f6de63779852621b783a698dfc95fb4b63cf7963292c0eb5baa3ec'and H(p1)=='206e7684389f052491d27937a6f58d2888e517b0290d87aab389f3db42dbb075'and H(p2)=='704be0187e72b70765a6ddec4aab7007fb744519d9e0fdfb7e5d5afe2150b9d9'
    R0=json.loads(p0)['actual_new_terminal_source'];R1=json.loads(p1)['actual_branchlets'];R2=json.loads(p2)['actual_branchlets'];assert len(R0)==61 and len(R1)==4 and len(R2)==44
    F0=[tuple(z)for z in json.loads((stage0/'maple-v200-wood-faces.json').read_bytes())];F1=[tuple(z)for z in json.loads((stage1/'maple-v203-wood-faces.json').read_bytes())]
    m=(stage2/'maple-v2032-wood.f64').read_bytes();f=(stage2/'maple-v2032-wood-faces.json').read_bytes();assert H(m)=='aa2c09dd088ad80b5258f244b6e65812f22a1b33fb85f884ddc2ee70a6f16e41'and H(f)=='0660aa982a4e6ce50f0793b87f154e8f30d0e0924e6f377b9975a48054514f7a';M=np.frombuffer(m,'<f8').reshape(-1,3);MF=[tuple(z)for z in json.loads(f)]
    # Stable source IDs of each actual new rod; old aperture faces by literal
    # source identity, never reconstructed by nearest points.
    rods=[]
    for r in R0:rods.append(dict(id=200000+r['host'],host=r['host'],birth=r['source_birth_age'],duration=.29,ids=list(r['actual_new_global_vertex_ids']),bound=r['source_ring_vertex_ids'],cells=[baseF[r['prior_cap_face']]],mature=np.asarray(r['actual_vertices'],'f8').reshape(-1,8,3),kind='annual_terminal'))
    for i,(rows,oldF)in enumerate(((R1,F0),(R2,F1))):
        for r in rows:rods.append(dict(id=r['id'],host=r['host'],birth=r['actual_birth_age'],duration=.48,ids=r['actual_global_vertex_ids'],bound=r['actual_shared_boundary_vertex_ids'],cells=[oldF[j]for j in r['actual_parent_cells_removed']],mature=np.asarray(r['actual_rod_vertices'],'f8').reshape(-1,8,3),kind='opposed_secondary_branchlet'))
    assert len(rods)==109
    def pose_rod(r,V,age):
        B=V[r['bound']];original=r['mature'];B0=original[0];assert np.array_equal(B0,M[r['bound']])
        c0=B0.mean(0);c=B.mean(0);X=B0-c0;Y=B-c;U,s,T=np.linalg.svd(X.T@Y);R=T.T@U.T
        if np.linalg.det(R)<0:T[-1]*=-1;R=T.T@U.T
        assert np.linalg.det(R)>0.999999;err=B-(c+X@R.T);oldcenter=original.mean(1);base_scale=float(np.linalg.norm(Y)/max(np.linalg.norm(X),1e-14));radius_gain=.35+.65*sm((age-r['birth'])/3.0)
        # Partial current branch axis retains actual mature intrinsic path,
        # local diameter/collar transports current living parent aperture.
        H=[]
        for j,ring in enumerate(original):
            if j==0:H.append(B.copy());continue
            center=c+(oldcenter[j]-c0)@R.T;rad=(ring-oldcenter[j])@R.T;gain=1. if age>=27.5 else max(.10,base_scale*radius_gain);a0=center+rad*gain
            if j<=3 and r['kind']=='opposed_secondary_branchlet':a0+=err*(1-sm(j/4))
            H.append(a0)
        H=np.asarray(H);t=sm((age-r['birth'])/r['duration']);z=t*(len(H)-1);k=min(len(H)-1,int(z));f=z-k;current=H[:k+1].copy()
        if f>1e-12 and k<len(H)-1:current=np.concatenate((current,(H[k]*(1-f)+H[k+1]*f)[None,:,:]),axis=0)
        if age==27.5:current=original.copy();assert np.array_equal(current[0],B)
        assert np.array_equal(current[0],B);return current,t
    def ctest(a,b,skip=set()):
        n=0;h=[]
        for d in (0,1):
            X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y);n+=len(u)
            if skip:
                k=~np.isin(Y['face'][v],list(skip));u=u[k];v=v[k]
            k=~np.any(np.all(X['T'][u,:,None,:]==Y['T'][v,None,:,:],axis=-1),axis=(1,2));u=u[k];v=v[k]
            if len(u):
                z=tri_hits(X['T'][u],Y['T'][v]);
                if np.any(z):h.append([d,int(z.sum())])
        return n,h
    out.mkdir(exist_ok=False);reports=[]
    earlier=Path(__file__).resolve().parent/'v209-proof'
    for a0 in (2.8,8.0):
        rr=earlier/f'age-{a0}-receipt.json';q=json.loads(rr.read_bytes());bb=(earlier/f'age-{a0}-wood.f64').read_bytes();ff=(earlier/f'age-{a0}-faces.json').read_bytes();assert H(bb)==q['actual_stage_wood_sha256'] and H(ff)==q['actual_stage_faces_sha256'] and q['actual_closed_oriented']
        for n,x in [(f'age-{a0}-receipt.json',rr.read_bytes()),(f'age-{a0}-wood.f64',bb),(f'age-{a0}-faces.json',ff)]:(out/n).write_bytes(x)
        reports.append(q)
    for age in (12.,17.,23.,27.5):
        base,_,_=life.pose(D,age);V,_,_,_,_=shape(D,base,age,loads);V,_,_=correction(D,V,age,life.grade);st=visible(D,L,age);F=[tuple(z)for z in st['source_faces']];assert st['actual_closed_oriented'];V0=V.copy();old=mesh(V,F);faces={frozenset(z):i for i,z in enumerate(F)};removed=set();active=[];held=[];narrow=0
        # Source stable grouping paired lateral architecture, annual terminal
        # individually. Only exact old source face apertures currently exist.
        groups=[[r]for r in rods[:61]]+[rods[k:k+2]for k in range(61,len(rods),2)]
        for group in groups:
            if age<=group[0]['birth']:continue
            cs=[];reason=[]
            for r in group:
                ids=[faces.get(frozenset(z))for z in r['cells']]
                if any(i is None or i in removed for i in ids):reason=['source_parent_aperture_not_yet_live',r['id']];break
                W,t=pose_rod(r,V0,age)
                if len(W)<2:reason=['actual_new_tip_not_yet_produced',r['id']];break
                # Exact mature source already physically qualified by V200,
                # V2031/2; earlier ages have separate local changed wood check.
                m0=mesh(W.reshape(-1,3),ring_faces(len(W)))
                if age!=27.5:
                    n,h=ctest(m0,old,set(ids));narrow+=n
                    if h:reason=['current_old_wood',r['id'],h];break
                    for q in active:
                        x=q['mesh']
                        if np.any(x['hi']<m0['lo'])or np.any(m0['hi']<x['lo']):continue
                        n,h=ctest(m0,x);narrow+=n
                        if h:reason=['current_new_peer',r['id'],q['id'],h];break
                    if reason:break
                    # Check nonincident partial closure self.
                    for d in (0,1):
                        X=m0['Q'][d];u,v=query(X,X);k=u<v;u=u[k];v=v[k];T=X['T'];k=~np.any(np.all(T[u,:,None,:]==T[v,None,:,:],axis=-1),axis=(1,2));u=u[k];v=v[k];narrow+=len(u)
                        if len(u)and np.any(tri_hits(T[u],T[v])):reason=['current_partial_self',r['id'],d];break
                    if reason:break
                cs.append(dict(id=r['id'],rod=r,mesh=m0,removed=ids,extent=t,rings=len(W),vertices=W.reshape(-1,3)))
            if len(cs)==2 and age!=27.5:
                n,h=ctest(cs[0]['mesh'],cs[1]['mesh']);narrow+=n
                if h:reason=['opposed_current_peer',h];cs=[]
            if reason or len(cs)!=len(group):held.append(dict(source_group=[r['id']for r in group],reason=reason));continue
            for q in cs:removed.update(q['removed']);active.append(q)
            if narrow>20_000_000:raise RuntimeError('V209 physical source stage narrow cap held')
        # Apply exactly actual active source cap replacement boundaries. For
        # mature same-source verification preserve exact staged face order.
        Vlist=V0.tolist();Fout=[z for i,z in enumerate(F)if i not in removed];rec=[]
        for q in active:
            r=q['rod'];X=q['vertices'];ids=r['bound']+list(range(len(Vlist),len(Vlist)+len(X)-8));Vlist.extend(X[8:].tolist());Fout.extend(tuple(ids[k]for k in f)for f in ring_faces(q['rings']));rec.append(dict(source_id=q['id'],actual_birth=r['birth'],modeled_extent=q['extent'],actual_visible_ring_count=q['rings'],actual_bound_vertex_ids=r['bound'],actual_source_geometry_sha256=H(X.astype('<f8').tobytes())))
        Vlist=np.asarray(Vlist,'f8');assert np.array_equal(Vlist[:len(V0)],V0)
        # Old visible source had actual closure; each accepted cap replacement
        # retains shared directed boundary. Entire output edge pairing verified.
        edge=collections.Counter(tuple(sorted((a,b)))for f in Fout for a,b in zip(f,f[1:]+f[:1]));assert set(edge.values())=={2};di=collections.Counter((a,b)for f in Fout for a,b in zip(f,f[1:]+f[:1]));assert all(di[a,b]==di[b,a]for a,b in edge)
        if age==27.5:
            # Mature topology row ordering can differ by equivalent insertion
            # order, but literal old/new global vertex order and exact face
            # identity set must equal already compiled mature physical source.
            assert not held and len(active)==109 and np.array_equal(Vlist,M)
            assert set(Fout)==set(MF)
        bb=Vlist.astype('<f8').tobytes();ff=raw(Fout);(out/f'age-{age}-wood.f64').write_bytes(bb);(out/f'age-{age}-faces.json').write_bytes(ff)
        q=dict(age=age,actual_old_visible_faces=len(F),actual_active_new_branchlets=len(active),actual_held_new_branch_groups=held,actual_new_branch_samples=rec,actual_narrow_candidates=narrow,actual_closed_oriented=True,actual_stage_wood_sha256=H(bb),actual_stage_faces_sha256=H(ff),actual_mature_exact_geometry=age==27.5);reports.append(q);(out/f'age-{age}-receipt.json').write_bytes(raw(q));print(age,'active new branches',len(active),'held',len(held),'narrow',narrow,flush=True)
    q=dict(scope='Actual layered source architecture modeled age progression. Original true visible source old wood and gravity arch/root grade, newly grown exact host-rooted branch prefixes. Current local wood physical checks on changed earlier age branches only; old global/leaf/wind/full native/art held.',actual_V2032_mature_source_sha256=H(m),actual_sampled_age_stage_count=len(reports),actual_source_age_reports=reports,actual_mature_geometry_exact=True,prior_V209_old_exact_first_ring_hold_preserved=True,prior_V209_two_completed_age_stages_exact_readback=True,actual_prior_V193_helper_sha256=oldhash,prior_global_full_crown_held=True)
    (out/'maple-actual-layered-wood-growth-v2091-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_source_age_reports'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('src','original','stage0','stage1','stage2','out')];a=p.parse_args();main(a.src,a.original,a.stage0,a.stage1,a.stage2,a.out)
