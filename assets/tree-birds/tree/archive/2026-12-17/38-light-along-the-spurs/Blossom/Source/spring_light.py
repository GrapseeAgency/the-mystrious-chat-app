"""Light Along the Spurs. Only the same mature buds' and corymbs' return opening is varied."""
import bpy, sys, math, hashlib, json, runpy
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import Nodes,attribute

D=bpy.data;S=bpy.context.scene
BASE='cc33c5fe457f1102639bda72dd235e2b9e05622b'
INPUTS={'Yoshino-Under-the-Young-Wood-Studio.blend':'898dcde87ed0479f99faea49fd6fbff6a412f72ca75ac358e78e8c4d98bcc815',
        'Yoshino-Under-the-Young-Wood-Profile.blend':'50e6851b873eeb35fc4ac9b5f21e7ce72f26771b61b3d1b8ae3e98113c2a25a5'}
PARENT='Light Along the Spurs | same return sites'
ATTR='light_along_the_spurs_pocket'
PAIRS=[('03 • Axillary clusters','02 • Imbricate buds'),('Fan | clustered flowers','Fan | dormant buds')]
MAX_SHIFT=.021
START, FULL, END_START, END=1571.,1586.,1601.,1619.
a=sys.argv[sys.argv.index('--')+1:]
mode=a[0]
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def arr(x,k='value',dim=1,dt='f'):
 u=np.empty(len(x)*dim,dtype=dt);x.foreach_get(k,u);return u.reshape(-1,dim)if dim>1 else u
def same_field(m,n,k,dt='f'):
 return np.array_equal(arr(m.attributes[k].data,dt=dt),arr(n.attributes[k].data,dt=dt))
def linked(x):
 assert len(x.links)==1
 return x.links[0].from_socket
source=Path(D.filepath);parent_sha=sha(source)
assert INPUTS[source.name]==parent_sha
original_frame=S.frame_current;original_subframe=S.frame_subframe;original_camera=S.camera
records=[]
for fl,bu in PAIRS:
 A=D.objects[fl].data;B=D.objects[bu].data
 x=arr(A.vertices,'co',3).astype('d');y=arr(B.vertices,'co',3).astype('d')
 # The corresponding original buds and their blossoms use the same native
 # station order. Do not infer matching by appearance or an adjacent twig.
 assert len(A.vertices)==len(B.vertices)
 assert np.max(np.abs(x-y))<.00003,(fl,bu,float(np.max(np.abs(x-y))))
 for k in ('microclimate','salt','first_frame','last_frame'):
  assert same_field(A,B,k),(fl,bu,k)
 assert same_field(A,B,'parent_index','i')
 salt=arr(A.attributes['salt'].data)
 size=arr(A.attributes['size_m'].data).astype('d')
 xx,yy,zz=x.T
 breeze_exposure=.56*np.tanh((.74*xx-.58*yy)/1.40)
 canopy_depth=.17*np.tanh((zz-4.75)/1.5)
 near_patch=.205*np.sin(1.27*xx+.63*yy+.98*zz+.42+.34*np.cos(.8*xx+1.4*yy))
 difference_in_one_corymb=.065*(2*salt-1)
 field=breeze_exposure+canopy_depth+near_patch+difference_in_one_corymb
 if 'flight_socket'in A.attributes:
  kept=arr(A.attributes['flight_socket'].data,dt='i')>0
  assert int(kept.sum())==3
 else:kept=np.zeros(len(A.vertices),dtype=bool)
 records.append(dict(flower=fl,bud=bu,coords=x,shape=field,weights=np.square(size),protected=kept,original_surface_max_delta=float(np.max(np.abs(x-y)))))
center=sum(np.sum(r['shape'][~r['protected']]*r['weights'][~r['protected']])for r in records)/sum(np.sum(r['weights'][~r['protected']])for r in records)
normal=max(np.max(np.abs(r['shape'][~r['protected']]-center))for r in records)
def patch(o,is_bud):
 m=next(m for m in o.modifiers if m.type=='NODES')
 old=m.node_group
 g=old.copy();g.name=PARENT+' | '+o.name
 g['light_along_the_spurs_original']=old.name
 g.description='One measured opening variation on the same returning-spring sites. Original growth, timing, fruit, petals and detailed Fan release preserved.'
 m.node_group=g
 K=Nodes(g);V=g.nodes
 f=V['Scene Time'].outputs['Frame']
 old_phase=V['Math.001'].outputs[0]
 common=('Map Range.001','Map Range.002')if is_bud else ('Map Range.001',)
 for n in common:assert linked(V[n].inputs['Value'])==old_phase
 if not is_bud:
  assert linked(V['Map Range.002'].inputs['Value'])==old_phase
  assert linked(V['Map Range.003'].inputs['Value'])==old_phase
  assert linked(V['Map Range.004'].inputs['Value'])==old_phase
 seed=K.attr(ATTR,'Same original paired blossom/bud station',920,-1350)
 entering=K.map(f,START,FULL,0.,1.,'The same established return begins unaltered',650,-1990)
 leaving=K.map(f,END_START,END,1.,0.,'Protect full bloom, petal fall and summer',650,-2270)
 affected=K.math('MULTIPLY',entering,leaving,'A small envelope within the same season clock',925,-1910)
 amount=K.math('MULTIPLY',seed,MAX_SHIFT,'At most 5.04 native calendar frames of local difference',1150,-1550)
 amount=K.math('MULTIPLY',amount,affected,'No new sites or repeat-season global retime',1370,-1760)
 shift=K.math('ADD',old_phase,amount,'The same bud opens into its own corymb',1570,-1530)
 for n in common:K.feed(shift,V[n].inputs['Value'])
 return [o.name,old.name,g.name]
output=[]
site_notes=[]
for r in records:
 p=np.asarray((r['shape']-center)/normal,'f');p[r['protected']]=0.
 for n,is_bud in ((r['flower'],False),(r['bud'],True)):
  o=D.objects[n]
  attribute(o.data,ATTR,p)
  output.append(patch(o,is_bud))
 def samples(side):
  mask=(p>.60)if side=='warm' else (p<-.60)
  xs=r['coords'][mask]
  ixs=np.flatnonzero(mask)
  nearest=[]
  # Sample actual responsive stations rather than choosing an empty lens pocket.
  j=np.argpartition(np.abs(p[mask]),-min(12,len(ixs)))[-min(12,len(ixs)):]
  for i in ixs[j]:
   nearest.append(dict(id=int(i),co=r['coords'][i].tolist(),relative=float(p[i])))
  return dict(count=len(ixs),extreme_sites=nearest)
 site_notes.append(dict(flower=r['flower'],buds=r['bud'],sites=len(p),protected_flight_ids=np.flatnonzero(r['protected']).tolist(),
     min=float(np.min(p)),maximum=float(np.max(p)),original_paired_point_delta_m=r['original_surface_max_delta'],
     warm=samples('warm'),cool=samples('cool')))
S.frame_set(original_frame,subframe=original_subframe);S.camera=original_camera;bpy.context.view_layer.update()
receipt=dict(name='Yoshino · Light Along the Spurs',base_commit=BASE,input_sha256=parent_sha,body=source.name,
             the_same_4_original_banks=output,chosen_site_summary=site_notes,gate_frames=[START,FULL,END_START,END],
             authored_maximum_phase_offsets=MAX_SHIFT,original_other_layers_unchanged=['wood','seedling','first mature spring','fruit','detailed 3-corymb flight','petal banks','summer leaves','autumn litter','native cameras'],
             scope='Art-directed relative opening along real matched branch sites; not temperatures or field rates.')
if mode=='save':
 f,r=Path(a[1]),Path(a[2]);assert not f.exists()and not r.exists()
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(f.resolve()),compress=True,check_existing=False)
 receipt.update(output_name=f.name,output_bytes=f.stat().st_size,output_sha256=sha(f))
 r.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
 print('LIGHT ALONG THE SPURS SAVED',f.name,flush=True)
elif mode=='survey':
 dest=Path(a[1]);dest.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
 p=Path(__file__).with_name('survey.py')
 sys.argv=[str(p),'--',*a[2:]]
 runpy.run_path(str(p),run_name='__main__')
elif mode=='review':
 p=Path(__file__).with_name('capture.py')
 sys.argv=[str(p),'--',a[1],'trial',*a[2:]]
 runpy.run_path(str(p),run_name='__main__')
else:
 assert mode=='probe'
 dest=Path(a[1]);dest.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
 print('LIGHT ALONG THE SPURS DRAFT IN MEMORY',flush=True)
