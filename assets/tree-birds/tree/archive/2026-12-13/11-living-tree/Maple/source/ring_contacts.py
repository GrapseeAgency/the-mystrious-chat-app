"""Seat the shaded fork along actual ring distances rather than ring indices."""
from pathlib import Path
import numpy as np
import bpy,json,sys,hashlib
D=bpy.data
s=bpy.context.scene;g=bpy.context.evaluated_depsgraph_get();out=Path(sys.argv[-1])
assert not out.exists() and s['wing_flight_count']==90 and s['follow_launch']==2602
bpy.context.preferences.filepaths.save_version=0
s.frame_set(1)
label='Light gap | a bending arm'
story=json.loads(D.texts['Keys | shaded branch map'].as_string())
sites=json.loads(D.texts['Summer wood · shoot ledger'].as_string())
W={k:D.objects['Wood '+k]for k in story['axes']}
def coords(o,k):
    A=o.data.shape_keys.key_blocks[k].data;v=np.empty(3*len(A),'f')
    A.foreach_get('co',v);return v.reshape(-1,3).astype(float)
def write(o,points):o.data.shape_keys.key_blocks[label].data.foreach_set('co',np.asarray(points,'f').ravel());o.data.update()
def rings(o,n,p='Basis'):
    return coords(o,p).reshape(-1,n,3).mean(1)+np.asarray(o.location)
def nearest(c,p):
    d=c[1:]-c[:-1];v=p-c[:-1];u=np.clip((v*d).sum(1)/np.maximum((d*d).sum(1),1e-18),0.,1.)
    distances=np.linalg.norm(v-u[:,None]*d,axis=1);j=distances.argmin()
    return int(j),float(u[j]),float(distances[j])
def seat(o,p,n):
    c=rings(p,16);delta=rings(p,16,label)-c
    base=rings(o,n)[0];j,u,dist=nearest(c,base)
    desired=(1-u)*delta[j]+u*delta[j+1]
    actual=rings(o,n,label)[0]-base
    shift=desired-actual
    write(o,coords(o,label)+shift)
    print('MOVE',o.name,j,round(u,4),round(dist*1000,5),shift.round(7),flush=True)
    return shift
moved={}
for k,o in W.items():
    p=o['source_parent_id']
    if p not in W:continue
    moved[k]=seat(o,W[p],16)
tips={}
for name in story['laterals']:
    o=D.objects[name]
    tips[name]=seat(o,W[o['source_parent_id']],8)
HF=next(o for o in s.objects if o.name.startswith('Acer | sheltered lateral fans'))
points=coords(HF,label)
for i,name,parent,row,side in sites['pairs']:
    if name in tips:points[i]+=tips[name]
write(HF,points)
for objname,k in story['markers'].items():
    if k in moved:
        ob=D.objects[objname];M=np.asarray(ob.matrix_world.to_3x3().inverted_safe())
        write(ob,coords(ob,label)+M@moved[k])
renew=next(o for o in s.objects if o.name.startswith('Acer | renewal on source sockets'))
ids=json.loads(D.texts['Maple · extension ledger.json'].as_string())['negative_socket_id_order']
parents={o['source_organ_id']:o['source_parent_id']for o in D.collections['Editable leaf organs'].objects}
P=coords(renew,label)
for i,ident in enumerate(ids):
    k=parents[ident]
    if k in moved:P[i]+=moved[k]
write(renew,P)
D.texts.new('Source · ring_contacts.py').from_string(Path(__file__).read_text())
D.texts.new('Keys | corrected ring contacts').from_string(json.dumps(dict(axes={n:x.tolist()for n,x in moved.items()},sides={n:x.tolist()for n,x in tips.items()})))
def measured(o,n):
    m=o.evaluated_get(g).data
    q=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',q);r=q.reshape(-1,n,3)
    c=r.mean(1);rad=np.linalg.norm(r-c[:,None],axis=2).mean(1)
    return c+np.array(o.location),rad
output=[]
for t in [2190,2486,2511,2552,2596,2669]:
    s.frame_set(t);test=[]
    for k in list(tips)+list(moved):
        o=D.objects[k] if k in tips else W[k]
        n=8 if k in tips else 16
        c,r=measured(o,n)
        P,R=measured(W[o['source_parent_id']],16)
        j,u,d=nearest(P,c[0])
        gap=max(0.,d-R[j]*(1-u)-R[j+1]*u-(0. if n==8 else r[0]))*1000
        test.append(float(gap))
    print('CONTACT',t,test,flush=True)
    output.append(max(test))
assert max(output)<.2
s.frame_set(1);bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)

