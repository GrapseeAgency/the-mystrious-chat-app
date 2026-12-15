"""Identify inherited geometry that strongly silhouettes at the existing close lenses."""
import bpy,math,json
from pathlib import Path
from mathutils import Vector as V
s=bpy.context.scene;D=bpy.data
assert s.name.startswith('Nodo')
sites=[]
def stats(o):
    z={'name':o.name,'type':o.type,'parent':o.parent.name if o.parent else None,'loc':list(o.location),
       't0': list(o.matrix_world.translation), 'scale':list(o.scale),
       'collections':[c.name for c in o.users_collection],'keys':{k:str(o[k])[:120]for k in o.keys()}}
    if o.type!='MESH':return z
    m=o.data
    z.update({'mesh':m.name,'verts':len(m.vertices),'faces':len(m.polygons),'outer_faces':[[p.index,list(p.vertices),p.material_index,p.use_smooth]for p in m.polygons if len(p.vertices)!=4][:35],
              'modifiers':[(q.name,q.type,q.show_render,q.show_viewport)for q in o.modifiers],
              'mat':[q.name if q else None for q in m.materials],
              'holes':list(set(len(p.vertices)for p in m.polygons)),
              'close':[(v.index,list(v.co))for v in list(m.vertices)[-50:]],
              'base':[(v.index,list(v.co))for v in list(m.vertices)[:50]],
              'shapes':[(k.name,k.value)for k in m.shape_keys.key_blocks]if m.shape_keys else [],
              'vertex_groups':[q.name for q in o.vertex_groups],
              'dimension':list(o.dimensions),'n_datausers':m.users,
              'smoothing':sum(p.use_smooth for p in m.polygons)})
    return z
for num,f in [(83,991),(83,1068),(43,93),(72,620)]:
 s.frame_set(f);d=bpy.context.evaluated_depsgraph_get()
 c=next(o for o in s.objects if o.type=='CAMERA'and o.name.startswith(f'{num:02d} ·')).evaluated_get(d)
 if c.data.type!='PERSP':
    print('SKIP',num,f,c.data.type,flush=True);continue
 M=c.matrix_world;C=M.translation;r=c['Height']/c['Width']
 samples=[];seen=set();w=max(.15,c.data.dof.focus_distance*1.16)
 for y in (.10,.28,.45,.50,.57,.73):
  for x in (.18,.38,.46,.50,.56,.64,.70,.79):
   v=math.tan(c.data.angle_x*.5)
   ray=M.to_3x3()@V(((x-.5)*2*v,(.5-y)*2*v*r,-1.))
   hit=s.ray_cast(d,C,ray.normalized(),distance=w)
   if not hit[0]:continue
   o=hit[4].original
   samples.append({'uv':(x,y),'object':o.name,'world':list(hit[1]),'normal':list(hit[2]),'poly':hit[3]})
   if o not in seen:
      seen.add(o)
      print('OBJECT',num,f,o.name,o.type, o.parent.name if o.parent else '', f'{x:.2f}/{y:.2f}',len(o.data.vertices)if o.type=='MESH'else 0,flush=True)
 sites.append(dict(lens=num,frame=f,samples=samples,objects=[stats(q)for q in sorted(seen,key=lambda x:x.name)]))
Path('optical-probe.json').write_text(json.dumps(sites,indent=2,ensure_ascii=False))
print('PROBE DONE',len(sites),flush=True)
