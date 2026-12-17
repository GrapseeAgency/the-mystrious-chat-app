"""Ease four existing fast juvenile framework internodes into the time already available before their dependents."""
from pathlib import Path
import bpy,sys,json,hashlib,math,numpy as np
D=bpy.data;sys.dont_write_bytecode=True
BASE='92a269d50c96621facfee3eddddbde783f0dd68fd03c5ec48f97768a24c45a57'
BASE_BLOB='c1207e91b44fd0d2ecbc61c943debf754266b1bc'
PARENT='3a8b4d0f507aa813e59c6046794786f4f77bb4b6'
NS='Maple | In Its Own Time · '
IDS=('c3a9bde098cd215821ce1a18','98d12ff50aff5751e80ef0ab','6b262d6c5a5a8622c11df9a8','9c11137ebaad6aa9ca8058f7')
PROTECTED=(1,124,203,540,650,720,760,900,1080,1260,1440,1620,1801,2450,2578,2698,2758,2824,2826,2846,2858,2868,2897,2938,2958,2972,2996,3004,3008,3026,3033,3039,3064,3098,3120)
# The early f900 framing guide is an original key pose/view; an earlier finish
# for the f895 internode leaves that accepted visible pose exactly alone.
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def frozen(a):
 return [(f.data_path,f.array_index,f.extrapolation,[(list(k.co),list(k.handle_left),list(k.handle_right),k.interpolation,k.easing)for k in f.keyframe_points])for f in a.fcurves if NS not in f.data_path]
def digest(rows):return hashlib.sha256(json.dumps(rows,ensure_ascii=False).encode()).hexdigest()
def coords(v):
 p=np.empty(3*len(v.data),'f');v.data.foreach_get('co',p);return p.reshape(-1,16,3).astype('d')
def ramp(p):
 t=np.clip(p,0.,1.);return t*t*(3-2*t)
def unroll(t,h=.18):
 v=max(0.,min(1.,t))
 if v<=h:
  u=v/h;return h*(u**3-.5*u**4)/(1-h)
 if v>=1-h:return 1-unroll(1-v,h)
 return (v-h*.5)/(1-h)
def visible(o,t):
 a=getattr(getattr(o,'animation_data',None),'action',None);f=a.fcurves.find('hide_render',index=0)if a else None
 return f.evaluate(t)<.5 if f else not o.hide_render
def main(survey,out,rec):
 assert sha(D.filepath)==BASE and not out.exists()and not rec.exists()
 S=D.scenes['Maple | Between the Lobes'];p=json.loads(survey.read_text());assert p['parent_sha256']==BASE and p['wood_axes']==2889
 candidates={x['organ_id']:x for x in p['candidates']};oMap={x.name:x for x in S.objects};W={x['source_organ_id']:x for x in S.objects if x.name.startswith('Wood ') and 'source_organ_id' in x}
 L=json.loads(D.texts['First forks · stem and leaf correspondence.json'].as_string())['pairs'];R=[]
 for k in IDS:
  x=candidates[k];o=W[k];K=o.data.shape_keys;A=K.animation_data.action;before=frozen(A)
  assert K.use_relative and o.data.users==1 and o.name==x['name'] and not any(row[1]==k for row in L)
  assert not any(K0!=K and K0.animation_data and K0.animation_data.action==A for K0 in D.shape_keys)
  expected_length=.075 if k=='6b262d6c5a5a8622c11df9a8' else .0975
  assert not x['static_leaf_pair_stations'] and x['typ']=='framework' and abs(x['length_m']-expected_length)<.00002 and x['duration']<3.5
  f=A.fcurves.find(K.key_blocks['In the bud'].path_from_id('value'))
  y=A.fcurves.find(K.key_blocks['First-year wood'].path_from_id('value'))
  a,b=[float(q.co.x)for q in f.keyframe_points[:2]];assert abs(a-x['birth'])<.001 and abs(b-x['end'])<.001
  assert W[x['source_parent']]['tip_frame']<a and len(f.keyframe_points)==2
  assert abs(f.evaluate(a)-1.)<.00001 and abs(f.evaluate(b))<.00001 and all(abs(f.evaluate(t)+y.evaluate(t)-1.)<.0003 for t in np.linspace(a,b,21))
  limit=min([float(q['born']) for q in x['known_child_axes']]+[t for t in PROTECTED if t>b]+[1749.]);finish=min(b+4.1,limit-.34)
  # The f895 run joins the inherited protection at f900, not after it.
  assert finish>b+1.35 and floor_season(a)==floor_season(finish) and (finish+51)%180<100,(k,a,b,finish)
  owners=[]
  for v in oMap.values():
   if v==o:continue
   route=(','.join(str(v.get(q,''))for q in ('leader_organs','axes'))).split(',')
   if v.get('source_parent_id')==k or k in route:
    owners.append(v)
  assert len(owners)>=2
  for v in owners:
   assert all(not visible(v,t)for t in np.linspace(a,finish,max(27,math.ceil((finish-a)*12)))),(k,v.name,a,finish)
  before_rings=coords(K.key_blocks['In the bud']);out_rings=coords(K.key_blocks['First-year wood']);base=coords(K.reference_key)
  centers=out_rings.mean(1);edge=np.asarray([0.0]+[float(w)for w in np.linalg.norm(np.diff(centers,axis=0),axis=1)]).cumsum();eta=edge/max(float(edge[-1]),1e-8)
  vector=(out_rings.mean(1)-before_rings.mean(1))*ramp(eta/.43)[:,None]
  assert len(base)>=3 and np.all(vector[0]==0.) and abs(float(np.linalg.norm(vector[-1]))-expected_length)<.00021
  key=o.shape_key_add(name=NS+'A softer juvenile extension',from_mix=False);key.slider_min=-1.;key.slider_max=1.
  assert key.relative_key==K.reference_key;key.data.foreach_set('co',(base+vector[:,None]).astype('f').ravel())
  natural_horizon=(finish-a);knots={1.:0.,a-1.:0.,a:0.,finish:0.,finish+.25:0.,3120.:0.}
  ticks=sorted(set([b]+[a+(finish-a)*i/72 for i in range(1,72)]))
  for t in ticks:
   v=unroll((t-a)/natural_horizon)-(1.-float(f.evaluate(t)))
   assert -.78<v<.16,(k,t,v);knots[float(t)]=v
  for t,v in sorted(knots.items()):
   key.value=v;assert key.keyframe_insert('value',frame=t,group=NS+'Between bud and the next branch')
  fc=A.fcurves.find(key.path_from_id('value'));assert fc
  for q in fc.keyframe_points:q.interpolation='LINEAR'
  assert all(fc.evaluate(t)==0. for t in PROTECTED)and frozen(A)==before
  max_old=max(abs(f.evaluate(t+.05)-f.evaluate(t))/.05 for t in np.linspace(a,b-.05,80))
  max_new=max(abs((1-f.evaluate(t+.05)+fc.evaluate(t+.05))-(1-f.evaluate(t)+fc.evaluate(t)))/.05 for t in np.linspace(a,finish-.05,150))
  assert max_new<.82*max_old,(k,max_old,max_new)
  R.append(dict(organ_id=k,actor=o.name,source_parent=x['source_parent'],action=A.name,key=key.name,old_action_sha256=digest(before),birth=a,old_full=b,new_full=finish,
   first_dependent_visible_no_earlier_than_frame=limit,protected_branch_owners=[v.name for v in owners],original_station_rows_during_extension=0,existing_axis_length_mm=float(x['length_m']*1000.),
   old_fractional_peak_per_frame=max_old,new_fractional_peak_per_frame=max_new,extent_under_cage_world_reference=o.matrix_world.translation[:],knots=sorted(knots.items())))
  print('JUVENILE EASE',k,a,b,finish,len(owners),'speed fractions',max_old,max_new,flush=True)
 Q=dict(parent_commit=PARENT,parent_sha256=BASE,parent_git_blob=BASE_BLOB,source_survey_sha256=sha(survey),edited_axes=R,old_signed_frames=PROTECTED,
    author_intent='The same supporting axis no longer jumps into length. Its first ring is anchored; old leaf, bark, fork and camera registrations remain. Only four juvenile axes use the safe time already available before their dependent organs. Existing autumn and mature spring/winter studies remain unchanged.')
 D.texts.new(NS+'Native growth supplement').from_string(json.dumps(Q,indent=2,ensure_ascii=False))
 D.texts.new(NS+'Exact author source').from_string(Path(__file__).read_text())
 bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
 S.frame_set(S.frame_current);bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
 with rec.open('x')as f:json.dump(Q,f,indent=2,ensure_ascii=False);f.write('\n')
 print('JUVENILE CONTINUITY SAVED',out.stat().st_size,flush=True)
def floor_season(t):return math.floor((t+51)/180)
if __name__=='__main__':main(*map(Path,sys.argv[sys.argv.index('--')+1:]))
