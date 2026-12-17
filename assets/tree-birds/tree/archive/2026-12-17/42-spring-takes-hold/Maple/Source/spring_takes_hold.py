"""An additive native supporting-wood response for two leaf-bearing springs of this exact maple."""
from pathlib import Path
import bpy,sys,json,hashlib,math,numpy as np
D=bpy.data;sys.dont_write_bytecode=True
BASE='45bc4934776d60f28b9d35c9a517501a6db7dd6ee047fd58795db29a8d46fdb4'
BASE_GIT='f6d3d652d7a4d6630eb04e17adbb1d1b716f4c1a'
MAIN='cc33c5fe457f1102639bda72dd235e2b9e05622b'
CAGE='Acer | higher resolution sway · leeward shoulder'
NS='Maple | Spring Takes Hold · '
OLD_NS='Maple | Held by the Fork · '
PROTECTED=(1,124,760,2578,2594,2619,2698,2758,2775,2824,2846,2850,2868,2897,2938,2958,2972,2996,3004,3026,3039,3041,3064,3098,3120)
WINDOWS=((2851,2867,1.),(3028,3039,.82))
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def curve(f):
 return (f.data_path,f.array_index,f.extrapolation,tuple((tuple(p.co),tuple(p.handle_left),tuple(p.handle_right),p.interpolation,p.easing)for p in f.keyframe_points))
def signature(A):return hashlib.sha256(json.dumps([curve(f)for f in A.fcurves],ensure_ascii=False).encode()).hexdigest()
def ease(x): t=np.clip(x,0.,1.);return t*t*(3-2*t)
def lobe(t,center,radius):
 return .5+.5*math.cos(math.pi*(t-center)/radius)if abs(t-center)<radius else 0.
def edit(census):
 assert sha(D.filepath)==BASE
 R=json.loads(Path(census).read_text());assert R['parent_sha256']==BASE and R['parent_commit']==MAIN
 for start,end,_ in WINDOWS:
  r=[R['frames'][str(f)]for f in range(start,end+1)]
  assert all(x['attached_leaves']>15000 and not x['detached_or_finishing'] and 0<=x['attached_wing_count']<=90 for x in r), (start,end)
 assert not any(a<f<b for f in PROTECTED for a,b,_ in WINDOWS)
 # The true existing early samaras can be borne on the same moving stalk;
 # the new field must be absent for every released, airborne or landed phase.
 # Read exact native support influence per object (not just the coarse census).
 wings=[]
 for q in D.scenes['Maple | Between the Lobes'].objects:
  if not q.name.startswith('Windborne | ') or not q.animation_data or not q.animation_data.action:continue
  c=q.constraints.get('On the pedicel until release')
  if not c:continue
  a=q.animation_data.action.fcurves
  influence=a.find(c.path_from_id('influence'));shown=a.find('hide_render');scale=a.find('scale',index=0)
  assert c.type=='COPY_LOCATION' and c.target and c.target.name.startswith('Stigma seat ') and influence and shown and scale
  for start,end,_ in WINDOWS:
   for j in range(2*start,2*end+1):
    f=j/2
    if shown.evaluate(f)<.5 and scale.evaluate(f)>.025:assert influence.evaluate(f)>.9999,(q.name,f)
  wings.append(q.name)
 assert len(wings)==90

 o=D.objects[CAGE];K=o.data.shape_keys;A=K.animation_data.action;old={f.data_path:curve(f)for f in A.fcurves}
 assert len(old)==22 and K.use_relative and o.data.users==1 and sum(OLD_NS in k.name for k in K.key_blocks)==3
 assert all(x.shape_keys is None or x.shape_keys==K or not x.shape_keys.animation_data or x.shape_keys.animation_data.action!=A for x in D.lattices)
 B=np.array([tuple(v.co)for v in K.reference_key.data],dtype='d');M=np.array(o.matrix_world,dtype='d');X=B@M[:3,:3].T+M[:3,3]
 # Anchored first metre, stronger lever arm off the outer scaffold, with
 # a low shelf tucked behind the developing spring crown. This stays on the
 # original support, not on a replacement mesh or a root translation.
 reach=np.linalg.norm(X[:,:2],axis=1)
 gate=ease((X[:,2]-1.04)/1.87)*(.40+.60*ease((reach-.26)/1.66))
 modes=(('Living outer bough gives','11 | Breath through the forks',.046,((.86,.44,.34),(-.25,.84,.14))),
    ('A later return in the sheltered sprays','12 | Rebound along the grain',.028,((.69,.56,.34),(-.23,.87,.13))),
    ('Air slips past the leeward edge','19 | Gusts between the branches',.017,((.42,.33,.25),(-.28,.68,.22))))
 output=[]
 for label,donor,limit,field in modes:
  X0=np.array([tuple(v.co)for v in K.key_blocks[donor].data],dtype='d');raw=(X0-B)*gate[:,None];dy=np.linalg.norm(raw@M[:3,:3].T,axis=1).max()
  assert dy>.01 and np.all(raw[X[:,2]<=1.04]==0.)
  v=o.shape_key_add(name=NS+label,from_mix=False);assert v.relative_key==K.reference_key
  v.slider_min=-1.;v.slider_max=1.;v.data.foreach_set('co',(B+limit*raw/dy).astype('f').ravel())
  times={1.:0.,3120.:0.}
  for start,end,m in WINDOWS:
   for q in range(2*start-2,2*end+3):
    t=q/2;ph=(t-start)/(end-start)
    times[t]=m*sum(a*lobe(ph,b,r)for a,b,r in field)if 0<ph<1 else 0.
  for t,value in sorted(times.items()):
   assert abs(value)<1.;v.value=value;assert v.keyframe_insert(data_path='value',frame=t,group=NS+'Brief spring bend')
  q=A.fcurves.find(v.path_from_id('value'))
  for k in q.keyframe_points:k.interpolation='LINEAR'
  assert all(q.evaluate(f)==0. for f in PROTECTED)
  output.append(dict(key=v.name,donor=donor,world_max_field_m=limit,normalized_profile=field,knots=list(times.items())))
 assert {f.data_path:curve(f)for f in A.fcurves if f.data_path in old}==old
 E=dict(parent_sha256=BASE,parent_git_blob=BASE_GIT,parent_commit=MAIN,source_survey_sha256=sha(census),original_support_curve_count=len(old),
   original_support_action_digest=hashlib.sha256(json.dumps(list(old.values()),ensure_ascii=False).encode()).hexdigest(),
   original_winter_modes_unchanged=True,spring_attached_samara_guard_objects=len(wings),cage=CAGE,windows=WINDOWS,protected_frames=PROTECTED,shape_fields=output,
   role='Two brief rooted supporting-wood movements after the earlier short wind tracks stopped; exact living leaf clocks, flower/fruit timing, and both held winter gusts remain. No new geometry, optic, fall trajectory, or planted movement.')
 D.texts.new(NS+'Native spring ledger').from_string(json.dumps(E,indent=2,ensure_ascii=False))
 D.texts.new(NS+'Original authoring source').from_string(Path(__file__).read_text())
 D.texts.new(NS+'Start here').from_string('The same Japanese maple leans just where its outer wood is tender enough to give. Try the two brief passages in late spring. The existing leaves and flowers remain on their own stems. The same slow growth, dormant breeze, fruit clocks and fall continue unhindered. This is an authored study, not measured wind physics or app output.')
 return E
if __name__=='__main__':
 src,out,record=map(Path,sys.argv[sys.argv.index('--')+1:]);assert not out.exists() and not record.exists()
 x=edit(src);S=D.scenes['Maple | Between the Lobes'];S.frame_set(S.frame_current)
 bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
 bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
 record.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
 print('SPRING SUPPORT SAVED',out.stat().st_size,flush=True)
