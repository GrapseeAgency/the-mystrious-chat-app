"""A small bare-crown breeze using the exact same original maple’s supporting lattice."""
from pathlib import Path
import bpy,sys,json,hashlib,math,numpy as np
sys.dont_write_bytecode=True
BASE='341d4004c814c45454a9a1a998afaef71274399b3852304341b6b9cabf16a32e'
MAIN='2e15fa0829b5780c6c5b1332a5451a6c7e909bb5'
CAGE='Acer | higher resolution sway · leeward shoulder'
NS='Maple | Held by the Fork · '
D=bpy.data
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def curve(f):
    return (f.data_path,f.array_index,f.extrapolation,tuple((tuple(p.co),tuple(p.handle_left),tuple(p.handle_right),p.interpolation,p.easing)for p in f.keyframe_points))
def signature(A):
    t=[curve(f)for f in A.fcurves]
    return hashlib.sha256(json.dumps(t,ensure_ascii=False).encode()).hexdigest()
def ease(x): y=np.clip(x,0.,1.);return y*y*(3.-2.*y)
def lobe(t,k,r):
    if abs(t-k)>=r:return 0.
    return .5+.5*math.cos(math.pi*(t-k)/r)
def edit(calendar):
    assert sha(D.filepath)==BASE
    cal=json.loads(Path(calendar).read_text())
    assert cal['parent_sha256']==BASE
    # These are the exact existing winter stills, not moved to make a new date.
    ranges=((2820,2824,2831,.90),(2999,3004,3011,1.))
    protected=('attached_or_not_detached','airborne_or_finishing','attached_visible_wings')
    for a,m,b,_ in ranges:
        assert all(not any(cal['rows'][format(f/2,'g')][k] for k in protected)for f in range(a*2,b*2+1)),(a,m,b)
    o=D.objects[CAGE];d=o.data;K=d.shape_keys;A=K.animation_data.action
    names=[k.name for k in K.key_blocks]
    assert len(names)==20 and K.use_relative and d.users==1
    old_action=signature(A);old_curves={f.data_path:curve(f)for f in A.fcurves}
    assert len(old_curves)==19
    assert all(x.shape_keys is None or x.shape_keys==K or not x.shape_keys.animation_data or
        x.shape_keys.animation_data.action!=A for x in D.lattices)
    n=len(K.reference_key.data)
    base=np.asarray([tuple(v.co)for v in K.reference_key.data],dtype='d')
    M=np.asarray(o.matrix_world,dtype='d')
    world=base@M[:3,:3].T+M[:3,3]
    spread=np.linalg.norm(world[:,:2],axis=1)
    mask=ease((world[:,2]-.86)/1.92)*(.43+.57*ease((spread-.34)/1.43))
    # Reuse three distinct local directional patterns authored on this exact cage.
    # A delayed lobe and weaker return keep the old parent from rocking as a rigid card.
    modes=[
      ('Outer fans lead','04 | Leeward tips',.027,[(.29,-2.1,1.8),(.95,2.7,2.6),(-.24,5.85,1.15)]),
      ('Sheltered arms answer','12 | Rebound along the grain',.016,[(.35,-1.5,1.45),(.78,3.7,2.90),(-.21,6.2,.8)]),
      ('Small crown eddy','19 | Gusts between the branches',.012,[(.23,-2.8,1.1),(.39,2.1,1.8),(-.52,4.95,1.8)]),
    ]
    rows=[]
    for i,(label,donor,limit,profile)in enumerate(modes):
        p=np.asarray([tuple(v.co)for v in K.key_blocks[donor].data],dtype='d')
        d0=(p-base)*mask[:,None]
        norms=np.linalg.norm(d0@M[:3,:3].T,axis=1);largest=float(norms.max())
        assert largest>.015 and np.all(d0[world[:,2]<=.86]==0.)
        v=d0*(limit/largest)
        p=base+v
        key=o.shape_key_add(name=NS+label,from_mix=False)
        assert len(key.data)==n and key.relative_key==K.reference_key
        key.slider_min=-1.;key.slider_max=1.;key.data.foreach_set('co',p.astype('f').ravel())
        values={1:0.,3120:0.}
        for a,m,b,mul in ranges:
            for f in range(a-1,b+2):
                t=-(m-f)*4./(m-a)if f<m else (f-m)*7./(b-m)
                y=mul*sum(h*lobe(t,k,r)for h,k,r in profile)if a<f<b and f!=m else 0.
                assert abs(y)<=1.;values[f]=y
        for f,v in sorted(values.items()):
            key.value=v
            assert key.keyframe_insert(data_path='value',frame=f,group=NS+'Faint air between seasons')
        for f in A.fcurves:
            if f.data_path==key.path_from_id('value'):
                for q in f.keyframe_points:q.interpolation='LINEAR'
        rows.append(dict(key=key.name,donor_key=donor,world_field_limit_m=limit,temporal_profile=profile,values=values))
    assert {f.data_path:curve(f)for f in A.fcurves if f.data_path in old_curves}==old_curves
    R=dict(parent_commit=MAIN,parent_sha256=BASE,cage=CAGE,old_action_name=A.name,old_action_digest=old_action,old_curves=len(old_curves),
      chronology=[list(x)for x in ranges],keys=rows,protected_source_poses=[2824,3004],bare_calendar_sha256=sha(calendar),
      scope='Original continuous shared cage and native wood, root, bud and station dependencies, only 3 zero-based added fields. Static/seasonal old wood poses, all leaf and wing flight curves, old root, bedding, inherited cameras and all other original animation left as they were.',
      interpretation='Drawn breath through a bare crown, not measured real Japanese maple mechanics. Original transient field modes softened towards old trunk; shorter, smaller winter motion only.')
    D.texts.new(NS+'Native wind ledger').from_string(json.dumps(R,indent=2,ensure_ascii=False))
    D.texts.new(NS+'Held by the Fork.py').from_string(Path(__file__).read_text())
    D.texts.new(NS+'Start here').from_string('''The same mature Japanese maple now gives slightly where a bare twig is thin, then recovers into the old fork. Its thin outer wood responds while the original base, previously signed winter stills, earliest shoots and next spring’s calendar are held fixed. Branch, bud and contact positions are still driven by the same native support, and the existing leaf flights and rain-weathered moss beds are retained. No measured wind simulation or app capture is claimed.''')
    return R
if __name__=='__main__':
    out,cal,rec=map(Path,sys.argv[sys.argv.index('--')+1:]);assert not out.exists()
    r=edit(cal)
    S=D.scenes['Maple | Between the Lobes'];S.frame_set(S.frame_current)
    bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
    bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
    rec.write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
    print('DORMANT BREEZE NATIVE SAVED',out.stat().st_size,flush=True)
