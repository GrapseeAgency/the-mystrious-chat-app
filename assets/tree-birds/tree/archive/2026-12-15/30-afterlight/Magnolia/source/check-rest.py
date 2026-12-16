"""Independently reopen the compiled file, confirming actual depsgraph instances.
Measured contacts are local and sampled; we do not infer a physics solver."""
import bpy,sys,hashlib,json,collections
from pathlib import Path
import numpy as np
from mathutils import Matrix
a=sys.argv[sys.argv.index('--')+1:]
D=Path(a[0]);D.mkdir(parents=True,exist_ok=True)
cap=Path(a[1])
report=json.loads((Path(bpy.data.filepath).parent/'afterlight-authoring.json').read_text())
sha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
assert sha==report['master_SHA256']
def frame(s,f):
    s.frame_set(f-1);bpy.context.view_layer.update()
    s.frame_set(f);bpy.context.view_layer.update()
    return bpy.context.evaluated_depsgraph_get()
def xyz(d):
    a=np.empty(len(d.vertices)*3,'f');d.vertices.foreach_get('co',a);return a.reshape(-1,3)
def props(o,n,t='f'):
    q=o.data.attributes[n].data;a=np.empty(len(q),t);q.foreach_get('value',a);return a
def civil(y,d):return 1144+(y-2)*365+d
overall={}
for scene,info in report['scenes'].items():
    S=bpy.data.scenes[scene];bpy.context.window.scene=S;sid=scene[:2];exact=[]
    for x in info['first_year']:
        old=S.objects[x['original']];new=S.objects[x['new']];f=x['new_start']
        frame(S,f-10)
        dg=frame(S,f-1)
        clo=lambda o,k:float(next(c for c in o.animation_data.action.fcurves if c.data_path=='hide_render').evaluate(k))
        assert clo(old,f-1)==0 and clo(new,f-1)==1
        assert not old.evaluated_get(dg).hide_render and new.evaluated_get(dg).hide_render,(sid,f,old.name,new.name,'before',old.hide_render,new.hide_render)
        o=old.evaluated_get(dg);bare=xyz(o.data);M=np.array(o.matrix_world)
        dg=frame(S,f)
        assert clo(old,f)==1 and clo(new,f)==0
        assert old.evaluated_get(dg).hide_render and not new.evaluated_get(dg).hide_render,(sid,f,old.name,new.name,'after',old.hide_render,new.hide_render)
        o=new.evaluated_get(dg);same=xyz(o.data);K=np.array(o.matrix_world)
        err=float(np.max(abs(M-K)))
        assert np.array_equal(bare,same) and err<5e-7,(sid,f,new.name,err)
        measured_mats=0
        for slot in new.material_slots:
            m=slot.material
            a0=m.node_tree.nodes.get('Weather / original on day one')
            if not a0:continue
            measured_mats+=1
            value=a0.outputs[0].default_value
            assert value==0., (m.name,value)
        assert measured_mats>=1
        dg=frame(S,1144);assert 1144>=f and not new.hide_render
        dg=frame(S,1145);assert not new.hide_render
        dg=frame(S,1258);assert not new.hide_render
        w=new.evaluated_get(dg);actual=xyz(w.data)
        wet=float(np.max(abs(actual-bare)))
        assert wet>.0001
        dg=frame(S,x['retire_frame']);assert new.hide_render
        exact.append(dict(donor=old.name,start=f,basis_point_positions=len(bare),max_entry_drift=err,weathered_local_delta=wet,spans_handoff=True))
    whole=[]
    mats_err=[]
    bank=S.objects.get(sid+' · Afterlight / annual floor record')
    if bank is not None:
        items=[];years=[]
        for file in sorted(cap.glob('annual-'+sid+'-*.json')):
            j=json.loads(file.read_text());items.extend(dict(d,start=d['sampled_on']+1)for d in j['stations']);years.extend(q['year']for q in j['counts'])
        assert len(items)==len(bank.data.vertices)>0
        frm=props(bank,'Afterlight start');end=props(bank,'Afterlight retire');X=xyz(bank.data)
        assert np.array_equal(X,np.asarray([q['matrix'] for q in items],'f')[:,:3,3])
        check=sorted({civil(y,d) for y in set(years) for d in (365,) }|{civil(y+1,d)for y in set(years)if y<25 for d in (1,78,207)})
        for f in check:
            dg=frame(S,f)
            act=[(x.object.name,np.asarray(x.matrix_world)) for x in dg.object_instances if x.is_instance and x.parent.name==bank.name]
            idx=np.flatnonzero((frm-.5<f)&(f<end))
            assert len(act)==len(idx),(scene,f,len(act),len(idx),bank.name)
            err=0.
            for (donor,M),i in zip(act,idx):
                src=bpy.data.objects[donor]
                base=items[int(i)]
                assert src['Afterlight ancestor']==base['original_blade'],(scene,f,i,donor,base['original_blade'])
                err=max(err,float(np.max(abs(M-np.asarray(base['matrix'])))))
            assert err<7e-6,(scene,f,err)
            if len(act):mats_err.append(err)
            whole.append(dict(frame=f,floor_instances=len(act),max_transform_entry_error=err,
                              from_original_autumn_years=sorted(set(items[int(i)]['year']for i in idx))))
            print(sid,f,len(act),err,flush=True)
        assert any(len(q['from_original_autumn_years']) for q in whole)
    overall[sid]=dict(juvenile=exact,annual=whole,annual_max_transform_entry_error=max(mats_err,default=0))
(D/'rest-readback.json').write_text(json.dumps(dict(master_SHA256=sha,scenes=overall),indent=2,ensure_ascii=False)+'\n')
print('Rest readback verified',sum(len(v['juvenile'])for v in overall.values()),sum(len(v['annual'])for v in overall.values()),flush=True)
