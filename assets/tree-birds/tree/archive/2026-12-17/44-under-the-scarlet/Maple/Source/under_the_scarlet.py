"""Add a shelter-linked delay to the existing, living Japanese maple autumn pigment route."""
from pathlib import Path
import bpy,sys,json,hashlib,math,collections,numpy as np
from mathutils import Quaternion,Vector
sys.dont_write_bytecode=True
D=bpy.data; BASE='1f5be5c356d74f451015cd70989f145d77b9161ab8c043fc9020de8841458f78'
BASE_GIT='db05eae963f6b422f6d056558f9eac6d4745285a'
MAIN='fadde8e7721ccdb5539ad62667614dfafbe3fe0c'
SCENE='Maple | Between the Lobes'
NS='Maple | Under the Scarlet · '
DATA_ATTR='maple_autumn_optical_shelter'
HISTORIC_MAT='Lamina | two surfaces; mottled pigment and translucent edges'
MAT='Maple | At the Leaf Seat · Lamina at the vascular fan'
PALETTE='07 | Inherited leaf palette · hidden in scene'
DRY='Windrows | a winter on the lawn'
LAMP='October | clearing light'
SOURCE_NODE='Crown | branch by branch'
TARGET_NODE='Math.009'
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def H(vals):return hashlib.sha256(np.asarray(vals,dtype='<f4').tobytes()).hexdigest()
def clamp(x):return np.clip(x,0.,1.)
def ease(x):t=clamp(x);return t*t*(3-2*t)
def array(m,n):
 a=m.attributes[n].data;p=np.empty(len(a),'f');a.foreach_get('value',p);return p
def graph_edges(nt):
 return sorted((x.from_node.name,x.from_socket.identifier,x.to_node.name,x.to_socket.identifier)for x in nt.links)
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
def directional_rank(P,active,dir0,width):
 u=np.cross(dir0,np.array((0.,0.,1.)));u/=np.linalg.norm(u)
 v=np.cross(dir0,u);xy=np.column_stack((P[active]@u,P[active]@v));dep=P[active]@dir0
 values=np.zeros(len(active),'d')
 for shift in ((.0,.0),(.43,.57)):
  cells=np.floor(xy/width+shift).astype('i4');bins=collections.defaultdict(list)
  for i,k in enumerate(cells):bins[tuple(k)].append(i)
  depth={k:np.sort(dep[vs])for k,vs in bins.items()}
  for k,vs in bins.items():
   hi=dep[vs]+.085
   for a,b,w in ((0,0,1.),(-1,0,.32),(1,0,.32),(0,-1,.32),(0,1,.32),(-1,-1,.14),(-1,1,.14),(1,-1,.14),(1,1,.14)):
    p=depth.get((k[0]+a,k[1]+b))
    if p is not None:values[vs]+=w*(len(p)-np.searchsorted(p,hi,side='left'))
 return values*.5
def shelter(S,register):
 pc=[];start=[];end=[];slices=[];offset=0;owners=set()
 light=S.objects[LAMP];A=light.animation_data.action;C=[A.fcurves.find('rotation_quaternion',index=i)for i in range(4)]
 assert all(C);q=Quaternion([f.evaluate(2972)for f in C]).normalized();towards=np.array(q@Vector((0.,0.,1.)),dtype='d');assert towards[2]>.31
 for j in register['actors']:
  o=S.objects[j['actor']];m=o.data;N=len(m.vertices);p=np.empty(N*3,'f');m.vertices.foreach_get('co',p)
  W=np.asarray(o.matrix_world,dtype='d');p=p.reshape(-1,3).astype('d')@W[:3,:3].T+W[:3,3]
  first=array(m,'first_flush')+1800.;last=array(m,'last_flush')+1800.
  assert np.isfinite(p).all()and len(first)==len(last)==N==j['stations'] and DATA_ATTR not in m.attributes and m not in owners
  assert 0.<np.ptp(p[:,2])<8. and np.abs(p).max()<12.
  owners.add(m);slices.append((o,offset,offset+N));offset+=N;pc.append(p);start.append(first);end.append(last)
 p=np.concatenate(pc);a=np.concatenate(start);b=np.concatenate(end);assert len(p)==49633
 allshade=np.zeros(len(p),'d');weight=np.zeros(len(p),'d');observations=[]
 for f in range(92,3121,180):
  ids=np.flatnonzero((a<=f-.1)&(b>f-.1)&(p[:,2]>.09))
  if len(ids)<12:continue
  z=p[ids,2];width=float(np.clip((np.percentile(z,95)-np.percentile(z,8))*.081,.11,.242))
  oc=directional_rank(p,ids,towards,width)
  # An approximate sky-screen density, not a radiative transfer model.
  # Continuous distance weights are averaged over two shifted spatial grids.
  density_scale=max(3.4,float(np.percentile(oc,70))*.93)
  v=ease(oc/density_scale)*(.76+.24*(1.-np.exp(-oc/11.)))
  allshade[ids]+=v;weight[ids]+=1
  observations.append(dict(source_autumn_frame=f,recorded_station_candidates=len(ids),projected_bin_width_m=width,overlying_proxy_p=[float(x)for x in np.percentile(oc,[0,20,50,80,100])]))
 shade=np.divide(allshade,weight,out=np.zeros_like(allshade),where=weight>0)
 values=(.17+.83*shade).astype('f');out=[]
 for o,b,e in slices:
  m=o.data;p=values[b:e];q=m.attributes.new(DATA_ATTR,'FLOAT','POINT');q.data.foreach_set('value',p);m.update()
  out.append(dict(actor=o.name,mesh=m.name,stations=len(p),attribute_sha256=H(p),range=[float(p.min()),float(p.max())],
        shelter_p=[float(v)for v in np.percentile(shade[b:e],[0,25,50,75,95,100])]))
 assert len(out)==12 and np.percentile(shade,72)>.27 and np.percentile(shade,12)<.28
 return dict(actors=out,point_count=len(shade),same_existing_sun_ray_world=towards.tolist(),
      estimated_reference_seasons=observations,shade_percentiles=[float(x)for x in np.percentile(shade,[0,10,25,50,75,90,100])])
def shader(amp):
 m=D.materials[MAT];g=m.node_tree;N=g.nodes;old=graph_edges(g);old_clock=[(f.data_path,[tuple(p.co)for p in f.keyframe_points])for f in g.animation_data.action.fcurves]
 target=N[TARGET_NODE].inputs[0];origin=target.links[0].from_socket;assert origin.node.name==SOURCE_NODE and len(target.links)==1,(origin.node.name,origin.identifier)
 def node(typ,label,x,y):
  n=N.new(typ);n.name=n.label=NS+label;n.location=(x,y);return n
 def put(n,i,x):
  if isinstance(x,(int,float)):n.inputs[i].default_value=x
  else:g.links.new(x,n.inputs[i])
 def math(op,label,x,y,a,b=None):
  n=node('ShaderNodeMath',label,x,y);n.operation=op;put(n,0,a)
  if b is not None:put(n,1,b)
  return n.outputs[0]
 def span(label,x,y,v,a,b,c,d):
  n=node('ShaderNodeMapRange',label,x,y);n.clamp=True;n.interpolation_type='SMOOTHERSTEP'
  for j,k in enumerate((v,a,b,c,d)):put(n,j,k)
  return n.outputs[0]
 u=node('ShaderNodeAttribute','Shelter stays with its original leaf seat',-2140,-15620);u.attribute_type='INSTANCER';u.attribute_name=DATA_ATTR
 same=span('Open edges keep the original colour',-1900,-15620,u.outputs['Fac'],.18,1.,0.,1.)
 amt=math('POWER','No uniform brown wash',-1670,-15620,same,1.32)
 v=span('After the existing autumn begins',-2140,-15920,N['Autumn · pigment spread'].outputs[0],-.34,.17,0.,1.)
 end=span('Exact bypass once the old dry-down is established',-2140,-16220,N['Drying in winter'].outputs[0],.47,.87,1.,0.)
 season=math('MULTIPLY','Only while the canopy is turning',-1900,-15920,v,end)
 slow=math('MULTIPLY','Interior shelter delays existing red',-1450,-15620,amt,season)
 loss=math('MULTIPLY','The original olive and amber persist locally',-1230,-15620,slow,-abs(float(amp)))
 n=math('ADD','Original pigment plus sheltered lag',-1010,-15620,origin,loss)
 g.links.new(n,target)
 assert len(graph_edges(g))==len(old)+11 and digest(old_clock)==digest([(f.data_path,[tuple(p.co)for p in f.keyframe_points])for f in g.animation_data.action.fcurves]),'Original action must remain exact'
 return dict(living_material=MAT,litter_material_untouched=DRY,existing_source=[origin.node.name,origin.identifier],target=[target.node.name,target.identifier],
     original_edges_sha256=digest(old),original_clock_sha256=digest(old_clock),added_own_nodes=[x.name for x in N if x.name.startswith(NS)],amplitude=amp)
def live_slots():
 p=D.collections[PALETTE];palette=sorted((o for o in p.objects if o.type=='MESH'),key=lambda z:z.name)
 g=D.node_groups['Maple | At the Leaf Seat · One continuous petiole']
 n=g.nodes['Soften the start of the original rays']
 assert n.bl_idname=='GeometryNodeReplaceMaterial'
 assert n.inputs['Old'].default_value==D.materials[HISTORIC_MAT] and n.inputs['New'].default_value==D.materials[MAT]
 source=n.inputs['Geometry'].links[0].from_node.name;assert source=='Retain blade and hairs without the old petiole'
 assert len(palette)==19;out=[]
 for o in palette:
  m=[q for q in o.modifiers if q.type=='NODES' and q.node_group==g];assert len(m)==1 and m[0].show_render
  raw=[i for i,q in enumerate(o.data.materials)if q and q.name==HISTORIC_MAT];assert len(raw)==1
  out.append(dict(prototype=o.name,source_slot=raw[0],preserved_modifier=m[0].name,preserved_geometry_group=g.name,
      preserved_replace_node=n.name,geometry_input=source,actual_evaluated_lamina_material=MAT,unmodified_datablock_fallback=HISTORIC_MAT))
 return out
def edit(survey,amp):
 assert sha(D.filepath)==BASE
 R=json.loads(Path(survey).read_text());assert R['parent_sha256']==BASE and HISTORIC_MAT in R['materials']; binding=live_slots()
 S=D.scenes[SCENE];register=json.loads(D.texts['Maple | Staying with the Moss · Edit ledger'].as_string())
 d=shelter(S,register);w=shader(amp)
 print('NATIVE SHELTER',d['point_count'],d['shade_percentiles'],flush=True)
 return dict(parent_commit=MAIN,parent_sha256=BASE,parent_git_blob=BASE_GIT,survey_sha256=sha(survey),stateless_original_attributes=d,shader=w,native_original_leaf_slot_binding=binding,
  scope='A fixed autumn shading proxy derived from original blade stations and lighting direction. A single additive, gated remap of the live lamina pigment input; all meshes, point positions, original shader actions, leaf opening/release clocks, wood, wind, buds/flowers and litter remain as authored. The measured plant studies do not calibrate this illustration.')
if __name__=='__main__':
 survey,target,receipt=map(Path,sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+4]);amp=float(sys.argv[-1])
 assert not target.exists()and not receipt.exists();a=edit(survey,amp)
 D.texts.new(NS+'Native pigment supplement').from_string(json.dumps(a,indent=2,ensure_ascii=False))
 D.texts.new(NS+'Reproducible author source').from_string(Path(__file__).read_text())
 bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
 bpy.ops.wm.save_as_mainfile(filepath=str(target.resolve()),compress=True)
 with receipt.open('x')as f:json.dump(a,f,indent=2,ensure_ascii=False);f.write('\n')
 print('MAPLE SHELTER NATIVE SAVED',target.stat().st_size,flush=True)
