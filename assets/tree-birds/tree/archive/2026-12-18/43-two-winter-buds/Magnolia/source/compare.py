"""Native identity, tissue support, annual camera and non-bud readback; each input reopened independently."""
import sys,json,hashlib,bpy,numpy as np
from collections import Counter
from pathlib import Path
A=sys.argv[sys.argv.index('--')+1:];P=Path(A[0]);TAG=A[1];MODE=A[2]; FR=[int(z)for z in A[3].split(',')]; BATCH=A[4]
BASE='650f209fdd3ebd73130647545c008f5fb8559c7f6b7895856ce880e32d6cee3f'
def sha(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
source=sha(bpy.data.filepath);assert source==(json.loads((P/'authoring.json').read_text())['master']if MODE=='exact'else BASE)
if MODE=='pilot':
 argv=sys.argv[:];sys.argv=[sys.argv[0],str(P)]
 p=P/'pilot.py';exec(compile(p.read_bytes(),str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
 sys.argv=argv
S=next(s for s in bpy.data.scenes if s.name.startswith(TAG));bpy.context.window.scene=S
names=set(('Bud • winter casing','Field / Spur casings','Field / Young tips') if TAG=='01' else ('P / Bud • winter casing','Profile / Spur casings','Profile / Young tips'))
def arr(c,n,k,d):
 x=np.empty(len(c)*n,d);c.foreach_get(k,x);return x.reshape(-1,n)
def hashall(rows):
 q=hashlib.sha256()
 for v in rows:q.update(v)
 return q.hexdigest()
def numb(n):
 if n.startswith('Vegetative ')and ' • close winter hairs'in n:return n[11:13],True
 if n.startswith('Bud ')and ' • casing and spur'in n:return n[4:6],False
 raise RuntimeError(n)
rows=[];positions={}
for f in FR:
 S.frame_set(f);bpy.context.view_layer.update();G=bpy.context.evaluated_depsgraph_get()
 rest=[];floral=[];bud=[];cams=[];direct=[];changed=Counter();roster=[];records={}
 for i in G.object_instances:
  if not i.is_instance:continue
  O=i.object; K=i.parent.name; M=np.asarray(i.matrix_world,'<f4')
  if K not in names:
   rest.append((K+'\0'+O.name).encode()+M.tobytes());continue
  d,v=numb(O.name)
  key=(K+'\0'+d).encode()+M.tobytes()
  bud.append(key)
  if v:
   changed[K]+=1
   if f in (1222,9564,9933) and M[2,3]>.12:
    roster.append(dict(owner=K,donor=d,matrix=M.tolist()))
  else:floral.append(key)
  # Original floral cages are byte controls; for alternate donors exact seat coordinates are tested.
  if O.name not in records:
   Q=arr(O.data.vertices,3,'co','<f4')
   if len(Q)==3021:
    seat=[k for p in O.data.polygons if p.material_index==1 for k in p.vertices]
    seat=sorted(set(seat));assert len(seat)==18
    records[O.name]=dict(seat=hashall([Q[seat].tobytes()]),vertices=hashall([Q.tobytes()]),
       counts=[len(O.data.vertices),len(O.data.edges),len(O.data.polygons)],
       raw_identity=d,vegetative=v)
 for o in sorted(S.objects,key=lambda o:o.name):
  if o.type=='CAMERA':
   e=o.evaluated_get(G)
   cams.append(o.name.encode()+np.array([*np.asarray(e.matrix_world).ravel(),e.data.lens,e.data.shift_x,e.data.shift_y,e.data.ortho_scale],'<f4').tobytes())
  if o.type=='MESH' and (o.get('V67 ID') or 'First Wood' in o.name or 'Afterlight / settled' in o.name or 'Root flare' in o.name):
   e=o.evaluated_get(G);direct.append(o.name.encode()+bytes([e.hide_render,e.hide_viewport])+np.asarray(e.matrix_world,'<f4').tobytes())
   if not(e.hide_render or e.hide_viewport):direct.append(arr(e.data.vertices,3,'co','<f4').tobytes())
 rows.append(dict(frame=f,buds=len(bud),transforms_and_common_identity=hashall(sorted(bud)),other_instances=hashall(sorted(rest)),
  cameras=hashall(cams),direct_wood_litter_and_roots=hashall(direct),
  distinct_leaf_buds=dict(changed),retained_original_count=len(floral),prototype_data=records))
 if roster:
  # Choose genuinely lit, readable camera targets from the saved evaluated local matrices.
  ref=S.camera.matrix_world.translation
  if f==1222: q=max(roster,key=lambda q: np.linalg.norm(np.asarray(q['matrix'])[:3,2]))
  else:
   q=min(roster,key=lambda q: float(np.linalg.norm(np.asarray(q['matrix'])[:3,3]-np.asarray(ref)))+10*abs(q['matrix'][2][3]-2.1))
  positions[str(f)]=q
 print(TAG,MODE,f,len(bud),dict(changed),flush=True)
(P/f'{MODE}-{TAG}-{BATCH}.json').write_text(json.dumps(dict(parent=BASE,native_sha=source,scene=S.name,observations=rows,matched_photo_anchors=positions),indent=1,ensure_ascii=False)+'\n')
