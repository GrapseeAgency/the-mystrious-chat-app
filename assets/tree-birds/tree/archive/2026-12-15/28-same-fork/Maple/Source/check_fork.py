"""Native contact, original forms, scene-strip boundaries and two-junction readback."""
import sys,hashlib,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bpy
D=bpy.data
W=bpy.context.window
P,R=map(Path,sys.argv[sys.argv.index('--')+1:])
NS='Maple | The Same Fork · '
M=Path(D.filepath);H=Path(__file__).resolve().parent
led=json.loads(D.texts[NS+'Native ledger'].as_string())
for f in ('same_fork.py','seats.py','wood.py','endcaps.py','first_green_utils.py','growth.py'):
    assert D.texts[NS+f].as_string().rstrip()==(H/f).read_text().rstrip(),f
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert led['parent_sha256']==h(P)
def scenes():
    return D.scenes['Maple | Where the Wing Fell · origin'],D.scenes['Maple | Between the Lobes'],D.scenes['Maple | One continuous life']
O,S,T=scenes()
assert len(D.scenes)==3 and (O.frame_end,S.frame_end,T.frame_end)==(168,3120,3287)
assert not bpy.utils.blend_paths(absolute=False,packed=False)
strips=[dict(start=q.frame_final_start,end_exclusive=q.frame_final_end,source=q.scene.name,camera=q.scene_camera.name)for q in sorted(T.sequence_editor.sequences,key=lambda q:q.frame_start)]
assert [(q['start'],q['end_exclusive'])for q in strips]==[(1,168),(168,3288)]
assert [x['camera']for x in strips]==led['original_cameras']

def light():
    D.batch_remove(ids=[x for n in ('Permanent leaf scars','Editable leaf organs')for x in D.collections[n].objects])
    D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
def native(sc,t):
    W.scene=sc
    if sc.name.endswith('· origin'):
        W.view_layer=sc.view_layers['Above the soil']
    sc.frame_set(t);return bpy.context.evaluated_depsgraph_get()
def there(ob,t):
    a=ob.animation_data.action if ob.animation_data else None
    f=a.fcurves.find('hide_render') if a else None
    return f.evaluate(t)<.5 if f else not ob.hide_render
def body(n,g):
    e=D.objects[n].evaluated_get(g);q=e.data;x=np.empty(3*len(q.vertices),'f');q.vertices.foreach_get('co',x)
    a=np.asarray(e.matrix_world);w=x.reshape(-1,3)@a[:3,:3].T+a[:3,3]
    return q,w
def v(q,key,kind='vector'):
    z=q.attributes[key];dt='?'if z.data_type=='BOOLEAN'else'f';x=np.empty(len(z.data)*(3 if kind=='vector'else 1),dt);z.data.foreach_get(kind,x)
    return x.reshape(-1,3)[0].astype('d')if kind=='vector'else x
def gap(a,b):return float(np.linalg.norm(np.asarray(a)-np.asarray(b),axis=-1).max())*1000.
def ctr(w,i):return w.reshape(-1,16,3)[i].mean(0)
def bv(q,w):return BVHTree.FromPolygons([Vector(d)for d in w],[list(p.vertices)for p in q.polygons],all_triangles=False)
def range_pose(f):
    v0=f['origin'];t=v0['birth'];full=v0['full']
    return sorted(set([t,t+1,t+2,t+4,t+6,full,full+3,full+6,145,167,168]))
DROP=[i['origin'] for i in led['forks']];light()
info=dict(master_sha256=h(M),parent_sha256=h(P),parent_blob=led['parent_blob'],timeline=strips,ending_frame=T.frame_end,sites=[])
snap={}
terminal=[]
for k in led.get('terminal',[]):
    dates=sorted(set((k['start'],k['fade'],k['end']-1,k['end'],168)))
    for f in dates:
        g=native(O,f);ob=D.objects[k['actor']]
        if f>=k['end']:
            assert not there(ob,f),(f,ob.name)
            continue
        assert there(ob,f),(k,f,ob.name)
        m,p0=body(k['actor'],g);_,w0=body(k['shaft'],g)
        X=w0.reshape(-1,16,3);C=X[-1].mean(0);V=X[-2].mean(0)
        radius=float(np.linalg.norm(X[-1]-C,axis=1).mean())
        d=(C-V)/np.linalg.norm(C-V);B=p0.reshape(-1,16,3).mean(1)
        root=float(np.dot(B[0]-C,d));ext=float(np.dot(B[-1]-C,d))
        assert -.25*radius<root<.000005 and -1e-6<ext<1.04*radius,(k,f,radius,root,ext)
        terminal.append(dict(frame=f,actor=ob.name,local_radius_mm=radius*1000.,native_root_overlap_mm=-root*1000.,live_free_end_mm=ext*1000.))
info['new_end_tissue_samples']=terminal
for site in led['forks']:
    o=site['origin']; c=site['origin_shoulder'];s=site['established']
    rec=dict(id=site['id'],origin=o,checks=[],surface=[])
    for t in range_pose(site):
        g=native(O,t)
        m,ch=body(o['child'],g);_,p=body(o['parent'],g)
        pp=ctr(p,o['ring']);now=ctr(ch,0)
        source=v(m,'same_fork_source_seat');dest=v(m,'same_fork_fixed_seat');amount=float(v(m,'same_fork_live_fraction','value')[0])
        was=gap(source,pp);near=gap(now,pp)
        assert .23<amount<=1.001 and gap(now,dest)<.003
        if t<=o['full']:assert near<.004,(site['id'],t,near)
        # Verify each existing visible leaf exactly uses the same transform as its lateral.
        leaves={n:body(n,g)[1]for n in o['leaves']if there(D.objects[n],t)}
        snap[(site['id'],t)]=dict(source=source,dest=dest,amount=amount,child=ch,leaves=leaves)
        rec['checks'].append(dict(frame=t,previous_socket_to_same_parent_ring_mm=was,current_socket_to_same_parent_ring_mm=near,relative_lateral_growth=amount,
                                  leaves_checked=len(leaves)))
        print('FORK ORIGIN',site['id'],t,round(was,5),round(near,5),len(leaves),flush=True)
    for sc,pocket,dates in ((O,c,(o['birth'],o['birth']+3,o['full'],145,168)),(S,s,(1,18,90,365,760,1260,1801,2972,3004,3098))):
        for t in dates:
            g=native(sc,t);m,q=body(pocket['name'],g)
            assert len(q)==160 and np.isfinite(q).all()
            active=bool(v(m,'same_fork_exposed','value')[0]>.5)
            flags=v(m,'same_fork_parent_hit','value').reshape(10,16)[0]
            qa,pa=body(pocket['parent'],g);qb,pb=body(pocket['child'],g)
            pr=np.linalg.norm(pa.reshape(-1,16,3)[pocket['station']]-ctr(pa,pocket['station']),axis=1).mean()
            er=[None,None];count=int(flags.sum())
            if active:
                Q=q.reshape(10,16,3);b1=bv(qa,pa);b2=bv(qb,pb)
                limit=float(pr)*1000.
                er=[max(b1.find_nearest(Vector(p))[3]for p,k in zip(Q[0],flags)if k)*1000.,max(b2.find_nearest(Vector(p))[3]for p in Q[-1])*1000.]
                assert count==16 and er[0]<max(.032,limit*.10) and er[1]<max(.04,.13*limit),(t,count,limit,er)
            else:
                assert float(np.linalg.norm(q-q[0],axis=1).max())<1e-7
            rec['surface'].append(dict(scene='origin'if sc==O else 'established',frame=t,exposed=active,actual_parent_ray_hits=count,source_parent_basal_radius_mm=float(pr)*1000.,
                                       tucked_parent_band_max_mm=er[0],tucked_child_band_max_mm=er[1]))
            print('FORK SURFACE',site['id'],sc.name,t,active,count,er,flush=True)
    g=native(O,168);A=body(c['name'],g)[1].copy()
    g=native(S,1);B=body(s['name'],g)[1].copy()
    x=gap(A,B);rec['carried_shoulder_geometry_max_mm']=x
    assert x<.005,(site['id'],x)
    info['sites'].append(rec)
print('FORK ABOUT TO REOPEN EXACT PARENT',flush=True)
bpy.ops.wm.open_mainfile(filepath=str(P),load_ui=False,use_scripts=False)
R0,S0,V0=scenes();W=bpy.context.window;light()
prev_strips=[dict(start=q.frame_final_start,end_exclusive=q.frame_final_end,source=q.scene.name,camera=q.scene_camera.name)for q in sorted(V0.sequence_editor.sequences,key=lambda q:q.frame_start)]
assert prev_strips==strips
for site,record in zip(led['forks'],info['sites']):
    o=site['origin']
    for row in record['checks']:
        t=row['frame'];g=native(R0,t);test=snap[(site['id'],t)]
        def expected(n):
            ref=body(n,g)[1];return test['dest']+(ref-test['source'])*test['amount']
        err=gap(expected(o['child']),test['child'])
        e=max([gap(expected(n),p)for n,p in test['leaves'].items()]or[0.])
        assert max(e,err)<.005,(site['id'],t,e,err)
        row.update(match_to_signed_child_deformed_only_on_analytic_seat_mm=err,
                   original_leaves_same_parent_affine_max_mm=e)
    assert record['checks'][0]['previous_socket_to_same_parent_ring_mm']>5
    assert record['checks'][0]['current_socket_to_same_parent_ring_mm']<.004
R.write_text(json.dumps(info,indent=2,ensure_ascii=False))
print('SAME FORK EXACT NATIVE CHECKS PASS',flush=True)
