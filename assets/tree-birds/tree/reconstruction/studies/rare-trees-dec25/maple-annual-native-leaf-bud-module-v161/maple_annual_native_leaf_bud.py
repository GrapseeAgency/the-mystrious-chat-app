"""Future conditional Maple V16 native annual leaf + winter bud author.
No native launch/save/CLI. Exactly shared original adult leaf and original
winter-bud mesh/material identities, physically rooted new cambium, true
local/spatial wind sampled with smooth transport, same actor exact release
and real subframe ground clearance. Old organs/scene untouched. Native
actual evaluated readback is required separately across every source date
and all 256 landing actors; pure author recipe is not acceptance."""
import sys,json,hashlib,math,collections
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
WIND='a86c7363228861d4573e71133c965514dfcb7915bc200a90128f759bf8a93413';BUD='63fa65fd029c8f7be3283c953d2e484f57135a1e80aec29f25fe0c79e3da10ca';GRAFT='595ec7c31d3bd6b99daf31a65dc1f6db208b75916cf99f1b42ba575d9d004b30';DORM='d26df0c3495f0f11ebe4fef8a9403fb2dad3f5555c8329eebe97448988d91678';OFFSET='f88b4b3cc071c87ef7925ae10c2909b3e1fc0351af201b2385878ae0a8b092ac';LEAFPROT='bc5a76f7544e9e47364a93011a05dc865408775a7ef6b740a8aa60b260cefee4';BUDPROT='f257f5247bd2970df034bde1af62b47aa65f2b87027e7c1b2e9b745e834174d5'
OLDLEAF='V12 adult year two original-shape prototype';OLDBUD='V12 opposed living winter bud';COLL='Maple V16 · true living annual blades and winter buds'
def H(b):return hashlib.sha256(b).hexdigest()
def rd(p,h):b=p.read_bytes();assert H(b)==h;return b
def f32(a):return np.asarray(a,'<f4')
def co(items):
    a=np.empty(len(items)*3,dtype='<f4');items.foreach_get('co',a);return a.reshape(-1,3)
def load():
    p=BASE/'japanese-maple';a=p/'annual-rooted-leaf-wind-v167-expectations';b=p/'new-annual-winter-bud-source-v16-expectations'
    w=json.loads(rd(a/'source-proof.json',WIND));z=json.loads(rd(b/'source-proof.json',BUD));q=json.loads(rd(p/'adult-vegetative-renewal-v164-expectations/annual-shoot-grafts-and-seats.json',GRAFT))
    assert w['actual_source_unchanged_real_outward_petiole_y_direction']and w['actual_max_consecutive_source_leaf_orientation_deg']<15 and w['actual_256_distinct_same_pose_release_max_origin_or_rotation_norm_gap']==0.
    assert z['actual_original_native_bud_prototype_sha256']==BUDPROT and z['actual_true_new_persistent_winter_bud_count']==128
    r={x['name']:x for x in w['local_source_caches']};names=['source-actual-rooted-leaf-wind-poses.json','source-wind-release-quarter-frame-paths.json'];L=[]
    for name in names:
        raw=rd(a/name,r[name]['sha256']);assert len(raw)==r[name]['bytes'];L.append(json.loads(raw))
    row=z['local_source_data'];b0=rd(b/row['name'],row['sha256']);assert len(b0)==row['bytes'];buds=json.loads(b0);assert len(L[0])==len(L[1])==len(q['leaves'])==256 and len(buds)==128
    g=p/'adult-vegetative-renewal-v164-expectations';D=np.frombuffer(rd(g/'annual-shoot-dormant-added-15-source-poses.f32',DORM),'<f4').reshape(15,2496,3)[-1].astype('f8');O=np.frombuffer(rd(g/'annual-shoot-new-full-mature-offsets.f32',OFFSET),'<f4').reshape(2496,3).astype('f8');by={(s['axis'],s['side']):s for s in q['shoots']}
    return dict(w=w,z=z,q=q,attached=L[0],fallen=L[1],buds=buds,D=D,O=O,shoot=by)
def rotates_xyzw(q,v):
    q=np.asarray(q,'f8');q=q/np.linalg.norm(q,axis=-1,keepdims=True);vv=np.broadcast_to(v,q.shape[:-1]+(3,));p=np.cross(q[...,:3],vv);return vv+2.*q[...,3,None]*p+2.*np.cross(q[...,:3],p)
def physical_attached_recipe(c,l,T,rot,sf,scale):
    s=c['shoot'][l['shoot_axis'],l['shoot_bud_side']];k=l['actual_new_twig_physical_support_vertex']-53505;assert 0<=k<2496
    b,e=s['actual_living_new_annual_shoot_birth'],s['actual_living_new_annual_shoot_full'];root=np.asarray(l['actual_original_leaf_prototype_unit_root_vertex0'],'f8');d=c['D'][k];o=c['O'][k]
    def seats(f):
        x=np.clip((np.asarray(f,'f8')-b)/(e-b),0.,1.);g=x*x*x*(x*(6*x-15)+10);return d+g[...,None]*o
    # Original source recipe's invisible birth sample copied first active
    # point. Actual quarter source proved that would create .50mm visual
    # separation before open+1. Replace that zero-scale origin by the exact
    # real wood vertex at the actual open frame, not by a visual disguise.
    T[0,1:4]=seats(T[0,0]);frames=np.arange(l['leaf_open']+.25,l['leaf_release']+.001,.25);A=T[:,0].copy()
    def measure(T,q,frames):
        dates=T[:,0];j=np.searchsorted(dates,frames,side='right')-1;j=np.clip(j,0,len(dates)-2);t=(frames-dates[j])/(dates[j+1]-dates[j]);Q=q[j]*(1.-t[:,None])+q[j+1]*t[:,None];Q/=np.linalg.norm(Q,axis=1)[:,None];loc=T[j,1:4]*(1.-t[:,None])+T[j+1,1:4]*t[:,None];sz=np.interp(frames,sf,scale)
        p=loc+rotates_xyzw(Q,root[None,:]*sz[:,None]);return np.linalg.norm(p-seats(frames),axis=1),Q,sz
    # Use exact future native float32 curves in the actual source quarter
    # test. Midpoints only where analytic source petiole curvature warrants
    # it. All integer world poses and entire detached path remain exact.
    gap,_,_=measure(f32(T).astype('f8'),f32(rot).astype('f8'),frames);bad=np.unique(np.floor(frames[gap>2.e-6]).astype('i4'));mid=bad.astype('f8')+.5;mid=mid[mid<l['leaf_release']];assert len(mid)==len(set(mid))
    if len(mid):
        _,q,sz=measure(T,rot,mid);pos=seats(mid)-rotates_xyzw(q,root[None,:]*sz[:,None]);X=np.c_[mid,pos,q];T=np.concatenate((T,X));rot=np.concatenate((rot,q));order=np.argsort(T[:,0]);T=T[order];rot=rot[order];assert np.all(np.diff(T[:,0])>0)
    g,_,_=measure(f32(T).astype('f8'),f32(rot).astype('f8'),frames)
    assert np.max(g)<2.7e-6,(l['shoot_axis'],l['opposite_node'],float(np.max(g)))
    return T,rot,dict(actual_source_quarter_attached_root_witness_count=len(g),actual_source_midframe_physical_petiole_keys=len(mid),actual_source_max_quarter_attached_native_f32_recipe_root_error_m=float(np.max(g)))
def leaf_recipe(c,i):
    l=c['q']['leaves'][i];a=c['attached'][i];f=c['fallen'][i]
    assert a['index']==f['index']==i and a['physical_seat_vertex']==l['actual_new_twig_physical_support_vertex']
    assert (a['axis'],a['side'],a['node'],a['leaf_side'])==(l['shoot_axis'],l['shoot_bud_side'],l['opposite_node'],l['opposite_leaf_side'])
    attached=np.asarray(a['source_every_attached_wind_pose'],'f8');fallen=np.asarray(f['source_distinct_same_actual_leaf_prototype_wind_release_and_grounded_path'],'f8');assert attached.shape[1]==fallen.shape[1]==9
    assert attached[0,0]==l['leaf_open']+1 and attached[-1,0]==fallen[0,0]==l['leaf_release'] and fallen[-1,0]==l['leaf_release']+l['detached_flight_length_frames'] and fallen[-1,8]<.00100001
    assert np.array_equal(attached[:,0],np.arange(l['leaf_open']+1,l['leaf_release']+1))and np.array_equal(fallen[:,0],np.arange(l['leaf_release'],l['leaf_release']+l['detached_flight_length_frames']+.25,.25))
    assert np.linalg.norm(attached[-1,1:4]-fallen[0,1:4])<1e-12 and min(np.linalg.norm(attached[-1,4:8]-fallen[0,4:8]),np.linalg.norm(attached[-1,4:8]+fallen[0,4:8]))<1e-12 and attached[-1,8]==f['source_uniform_scale']
    # One object, no release visibility handoff; same curve and exact
    # shared quaternion at release. Prebirth zero-size and hidden.
    T=np.concatenate((attached[:1,:8].copy(),attached[:,:8],fallen[1:,:8]));T[0,0]=l['leaf_open'];rot=T[:,4:8].copy()
    for j in range(1,len(rot)):
        if np.dot(rot[j-1],rot[j])<0:rot[j]=-rot[j]
    assert np.all(np.isfinite(T))and np.all(np.diff(T[:,0])>0)and np.max(abs(np.linalg.norm(rot,axis=1)-1.))<1e-12
    keep=attached[:,0]<=l['leaf_full'];scale=np.r_[0.,attached[keep,8]];sf=np.r_[float(l['leaf_open']),attached[keep,0]];assert sf[-1]==l['leaf_full'] and scale[-1]==f['source_uniform_scale'] and np.all(np.diff(scale)>=0)
    T,rot,physical=physical_attached_recipe(c,l,T,rot,sf,scale)
    return dict(name=f'Maple V16 annual blade {i:03d}',birth=l['leaf_open'],release=l['leaf_release'],last=int(fallen[-1,0]),transform_dates=f32(T[:,0]),location=f32(T[:,1:4]),rotation=f32(rot[:,[3,0,1,2]]),scale_dates=f32(sf),scale=f32(np.repeat(scale[:,None],3,axis=1)),actual_source_attached=a,actual_source_fallen=f,actual_source_subframe_physical=physical)
def bud_recipe(c,i):
    b=c['buds'][i];assert b['index']==i and b['actual_bud_persists_through_final_winter1085'];f=b['source_actual_bud_birth'];e=b['source_actual_bud_full'];days=np.arange(f,e+1,dtype='f8');x=np.clip((days-f)/(e-f),0.,1.);g=x*x*x*(x*(6*x-15)+10);scale=g*b['source_actual_real_native_bud_scale'];q=np.asarray(b['source_actual_world_bud_rotation_xyzw'],'f8')
    assert abs(np.linalg.norm(q)-1)<1e-12 and scale[0]==0 and abs(scale[-1]-b['source_actual_real_native_bud_scale'])<1e-12
    return dict(name=f'Maple V16 opposed winter bud {i:03d}',birth=f,transform_dates=f32([f]),location=f32([b['source_actual_world_bud_origin_m']]),rotation=f32([q[[3,0,1,2]]]),scale_dates=f32(days),scale=f32(np.repeat(scale[:,None],3,axis=1)),actual_source_bud=b)
def channels(recipe):
    for path,date,data in (('location',recipe['transform_dates'],recipe['location']),('rotation_quaternion',recipe['transform_dates'],recipe['rotation']),('scale',recipe['scale_dates'],recipe['scale'])):
        assert data.shape==(len(date),4 if path=='rotation_quaternion'else 3)
        for i in range(data.shape[1]):
            xy=f32(np.c_[date,data[:,i]]);assert np.all(np.diff(xy[:,0])>0)and np.isfinite(xy).all();yield path,i,xy
def curve_proof(actor,recipe):
    a=actor.animation_data;assert a and a.action and not a.nla_tracks
    paths={(x.data_path,x.array_index):x for x in a.action.fcurves};expected=list(channels(recipe));assert len(paths)==len(expected)==10;h=hashlib.sha256();samples=0
    for path,i,xy in expected:
        f=paths[path,i];assert f.extrapolation=='CONSTANT'and not f.mute and len(f.keyframe_points)==len(xy)
        co=np.empty(xy.size,'<f4');f.keyframe_points.foreach_get('co',co);assert co.tobytes()==xy.reshape(-1).tobytes()
        assert all(k.interpolation=='LINEAR'for k in f.keyframe_points);h.update(path.encode()+bytes([i])+co.tobytes());samples+=len(xy)
    dr=list(a.drivers);assert len(dr)==1 and dr[0].data_path=='hide_render'and dr[0].driver.expression==f'frame<={recipe["birth"]}' and dr[0].driver.is_simple_expression and dr[0].driver.is_valid and dr[0].is_valid and not dr[0].mute
    return dict(action=a.action.name,actual_source_curve_sha256=h.hexdigest(),actual_exact_native_scalar_curve_key_count=samples,actual_prebirth_hidden_native_simple_driver=True)
def add_actor(bpy,coll,mesh,recipe):
    assert bpy.data.objects.get(recipe['name'])is None;actor=bpy.data.objects.new(recipe['name'],mesh);coll.objects.link(actor);actor.rotation_mode='QUATERNION';assert actor.name==recipe['name']and actor.parent is None
    # Create action using supported native keyframe_insert then populate
    # exact fast flat FCurve coordinate arrays, avoiding nearly one million
    # repeated individual keyframe_insert calls. No geometry realization.
    for path,data,dt in [('location',recipe['location'],recipe['transform_dates']),('rotation_quaternion',recipe['rotation'],recipe['transform_dates']),('scale',recipe['scale'],recipe['scale_dates'])]:
        setattr(actor,path,tuple(float(v)for v in data[0]));assert actor.keyframe_insert(data_path=path,frame=float(dt[0]))
    action=actor.animation_data.action;action.name=actor.name+' · rooted life';paths={(x.data_path,x.array_index):x for x in action.fcurves};assert len(paths)==10
    for path,i,xy in channels(recipe):
        f=paths[path,i];assert len(f.keyframe_points)==1
        if len(xy)>1:f.keyframe_points.add(len(xy)-1)
        f.keyframe_points.foreach_set('co',xy.reshape(-1));f.extrapolation='CONSTANT'
        for k in f.keyframe_points:k.interpolation='LINEAR'
        f.update()
    f=actor.driver_add('hide_render');f.driver.type='SCRIPTED';f.driver.expression=f'frame<={recipe["birth"]}';assert f.driver.is_simple_expression
    return actor
def prototypes(bpy):
    l=bpy.data.objects[OLDLEAF];b=bpy.data.objects[OLDBUD];assert l.hide_render and b.hide_render and l.data!=b.data and len(l.data.vertices)==564 and len(l.data.polygons)==998 and len(b.data.vertices)==480 and len(b.data.polygons)==432
    assert H(co(l.data.vertices).tobytes())==LEAFPROT and H(co(b.data.vertices).tobytes())==BUDPROT
    return l,b
def author(bpy,c):
    S=bpy.context.scene;assert S.frame_current==484 and S.frame_end==1085 and bpy.data.collections.get(COLL)is None;l,b=prototypes(bpy)
    coll=bpy.data.collections.new(COLL);S.collection.children.link(coll);assert not coll.hide_render
    for i in range(256):
        add_actor(bpy,coll,l.data,leaf_recipe(c,i))
        if (i+1)%64==0:print('V16 native exact annual shared leaf curves',i+1,flush=True)
    for i in range(128):add_actor(bpy,coll,b.data,bud_recipe(c,i))
    S.frame_set(484);bpy.context.view_layer.update();return verify_source(bpy,c)
def verify_source(bpy,c):
    coll=bpy.data.collections[COLL];l,b=prototypes(bpy);assert len(coll.objects)==384 and not coll.hide_render
    rows=[];count=0
    for typ,n,mesh,fn in [('leaf',256,l.data,leaf_recipe),('bud',128,b.data,bud_recipe)]:
        for i in range(n):
            q=fn(c,i);o=coll.objects[q['name']];assert o.data==mesh and len(o.users_collection)==1 and o.users_collection[0]==coll and o.parent is None and o.rotation_mode=='QUATERNION'and not o.modifiers and not o.constraints
            p=curve_proof(o,q);count+=p['actual_exact_native_scalar_curve_key_count'];rows.append(dict(type=typ,source_index=i,object=o.name,mesh=o.data.name,**p))
    assert count>600000
    return dict(actual_shared_native_existing_leaf_mesh=l.data.name,actual_shared_native_existing_bud_mesh=b.data.name,actual_256_distinct_same_actor_annual_leaf_and_fall=True,actual_128_true_new_enduring_opposed_winter_buds=True,actual_all_384_native_source_actor_curves_exact=True,actual_native_scalar_curve_key_total=count,actual_384_exact_source_actor_records=rows,actual_future_native_full_seasonal_and_ground_contact_readback_required=True)
def source_matrix(mathutils,loc,quat,scale):
    return mathutils.Matrix.Translation(mathutils.Vector(loc))@mathutils.Quaternion(quat).normalized().to_matrix().to_4x4()@mathutils.Matrix.Diagonal((scale,scale,scale,1.))
def matrix_error(a,b):return max(abs(float(x)-float(y))for ra,rb in zip(a,b)for x,y in zip(ra,rb))
def native_date(bpy,c,wood,frame):
    # Called independently in root's guarded stock dynamic scopes; no actor
    # or timeline state is mutated other than exact reversible frame selection.
    import mathutils
    S=bpy.context.scene;f0=S.frame_current;sub0=S.frame_subframe;i0=int(math.floor(frame));s0=float(frame-i0);S.frame_set(i0,subframe=s0);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();e=wood.evaluated_get(dg);m=e.to_mesh();assert m is not None
    try:
        assert len(m.vertices)==56001 and e.matrix_world.is_identity
        x=co(m.vertices)
        l,b=prototypes(bpy);rootleaf=mathutils.Vector(co(l.data.vertices)[0]);pv=co(b.data.vertices);base=pv[abs(pv[:,2])<1e-10].mean(0);assert np.linalg.norm(base)<1e-9;rootbud=mathutils.Vector(base);out=dict(frame=frame,actual_attached_native_leaf_count=0,actual_source_release_same_actor_count=0,actual_native_detached_visible_leaf_count=0,actual_native_dormant_bud_count=0,actual_native_prebirth_hidden_count=0,actual_max_real_leaf_root_error_m=0.,actual_max_real_bud_root_embed_error_m=0.,actual_max_native_world_matrix_error=0.)
        for i,row in enumerate(c['attached']):
            q=c['q']['leaves'][i];o=bpy.data.objects[f'Maple V16 annual blade {i:03d}'];ev=o.evaluated_get(dg)
            if frame<=q['leaf_open']:assert ev.hide_render;out['actual_native_prebirth_hidden_count']+=1;continue
            assert not ev.hide_render
            A=np.asarray(row['source_every_attached_wind_pose'],'f8');F=np.asarray(c['fallen'][i]['source_distinct_same_actual_leaf_prototype_wind_release_and_grounded_path'],'f8')
            if frame<=q['leaf_release']:
                # Attached source proof uses every actual integer date. For
                # subframes evaluate exact physical joined-seat root from
                # native body and mark independent interpolation physically.
                root=ev.matrix_world@rootleaf;err=float((root-mathutils.Vector(x[q['actual_new_twig_physical_support_vertex']])).length);assert err<5e-6,(frame,i,'actual leaf petiole detaches before release',err);out['actual_max_real_leaf_root_error_m']=max(out['actual_max_real_leaf_root_error_m'],err);out['actual_attached_native_leaf_count']+=1
                if frame==q['leaf_release']:out['actual_source_release_same_actor_count']+=1
                if s0!=0.:continue
                rr=A[int(frame-A[0,0])];assert rr[0]==frame;scale=rr[8]
            else:
                out['actual_native_detached_visible_leaf_count']+=1;scale=c['fallen'][i]['source_uniform_scale'];n=(frame-F[0,0])*4
                if frame>=F[-1,0]:rr=F[-1]
                elif abs(n-round(n))>1e-8:continue
                else:rr=F[int(round(n))];assert rr[0]==frame
            target=source_matrix(mathutils,rr[1:4],rr[[7,4,5,6]],scale);gap=matrix_error(ev.matrix_world,target);assert gap<3e-6,(frame,i,gap);out['actual_max_native_world_matrix_error']=max(out['actual_max_native_world_matrix_error'],gap)
        for i,q in enumerate(c['buds']):
            o=bpy.data.objects[f'Maple V16 opposed winter bud {i:03d}'];ev=o.evaluated_get(dg)
            if frame<=q['source_actual_bud_birth']:assert ev.hide_render;out['actual_native_prebirth_hidden_count']+=1;continue
            assert not ev.hide_render;out['actual_native_dormant_bud_count']+=1;root=ev.matrix_world@rootbud;seat=mathutils.Vector(x[q['physical_actual_new_ring_vertex_id']]);expected=mathutils.Vector(q['actual_source_world_bud_root_m']);gap=max(float((root-expected).length),abs(float((seat-root).length)-q['actual_source_world_bud_radial_embed_m']));assert gap<5e-6;out['actual_max_real_bud_root_embed_error_m']=max(out['actual_max_real_bud_root_embed_error_m'],gap)
        return out
    finally:e.to_mesh_clear();S.frame_set(f0,subframe=sub0);bpy.context.view_layer.update()
def native_landed_ground(bpy,c,indices):
    # Independent final winter scope, disjoint bounded actor sections allowed.
    # All true 564 native prototype vertices ray-tested on actual terrain.
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    S=bpy.context.scene;f0=S.frame_current;sub0=S.frame_subframe;assert indices and len(set(indices))==len(indices) and all(0<=i<256 for i in indices);S.frame_set(1085);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();land=bpy.data.objects['Rolling shaded loam'];assert land.matrix_world.is_identity;B=BVHTree.FromObject(land,dg,epsilon=0.);p=prototypes(bpy)[0].data;V=[v.co.copy()for v in p.vertices];assert len(V)==564;rows=[]
    try:
        for i in indices:
            o=bpy.data.objects[f'Maple V16 annual blade {i:03d}'].evaluated_get(dg);assert not o.hide_render;g=[]
            for v in V:
                w=o.matrix_world@v;hit,_,_,_=B.ray_cast(Vector((w.x,w.y,4.)),Vector((0.,0.,-1.)),12.);assert hit is not None;g.append(float(w.z-hit.z))
            mn=min(g);assert .00098<=mn<=.00102,(i,mn);rows.append(dict(index=i,actual_real_native_564_vertex_ground_rays=len(g),actual_landed_prototype_minimum_grade_gap_m=mn))
        return rows
    finally:S.frame_set(f0,subframe=sub0);bpy.context.view_layer.update()
