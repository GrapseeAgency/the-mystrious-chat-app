"""Read-only census for rebuilding the R9 Yoshino from the exact released R8 parent."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
import numpy as np

R8 = {
    'Yoshino-R8-Studio-Rebuilt.blend': 'e812eea6be39f95966aa816657cd7338c1ce2012ffdab44314086a10fa13e5e5',
    'Yoshino-R8-Profile-Rebuilt.blend': '128d29313a067451a4b779ed9c8ecbf298f10c5a92f23a092a31bb3d7281627c',
}
FRAMES = (1, 40, 611, 675, 928, 1180, 1374, 1430, 1567, 1625, 1807)

def points(vertices):
    a = np.empty(len(vertices)*3, 'f')
    vertices.foreach_get('co', a)
    return a.reshape(-1, 3)

def rounded(a):
    return np.round(np.asarray(a, dtype='d'), 5).tolist()

def bounds(p):
    if not len(p):
        return None
    return [rounded(p.min(0)), rounded(p.max(0))]

def inventory(scene):
    records = {}
    for o in sorted(scene.objects,key=lambda q:q.name):
        def final_nodes(m):
            if m.type!='NODES' or not m.node_group:
                return None
            g=m.node_group
            return {
                'group':g.name,
                'types':sorted(set(n.bl_idname for n in g.nodes)),
                'output_feeders':[l.from_node.bl_idname for n in g.nodes if n.bl_idname=='NodeGroupOutput'
                                  and n.is_active_output for q in n.inputs for l in q.links],
            }
        d=o.data if o.type in {'MESH','CURVE','CURVES','POINTCLOUD'} else None
        rec = dict(type=o.type, collections=sorted(c.name for c in o.users_collection),
                   parent=o.parent.name if o.parent else None, hidden=[o.hide_render,o.hide_viewport],
                   rest_matrix=rounded(o.matrix_world),
                   original_count=len(d.vertices) if o.type=='MESH' else None,
                   keys=[k.name for k in d.shape_keys.key_blocks] if d and getattr(d,'shape_keys',None) else [],
                   attributes=[(a.name,a.domain,a.data_type) for a in d.attributes] if d and hasattr(d,'attributes') else [],
                   modifiers=[(m.name,m.type,m.show_render,m.show_viewport,final_nodes(m)) for m in o.modifiers])
        if o.type=='MESH':
            p=points(d.vertices);M=np.asarray(o.matrix_world)
            rec.update(rest_bounds=bounds(p@M[:3,:3].T+M[:3,3]))
        records[o.name] = rec
    return records

def one_frame(scene,frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    g=bpy.context.evaluated_depsgraph_get()
    bank={}
    def include(key,p):
        v=bank.setdefault(key,dict(time_instances=0,low=[math.inf]*3,high=[-math.inf]*3,z=[]))
        v['time_instances']+=1
        v['low']=[min(a,b) for a,b in zip(v['low'],p)]
        v['high']=[max(a,b) for a,b in zip(v['high'],p)]
        v['z'].append(float(p[2]))
    for inst in g.object_instances:
        if not inst.is_instance or not inst.parent:
            continue
        m=inst.matrix_world
        if abs(m.to_3x3().determinant()) > 1e-11:
            include(inst.parent.original.name,tuple(m.translation))
    for v in bank.values():
        v['low']=rounded(v['low']);v['high']=rounded(v['high'])
        v['z_q10_50_90']=rounded(np.quantile(v.pop('z'),[.1,.5,.9]))
    meshes={}
    for o in scene.objects:
        if o.type!='MESH' or o.hide_render or o.hide_viewport or not len(o.data.vertices):
            continue
        e=o.evaluated_get(g);m=e.data
        if m and len(m.vertices):
            p=points(m.vertices);M=np.asarray(e.matrix_world)
            p=p@M[:3,:3].T+M[:3,3]
            meshes[o.name]=dict(vertex_count=len(p),bounds=bounds(p))
    return dict(frame=frame,camera=scene.camera.name if scene.camera else None,meshes=meshes,instance_banks=bank)

def main(args):
    base=Path(bpy.data.filepath)
    with base.open('rb') as f:
        sha=hashlib.file_digest(f,'sha256').hexdigest()
    if R8.get(base.name)!=sha:
        raise RuntimeError('Input is not an exact released R8 master: '+sha)
    scene=bpy.context.scene
    print('R9_NATIVE_SURVEY_BEGIN',base.name,flush=True)
    objects=inventory(scene)
    runs=[]
    for frame in args.frames:
        runs.append(one_frame(scene,frame))
        print('R9_NATIVE_SURVEY_FRAME',frame,len(runs[-1]['instance_banks']),flush=True)
    payload=dict(source=base.name,source_sha256=sha,blender=bpy.app.version_string,
                 frame_range=(scene.frame_start,scene.frame_end),objects=objects,frames=runs,no_blender_save=True)
    with args.report.open('x') as f:
        json.dump(payload,f,ensure_ascii=False,indent=2,allow_nan=False)
        f.write('\n')
    print('R9_NATIVE_CENSUS',len(objects),len(runs),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--report',required=True,type=Path)
    parser.add_argument('--frames',default=FRAMES,nargs='+',type=int)
    main(parser.parse_args(sys.argv[sys.argv.index('--')+1:]))
