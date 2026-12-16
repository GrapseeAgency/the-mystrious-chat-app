"""Directed native proof with unchanged parent optical matrices and old scene dates."""
import bpy,sys,json,hashlib,os,numpy as np
from pathlib import Path
from mathutils import Matrix
A=sys.argv[sys.argv.index('--')+1:]
D,E,C=map(Path,A[:3]);MODE=A[3]
D.mkdir(parents=True,exist_ok=True)
H=json.loads((E/'spring-span-authoring.json').read_text())
def sha(p):
 with open(p,'rb')as x:return hashlib.file_digest(x,'sha256').hexdigest()
s0=sha(bpy.data.filepath);assert s0 in (H['parent_SHA256'],H['master_SHA256'])
registry={}
accepted=C/'accepted-optics.json'
optical={};preferred=set()
if accepted.exists():preferred=set(json.loads(accepted.read_text())['keys'])
testing=os.environ.get('SPRING_USE_CLEAR')=='1'
for tag in ('01','04'):
 o=C/f'clear-optics-{tag}.json'
 if o.exists():
  x=json.loads(o.read_text());assert x['parent']==H['parent_SHA256']
  for k,r in x['views'].items():
   if testing or k in preferred:optical[k]=r
date={};mid={}
for k in ('01','04'):
 a=json.loads((C/f'old-leaf-register-{k}.json').read_text());assert a['parent']==H['parent_SHA256']
 registry[k]=[r for r in a['entries'].values()]
 for q in registry[k]:
  for n,p in q['photos'].items():
   date[n]=(k,p['actual_frame'],None,dict(p,**optical[n]) if n in optical else p)
   mid[n]={'emitter':q['emitter'],'point':q['index'],'registered_axis':q['axis'],'old_leaf_onset_frame':q['start_frame'],'age':p['actual_frame']-q['start_frame']}
F=date['Mature-Settling'][1]
S={
 'First-Shoot':('01',978,'First Wood •',None),
 'First-Leaf':('01',1014,'First Wood •',None),
 'First-Rest':('01',1144,'First Wood •',None),
 'Second-Growth':('01',1326,'Years •',None),
 'Early-Crown':('01',3516,'Years •',None),
 'Middle-Crown':('01',6436,'Years •',None),
 'Crown-Bloom':('01',9617,'Years •',None),
 'Crown-Opening':('01',F,'Years •',None),
 'Crown-Summer':('01',9721,'Years •',None),
 'Crown-Autumn':('01',9826,'Years •',None),
 'Crown-Winter':('01',9904,'Years •',None),
 'Phone-First':('04',1058,'Seedbed •',None),
 'Phone-Form':('04',1326,'Seedbed •',None),
 'Phone-Blossom':('04',9617,'Grove • full profile',None),
 'Phone-Opening':('04',F,'Grove • full profile',None),
 'Phone-Autumn':('04',9826,'Grove • full profile',None),
 'Phone-Winter':('04',9904,'Grove • full profile',None),
}
date.update(S)
def pic(k):
 tag,f,old,c=date[k];sc=next(s for s in bpy.data.scenes if s.name.startswith(tag));bpy.context.window.scene=sc
 sc.frame_set(f);bpy.context.view_layer.update()
 if c:
  d=bpy.data.cameras.new('Spring Span parent optical witness '+k);d.lens=c['lens']
  d.sensor_fit='HORIZONTAL';d.sensor_width=36.
  d.clip_start=.00045;d.clip_end=200.
  d.dof.use_dof=True;d.dof.focus_distance=c['focus'];d.dof.aperture_fstop=21.
  cam=bpy.data.objects.new(d.name,d);sc.collection.objects.link(cam);cam.matrix_world=Matrix(c['view_matrix'])
 else:
  cam=next(o for o in sc.objects if o.type=='CAMERA'and o.name.startswith(old))
 sc.camera=cam
 sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.denoiser='OPENIMAGEDENOISE';cy.use_denoising=True
 cy.seed=170;cy.use_animated_seed=False;cy.adaptive_threshold=.048;cy.adaptive_min_samples=6
 mob=k.startswith('Phone-')
 W,H=(752,1482)if mob else ((432,432)if MODE=='motion'else(572,572))
 cy.samples=19 if mob else (15 if MODE=='motion'else 24)
 if MODE=='trial':W,H=(288,566)if mob else (352,352);cy.samples=9
 R=sc.render;R.image_settings.file_format='PNG';R.image_settings.color_depth='8';R.image_settings.color_mode='RGBA'if mob else'RGB'
 R.resolution_x=W;R.resolution_y=H;R.resolution_percentage=100;R.film_transparent=mob
 R.use_stamp=False;R.use_stamp_filename=False;R.use_persistent_data=False
 p=D/(k+'.png');R.filepath=str(p)
 bpy.context.view_layer.update();v=cam.evaluated_get(bpy.context.evaluated_depsgraph_get())
 M=np.asarray(v.matrix_world);assert np.isfinite(M).all()
 meta=dict(input_SHA256=s0,key=k,frame=f,scene=sc.name,camera=v.name,matrix=M.tolist(),projection=v.data.type,lens=v.data.lens,ortho=v.data.ortho_scale,
    shift=[v.data.shift_x,v.data.shift_y],focus=v.data.dof.focus_distance,aperture_fstop=v.data.dof.aperture_fstop,dimensions=[W,H],
    samples=cy.samples,transparent=mob,seed=cy.seed,stock_register=mid.get(k),scope_of_optical_fit=c.get('optic_method') if c else None)
 print('Spring Span photo',k,f,tag,flush=True);bpy.ops.render.render(write_still=True)
 meta['PNG_SHA256']=sha(p)
 (D/(k+'.json')).write_text(json.dumps(meta,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
for k in A[4:]:
 if not ((D/(k+'.png')).exists() and (D/(k+'.json')).exists()):pic(k)
