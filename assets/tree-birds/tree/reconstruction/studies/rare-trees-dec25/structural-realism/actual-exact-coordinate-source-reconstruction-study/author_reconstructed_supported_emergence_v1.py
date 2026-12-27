"""Root-only distinct supported-emergence native author from reconstructed V3/V4.
Replays exact fully recovered numerical owner transforms; binds actual current
structural stock and preserves all existing key blocks, meshes, organ local
rotation/location/scale actions. Explicitly does not recover old native bytes.
"""
from pathlib import Path
import hashlib,json,sys
import numpy as np
import bpy
from mathutils import Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
import reconstruct_archived_prior_wood_key_coordinates_v1 as source
from reconstruct_archived_owner_curves_from_exact_ring_archive_v1 import PINS as OWN
from verify_reauthored_v1_native_editable_stock_v1 import coords
from verify_recovered_root_upper_continuous_world_merge_v1 import owner_path
F=np.arange(1.,841.)
def fingerprint(fc):
    point=coords(fc.keyframe_points,'co',2)
    return hashlib.sha256(point.tobytes()+('|'.join(x.interpolation for x in fc.keyframe_points)).encode()).hexdigest()
def lookup(o,path,index=0):
    f=o.animation_data.action.fcurves.find(path,index=index)
    assert f is not None,(o.name,path,index)
    return f
def readfc(fc,interpolation):
    p=coords(fc.keyframe_points,'co',2)
    assert len(p) and np.isfinite(p).all() and np.all(np.diff(p[:,0])>0)
    assert all(k.interpolation==interpolation for k in fc.keyframe_points)
    return p
def evaluate(p,constant=False):
    if constant:
        return p[np.clip(np.searchsorted(p[:,0],F,side='right')-1,0,len(p)-1),1]
    return np.interp(F,p[:,0],p[:,1])
def boolean_curves(o):
    a,b=[readfc(lookup(o,k),'CONSTANT')for k in ('hide_render','hide_viewport')]
    assert np.array_equal(a,b) and np.all(np.isin(a[:,1],[0.,1.]))
    return a
def set_points(fc,data,interp):
    data=np.asarray(data,dtype='f4').reshape(-1,2)
    assert len(data) and np.isfinite(data).all() and np.all(np.diff(data[:,0])>0)
    # Remove all original points on only the specifically authorized visibility
    # curve; other local action paths are never changed.
    while len(fc.keyframe_points):fc.keyframe_points.remove(fc.keyframe_points[-1],fast=True)
    fc.keyframe_points.add(len(data));fc.keyframe_points.foreach_set('co',data.reshape(-1))
    for p in fc.keyframe_points:p.interpolation=interp
    fc.update()
    assert np.array_equal(readfc(fc,interp),data)
def set_new(o,path,i,d,v):
    a=o.animation_data.action
    assert a.fcurves.find(path,index=i)is None and a.users==1
    fc=a.fcurves.new(path,index=i);set_points(fc,np.column_stack((d,v)),'LINEAR')
def replace_gates(o,vis,scale):
    old=boolean_curves(o);oldv=evaluate(old,True)<.5
    if np.array_equal(vis,oldv):return []
    changes=np.r_[0,np.flatnonzero(vis[1:]!=vis[:-1])+1]
    # Every newly written transition strictly zero-sized at the date.
    assert all(float(np.max(np.abs(scale[j])))==0. for j in changes[1:]),o.name
    raw=np.column_stack((F[changes],~vis[changes])).astype('f4')
    for p in ('hide_render','hide_viewport'):set_points(lookup(o,p),raw,'CONSTANT')
    return raw.tolist()
def preserve_local(o):
    allc=o.animation_data.action.fcurves
    return {f"{f.data_path}:{f.array_index}":fingerprint(f) for f in allc if f.data_path not in ('hide_render','hide_viewport')}
def verify_source(root,sp,master,master_sha,stock_sha):
    assert source.sha(master)==master_sha and Path(bpy.data.filepath).resolve()==master
    stock=master.parent.parent/f'actual-rebuilt-structural-cambium-{sp}-stock-v1/actual-rebuilt-structural-native-stock-receipt.json'
    assert source.sha(stock)==stock_sha
    r=json.loads(stock.read_bytes());a=json.loads(master.with_suffix('.author.json').read_bytes())
    assert r['species']==sp and r['actual_reconstructed_master_sha256']==master_sha==a['sha256']
    assert r['actual_complete_structural_native_stock_pass'] and r['actual_all_native_corrected_coordinate_keys_exact'] and not r['original_historical_native_binary_recovered']
    q=owner_path(root,sp);assert source.sha(q)==OWN[sp]['owner_archive_sha'] and q.stat().st_size==OWN[sp]['owner_archive_bytes']
    assert len(a['stable_axis_history'])==source.PINS[sp]['total_axes'] and r['exact_archived_corrected_key_archive_sha256']==source.PINS[sp]['expected_ring_archive']
    return a,q
def build_plan(root,sp,A,q):
    D=bpy.data;hist=A['stable_axis_history'];P=OWN[sp]
    BIRTH={};G={};T={};wood=[]
    with np.load(q,allow_pickle=False)as z:
        assert len(z.files)==3*P['owner_count']
        for i,w in enumerate(hist):
            o=D.objects[w['native_object']]
            assert o.parent is None and not o.constraints and not o.modifiers
            assert o.animation_data.action.users==1 and o.data.shape_keys is not None
            gates=boolean_curves(o);old=evaluate(gates,True)<.5
            assert np.array_equal(old,F>=w['born'])
            if i<7:
                d=np.array([1,840],dtype='f4');g=np.ones(2,dtype='f4');l=np.zeros((2,3),dtype='f4')
                born=w['born'];G[i]=np.ones(len(F));T[i]=np.zeros((len(F),3))
            else:
                key=f'axis_{i:04d}'
                d=z[key+'_dates'];g=z[key+'_uniform_scale'];l=z[key+'_location']
                assert d[0]==1 and d[-1]==840 and len(d)==len(g)==len(l) and np.all(np.diff(d)>0)
                assert g[0]==g[1]==0. and g[-1]==g[-2]==1. and np.min(g)>=0 and np.all(l[-2:]==0.)
                born=int(d[1]);assert born>=w['born'] and born>BIRTH[w['parent']]
                G[i]=np.interp(F,d,g);T[i]=np.column_stack([np.interp(F,d,l[:,j])for j in range(3)])
                assert np.all(G[i][P['mature']-1:]==1.) and np.all(T[i][P['mature']-1:]==0.)
            BIRTH[i]=born
            wood.append((o,w,d,g,l,born))
    organs=[]
    key_count=0;premature=0;early_actor_hinges=0;max_seat=0.
    # The actual original corrected numeric coordinates are the authorized
    # physical owner points; compare each actual saved organ action against
    # its exact source station at ALL old integer visible nonzero dates.
    pre=source.bound(root,source.PINS[sp]['receipt']);p=json.loads(pre.read_bytes())
    ring=pre.parent/p['array_archive_filename'];assert source.sha(ring)==p['array_archive_sha256']
    centers={}
    with np.load(ring,allow_pickle=False)as z:
        for i in range(len(hist)):
            d=z[f'axis_{i:04d}_dates'];v=z[f'axis_{i:04d}_rings']
            low=np.clip(np.searchsorted(d,F,side='right')-1,0,len(d)-2);high=low+1
            t=np.clip((F-d[low])/(d[high]-d[low]),0,1)[:,None,None,None]
            # Match original source exact interpolation then ring centroid
            # order rather than approximating centroids before interpolation.
            c=(v[low].astype('f8')*(1-t)+v[high].astype('f8')*t).mean(2)
            centers[i]=c*G[i][:,None,None]+T[i][:,None,:]
    for k,key in [('leaf','leaf_anchor_witnesses'),('flower','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]:
        for w in A[key]:
            i=w['axis'];o=D.objects[w['name']]
            assert o.parent is None and not o.constraints and not o.modifiers and o.animation_data.action.users==1
            oldgate=boolean_curves(o);old=evaluate(oldgate,True)<.5;new=old&(F>=BIRTH[i])
            scale=np.column_stack([evaluate(readfc(lookup(o,'scale',j),'LINEAR'))for j in range(3)])
            loc=np.column_stack([evaluate(readfc(lookup(o,'location',j),'LINEAR'))for j in range(3)])
            assert np.min(scale)>=0
            world=scale*G[i][:,None];effective=new&(world.max(1)>0.)
            assert not np.any(effective&(F<BIRTH[i]))
            c=centers[i];station=float(w['station'])*(c.shape[1]-1);j=min(c.shape[1]-2,int(station));r=station-j
            expected=c[:,j]*(1-r)+c[:,j+1]*r
            actual=loc*G[i][:,None]+T[i]
            if np.any(effective):max_seat=max(max_seat,float(np.linalg.norm(actual-expected,axis=1)[effective].max()))
            key_count+=int(effective.sum())
            premature+=int(np.any(old&(scale.max(1)>0.)&(F<hist[i]['born'])))
            early_actor_hinges+=int(not np.array_equal(old,new))
            if not np.array_equal(old,new):
                changes=np.flatnonzero(new[1:]!=new[:-1])+1
                assert np.all(world[changes].max(1)==0.),o.name
            organs.append((o,w,k,new,world,preserve_local(o),source.hd(oldgate),o.data.name))
    assert len(organs)==(9092 if sp=='jac' else 4607) and max_seat<5e-5
    return wood,organs,dict(actual_native_visible_nonzero_organ_world_seat_pairs=key_count,maximum_actual_source_organ_world_seat_error_m=max_seat,prior_premature_organ_actors=premature,actual_organs_needing_new_gate=early_actor_hinges)
def author(root,sp,master,master_sha,stock_sha,out):
    assert not out.exists() and not out.with_suffix('.author.json').exists()
    A,q=verify_source(root,sp,master,master_sha,stock_sha)
    wood,organs,metrics=build_plan(root,sp,A,q)
    wrows=[];orows=[]
    for i,(o,w,d,g,l,born) in enumerate(wood):
        old=boolean_curves(o)
        if i>=7:
            for j in range(3):
                set_new(o,'scale',j,d,g);set_new(o,'location',j,d,l[:,j])
            oldvis=evaluate(old,True)<.5;newvis=F>=born
            # The archived owner scale is exactly zero at new visibility birth.
            assert np.interp(born,d,g)==0.
            if not np.array_equal(oldvis,newvis):
                a=np.array([[1.,1.],[born,0.]],dtype='f4')
                assert born>1
                for p in ('hide_render','hide_viewport'):set_points(lookup(o,p),a,'CONSTANT')
        wrows.append(dict(axis=i,actor=o.name,new_birth=born,mesh=o.data.name,original_native_shape_key_count=len(o.data.shape_keys.key_blocks)))
    for o,w,k,new,world,local,oldgate,mesh in organs:
        changed=replace_gates(o,new,world)
        o.parent=bpy.data.objects[A['stable_axis_history'][w['axis']]['native_object']]
        o.matrix_parent_inverse=Matrix.Identity(4)
        assert preserve_local(o)==local and o.data.name==mesh and o.parent is not None
        assert np.array_equal(evaluate(boolean_curves(o),True)<.5,new)
        orows.append(dict(actor=o.name,kind=k,axis=w['axis'],mesh=mesh,new_visibility_gate=changed,old_visibility_float32_sha256=oldgate,preserved_local_action_fingerprint=local))
    S=bpy.context.scene;S.frame_set(OWN[sp]['mature'])
    assert all(np.max(np.abs(np.asarray(o.matrix_world,dtype='f8')-np.eye(4)))<1e-6 for o,*_ in wood)
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
    assert out.exists() and source.sha(master)==master_sha
    A=dict(A);A.update(master=out.name,sha256=source.sha(out),nbytes=out.stat().st_size)
    A['distinct_supported_emergence_reconstruction']=dict(scope='Actual source-exact numerical owner transforms plus newly verified native organ ownership. Original historical native binary not recovered; downstream native stock, root/upper branches, flower/season/optic work remain.',
        species=sp,exact_reconstructed_prior_master_sha256=master_sha,exact_reconstructed_prior_structural_stock_sha256=stock_sha,
        exact_original_owner_archived_numeric_curves_sha256=source.sha(q),actual_wood_owner_transforms=len(wood)-7,
        actual_native_organs_bound=len(organs),actual_original_native_wood_keys=sum(x['original_native_shape_key_count']for x in wrows),original_native_binary_recovered=False,**metrics)
    out.with_suffix('.author.json').write_text(json.dumps(A,ensure_ascii=False,indent=2)+'\n')
    r=dict(A['distinct_supported_emergence_reconstruction'],master_sha256=A['sha256'],author_sha256=source.sha(out.with_suffix('.author.json')),wood_rows=wrows,organ_rows=orows)
    (out.parent/'actual-distinct-supported-emergence-author-receipt.json').write_text(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n')
    print(json.dumps({k:v for k,v in r.items()if k not in ('wood_rows','organ_rows')}),flush=True)
if __name__=='__main__':
    sp,p,sha,stock,out,permit=sys.argv[sys.argv.index('--')+1:]
    assert permit=='ROOT_COORDINATED_EXACT_RECONSTRUCTED_SUPPORTED_EMERGENCE_ONLY'
    author(Path(__file__).resolve().parents[2],sp,Path(p).resolve(),sha,stock,Path(out).resolve())
