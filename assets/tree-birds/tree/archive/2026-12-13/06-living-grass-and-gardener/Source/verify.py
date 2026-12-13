"""Evaluate the live field after a clean reopen; optional parameter is the output report path."""
import bpy,json,sys,hashlib
from pathlib import Path
import numpy as np
s=bpy.context.scene;d=bpy.data;p=Path(d.filepath).resolve()
def ob(code):return next(o for o in s.objects if o.name.startswith(code))
manual=ob('FIELD  /  Manual');controller=ob('FIELD  /  Care')
assert len(d.scenes)==1 and not d.libraries and not [i for i in d.images if i.filepath]
assert len(d.objects)==len(s.objects)
assert s['Blades on live fields']==89993
assert s['Incoming SHA256']=='741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476'
species=[o for o in s.objects if o.type=='MESH' and o.data.attributes.get('Root site')]
assert len(species)==15
report={'version':bpy.app.version_string,'model':p.name,'SHA256':hashlib.sha256(p.read_bytes()).hexdigest(),'previous':s['Incoming SHA256'],'study collar':s['Study collar source SHA256'],'rooted grass blades':s['Blades on live fields'],'responsive layers':len(species),'frame count':s.frame_end,'fps':s.render.fps,'linked libraries':len(d.libraries),'frames':{},'manual':{}}
def arr(seq,name,n):
    q=np.empty(n*len(seq),'f');seq.foreach_get(name,q);return q.reshape(-1,n)
data={}
for o in species:
    pos=arr(o.data.vertices,'co',3);root=arr(o.data.attributes['Root site'].data,'vector',3)
    pinned=(pos[:,2]-root[:,2])<=1.e-5;tips=pos[:,2]-root[:,2]>.063
    data[o.name]=(pos,root,pinned,tips)
def state(f):
    s.frame_set(f);bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
    delta=0.;lhs=[];rhs=[];total=[];tone=[];shade=[];elsewhere=[]
    for o in species:
        m=o.evaluated_get(deps).data
        pos,root,pinned,tips=data[o.name]
        points=arr(m.vertices,'co',3)
        assert points.shape==pos.shape and np.isfinite(points).all()
        if pinned.any():delta=max(delta,float(np.abs(pos[pinned]-points[pinned]).max()))
        if not o.name.startswith(('06','07','08','09','16','17','18','19','20')):continue
        h=(points[:,2]-root[:,2])[tips]
        x=root[tips,0];y=root[tips,1]
        rgb=arr(m.color_attributes['Pigment'].data,'color_srgb',4)[tips,:3]
        tone.append(rgb)
        lhs.append(h[x< -3.55]);rhs.append(h[x> -1.27]);total.append(h)
        shade.append(h[(((x+2.63)/.54)**2+((y+.83)/.575)**2)<1])
        elsewhere.append(h[x<-4.2])
    assert delta<.00001,delta
    med=lambda a:round(float(np.median(np.concatenate(a)))*1000,1)
    mean=np.concatenate(tone).mean(0)
    return {'frame':f,'maximum attachment motion m':delta,'tip sample median height mm':med(total),'left mm':med(lhs),'right mm':med(rhs),'mat mm':med(shade),'far mm':med(elsewhere),'green minus red':round(float(mean[1]-mean[0]),4)}
for f in [1,85,104,154,192,211,261,304,355,403,428]:
    report['frames'][f]=state(f);print('FIELD',report['frames'][f],flush=True)
    for prefix,lo,hi in [('01  /  Spring',93,142),('02  /  Compost',143,174),('03  /  Water',175,226),('04  /  Push',308,398),('Water  /  Falling',182,224)]:
        assert (not ob(prefix).hide_render)==(lo<=f<=hi),prefix
v=report['frames']
assert v[85]['green minus red']<0<v[304]['green minus red']
assert v[261]['tip sample median height mm']>v[85]['tip sample median height mm']
assert v[355]['left mm']<v[355]['right mm']*.6 and v[403]['tip sample median height mm']<v[304]['tip sample median height mm']*.53
for label,water,food,cover in [('water + food',1.,1.,0.),('low food',1.,.01,0.),('dry',.05,1.,0.),('cover only',1.,1.,1.)]:
    for k,v in [('Use overrides',1.),('Days uncut',1.),('Root water',water),('Food reserve',food),('Under leaves',cover)]:manual[k]=v
    manual.update_tag();report['manual'][label]=state(1);print('MANUAL',label,report['manual'][label],flush=True)
u=report['manual'];a='tip sample median height mm'
assert u['water + food'][a]>u['low food'][a]>u['dry'][a]
assert u['cover only']['mat mm']<u['cover only']['far mm']*.60
assert all(fc.driver.is_valid for fc in next(g for g in d.node_groups if g.name.startswith('FIELD')).animation_data.drivers)
if '--' in sys.argv and len(sys.argv)>sys.argv.index('--')+1:Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(report,indent=2)+'\n')
print('Verified. No changes saved.')
