"""Select and measure one real leaf for a close reading of its last season.
Usage under Blender 4.3.2; see REPRODUCE.md. No write to the master.
"""
from pathlib import Path
import sys,bpy,numpy as np,json,math,hashlib
from mathutils import Vector as V
from mathutils.kdtree import KDTree
exec((Path(__file__).resolve().with_name('abscission.py')).read_text().split('def survey(')[0])
s=bpy.context.scene;assert s.name.startswith('01')
o=s.objects['Leaf • living calendar']
tmp=probe(s,o);year=25
def at(day):
    f=calendar(year,day);s.frame_set(int(f),subframe=float(f-int(f)))
    g=bpy.context.evaluated_depsgraph_get()
    return g,query(g,o,tmp)
def pos_for(dg,pt):
    targets=[];d=10.
    for inst in dg.object_instances:
        if inst.is_instance and inst.parent.name==o.name:
            mat=inst.matrix_world
            delta=(mat.translation-pt).length
            if delta<d:
                d=delta;targets=[inst.object.name,mat.copy()]
                # Exhaust the graph iterator even on a zero-distance match.
                # Stopping it early can leave a temporary Blender dupli-list.
    assert d<.000015,d
    return targets[0],targets[1],d
g0,(xyz,on,_,_,_,sz)=at(182.)
allpts=[];scored={};orient=np.zeros_like(xyz)
for a in g0.object_instances:
    if not a.is_instance or not a.object.name.startswith('Blade '):continue
    m=a.matrix_world;allpts.append(tuple(m.translation))
    if a.parent.name==o.name:scored[tuple(m.translation)]=tuple(np.asarray(m.to_3x3()).T.ravel())
t=KDTree(len(scored));keys=list(scored)
for j,pt in enumerate(keys):t.insert(pt,j)
t.balance()
rad=np.linalg.norm(xyz[:,:2],axis=1);date=prop(o.data,'end')
dr=prop(o.data,'duration cap')
q=prop(o.data,'saved path')
w=prop(o.data,'settled delay')
ix=np.flatnonzero((on)&(rad>np.percentile(rad,80))&(sz>.92)&(q==0)&(date>286)&(date<311)&(dr>.63)&(w>7.)&(xyz[:,2]>2.7)&(xyz[:,2]<7.82))
print('Viable edge stations',len(ix),flush=True)
pts=np.array(allpts);candidates=[]
for j in ix:
    origin=xyz[j];_,k,err=t.find(origin);assert err<2.e-5
    frame=np.array(scored[keys[k]]).reshape(3,3)
    # Prefer a large, outward, low, somewhat isolated blade.
    direct=origin.copy();direct[2]=0.;direct/=np.linalg.norm(direct)
    a0=math.atan2(direct[1],direct[0])
    lateral=frame[0];normal=frame[2]
    point=origin+.107*lateral;near=pts-point
    v2=(near**2).sum(1);local=near[(v2<2.)&(((pts-origin)**2).sum(1)>.0000002)]
    if not len(local):continue
    best=(-1.,)
    for angle in [-.79,-.41,-.06,.35,.74]:
        for elev in [.076,.472,.911]:
            view=np.array([math.cos(a0+angle),math.sin(a0+angle),elev]);view/=np.linalg.norm(view)
            area=abs(view@normal);side=np.linalg.norm(np.cross(view,lateral))
            depth=local@view;perp=np.linalg.norm(local-depth[:,None]*view,axis=1)
            clear=perp+np.maximum(-depth,0.)*.5+np.maximum(depth-1.01,0.)*1.55
            score=clear.min()+np.percentile(clear,3)*.815+.073*area+.06*side+.08*rad[j]+.034*(direct@lateral)-.035*origin[2]
            if score>best[0]:best=(score,view)
    if len(best)>1:candidates.append((float(best[0]),int(j),best[1]))
candidates.sort(key=lambda row:-row[0]);assert len(candidates)
score,j,view=candidates[0]
x=o.data.shape_keys.key_blocks[-1].data[j].co.z
ratio=np.clip((x-.086)/(8.46-.086),0,1)
airtime=float(dr[j]*(.30+.70*ratio*ratio*(3.-2.*ratio)))
end=float(date[j])
result=dict(SHA256=whole,view=fmt(view),source=o.name,index=j,end=end,duration=airtime,year=year,score=round(score,4),samples=[])
print('CHOSEN',j,xyz[j],end,airtime,view,flush=True)
dates=[(k,v) for k,v in [('green',182.),('late',end-30.),('turn',end-19.),('ochre',end-9.),('held',end-2.)]]
dates += [('f%02d'%idx,end+airtime*idx/24.)for idx in range(25)]
dates += [('down',end+airtime+.18),('dry',end+5.)]
for key,d in dates:
    dg,(pos,life,hue,ground,phase,span)=at(d)
    assert life[j]
    obj,mat,err=pos_for(dg,V(pos[j]))
    target=mat@V((.101,.0,.013))
    sample=dict(key=key,day=float(d),frame=float(s.frame_current+s.frame_subframe),name=obj,
                base=fmt(mat.translation),centre=fmt(target),error_mm=round(1000*err,7),
                colour=float(hue[j]),dry=float(ground[j]),progress=float(phase[j]),size=float(span[j]))
    result['samples'].append(sample)
    if key in ('green','turn','f00','f12','f24','down','dry'):print(key,sample,flush=True)
bpy.data.objects.remove(tmp,do_unlink=True)
samples=result['samples'];m={z['key']:z for z in samples}
assert len(set(q['name'] for q in samples))==1
assert m['green']['colour']<.001 and m['f00']['colour']>.98
assert m['f00']['progress']<.003 and m['f24']['progress']>.997
assert m['f00']['base'][2]>2.7 and m['f24']['base'][2]<.052
assert max(abs(a-b)for a,b in zip(m['down']['base'],m['dry']['base']))<.0001
assert min(z['size']for z in samples)>.8
assert max(z['size']for z in samples)-min(z['size']for z in samples)<.005
(path/'flight.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')

