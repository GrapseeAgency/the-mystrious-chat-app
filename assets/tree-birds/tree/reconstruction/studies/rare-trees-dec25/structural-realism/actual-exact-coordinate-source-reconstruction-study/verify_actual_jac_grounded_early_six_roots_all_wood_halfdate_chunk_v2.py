"""Exact six early grounded root source candidates versus actual all old wood.
All root0 collar geometry and original native topology preserved. Verify
historical actual early source geometry patch receipts and actual owner world
transforms; classify only supported local below-grade/inside-parent root
collars, any other new possible inter-axis contact held. Actual existing
non-root organ source stations must not be swallowed. Full earlier per-root
self/terrain proof separate; no native scene or optical claim.
"""
from pathlib import Path
import sys,json,hashlib,ast,math
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as original
from verify_actual_recovered_jac_lateral_and_repaired_host_focal_v2 import tip_repair
from verify_recovered_curved_section_physical_coverage_v1 import soil
from root_source_triangle_closest_witness_v1 import closest
PINS={1:"e873326a54c3d6704e15091ba6471a559ca9318f7a84ade3488da72ce6e9f366",2:"5528feec466650f02201a07d92a8a3277767d3eaec15d3713b61d04147e999b0",3:"23153f2dbc7d4b8a5f719602950074a168080fc10546d024cf8d7c5b4c5b8f7a",4:"5951400175f63089b0641a5ed138bf6eb89a76e495feb431cc88e5ab39643281",5:"2d87795a105614211207b649f733f60c751f9c34ae7323528e60aab7067379ac",6:"73613f386523407d1edd7dd9b8581078baed14e200e2fece27560ada95aab210"}
def h(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def early_repair(base,v,d,i):
    folder=Path(__file__).resolve().parent/('actual-jac-early-grounded-root-arc-full-source-v2'if i==1 else'actual-jac-early-grounded-root-arc-full-source-v3')
    p=folder/f'root-{i}.json';assert sha(p)==PINS[i]
    r=json.loads(p.read_bytes());assert r['actual_full_early_physical_source_gate_pass'] and r['actual_full_source_halfdates']==489
    assert h(v)==r['exact_previous_active_repaired_root_archive_sha256']
    out=v.copy()
    for row in r['actual_early_source_key_patch']:
        j=row['key_index'];assert int(d[j])==row['frame']<220
        assert h(v[j])==row['exact_original_full_key_sha256']
        out[j,1:]=np.asarray(row['actual_new_early_rings1_through12_xyz_m'],dtype='f4')
        assert h(out[j])==row['exact_target_full_key_sha256']
    assert h(out)==r['exact_early_new_root_archive_sha256'] and np.array_equal(v[:,0],out[:,0]) and np.array_equal(v[d>=220],out[d>=220])
    return out
def main(base,times,out):
    assert not out.exists()
    E=original.binding(base,'jac');K=E['K'];owner=original.owner_path(base,'jac')
    assert sha(owner)==original.OWNER_PINS['jac']['owner_archive_sha']
    old={};new={};O={};top={}
    with np.load(E['arr'],allow_pickle=False)as z,np.load(owner,allow_pickle=False)as a:
        for i in range(original.RING_PINS['jac']['total_axes']):
            c=f'axis_{i:04d}';d=z[c+'_dates'];v=z[c+'_rings']
            if i in E['combined']:v=E['combined'][i]
            if 1<=i<=6:
                v=tip_repair(v,i);new[i]=(d,early_repair(base,v,d,i))
            old[i]=(d,v);top[i]=[K['indices'](*v.shape[1:3],m)for m in(0,1)]
            if i>=7:O[i]=(a[c+'_dates'],a[c+'_uniform_scale'],a[c+'_location'])
    # Exact root shell distance math extracted from restored original source,
    # no execution of that source's historical native SDNA parser.
    src=base/'structural-realism/persian-v42-trunk-foot-cap-source-study/conservative_trunk_foot_cap_source_bulk_candidate.py'
    assert sha(src)=='6a5274995c9288e2fbcc82a460bd4947de8e67b1cc8b2b0feff4c1caf8666230'
    nodes=[n for n in ast.parse(src.read_bytes()).body if isinstance(n,ast.FunctionDef)and n.name in ('closed_triangles','signed_shell_robust')]
    assert {n.name for n in nodes}=={'closed_triangles','signed_shell_robust'}
    P=dict(np=np,math=math,rfaces=K['faces'](13,11))
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(src),'exec'),P)
    def shell_range(points,r):
        a=P['signed_shell_robust'](points,r,0);b=P['signed_shell_robust'](points,r,1)
        return np.minimum(a,b),np.maximum(a,b)
    # Actual archived structural V3 source stable axes and all original actual
    # organ witness material stations. Later old V33 native scene not claimed.
    author=base/'cerrado-jacaranda-study/v3-structural-native-author-attempt1/cerrado-jacaranda-native-v3-living-junctions.author.json'
    assert sha(author)=='965c6144f57c91de20395476b50e6e3a07f470dcbe6ba601ec972a36c0ca1220'
    A=json.loads(author.read_bytes());assert len(A['stable_axis_history'])==len(old)
    stations={}
    for key in ('leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses'):
        for w in A[key]:
            assert w['axis']not in range(1,7)
            stations.setdefault(w['axis'],[]).append((w['name'],float(w['station'])))
    combined=np.concatenate([a.reshape(len(d),-1,3)for d,a in new.values()],axis=1)
    T,_,_=soil(base/'structural-realism','jac',combined.astype('f8'))
    prior=D=Path(__file__).resolve().parent
    q=D/"actual-jac-early-root-collar-held-witness-v2.json";assert sha(q)=="8962e0dba15581506224dd5d04dcebcb71893a1fcbd020daf17f70f103bbce07"
    assert json.loads(q.read_bytes())["actual_all_prior_held_witnesses_resolved"]
    rows=[];held=[]
    for f in times:
        X={};Y={};M={};bounds={};affected=set()
        for i,(d,v) in old.items():
            x=E['sample'](d,v,f);y=E['sample'](*new[i],f)if i in new else x
            if i in O:
                dd,g,l=O[i];scale=np.interp(f,dd,g);loc=np.array([np.interp(f,dd,l[:,j])for j in range(3)])
                if scale==0:continue
                x=x*scale+loc;y=y*scale+loc
            X[i]=x;Y[i]=y;m=np.any(x!=y,axis=2);M[i]=m
            if m.any():affected.add(i);assert not m[0].any()
            q=y.reshape(-1,3);bounds[i]=(q.min(0),q.max(0))
        permitted=[];failed=[];checked=0;new_contacts=0;anchor_checks=0
        for fan in(0,1):
            cache={};seen=set()
            def mesh(i):
                if i not in cache:cache[i]=K['Mesh'](X[i],Y[i],top[i][fan],M[i])
                return cache[i]
            for i in affected:
                a=mesh(i)
                for j in X:
                    if i==j:continue
                    pair=tuple(sorted((i,j)))
                    if pair in seen:continue
                    seen.add(pair)
                    if not K['overlaps'](a.changed_bound,bounds[j]) and not (j in affected and K['overlaps'](mesh(j).changed_bound,bounds[i])):continue
                    b=mesh(j);rp,n=K['new_pairs'](a,b);checked+=1
                    pair_rows=[];witness=[]
                    for ii,jj in rp:
                        new_contacts+=1;q=K['contact_points'](a.tri[ii],b.tri[jj])
                        ri=int(np.min(a.top[ii]//11));rj=int(np.min(b.top[jj]//11))if j<7 else None
                        row=dict(axis_pair=[i,j],fan=fan,candidate_triangle_pair=[int(ii),int(jj)],actual_contact_point_count=len(q),actual_first_member_ring=ri,actual_second_member_ring=rj)
                        if not len(q):
                            dist,p0,p1=closest(a.tri[ii],b.tri[jj]);row['actual_closest_distance_m']=dist
                            if dist>K['TOL']+1e-10:
                                row['classification']='strict true physical triangle separation';permitted.append(row);continue
                            q=np.stack((p0,p1))
                        local=i in range(1,7) and j in range(7) and ri<=1 and rj is not None and rj<=1
                        if not local:failed.append(row);continue
                        pair_rows.append(row);witness.append(q)
                    if not witness:continue
                    points=np.concatenate(witness);lo,hi=T.at(points,f)
                    try:
                        pfa=P['signed_shell_robust'](points,Y[0],0);pfb=P['signed_shell_robust'](points,Y[0],1)
                        pa,pb=np.minimum(pfa,pfb),np.maximum(pfa,pfb)
                        pcur=pfa if fan==0 else pfb
                        parent_ok=True
                    except AssertionError:
                        pa=pb=np.zeros(len(points));parent_ok=False
                    # Original parent contact interval from actual original
                    # root vertices, not an arbitrary world-space waiver.
                    last=-1;oldtop=radius=0.
                    if j==0:
                        try:
                            p0,p1=shell_range(X[i].reshape(-1,3),X[0])
                            v=np.flatnonzero((p0.reshape(13,11)<=.0001).any(1));last=int(v.max())if len(v)else -1
                        except AssertionError:last=-1
                        oldtop=float(X[i][:2,:,2].max());c=X[i][0].mean(0);radius=float(np.linalg.norm(X[i][0]-c,axis=1).max())
                    offset=0
                    for row,q in zip(pair_rows,witness):
                        n=len(q);sl=slice(offset,offset+n);offset+=n
                        buried=bool(np.all(q[:,2]<=lo[sl]-.0002));inside=parent_ok and bool(np.all(pb[sl]<-.0002))
                        if buried or inside:
                            row.update(actual_contact_fully_buried=buried,actual_contact_inside_both_parent_shell_fans=inside,classification='actual original local same-parent buried/inside collar');permitted.append(row);continue
                        if j==0 and row['actual_contact_point_count'] and last>=0 and row['actual_first_member_ring']<=last+1 and float(q[:,2].max())<=oldtop+radius+2.e-7 and parent_ok:
                            # Contact was extracted on the actual current
                            # parent triangle; check the exact current fan
                            # signed-shell distance, not a generic below-
                            # grade exemption.
                            s0=pcur[sl]
                            if np.max(np.abs(s0))<=2.e-7:
                                row.update(classification='actual original parent surface union at verified proximal collar',actual_parent_surface_max_distance_m=float(np.max(np.abs(s0))),actual_old_parent_contact_ring_limit=last)
                                permitted.append(row);continue
                        failed.append(row)
        # All original source material organ stations (not full meshes) near
        # candidate roots; a new actual root shell may not swallow them.
        anchors=[];names=[]
        for i,ss in stations.items():
            if i not in Y:continue
            c=Y[i].mean(1)
            for n,t in ss:
                u=t*(len(c)-1);j=min(len(c)-2,int(u));q=c[j]*(1-u+j)+c[j+1]*(u-j)
                anchors.append(q);names.append(n)
        anchors=np.asarray(anchors)
        organholds=[]
        for i in affected:
            lo,hi=bounds[i];ids=np.flatnonzero(np.all((anchors>=lo-1.e-7)&(anchors<=hi+1.e-7),axis=1))
            if not len(ids):continue
            p0,p1=shell_range(anchors[ids],Y[i]);anchor_checks+=len(ids)
            organholds.extend(dict(root_axis=i,actual_organ=names[j])for j in ids[p1<-.0001])
        if failed or organholds:held.append(float(f))
        rows.append(dict(frame=float(f),actual_early_changed_root_axes=sorted(affected),actual_old_wood_pair_fan_checks=checked,actual_new_possible_contacts=new_contacts,actual_strict_permitted_basal_root_collar_contacts=permitted,
            actual_held_unrelated_or_exposed_triangle_contacts=failed,actual_original_organ_stations_checked=anchor_checks,actual_held_swallowed_organ_stations=organholds))
    result=dict(scope='Actual six distinct early grounded root source candidates vs all actual old wood at source focal dates; original source V3 organ station anchors, exact owner curves. New unrelated/distal/exposed contact or swallowed organ held. Intended only strict local basal same-parent root collars inside or buried. No original V33 scene claim, full all-date contact proof and optics separate.',species='jac',actual_early_root_source_pins=PINS,
      actual_source_focal_dates=len(rows),actual_all_wood_pair_fan_checks=sum(x['actual_old_wood_pair_fan_checks']for x in rows),actual_all_organic_material_anchor_checks=sum(x['actual_original_organ_stations_checked']for x in rows),
      actual_held_focal_dates=held,actual_all_six_early_root_focal_old_wood_source_pass=not held,rows=rows)
    out.write_text(json.dumps(result,separators=(',',':'))+'\n')
    print(json.dumps({k:v for k,v in result.items()if k!='rows'}),flush=True)
    if held:raise SystemExit(3)
if __name__=='__main__':
    base,mode,a,b,out=sys.argv[1:]
    if mode=='focal':
        times=(1.,15.,48.,90.,132.,175.,198.,205.,210.,219.5,220.)
    else:
        assert mode=='halfdate' and 0<=int(a)<=int(b)<439 and int(b)-int(a)+1<=40
        times=np.arange(int(a),int(b)+1,dtype='f8')*.5+1.
    main(Path(base).resolve(),times,Path(out).resolve())
