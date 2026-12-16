"""Compare reopened original and new actual blade transforms against the original plant's clocks."""
import bpy,sys,json,hashlib,math,numpy as np
from pathlib import Path
argv=sys.argv[sys.argv.index('--')+1:]
D,C=map(Path,argv[:2]);TAG=argv[2]
H=json.loads((D/'spring-span-authoring.json').read_text())
Q=json.loads((C/('old-leaf-register-'+TAG+'.json')).read_text());assert Q['parent']==H['parent_SHA256']
out=D/'proof';out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(Path(__file__).resolve().parent))
from spring_nodes import span_factor
E=['Leaf • living calendar','Field / Soft terminal leaves','Field / Nursery flush']if TAG=='01'else['P / Leaf • living calendar','Profile / Soft terminal leaves','Profile / Nursery flush']
F=set([556,997,1251,1267,1312,1326,3516,6436,9356,9617,9721,9826,9904])
for q in Q['entries'].values():
 f=q['start_frame']
 if f>1300:F.update([f+1,f+6,f+10,f+17,f+23,f+34])
 for k,r in q['photos'].items():
  if not k.startswith('Ease-'):F.add(r['actual_frame'])
F=sorted(F)
def sha(p):
 with open(p,'rb')as z:return hashlib.file_digest(z,'sha256').hexdigest()
def m(o):return next(q for q in o.modifiers if q.type=='NODES'and q.node_group.nodes.get('Rooted to the branch'))
def v(seq,k,w):
 r=np.empty(len(seq)*w,dtype='f');seq.foreach_get(k,r);return r.reshape(-1,w)
def probe(s,o):
 q=o.copy();md=m(q);t=md.node_group.copy();md.node_group=t;s.collection.objects.link(q);q.hide_render=True
 n=t.nodes['Rooted to the branch'];g=t.nodes.new('GeometryNodeStoreNamedAttribute');g.data_type='FLOAT';g.domain='POINT'
 g.inputs['Name'].default_value='Spring Span active original'
 t.links.new(n.inputs['Points'].links[0].from_socket,g.inputs['Geometry'])
 t.links.new(n.inputs['Selection'].links[0].from_socket,g.inputs['Value'])
 t.links.new(g.outputs['Geometry'],next(x for x in t.nodes if x.type=='GROUP_OUTPUT').inputs[0])
 return q
def before():
 s=next(a for a in bpy.data.scenes if a.name.startswith(TAG));bpy.context.window.scene=s
 bodies={k:s.objects[k]for k in E}; probes={k:probe(s,bodies[k])for k in E[:2]}
 start={k:v(bodies[k].data.attributes['start'].data,'value',1)[:,0]for k in E[:2]}
 form={k:v(bodies[k].data.attributes['form'].data,'value',1)[:,0]for k in E[:2]}
 clock={k: next(f for f in m(bodies[k]).node_group.animation_data.action.fcurves
    if f.data_path==m(bodies[k]).node_group.nodes['Season • day of year'].outputs[0].path_from_id('default_value'))for k in E[:2]}
 rows={}
 for f in F:
  s.frame_set(f);bpy.context.view_layer.update();D=bpy.context.evaluated_depsgraph_get()
  own={k:[] for k in E}
  names={k:[]for k in E}
  for it in D.object_instances:
   if it.is_instance and it.parent.name in own and it.object.name.startswith('Blade '):
    key=it.parent.name;own[key].append(np.asarray(it.matrix_world,dtype='f'));names[key].append(it.object.name)
  for k in E:
   V=np.asarray(own[k],dtype='f').reshape(-1,4,4)
   ix=[];mature=np.ones(len(V),'f')
   # The archived first-year switch can hide a mature emitter at object
   # level even though a read-only probe still computes its internal mask.
   if k in probes and len(V):
    e=probes[k].evaluated_get(D);p=e.data
    ix=np.flatnonzero(v(p.attributes['Spring Span active original'].data,'value',1)[:,0]>.5)
    assert len(ix)==len(V),(TAG,f,k,len(ix),len(V))
    if len(ix):
     P=v(p.vertices,'co',3)[ix];Mt=np.asarray(e.matrix_world);W=P@Mt[:3,:3].T+Mt[:3,3]
     assert float(np.max(abs(W-V[:,:3,3])))<4.5e-5,(TAG,f,k)
    if 1145<=f<=9904:
     a=clock[k].evaluate(f)-start[k][ix]
     mature=np.asarray([span_factor(float(x),float(y),float(z)) for x,y,z in zip(form[k][ix],start[k][ix],a)],'f')
   rows[(f,k)]=(V,names[k],mature,ix)
  print('parent',TAG,f,[len(own[k])for k in E],flush=True)
 return rows
path=Path(bpy.data.filepath);M=D/'Magnolia-Spring-Span.blend'
assert sha(path)==H['parent_SHA256'] and sha(M)==H['master_SHA256']
old=before()
bpy.ops.wm.open_mainfile(filepath=str(M),load_ui=False,use_scripts=False)
sc=next(a for a in bpy.data.scenes if a.name.startswith(TAG));bpy.context.window.scene=sc
summ=[]
tally=0;same=0
for f in F:
 sc.frame_set(f);bpy.context.view_layer.update();D0=bpy.context.evaluated_depsgraph_get()
 own={k:[]for k in E};nn={k:[]for k in E}
 for it in D0.object_instances:
  if it.is_instance and it.parent.name in own and it.object.name.startswith('Blade '):
   k=it.parent.name
   own[k].append(np.asarray(it.matrix_world,dtype='f'));nn[k].append(it.object.name)
 for k in E:
  A,N,expected,ix=old[(f,k)]
  B=np.asarray(own[k],dtype='f').reshape(-1,4,4)
  assert A.shape==B.shape and N==nn[k],(TAG,f,k,len(A),len(B),'indices or donor order changed')
  if not len(A):continue
  assert np.array_equal(A[:,:,[0,2,3]],B[:,:,[0,2,3]]),(TAG,f,k,float(np.max(abs(A[:,:,[0,2,3]]-B[:,:,[0,2,3]]))))
  exact=expected==1.
  assert np.array_equal(A[exact],B[exact]),(TAG,f,k,'a finished or out-of-scope leaf moved')
  ratio=np.linalg.norm(B[:,:3,1],axis=1)/np.maximum(1e-12,np.linalg.norm(A[:,:3,1],axis=1))
  test=np.asarray(A[:,0:3,1])*expected[:,None]
  err=float(np.max(abs(test-B[:,:3,1])))
  assert err<7.5e-7,(TAG,f,k,err,float(np.max(abs(ratio-expected))))
  changed=int(np.count_nonzero(np.max(abs(A-B),axis=(1,2))>1e-10));tally+=changed;same+=len(A)-changed
  witness={}
  if len(ix):
   for label,h in Q['entries'].items():
    if h['emitter']==k and h['index'] in ix:
     m0=int(np.where(ix==h['index'])[0][0]);witness[label]=dict(point=h['index'],donor=N[m0],predicted_width=float(expected[m0]),measured_width=float(ratio[m0]),
      attachment=list(map(float,B[m0,:3,3])))
  summ.append(dict(f=f,emitter=k,original_foliage_count=len(A),changed_width_count=changed,unchanged_count=len(A)-changed,
                   expected_width_min=float(np.min(expected)),native_width_min=float(np.min(ratio)),max_y_column_variance=err,
                   frames_with_identity=changed==0,verified_exact_other_columns=True,registered_cinematic_leaves=witness))
 print('new',TAG,f,[(k,len(own[k])) for k in E],flush=True)
assert tally>0 and same>0
info=dict(source_SHA256=H['parent_SHA256'],master_SHA256=H['master_SHA256'],planting=TAG,frames=F,sampled_instances=tally+same,
          width_changed=tally,exact_full_transform=same,records=summ,scope='Same evaluated leaf-emitter instance order, donor and count. Original position, X and Z columns byte equal; young Y matches the original per-leaf clock. Parent anatomy beyond the modeled cases is not claimed.')
(out/('span-'+TAG+'.json')).write_text(json.dumps(info,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
print(TAG,'checked',len(F),tally,same,flush=True)
