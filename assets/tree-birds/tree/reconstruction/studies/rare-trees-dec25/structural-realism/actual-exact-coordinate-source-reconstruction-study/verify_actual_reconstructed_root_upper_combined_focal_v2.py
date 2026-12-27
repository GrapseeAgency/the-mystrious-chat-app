"""Independent exact-source recovered foot/crest/V5 upper cambial combined audit.
Uses actual earlier V3/V4 historical actor witness, exact recovered numerical
ring and owner archives, exact old plan payloads, both native polygon fans;
does not execute the legacy parser requiring unrecovered old native bytes.
Includes true source organ anchor swallowing, parent branch support, actual
changed root terrain underside, contact classifications of real local
parent unions only. Focal actual source; full-age old wood/optics separate.
"""
from pathlib import Path
import sys,json,hashlib,ast,math
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as original
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'actual-recovered-lateral-roundness-source-study'))
from verify_recovered_curved_section_physical_coverage_v1 import soil
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(base,sp,times):
    E=original.binding(base,sp);K=E['K'];root=base/'structural-realism'
    hist_path=base/("cerrado-jacaranda-study/v3-structural-native-author-attempt1/cerrado-jacaranda-native-v3-living-junctions.author.json"if sp=='jac'else"persian-silk-tree/v4-structural-clean-native-source/persian-silk-tree-native-v4-living-junctions.author.json")
    expected="965c6144f57c91de20395476b50e6e3a07f470dcbe6ba601ec972a36c0ca1220"if sp=='jac'else"0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe"
    assert sha(hist_path)==expected;A=json.loads(hist_path.read_bytes());W=A['stable_axis_history']
    owner=original.owner_path(base,sp);assert sha(owner)==original.OWNER_PINS[sp]['owner_archive_sha']
    old={};new=E['combined'];O={};top={}
    with np.load(E['arr'],allow_pickle=False)as z,np.load(owner,allow_pickle=False)as a:
        for i in range(original.RING_PINS[sp]['total_axes']):
            key=f'axis_{i:04d}';d=z[key+'_dates'];v=z[key+'_rings'];old[i]=(d,v);top[i]=[K['indices'](*v.shape[1:3],m)for m in(0,1)]
            assert W[i]['id']==i
            if i>=7:O[i]=(a[key+'_dates'],a[key+'_uniform_scale'],a[key+'_location'])
    prim=set(E['hi'])-{0}
    assert all(W[i]['parent']==0 for i in prim)
    # Exact original direct trunk leaf gate witness from prior V33/V42:
    # anchors preserved in earlier structural author; source state activity
    # not reconstructed. Conservative all actual source anchors checked.
    gate=root/'native-upper-cambium-source-study'/("jacaranda-v33-actual-trunk-organ-gate-census.json"if sp=='jac'else"persian-v42-actual-trunk-organ-gate-census.json")
    gatepins={"jac":"c4793862a452ecdad252c52944fb05b4e42fcc30a76c26adfe5a578c34b5f318","silk":"91088187fb2b2afb6ba9851d1de790dc753c78eca9681314d530711d035c2187"}
    assert sha(gate)==gatepins[sp]
    station={}
    for key in ('leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses'):
        for w in A[key]:
            assert w['axis'] not in range(1,7)
            station.setdefault(w['axis'],[]).append((w['name'],float(w['station'])))
    # Actual pure signed-shell source restored from immutable ordinary blob;
    # select only two exact mathematical definitions, not historical SDNA.
    src=root/'persian-v42-trunk-foot-cap-source-study/conservative_trunk_foot_cap_source_bulk_candidate.py';assert sha(src)=='6a5274995c9288e2fbcc82a460bd4947de8e67b1cc8b2b0feff4c1caf8666230'
    nodes=[n for n in ast.parse(src.read_bytes()).body if isinstance(n,ast.FunctionDef)and n.name in ('closed_triangles','signed_shell_robust')]
    assert len(nodes)==2
    P=dict(np=np,math=math);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(src),'exec'),P)
    def shell(points,r,fan):
        P['rfaces']=K['faces'](*r.shape[:2]);return P['signed_shell_robust'](points,r,fan)
    def shellrange(points,r):
        a=shell(points,r,0);b=shell(points,r,1);return np.minimum(a,b),np.maximum(a,b)
    # True original terrain source pressure and exact complete root rectangle.
    arr=np.concatenate([new[i].reshape(len(old[i][0]),-1,3)for i in range(7)],axis=1)
    S,_,_=soil(root,sp,arr.astype('f8'))
    rows=[];held=[]
    for f in times:
        X={};Y={};M={};bounds={};affected=[];fails=[]
        for i,(d,v)in old.items():
            x=E['sample'](d,v,f);y=E['sample'](d,new[i],f)if i in new else x
            if i in O:
                dd,g,l=O[i];scale=np.interp(f,dd,g);loc=np.array([np.interp(f,dd,l[:,j])for j in range(3)])
                if scale==0:continue
                x=x*scale+loc;y=y*scale+loc
            X[i]=x;Y[i]=y;m=np.any(x!=y,axis=2);M[i]=m
            if m.any():affected.append(i)
            q=y.reshape(-1,3);bounds[i]=(q.min(0),q.max(0))
        worstarea=1.;parent_brackets=0;root_undersides=0
        for i in affected:
            x=X[i];y=Y[i];m=M[i];q=y.reshape(-1,3)
            for t in top[i]:
                changed=m.reshape(-1)[t].any(1);a=x.reshape(-1,3)[t[changed]];b=q[t[changed]]
                area0=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1);area1=np.linalg.norm(np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]),axis=1)
                if np.any(area0<=1.e-20):fails.append(dict(axis=i,reason='changed actual source baseline triangle degenerate'));continue
                r=float(np.min(area1/area0));worstarea=min(worstarea,r)
                if r<.75:fails.append(dict(axis=i,reason='actual changed triangle area ratio',ratio=r))
            if 1<=i<=6:
                l,h=S.at(q,f);below=(q[:,2]<l-.0002).reshape(y.shape[:2])
                if not np.all(below[m.any(1)].any(1)):fails.append(dict(axis=i,reason='affected root ring lost buried underside'))
                root_undersides+=int(m.any(1).sum())
            if i in prim:
                assert np.array_equal(x[0],y[0])
                for w in W:
                    if w['parent']==i:
                        j=int(w['parent_station']*(len(x)-1))
                        if not np.array_equal(x[j:j+2],y[j:j+2]):fails.append(dict(axis=i,reason='actual child bracket altered',child=w['id']))
                        parent_brackets+=1
                c0=Y[0].mean(1);b0=X[0].mean(1);j=min(len(c0)-2,int(W[i]['parent_station']*(len(c0)-1)));t=W[i]['parent_station']*(len(c0)-1)-j
                drift=float(np.linalg.norm((c0[j]*(1-t)+c0[j+1]*t)-(b0[j]*(1-t)+b0[j+1]*t)))
                if drift>=3.e-7:fails.append(dict(axis=i,reason='actual parent source station moved',m=drift))
                a0=shellrange(x[0],X[0])[1];a1=shellrange(y[0],Y[0])[1];b0=shellrange(x[1],X[0])[1];b1=shellrange(y[1],Y[0])[1];c1=shellrange(y[2],Y[0])[0];old2=shellrange(x[2],X[0])[0]
                ok=(float(a1.max()-a0.max())<=.0001 and np.sum(b1>0)>=max(0,np.sum(b0>0)-4) and not np.any((old2>.0001)&(c1<=-.0001)))if f<451 else float(a1.max())<=.00015 and np.sum(b1>0)>=7 and np.all(c1>0)
                if not ok:fails.append(dict(axis=i,reason='actual parent shell cap/shaft support'))
        anchors=[];anchor_names=[]
        for i,ss in station.items():
            if i not in Y:continue
            c=Y[i].mean(1)
            for n,t in ss:
                u=t*(len(c)-1);j=min(len(c)-2,int(u));anchors.append(c[j]*(1-u+j)+c[j+1]*(u-j));anchor_names.append(n)
        anchors=np.asarray(anchors);anchorchecks=0
        for i in affected:
            lo,hi=bounds[i];ids=np.flatnonzero(np.all((anchors>=lo-1.e-7)&(anchors<=hi+1.e-7),axis=1))
            if len(ids):
                z0,z1=shellrange(anchors[ids],X[i]);q0,q1=shellrange(anchors[ids],Y[i]);anchorchecks+=len(ids)
                swallowed=ids[(z0>.0001)&(q1<-.0001)]
                if len(swallowed):fails.append(dict(axis=i,reason='actual preserved old organ anchor swallowed',names=[anchor_names[j]for j in swallowed]))
        checks=0;allowed=[];contacts=0
        for fan in(0,1):
            cache={};pairs=set()
            def mesh(i):
                if i not in cache:cache[i]=K['Mesh'](X[i],Y[i],top[i][fan],M[i])
                return cache[i]
            for i in affected:
                a=mesh(i)
                for j in Y:
                    if K['overlaps'](a.changed_bound,bounds[j]):pairs.add(tuple(sorted((i,j))))
            for i,j in sorted(pairs):
                a=mesh(i);b=mesh(j);rp,n=K['new_pairs'](a,b,same=i==j,exclude_proximal_below=Y[j].shape[1] if i==0 and j in prim else None)
                checks+=1;contacts+=n
                for ii,jj in rp:
                    q=K['contact_points'](a.tri[ii],b.tri[jj]);inside=buried=False
                    if len(q):
                        _,s1=shellrange(q,Y[0]);inside=bool(np.all(s1<-.0002))
                        if (i<7 and j<7):lo,hi=S.at(q,f);buried=bool(np.all(q[:,2]<lo-.0002))
                    reason=None
                    if i==0 and 1<=j<=6 and len(q):
                        # Exact existing root local collar interval and true
                        # old source proximal height, original reviewed margin.
                        p0,_=shellrange(X[j].reshape(-1,3),X[0]);r=np.flatnonzero((p0.reshape(X[j].shape[:2])<=.0001).any(1));last=int(r.max())if len(r)else 0
                        if int(np.min(b.top[jj]//Y[j].shape[1]))<=last+1 and np.max(q[:,2])<=float(X[j][:,:,2].max())+.025001:reason='actual original local root-parent collar interval'
                    elif i in prim and j in prim and inside:reason='actual concealed primary siblings inside candidate trunk parent'
                    if reason is None and i<7 and j<7 and (inside or buried):reason='actual basal concealed root contact (not no-contact)'
                    if reason:allowed.append(dict(axes=[i,j],fan=fan,triangle_pair=[int(ii),int(jj)],classification=reason))
                    else:fails.append(dict(axes=[i,j],fan=fan,triangle_pair=[int(ii),int(jj)],reason='unresolved new possible other/visible/self wood contact'))
        if fails:held.append(float(f))
        rows.append(dict(frame=f,actual_changed_axes=affected,actual_min_changed_triangle_area_ratio=worstarea,actual_root_underside_ring_checks=root_undersides,actual_child_parent_bracket_checks=parent_brackets,actual_old_organ_anchor_checks=anchorchecks,actual_changed_pair_fans=checks,actual_candidate_possible_touched_pairs=contacts,actual_permitted_intentional_or_concealed_parent_contacts=allowed,failures=fails))
    result=dict(scope="Independent actual combined root/upper numerical-source focal proof bound to exact earlier archived structural V3/V4 actor identity, exact owner trajectories, old root/upper plan arrays, actual direct trunk gate source and exact old terrain. Reports intentional source parent union and all unrelated contacts. Not original missing V33/V42 native parser or full native acceptance.",species=sp,archived_original_structural_author_sha256=expected,actual_gate_source_sha256=sha(gate),actual_focal_source_dates=len(rows),actual_changed_pair_fan_checks=sum(x['actual_changed_pair_fans']for x in rows),actual_held_focal_dates=held,actual_combined_source_focal_pass=not held,actual_full_age_and_native_optical_acceptance_held=True,rows=rows)
    print(json.dumps(result,separators=(',',':')))
    if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),sys.argv[2],tuple(map(float,sys.argv[3:])))
