"""Fingerprint the exact Moss mature cage, its still interval and direct woody support."""
from pathlib import Path
import bpy,sys,json,hashlib
import numpy as np
D=bpy.data
P=Path(D.filepath)
with P.open('rb')as f:h=hashlib.file_digest(f,'sha256').hexdigest()
assert h=='341d4004c814c45454a9a1a998afaef71274399b3852304341b6b9cabf16a32e'
S=D.scenes['Maple | Between the Lobes']
def fc(a):
    return [] if not a else [dict(path=f.data_path,idx=f.array_index,knots=len(f.keyframe_points),
        first=tuple(f.keyframe_points[0].co)if f.keyframe_points else None,last=tuple(f.keyframe_points[-1].co)if f.keyframe_points else None,
        sampled={str(i):float(f.evaluate(i))for i in (2695,2702,2720,2740,2760,2771,2772,2797,2818,2824,2829,2834,2897,2972,2999,3004,3008,3013,3018,3026,3098)})for f in a.fcurves]
stage={}
for g in sorted([o for o in S.objects if o.type=='LATTICE'],key=lambda x:x.name):
    ls=g.data;K=ls.shape_keys
    users=[o for o in S.objects if any(m.type=='LATTICE'and m.object==g for m in o.modifiers)]
    n=ls.points_u*ls.points_v*ls.points_w
    axes=np.asarray([list(x.co)for x in ls.points],dtype='d')
    config=dict(size=(ls.points_u,ls.points_v,ls.points_w),interpolation=[ls.interpolation_type_u,ls.interpolation_type_v,ls.interpolation_type_w],
       matrix=[list(row)for row in g.matrix_world], users=len(users),
       direct_mesh_origins=[], direct_other=[], shape_keys=[],curves=[],
       u=list(g.keys()),object_curves=fc(g.animation_data.action if g.animation_data else None))
    for o in users:
        if not any(o.name.startswith(p)for p in ('Wood ','Side Veins','Bark ','Cambium','Cambial','Acer |','First green','After the Rain','Under Silver Wood','Opposite')):
            continue
        mods=[(m.name,m.type,m.object.name if m.type=='LATTICE'and m.object else m.node_group.name if m.type=='NODES'and m.node_group else None)for m in o.modifiers]
        if o.name.startswith('Wood '):
            co=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',co)
            pos=co.reshape(-1,3)
            config['direct_mesh_origins'].append(dict(name=o.name,verts=len(pos),source=o.get('source_organ_id'),parent=o.get('source_parent_id'),box0=pos.min(0).tolist(),box1=pos.max(0).tolist(),mods=mods,
                      hidden=bool(o.hide_render),curves=len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0))
        else:
            config['direct_other'].append(dict(name=o.name,verts=len(o.data.vertices)if o.type=='MESH'else 0,mods=mods,hidden=bool(o.hide_render),collections=[c.name for c in o.users_collection]))
    if K:
        config['curves']=fc(K.animation_data.action if K.animation_data else None)
        base=np.asarray([list(v.co)for v in K.reference_key.data],dtype='d')
        def quant(x):return np.percentile(x,(0,10,50,90,100)).tolist()
        for k in K.key_blocks:
            pt=np.asarray([list(v.co)for v in k.data],dtype='d')
            d=np.linalg.norm(pt-base,axis=1)
            config['shape_keys'].append(dict(name=k.name,point_sample_relative_displace=quant(d),fixed_low_z=quant(d[axes[:,2]<axes[:,2].min()+.09]),fixed_high_z=quant(d[axes[:,2]>axes[:,2].max()-.09]),
                  raw_value=float(k.value),relative=k.relative_key.name if k.relative_key else None))
    stage[g.name]=config
dest=Path(sys.argv[-1]);dest.write_text(json.dumps(dict(parent_commit='2e15fa0829b5780c6c5b1332a5451a6c7e909bb5',parent_sha256=h,cages=stage,frame_range=[S.frame_start,S.frame_end]),indent=2,ensure_ascii=False))
print('MATURE WIND SURVEY',[(k,v['users'],len(v['curves']))for k,v in stage.items()],flush=True)
