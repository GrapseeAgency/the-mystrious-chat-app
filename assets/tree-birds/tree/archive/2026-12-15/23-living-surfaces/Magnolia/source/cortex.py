"""Magnolia × soulangeana • Silver Skin
Append a rest-coordinate bark layer and a margin-safe presentation camera
to exact First Wood. No mesh points, keys, real cameras or calendar retimed."""
import bpy,sys,math,json,hashlib,re,numpy as np
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shader import surface
from handoff import palette,seat
D=Path(sys.argv[sys.argv.index('--')+1]).resolve()
D.mkdir(exist_ok=True,parents=True)
base=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
assert base=='040983f04a3ecd8ccc7fbdb573403c2a3648868d41e832914bc5247f161ab707'
mat=surface()
handoff=palette(mat)
coord='FW Cork coordinates';birth='FW Cork born'
def ar(a,k='co',n=3):
 x=np.empty(len(a)*n,dtype='f');a.foreach_get(k,x);return x.reshape(-1,n).astype('d')
def xyz(k):
 return ar(k.data)
def write(m,C,B,W):
 q=m.attributes.new(coord,'FLOAT_VECTOR','POINT')
 q.data.foreach_set('vector',np.ascontiguousarray(C,dtype='f').ravel())
 p=m.attributes.new(birth,'FLOAT','POINT')
 p.data.foreach_set('value',np.ascontiguousarray(B,dtype='f').ravel())
 x=m.attributes.new('FW Mature cortex','FLOAT_VECTOR','POINT')
 x.data.foreach_set('vector',np.ascontiguousarray(W,dtype='f').ravel())
def unit(v):
 return v/np.linalg.norm(v,axis=-1,keepdims=True).clip(min=1e-8)
def rings(P,n):
 # Coordinates form an uncut tube: u/v = radius * cos/sin, w = arc.
 # Point attributes are interpolated by the existing subdivision and follow
 # the inherited silhouette and wind. No new projection each season.
 k=len(P)//n
 assert k>2 and len(P)%n==0,(len(P),n)
 raw=P.reshape(k,n,3)
 C=raw.mean(1);delta=np.diff(C,axis=0)
 arc=np.r_[0.,np.cumsum(np.linalg.norm(delta,axis=1))]
 Q=raw-C[:,None,:]
 T=unit(np.gradient(C,axis=0))
 X=unit(Q[:,0,:]-(Q[:,0,:]*T).sum(1)[:,None]*T)
 Y=unit(np.cross(T,X))
 V=np.stack([np.sum(Q*X[:,None,:],2),np.sum(Q*Y[:,None,:],2),np.repeat(arc[:,None],n,1)],2)
 # Floating-point zero tangent is possible at collapsed closing rings.
 assert np.isfinite(V).all()
 return V.reshape(-1,3),arc,n
def smooth(a,b,x):
 v=np.clip((x-a)/(b-a),0,1);return v*v*(3-2*v)
def bark_slots(o):
 slots=[]
 for i,m in enumerate(o.data.materials):
  if m is None:continue
  if 'bark' not in m.name.casefold():continue
  # Retain untouched asset and editable graph, although inactive in the new view.
  m.use_fake_user=True
  slots.append(i)
 return slots
def keeper(o,slots):
 assert slots,o.name
 for i in slots:o.data.materials[i]=mat
def pin_years(sc,trunk,stem,pre):
 # Point-mesh wood may have arbitrary positions in the underlying cage;
 # retain slots and only apply if a coherent per-arc grid is observed.
 nattr=[];rows=[];seen=set();offsets={}
 for o in sorted(sc.objects,key=lambda v:v.name):
  n=o.name;M=o.data
  if o.type!='MESH' or o.name.startswith(('Axil / ',)):continue
  order=o.get('branch order')
  is_early=n.endswith(('First Wood / Leader','First Wood / Lateral'))
  is_root=n.startswith((stem+'Root flare ',stem+'Root verge '))
  is_spur=n==pre+'Spur wood'
  is_feather=n==pre+'Feather shoots'
  if order is None and not (is_root or is_early or is_spur or is_feather):continue
  slots=bark_slots(o)
  if not slots:
   print('No bark material:',n,[m.name for m in o.data.materials],flush=True)
   continue
  if is_early:continue
  if M.name in seen:continue
  seen.add(M.name)
  if order is not None:
   keys = M.shape_keys.key_blocks
   age=int(o['first sampled age'])
   p=xyz(next(x for x in keys if int(x.name[-2:])>=age))
   born=float(o['first sampled age'])-1.
   # Trunk lower rings carry earlier tissue; each permanent branch starts
   # with its own age, not the date the plant was started.
   if o==trunk:
    born=0.
   width=(28,16,11,8,6)[int(order)]
   C,L,_=rings(p,width)
   W,__,___=rings(xyz(keys[-1]),width)
   assert len(C)==len(M.vertices)
   axis_id=o['V67 ID']
   if o==trunk:
    h=p.reshape(-1,width,3).mean(1)[:,2]
    # The lower, persistent first-year stem is already present in First Wood.
    # Later stations darken gradually along the older trunk. Distal material
    # behaves younger in the illustrative shader; no cambial simulation.
    # Express age relative to the stage at which this station reads as branch.
    span=L[-1];h0=0.035
    B=np.repeat((.36*smooth(h0,.273,h)) +.16*smooth(.25*span,span,L),width)
   else:
    B=np.repeat(born+.38*smooth(.09*L[-1],.93*L[-1],L),width)
   M['Periderm arc m']=float(L[-1])
  elif is_spur or is_feather:
   print('Deferred bare point-wood:',n,len(M.vertices),flush=True)
   continue
  else:
   C=ar(M.vertices);B=np.zeros(len(C));W=C.copy();axis_id=n
  offset=int.from_bytes(hashlib.blake2b(n.removeprefix(stem).encode(),digest_size=4).digest(),'little')
  # Small deterministic, unique translation; avoids a repeated pore pattern
  # on each new lateral. Rest derivatives and morphology do not change.
  O=.053*(np.array([(offset>>(8*i))&255 for i in range(3)])/255.)
  C=C+O
  write(M,C,B,W+O);keeper(o,slots);offsets[axis_id]=O.tolist()
  rows.append(dict(name=n,axis=axis_id,coordinates=len(C),born_min=float(np.min(B)),born_max=float(np.max(B)),min=C.min(0).tolist(),max=C.max(0).tolist(),material_slots=slots))
 assert len(rows)>=1016,(sc.name,len(rows))
 return rows
def wood_prelude(sc,stem,pre,trunk):
 bpy.context.window.scene=sc
 sc.frame_set(1145)
 dg=bpy.context.evaluated_depsgraph_get()
 ret=[]
 for tail,donor in [('Leader',trunk),('Lateral',sc.objects[pre+'Feather shoots'])]:
  o=sc.objects[sc.name[:2]+' / First Wood / '+tail]
  d=donor.evaluated_get(dg).data
  original=ar(o.data.vertices);expected=ar(d.vertices)
  assert len(original)==len(expected)
  attrs=all(x in d.attributes for x in (coord,birth))
  if attrs:
   C=ar(d.attributes[coord].data,'vector');B=ar(d.attributes[birth].data,'value',1).ravel();W=ar(d.attributes['FW Mature cortex'].data,'vector')
  else:
   assert tail=='Lateral', list(d.attributes.keys())
   C,L,n=rings(original,10);B=np.repeat(.35+.36*L/L[-1],10);W=C.copy()
  assert np.max(np.linalg.norm(original-expected,axis=1))<1.e-7
  slots=bark_slots(o);write(o.data,C,B,W)
  if tail=='Leader':keeper(o,slots)
  else:seat(o,o.data.materials[slots[0]],handoff,slots)
  ret.append(dict(name=o.name,points=len(C),donor=donor.name,matched_xyz=max(np.linalg.norm(original-expected,axis=1)),inherited_rest_coordinates=attrs))
 return ret
def profile(sc):
 bpy.context.window.scene=sc
 # A new camera, not a re-key of the proven profile lens. A progressive
 # margin by the final flowering years leaves room for the actual twig tips.
 prior=next(o for o in sc.objects if o.name.startswith('Seedbed • full profile'))
 cam=prior.copy();cam.data=prior.data.copy();cam.name='Grove • full profile';cam.data.name=cam.name
 cam.animation_data_clear();cam.data.animation_data_clear();sc.collection.objects.link(cam)
 cam.rotation_mode='QUATERNION'
 for frame in sorted({*[int(k.co.x)for f in prior.animation_data.action.fcurves for k in f.keyframe_points],8895,9200,9497,9617,9721,9826,9904}):
  sc.frame_set(frame);bpy.context.view_layer.update();M=prior.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.copy()
  cam.location=M.translation;cam.rotation_quaternion=M.to_quaternion()
  u=smooth(8900,9617,frame)
  cam.data.ortho_scale=prior.data.ortho_scale+.72*u
  cam.data.shift_x=prior.data.shift_x+.003*u
  cam.data.shift_y=prior.data.shift_y+.0165*u
  for r,k in ((cam,'location'),(cam,'rotation_quaternion'),(cam.data,'ortho_scale'),(cam.data,'shift_x'),(cam.data,'shift_y')):
   r.keyframe_insert(data_path=k,frame=frame)
 sc.camera=cam
 return cam.name
q={}
for sc in [s for s in bpy.data.scenes if s.name.startswith(('01','04'))]:
 code=sc.name[:2];field=code=='01';prefix='' if field else 'P / ';pre='Field / ' if field else 'Profile / '
 trunk=sc.objects[prefix+'trunk'];q[code]={}
 q[code]['wood']=pin_years(sc,trunk,prefix,pre)
 q[code]['prelude']=wood_prelude(sc,prefix,pre,trunk)
 if not field:q[code]['profile_camera']=profile(sc)
 sc['Silver Skin source']=base
 sc['Silver Skin origin']='GrapseeAgency/the-mystrious-chat-app @ 664a6d7f2d7f5b96e2cc73d10001b92b9695e5f1'
 sc['Edition']='Silver Skin • First Wood continued'
 sc.frame_set(1145 if field else 9721)
tx=bpy.data.texts.new('Silver Skin • read me')
tx.write('Same editable Magnolia First Wood at 664a6d7. World-space silhouette and existing annual anatomy are unchanged. Branch-aligned, seam-free material coordinates and age shading accompany the stock growth and seasonal timeline. Grove is a margin-safe framing option in scene 04; earlier cameras remain. Refer to README.md for proven scope and field references.')
main=next(s for s in bpy.data.scenes if s.name.startswith('01'))
bpy.context.window.scene=main;main.frame_set(9798)
out=D/'Magnolia-Silver-Skin.blend'
assert not out.exists(),out
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
(D/'authoring.json').write_text(json.dumps({'input_sha256':base,'output_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'scenes':q},indent=2,ensure_ascii=False)+'\n')
print('Saved',out.name,out.stat().st_size,[(code,len(v['wood']))for code,v in q.items()],flush=True)
