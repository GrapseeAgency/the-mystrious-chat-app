"""Independently compare the exact old tissue in a reopened master, with no photograph layers active."""
import bpy,sys,hashlib,json,numpy as np
from pathlib import Path
D=bpy.data;W=bpy.context.window
old,target,mode=sys.argv[sys.argv.index('--')+1:]
old,out=Path(old),Path(target);new=Path(D.filepath)
H=lambda b:hashlib.sha256(b).hexdigest()
NS='Maple | In the Same Clearing · '
Sname='Maple | Between the Lobes';Oname='Maple | Where the Wing Fell · origin';Tname='Maple | One continuous life'
R=json.loads(D.texts[NS+'Native portrait ledger'].as_string())
assert H(old.read_bytes())==R['parent_sha256'] and mode in ('early','late')
outdata=dict(output_sha256=H(new.read_bytes()),parent_sha256=R['parent_sha256'],mode=mode)
def world(o):return np.array(o.matrix_world)

def track():
 t=D.scenes[Tname]
 return [(x.scene.name,x.scene_camera.name,x.frame_final_start,x.frame_final_end)for x in sorted(t.sequence_editor.sequences,key=lambda a:a.frame_start)]
def cut():
 W.scene=D.scenes[Sname]
 for sc in (D.scenes[Sname],D.scenes[Oname]):
  sc.render.use_persistent_data=False
  # The old working landscape layer is the actual plant test. Optional
  # photographic layers (both old and new) are not needed in this
  # unsaved comparison and are stripped from the temporary replay.
  for q in list(sc.view_layers):
   if q.name.startswith(('Whole ','Maple portrait ·')):sc.view_layers.remove(q)
 D.batch_remove(ids=[o for k in ('Permanent leaf scars','Editable leaf organs')for o in D.collections[k].objects])
 D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
def at(sc,t):
 W.scene=sc
 W.view_layer=sc.view_layers['Above the soil']if sc.name==Oname else next(q for q in sc.view_layers if q.use)
 sc.frame_set(t);return bpy.context.evaluated_depsgraph_get()
def body(o,g):
 q=o.evaluated_get(g);n=len(q.data.vertices)
 a=np.empty(3*n,'f');q.data.vertices.foreach_get('co',a)
 M=world(q);return a.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def count(trunks):
 obj=D.objects;S=D.scenes[Sname];O=D.scenes[Oname]
 originals={}; leaves={}
 def pose_stage(sc,t,items,Y=None):
  g=at(sc,t);V={x:body(obj[x],g)for x in items if not obj[x].evaluated_get(g).hide_render}
  if Y is not None:V['Original leaf lattice']=body(Y,g)
  key=(sc.name,t);originals[key]=V
  if mode=='late'and t>=2973:
   w={}
   # The real readback compares attached animated instances when a season
   # has foliage. A calm bare branch interval need not have leaf-like sway.
   for z in g.object_instances:
    if not z.is_instance or not z.object.name.startswith('Leaf ·'):continue
    k=tuple(z.persistent_id)
    if k[0]%61!=6:continue
    h=z.parent.name if z.parent else ''
    if any(n in h.lower()for n in ('windrow','litter','flight','falling blades')):continue
    w[(h,z.object.name,*k)]=np.array(z.matrix_world,dtype='f')
   leaves[t]=w
 W.scene=S
 a=next(x for x in S.objects if x.name.startswith('Acer | young leaf pairs'));B=a.copy();S.collection.objects.link(B);B.modifiers.remove(B.modifiers[-1])
 if mode=='early':
  for t in (1,16,21,27,38,183,186,193,203,365):pose_stage(S,t,trunks['young'],B)
  for t in (66,101,104,108,132,168):pose_stage(O,t,trunks['origin'])
 else:
  for t in (610,760,1801,2973,2976,2979,3005,3008,3011,3025,3028,3031,3090,3093,3096):
   pose_stage(S,t,trunks['mature'],B)
 return originals,leaves
newstr=track()
assert [list(x)for x in newstr]==R['prior_strips']
D0=json.loads(D.texts['Maple | Finding the Crown · Native growth ledger'].as_string())
orig=json.loads(D.texts['Where the Wing Fell | Native origin ledger'].as_string())
cut()
tall=[]
if mode=='late':
 g=at(D.scenes[Sname],2700)
 available=[x for x in list(D.collections['Source woody axes'].objects)[::9] if not x.evaluated_get(g).hide_render]
 tall=sorted(available,key=lambda o:-float(body(o,g)[:,2].max()))[:25]
names=dict(young=[x['name']for x in D0['branch_rows']],mature=[x.name for x in tall],
           origin=[x['origin']for x in orig['axes']])
X,L0=count(names);print('CLEARING CANDIDATE NATIVE TISSUE',len(X),flush=True)
bpy.ops.wm.open_mainfile(filepath=str(old.resolve()),load_ui=False,use_scripts=False)
W=bpy.context.window
assert track()==newstr
cut()
Y,L1=count(names)
assert X.keys()==Y.keys()
n=0;dmax=0.
for k,d in X.items():
 assert d.keys()==Y[k].keys()
 for x,a in d.items():
  b=Y[k][x];n+=len(a);delta=float(np.linalg.norm(a-b,axis=-1).max())*1000.
  assert delta<.002,(k,x,delta)
  dmax=max(dmax,delta)
lsum=0;maxleaf=0.
assert L0.keys()==L1.keys()
for t,A0 in L0.items():
 B0=L1[t];assert A0.keys()==B0.keys(),t
 for k,m in A0.items():
  q=float(np.max(np.abs(m-B0[k])));assert q<.000002,(t,k,q);lsum+=1;maxleaf=max(maxleaf,q)
outdata['matched_original_leaf_instance_matrices']=lsum;outdata['maximum_original_leaf_matrix_delta']=maxleaf
weather=(('opening',(101,104,108),Oname),)if mode=='early'else(('autumn',(2973,2976,2979),Sname),('winter',(3005,3008,3011),Sname),('spring',(3025,3028,3031),Sname),('summer',(3090,3093,3096),Sname))
for season,dates,scene in weather:
 f=[X[(scene,t)]for t in dates]
 common=sorted(set(f[0]).intersection(*(set(q)for q in f[1:]))-{'Original leaf lattice'})
 movement=max(float(np.linalg.norm(z[id]-f[0][id],axis=-1).max())*1000. for z in f[1:]for id in common)
 if mode=='early':assert movement>.02
 leaves=[]
 if mode=='late':
  for t in dates[1:]:
   l0,l1=L0[dates[0]],L0[t]
   leaves.extend([float(np.max(np.abs(l0[k]-l1[k])))for k in l0.keys()&l1.keys()])
 outdata.setdefault('inherited_wood_movement',{})[season]=dict(native_frames=dates,unchanged_original_actor_count=len(common),
   above_ground_world_motion_mm=movement,mature_leaf_transform_observations=len(leaves),
   actual_leaf_matrix_motion=max(leaves)if leaves else 0.0,
   meaning='Observed inherited movement (or quiet) in a native window. It is not an isolated wind-force measurement.')
 print('CLEARING INHERITED WINDOW',season,len(common),movement,len(leaves),max(leaves)if leaves else 0.,flush=True)
outdata.update(dict(original_tissue_points_compared=n,maximum_changed_original_tissue_mm=dmax,
                    native_tissue_sampled_date_pairs=len(X),unchanged_old_strips=newstr))
out.write_text(json.dumps(outdata,ensure_ascii=False,indent=2))
print('CLEARING EXACT NATIVE TISSUE PASS',mode,n,dmax,flush=True)
