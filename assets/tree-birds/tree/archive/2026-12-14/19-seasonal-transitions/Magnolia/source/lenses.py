"""An independent camera survey of one native tepal and its actual world transform.
Survey the master once with this script. Rendering scripts use only inspect(), 
which sets up nonpersistent cameras and does not touch the model or its animation.
"""
import bpy,sys,math,json,hashlib
from mathutils import Vector as V
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def sample(out):
    d=json.loads((out/'flowerproof.json').read_text())
    assert d['SHA256']==hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
    name=d['tracked']['carrier'];source=d['tracked']['site']
    scene=bpy.context.scene;assert scene.name.startswith('01')
    visits=[]
    for sample in d['tracked']['samples']:
        key=sample['label'];k=sample['tracked']
        if not key.startswith('drop') and key not in ['485','491','493']:continue
        f=sample['frame']
        scene.frame_set(int(f),subframe=f-int(f));graph=bpy.context.evaluated_depsgraph_get()
        name0='Tepal %02d.%02d '%divmod(k['prototype'],9)
        donor=next(o for o in bpy.data.objects if o.name.startswith(name0))
        heel=V(k['origin']);nearest=1000.;hits=0;hit=None
        for inst in graph.object_instances:
            if not inst.is_instance or inst.parent.name!=name or inst.object.name!=donor.name:continue
            W=inst.matrix_world
            err=(W.translation-heel).length
            if err<.00002:hits+=1
            if err<nearest:
                nearest=err;hit=W.copy()
        assert hits==1 and nearest<.00002,(key,hits,nearest)
        # Centre the camera on the sculpt's own midrib, not its heel.
        assert len(donor.data.vertices)==126
        a,b=[hit@donor.data.vertices[j*63+4*7+3].co for j in (0,1)]
        mid=(a+b)*.5
        edge=[hit@donor.data.vertices[j*63+8*7+3].co for j in (0,1)]
        length=(sum(edge,V())*.5-hit.translation).length
        visits.append(dict(label=key,frame=f,prototype=donor.name,progress=k['progress'],origin=list(hit.translation),midrib=list(mid),
            tip=list(sum(edge,V())*.5),length_m=length,origin_delta_mm=nearest*1000.,transform=[list(v)for v in hit]))
        print('TRACE',key,f,round(length,5),round(nearest*1000,6),flush=True)
    visits.sort(key=lambda v:v['frame'])
    assert len(visits)==16 and len(set(v['prototype']for v in visits))==1
    assert all(a['progress']<=b['progress'] for a,b in zip(visits,visits[1:]))
    for v in visits:
        assert v['length_m']>.053
    late=visits[-2:]
    assert all(v['progress']==1. for v in late)
    assert (V(late[1]['midrib'])-V(late[0]['midrib'])).length<.00001
    info=dict(SHA256=d['SHA256'],carrier=name,site=source,segment=d['tracked']['segment'],samples=visits,
        scope='Read from the saved file. Each sample selects the only occurrence of this native mesh with the right parent and insertion point within 0.02 mm. Coordinates are in metres. The two transport anchors use the original sculpt before subdivision, transformed by the measured instance matrix. No mesh or camera is saved.')
    (out/'tepal-flight.json').write_text(json.dumps(info,indent=2,ensure_ascii=False)+'\n')

def inspect(sc,moving=False):
    group=json.loads((root/'tepal-flight.json').read_text())
    source=next(o for o in sc.objects if o.name.startswith('April •') and o.type=='CAMERA')
    for q in group['samples']:
        key=q['label'];label='Trace '+key+' | terminal '+str(group['site'])
        if label in sc.objects:continue
        p=q['progress'];ground=max(0.,min(1.,(p-.52)/.46))
        ease=ground*ground*(3.-2.*ground)
        uncup=max(0.,1.-p/.405)
        angle=.41+.83*ease+.49*uncup*uncup*(3.-2.*uncup)
        eye=V((.48,-.875,0.)).normalized()*math.cos(angle)+V((0,0,math.sin(angle)))
        target=V(q['midrib'])
        w=(.32 if moving else .376)-.019*math.sin(p*math.pi)+.018*ease
        a=source.copy();a.data=source.data.copy()
        a.animation_data_clear();a.data.animation_data_clear()
        source.users_collection[0].objects.link(a)
        a.name=a.data.name=label;a.data.lens=69.
        a.data.dof.use_dof=True;a.data.dof.aperture_fstop=13.5+4.8*ease
        dist=w*a.data.lens/36.;a.data.dof.focus_distance=dist
        a.location=target+eye*dist;a.rotation_euler=(-eye).to_track_quat('-Z','Y').to_euler()
        a['Fixed field width (m)']=w;a['Native frame including subframe']=q['frame']
        a['Source']=group['carrier'];a['Study']='Original first tepal • flight'
if __name__=='__main__':sample(Path(sys.argv[sys.argv.index('--')+1]))

def fruit(sc,fr):
    # The historic camera followed summer wind but not Understory's
    # additional leaf load. Reacquire the fruit on terminal 558.
    origin=V((2.54,-4.,7.1));dg=bpy.context.evaluated_depsgraph_get()
    found=[]
    for obj in dg.object_instances:
        if not obj.is_instance or obj.parent.name!='Field / Fruit set':continue
        if not obj.object.name.startswith('Fruit '):continue
        T=obj.matrix_world.copy()
        if (T.translation-origin).length<.32:found.append(T)
    assert len(found)==1,(fr,len(found))
    T=found[0];centre=T@V((.001,.0,.059))
    if fr<553:centre.z=max(centre.z,T.translation.z+.03)
    label='Inspect loaded fruit '+str(int(fr))+' | terminal 558'
    source=sc.camera
    a=source.copy();a.data=source.data.copy()
    a.animation_data_clear();a.data.animation_data_clear()
    source.users_collection[0].objects.link(a)
    a.name=a.data.name=label;a.data.lens=99.
    a.data.dof.use_dof=True;a.data.dof.aperture_fstop=18.0
    width=.160 if fr<553 else .221
    distance=width*a.data.lens/36.;a.data.dof.focus_distance=distance-.005
    eye=V((.58,-.94,.27)).normalized()
    a.location=centre+eye*distance;a.rotation_euler=(-eye).to_track_quat('-Z','Y').to_euler()
    sc.camera=a
    print('FRUIT',fr,tuple(centre),flush=True)



