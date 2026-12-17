"""Trace already settled blades to their original point ID and actual instance pose.
The only Graph Nodes edits here are temporary probes. They are restored before return.
"""
import bpy, numpy as np, json, sys, math, hashlib
from pathlib import Path
from collections import defaultdict
from mathutils import Matrix
from mathutils.kdtree import KDTree
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import Nodes
ORIGINAL_GROUPS=('Yoshino • 06 • Whip and scaffold foliage','What winter keeps | handoff from the original autumn leaves')
TEMPLATE='D | Serrate blades with petiole'
BASE='2e15fa0829b5780c6c5b1332a5451a6c7e909bb5'
INPUTS={'Yoshino-What-Spring-Leaves-Reconstructed-Studio.blend':'706970c7579ca1623a9a7dd6a29a906f561bc44a4e2914465d7d55747ebcd67e',
        'Yoshino-What-Spring-Leaves-Reconstructed-Profile.blend':'0350b8f1f25ed981b0c0d5f1cfdbe9f9a98f2b3947afd4cc95cb947c54b589ce'}
WINDOWS=[-38+i*105 for i in range(13)]
TAKE=96

def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def arr(items,key,dim=1):
 a=np.empty(dim*len(items),dtype='f');items.foreach_get(key,a);return a if dim==1 else a.reshape(-1,dim)
def attr(mesh,n,dim=1):
 return arr(mesh.attributes[n].data,'vector'if dim==3 else'value',dim)
def plugged(s):
 assert len(s.links)<=1
 return s.links[0].from_socket if s.is_linked else s.default_value

def bindings():
 D=bpy.data
 out={}
 for o in D.objects:
  if o.type=='MESH':
   for m in o.modifiers:
    if m.type=='NODES' and m.node_group and m.node_group.name in ORIGINAL_GROUPS:
     out[o.name]=m
 return out

def collect(years,required=None):
 D=bpy.data;S=bpy.context.scene
 org_links=bindings(); assert len(org_links)>=16
 known=set(o.name for o in D.collections[TEMPLATE].objects);assert len(known)==22
 watch=[];probes={}
 for n,m in org_links.items():
  g=m.node_group
  if g not in probes:
   a=g.copy();probes[g]=a
   N=Nodes(a)
   node=N.nodes['Instance on Points']
   points=plugged(node.inputs['Points'])
   for field,val in (('young_rest_probe',N.nodes['Map Range.004'].outputs['Result']),
                     ('young_select_probe',plugged(node.inputs['Selection'])),
                     ('young_scale_probe',plugged(node.inputs['Scale']))):
    points=N.store(points,field,val,'Temporary original station probe')
   N.feed(points,N.nodes['Group Output'].inputs['Geometry'])
  watch.append((m,g,probes[g]))
 origin={};out=[];meta={}
 previous=S.frame_current;sub=S.frame_subframe;camera=S.camera
 try:
  for y in years:
   f=WINDOWS[y]+TAKE
   for m,g,_ in watch:m.node_group=g
   S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
   buckets=defaultdict(list)
   for q in dg.object_instances:
    if not q.is_instance or not q.parent:continue
    p=q.parent.original.name;name=q.object.original.name
    if p not in org_links or name not in known or q.parent.original.hide_render:continue
    mat=q.matrix_world.copy()
    if not (.008<mat.translation.z<.060) or abs(mat.to_3x3().determinant())<1e-12:continue
    if min(mat.to_scale())<.19:continue
    buckets[p].append((mat,name))
   all_=sorted(buckets)
   for m,g,c in watch:m.node_group=c
   S.frame_set(f)
   bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
   candidates=[];seen={};counts={}
   for name in all_:
    o=D.objects[name];q=o.evaluated_get(dg);mesh=q.data
    coords=arr(mesh.vertices,'co',3);rest=attr(mesh,'young_rest_probe');gate=attr(mesh,'young_select_probe')
    sc=attr(mesh,'young_scale_probe');salt=attr(mesh,'salt')
    pre=attr(mesh,'quiet_fall_litter')if 'quiet_fall_litter'in mesh.attributes else np.zeros(len(coords),'f')
    original=buckets[name];b=KDTree(len(original));inv=o.matrix_world.inverted()
    for i,(M,_)in enumerate(original):b.insert(inv@M.translation,i)
    b.balance();sel=np.flatnonzero((rest>.999999)&(gate>.5)&(sc>.19))
    ambiguous=0;used=set();mismatch=0;maxerr=0.
    for i in sel:
     _,j,e=b.find(coords[i])
     if e>2.e-5:continue
     if j in used:ambiguous+=1;continue
     M,t=original[j];p,r,s=M.decompose()
     restored=Matrix.LocRotScale(p,r,s)
     err=max(abs(restored[a][b]-M[a][b])for a in range(4) for b in range(4))
     if err>2.5e-5:mismatch+=1;continue
     used.add(j);maxerr=max(maxerr,float(e))
     J=int(i);xx,yy,z=p
     jitter=float(salt[J])
     h=math.exp(-.65*(xx*xx+yy*yy))*.44+.38*jitter+.18*(.5+.5*math.sin(4.7*xx+2.8*yy+.73*y))
     candidates.append(dict(year=y,bank=name,id=J,frame=f,template=t,origin=list(p),quaternion=list(r),rotation=list(r.to_euler('XYZ')),
                            scale=list(s),prior_wear=float(pre[J]),match_m=float(e),native_matrix=[list(z)for z in M],
                            rank=h,salt=jitter))
    counts[name]=dict(original_ground=len(original),traced=len(used),max_point_error_m=maxerr,
                      ambiguous_selected_pairs=ambiguous,rejected_matrix_decompositions=mismatch)
   # Choose an observable, sparse part of the exact existing litter, never spray over the lawn.
   if required is None:
    cap=min(475,max(8,round(.60*len(candidates))))
    kept=sorted(candidates,key=lambda c:(-c['rank'],c['bank'],c['id']))[:cap]
   else:
    old={(r['bank'],r['id'])for r in required if r['year']==y}
    kept=[r for r in candidates if (r['bank'],r['id'])in old]
    assert {(r['bank'],r['id'])for r in kept}==old,(y,len(kept),len(old))
   assert kept,(y,'no safe resting originals',counts)
   assert len({(p['bank'],p['id'])for p in kept})==len(kept)
   meta[y]=dict(frame=f,bank_counts=counts,accepted=len(candidates),chosen=len(kept))
   out.extend(sorted(kept,key=lambda r:(r['bank'],r['id'])))
   print('YOUNG WINTER DONORS',y+1,f,'native ground',sum(len(v)for v in buckets.values()),'traced',len(candidates),'chosen',len(kept),flush=True)
 finally:
  for m,g,_ in watch:m.node_group=g
  for c in probes.values():D.node_groups.remove(c)
  S.frame_set(previous,subframe=sub);S.camera=camera;bpy.context.view_layer.update()
 return out,meta

if __name__=='__main__':
 p=Path(bpy.data.filepath);h=sha(p);assert INPUTS[p.name]==h
 a=sys.argv[sys.argv.index('--')+1:];out,part=Path(a[0]),a[1]
 years={'open':list(range(4)),'rise':list(range(4,9)),'older':list(range(9,13))}[part]
 req=json.loads(Path(a[2]).read_text())['records']if len(a)>2 else None
 rows,meta=collect(years,req)
 out.write_text(json.dumps(dict(base=BASE,body=h,years=years,records=rows,diagnostics=meta),ensure_ascii=False,separators=(',',':'))+'\n')
