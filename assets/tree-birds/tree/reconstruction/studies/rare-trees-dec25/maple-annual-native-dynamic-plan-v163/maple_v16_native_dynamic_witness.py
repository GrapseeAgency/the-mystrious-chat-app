"""Future root-only independent actual native lifecycle/physical release
scope. One source-planned bounded scope, no render/save or native launch
from worker. Exact full accepted static native V16 required. Real evaluated
old and connected new wood, every 256 release actual same actor and first
detached quarter, actual terrain rays on physical old prototype."""
import sys,json,hashlib,math,importlib.util
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(BASE/'maple-annual-native-staged-author-v161'))
import maple_v16_staged_native as N
assert Path(N.__file__).resolve()==BASE/'maple-annual-native-staged-author-v161/maple_v16_staged_native.py'
PLAN='904f4fcad2c5521dd0804b8107655acdfb0e72a8ace5292ceaf5e2d7c61425b8'
W=N.W;L=N.L;G=N.G
def rd(p,h):assert G.disk(p)==h;return json.loads(p.read_bytes())
def tri(f):return [(f[0],f[i],f[i+1])for i in range(1,len(f)-1)]
def f32(x):return np.asarray(x,'<f4')
def model(c,f):
    A=c['W'];B=A[0];K=[1,20,40,64,88,112,140,168,196,224,250,280,312,340,366]
    if f<=366:
        j=min(13,max(0,int(np.searchsorted(K,f,'right'))-1));u=np.float32((f-K[j])/(K[j+1]-K[j]));return B+(A[j]-B)*np.float32(1.-u)+(A[j+1]-B)*u
    old=B+(A[-1]-B);out=old.copy();delta=(A[-1,53505:]+c['offset'])-A[-1,53505:]
    for S in c['G']['shoots']:
        i=S['actual_new_source_vertex_start']-53505;b=S['actual_living_new_annual_shoot_birth'];e=S['actual_living_new_annual_shoot_full'];u=np.clip((f-b)/(e-b),0.,1.);g=float(u*u*u*(u*(6*u-15)+10));out[53505+i:53505+i+39]+=delta[i:i+39]*np.float32(g)
    assert np.array_equal(old[:53505],out[:53505]);return out
def wood_date(bpy,c,wood,f):
    S=bpy.context.scene;f0=S.frame_current;sub0=S.frame_subframe;S.frame_set(int(math.floor(f)),subframe=float(f-math.floor(f)));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();o=wood.evaluated_get(dg);m=o.to_mesh();assert m is not None
    try:
        assert len(m.vertices)==56001 and len(m.polygons)==52531 and o.matrix_world.is_identity;v=W.array(m.vertices,'co',3,'<f4');expected=model(c,f);err=np.linalg.norm(v.astype('f8')-expected.astype('f8'),axis=1);assert float(err.max())<2e-6,(f,float(err.max()))
        out=dict(actual_source_frame=f,actual_original_53505_native_wood_vertex_same_source_model_max_error_m=float(err[:53505].max()),actual_2496_new_native_annual_wood_vertex_source_model_max_error_m=float(err[53505:].max()),actual_exact_original_body_and_new_wood_native_evaluated_together=True)
        if f>=721:
            faces=c['G']['exact_original_face_replacements'];T=np.asarray([a for values in faces.values()for row in values for a in tri(row)if any(v>=53505 for v in a)],'i4');p=v[T].astype('f8');area=.5*np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1);assert len(area)==5056 and float(area.min())>1e-15
            lengths=[];active=0
            for s in c['G']['shoots']:
                rings=[s['actual_new_real_parent_welded_socket_ring']]+s['actual_new_6_vertex_cambial_growth_rings'];q=np.asarray([v[r].astype('f8').mean(0)for r in rings]);arc=float(np.linalg.norm(np.diff(q,axis=0),axis=1).sum());lengths.append(arc);active+=int(f>s['actual_living_new_annual_shoot_birth'])
            if f>=845:assert active==64 and min(lengths)>.020
            out.update(actual_all_new_native_surface_triangles_nonzero=True,actual_new_native_surface_triangle_count=len(area),actual_min_new_native_surface_triangle_area_m2=float(area.min()),actual_living_new_native_annual_shoots=active,actual_total_native_new_annual_wood_arclength_m=sum(lengths),actual_min_new_native_annual_wood_arclength_m=min(lengths))
        return out
    finally:o.to_mesh_clear();S.frame_set(f0,subframe=sub0);bpy.context.view_layer.update()
def flight_grade(bpy,c,f):
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    S=bpy.context.scene;f0=S.frame_current;sub0=S.frame_subframe;S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();land=bpy.data.objects['Rolling shaded loam'];assert land.matrix_world.is_identity;g=BVHTree.FromObject(land,dg,epsilon=0.);p=L.prototypes(bpy)[0].data;V=[v.co.copy()for v in p.vertices];assert len(V)==564
    # First exact actual matrix source binding at this source date; use
    # actual same actor native evaluated world geometry then real terrain.
    rows=[]
    try:
        for i,q in enumerate(c['q']['leaves']):
            if f<=q['leaf_release']:continue
            o=bpy.data.objects[f'Maple V16 annual blade {i:03d}'].evaluated_get(dg);assert not o.hide_render
            F=np.asarray(c['fallen'][i]['source_distinct_same_actual_leaf_prototype_wind_release_and_grounded_path'],'f8');target=F[-1]if f>=F[-1,0]else F[int((f-F[0,0])*4)];assert target[0]==min(f,F[-1,0])
            import mathutils
            M=L.source_matrix(mathutils,target[1:4],target[[7,4,5,6]],c['fallen'][i]['source_uniform_scale']);assert L.matrix_error(o.matrix_world,M)<3e-6
            values=[]
            for v in V:
                w=o.matrix_world@v;hit,_,_,_=g.ray_cast(Vector((w.x,w.y,4.)),Vector((0.,0.,-1.)),12.);assert hit is not None;values.append(float(w.z-hit.z))
            mn=min(values);assert mn>=.00098,(f,i,mn)
            if f>=F[-1,0]:assert mn<=.00102
            rows.append(dict(index=i,actual_native_prototype_vertex_rays=564,actual_source_flying=f<F[-1,0],actual_min_native_prototype_ground_separation_m=mn))
        assert rows and len(rows)==sum(f>q['leaf_release']for q in c['q']['leaves'])
        return rows
    finally:S.frame_set(f0,subframe=sub0);bpy.context.view_layer.update()
def main(bpy,mode,bcp,mp,ap,sp,out):
    out=Path(out);assert not out.exists() and out==N.LROOT/'dynamic'/mode/'proof.json'
    q=rd(HERE/'source-plan.json',PLAN);a=N.source_authority(bcp);r=N.stored(bpy,N.LMASTER,N.LAUTH,mp,ap,N.LTEXT);stock=rd(N.LROOT/'verify-source/proof.json',sp)
    assert stock['native_sha256']==mp and stock['source_author_sha256']==ap and stock['source_V15_full_acceptance_sha256']==bcp and stock['actual_independent_exact_full_source']and stock['actual_prior_453_original_source_exact']and r['source_V15_full_acceptance_sha256']==bcp and stock['actual_organ_source_native']==r['actual_organ_source_native']
    c=N.old_context(bpy,a);S=c['S'];assert len(bpy.data.objects)==837 and S.frame_current==484 and S.frame_subframe==0;lc=L.load();wc=W.load();stages={x['scope']:x for x in q['actual_time_scopes']};land={x['scope']:x for x in q['actual_final_native_landed_all256_prototype_rays']};ground={x['scope']:x for x in q['actual_flight_terrain_sample_scopes']}
    z=dict(scope='Exact independent actual native Maple V16 original and new connected growth, leaf and winter bud source witness; not a visual acceptance.',native_sha256=mp,source_author_sha256=ap,source_independent_stock_sha256=sp,source_V15_full_acceptance_sha256=bcp,source_dynamic_plan_sha256=PLAN,mode=mode,actual_native_dynamic_scope_complete=True)
    if mode in stages:
        Q=stages[mode];rows=[];release=[];first=[]
        for f in Q['date_samples']:
            w=wood_date(bpy,wc,c['wood'],f);v=L.native_date(bpy,lc,c['wood'],f);assert v['frame']==f and w['actual_source_frame']==f
            exact=[i for i,x in enumerate(lc['q']['leaves'])if x['leaf_release']==f]
            if exact:assert Q['source_exact_release_indices'][str(f)]==exact and v['actual_source_release_same_actor_count']==len(exact);release.extend(exact)
            else:assert v['actual_source_release_same_actor_count']==0
            if f%1==.25:
                x=[i for i,q0 in enumerate(lc['q']['leaves'])if q0['leaf_release']+.25==f];assert Q['source_exact_first_detached_quarter_indices'][str(f)]==x and v['actual_native_detached_visible_leaf_count']>=len(x);first.extend(x)
            if f<=721:assert v['actual_native_prebirth_hidden_count']==384
            if f==1085:assert v['actual_attached_native_leaf_count']==0 and v['actual_native_detached_visible_leaf_count']==256 and v['actual_native_dormant_bud_count']==128
            rows.append(dict(actual_wood=w,actual_leaf_and_bud=v));print('Maple V16 actual source time',f,flush=True)
        z.update(actual_source_time_rows=rows,actual_all_exact_release_source_leaf_indices=release,actual_all_exact_first_detached_quarter_source_leaf_indices=first)
    elif mode in land:
        Q=land[mode];rows=L.native_landed_ground(bpy,lc,Q['source_actor_indices']);assert [x['index']for x in rows]==Q['source_actor_indices'];z['actual_native_final_ground_contact_rows']=rows
    elif mode in ground:z['actual_source_flight_ground_rows']=flight_grade(bpy,lc,ground[mode]['source_frame'])
    else:raise AssertionError(mode)
    assert S.frame_current==484 and S.frame_subframe==0 and c['A']['camera_digest'](S)==c['old_author']['original_exact_camera_sha256']and G.disk(N.LMASTER)==mp and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    N.write(out,z)
if __name__=='__main__':
    import bpy
    main(bpy,*sys.argv[sys.argv.index('--')+1:])
