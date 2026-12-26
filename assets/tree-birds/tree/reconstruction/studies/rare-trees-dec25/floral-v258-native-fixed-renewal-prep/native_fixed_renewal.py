"""Future exact additive native V258 real original spring-renewal leaf.
Every old original donor and action retained; copy mesh for analytic
real fixed-seat, tissue opening and per-leaf age field. Native original
positions exact at full maturity, actual source identity unchanged.
This is source-only; no bpy launch or future native claim.
"""
import ast,math,json,hashlib,sys,types
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;JUV=ROOT/'floral-v24-juvenile-persistence';V258=ROOT/'floral-v258-fixed-seat-evergreen-renewal-source'
sys.path.insert(0,str(V258))
from fixed_seat_renewal_leaf import real_prior_leaf_seats,local_progress,dig,leaf_visibility_and_maturity
from animation_plan import scale_rows,renewal_rows,visibility_rows,smooth_rows
from exact_age_shader_source import bind_mesh_age
PINS={'camellia-japonica':'8f7f45c332429acf524a4453e4fbf9bad31766bd7dcc134e5c4fc29329e992ea','rhododendron-arboreum':'c6766c067f2cfe74c9475275af11ad4b84788d62973ecb789d06f700eb765e0a'}
MOD='V258 true attached renewal leaves'
AGE='V258 true local renewal tissue age'
A={'piv':'V258 exact original leaf pivot','X':'V258 old blade x','Y':'V258 old blade y','Z':'V258 old blade z','x':'V258 source local x','y':'V258 source local y','z':'V258 source local z','member':'V258 original true member','id':'V258 original source vertex index','petiole':'V258 actual petiole rings','Lp':'V258 true petiole length','len':'V258 exact blade length','width':'V258 exact blade width','onset':'V258 local onset','finish':'V258 local finish'}
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pure_org():
 # Exact pure source Vec and original organs functions without monkey-
 # patching Blender native mathutils or global imported source. Native
 # float32 old actual mesh independently checked before any derivative.
 p=JUV/'source_only_juvenile_audit.py';need(sha(p)=='661201c7bbeb9ee6983f676d0cedc782ff6f9f408c434883d0277eda956b2c60','pinned source Vec shim changed')
 t=ast.parse(p.read_text());vec=next(x for x in t.body if isinstance(x,ast.ClassDef)and x.name=='Vec');ns={'math':math};exec(compile(ast.fix_missing_locations(ast.Module(body=[vec],type_ignores=[])),str(p),'exec'),ns)
 p=JUV/'organs_traced.py';need(sha(p)=='6d26086c2b5cb15784d08679ed10b87c14a9b49990d759fdb35cab5a14e3a6ff','pinned exact original organ generator differs');t=ast.parse(p.read_text());nv=types.ModuleType('_actual_readonly_v258_exact_pure_original_organ_source');nv.__dict__['Vector']=ns['Vec'];body=[x for x in t.body if not(isinstance(x,ast.ImportFrom)and x.module=='mathutils')];exec(compile(ast.fix_missing_locations(ast.Module(body=body,type_ignores=[])),str(p),'exec'),nv.__dict__);return nv
def mesh_digest(m):return dig([[(float(x),float(y),float(z))for x,y,z in (tuple(p.co)for p in m.vertices)],[(tuple(f.vertices),f.material_index)for f in m.polygons],[x.name for x in m.materials]])
def channel(o,prop,i=0):
 a=o.animation_data.action;f=[v for v in a.fcurves if v.data_path==prop and v.array_index==i];need(len(f)==1,'actual original native track channel missing');return f[0]
def exact_keys(fc,want,mode):
 got=[(int(round(k.co.x)),float(k.co.y))for k in fc.keyframe_points];need(len(got)==len(want)and all(a==b and abs(x-y)<5e-6 for (a,x),(b,y)in zip(got,want))and all(k.interpolation==mode for k in fc.keyframe_points),'exact prior renewal actor native FCurve changed')
def replace_keys(fc,want,o,mode):
 k=fc.keyframe_points
 for q in list(reversed(k)):k.remove(q,fast=True)
 k.add(len(want));k.foreach_set('co',[x for r in want for x in r])
 for q in k:q.interpolation=mode
 fc.update();fc.update_autoflags(o)
def bind_action(o,act,slotid):
 o.animation_data.action=act
 if slotid is not None:
  slots=[s for s in act.slots if s.identifier==slotid];need(len(slots)==1,'exact copied compatible source slot missing');o.animation_data.action_slot=slots[0]
def actual_slot(o):
 s=getattr(o.animation_data,'action_slot',None);return s.identifier if s is not None else None
def new_modifier_channel(o,mod,sid,want):
 prop='modifiers["%s"]["%s"]'%(mod.name,sid);mod[sid]=want[0][1]
 need(o.keyframe_insert(data_path=prop,frame=want[0][0]),'actual native new growth field keyframe creation failed')
 replace_keys(channel(o,prop),want,o,'LINEAR')
def mesh_fields(bpy,old,geo,leaves,variant,rho):
 me=old.copy();me.name=old.name+' | V258 fixed petiole seats';old.use_fake_user=True
 rows={k:[]for k in A}
 for leaf in leaves:
  j=leaf['j'];r=leaf['source_original_actual_leaf_range'];X,Y,Z=leaf['source_actual_basis'];o=leaf['source_true_fixed_petiole_base_m'];Lp=leaf['source_original_actual_petiole_distance_m'];d=(0.,.021,.048)[j]if rho else(0.,.014,.036)[j];d*=.94+.06*math.sin(variant+j);fin=1. if j==2 else .94 if j==0 else .977
  for i in range(r['first_vertex'],r['last_vertex']):
   q=tuple(float(x)-y for x,y in zip(old.vertices[i].co,o))
   row=dict(piv=o,X=X,Y=Y,Z=Z,x=sum(a*b for a,b in zip(q,X)),y=sum(a*b for a,b in zip(q,Y)),z=sum(a*b for a,b in zip(q,Z)),member=j,id=i,petiole=float(i<r['first_vertex']+18),Lp=Lp,len=r['blade_length_m'],width=r['blade_width_m'],onset=d,finish=fin)
   for k in A:rows[k].append(row[k])
 for k,values in rows.items():
  typ='FLOAT_VECTOR' if k in ('piv','X','Y','Z')else'INT' if k in ('id','member')else'FLOAT';attr=me.attributes.new(A[k],typ,'POINT')
  attr.data.foreach_set('vector' if typ=='FLOAT_VECTOR'else'value',[x for v in values for x in v]if typ=='FLOAT_VECTOR'else values)
 me.update();return me

def node_group(bpy,rho):
 group=bpy.data.node_groups.new('V258 exact fixed-source-petiole renewal | '+('Rhodo'if rho else'Cam'),'GeometryNodeTree');group.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');group.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 fields=('Actual old growth fraction','First true leaf age','Second true leaf age','Third true leaf age');sids={}
 for name in fields:
  q=group.interface.new_socket(name=name,in_out='INPUT',socket_type='NodeSocketFloat');q.min_value=0.;q.max_value=1.;q.default_value=0.;sids[name]=q.identifier
 n=group.nodes;l=group.links;inp=n.new('NodeGroupInput');out=n.new('NodeGroupOutput')
 def put(sock,val):
  if isinstance(val,(int,float,tuple,list)):sock.default_value=val
  else:l.new(val,sock)
 def mathn(op,*vals):
  q=n.new('ShaderNodeMath');q.operation=op
  for i,v in enumerate(vals):put(q.inputs[i],v)
  return q.outputs[0]
 def vn(op,a,b=None):
  q=n.new('ShaderNodeVectorMath');q.operation=op;put(q.inputs[0],a)
  if b is not None:put(q.inputs['Scale']if op=='SCALE'else q.inputs[1],b)
  return q.outputs['Vector']
 def add(a,b):return mathn('ADD',a,b)
 def sub(a,b):return mathn('SUBTRACT',a,b)
 def mul(a,b):return mathn('MULTIPLY',a,b)
 def clamp(x):return mathn('MINIMUM',1.,mathn('MAXIMUM',0.,x))
 def smooth(x):return mul(mul(x,x),sub(3.,mul(2.,x)))
 def sw(typ,cond,a,b):
  q=n.new('GeometryNodeSwitch');q.input_type=typ;put(q.inputs['Switch'],cond);put(q.inputs['False'],a);put(q.inputs['True'],b);return q.outputs['Output']
 def attr(k):
  q=n.new('GeometryNodeInputNamedAttribute');q.data_type='FLOAT_VECTOR'if k in ('piv','X','Y','Z')else'INT'if k in ('id','member')else'FLOAT';q.inputs['Name'].default_value=A[k];return q.outputs['Attribute']
 Q={k:attr(k)for k in A};gg=inp.outputs[fields[0]]
 raw=clamp(mathn('DIVIDE',sub(gg,.00001),.99999));local=clamp(mathn('DIVIDE',sub(raw,Q['onset']),sub(Q['finish'],Q['onset'])));t=mathn('MAXIMUM',.00001,local)
 pt=add(.20,mul(.80,mathn('POWER',t,.72)));ps=mathn('MAXIMUM',.16,mathn('POWER',t,.65));ws=mul(t,add(.24,mul(.76,mathn('SQRT',t))));depth=mathn('MAXIMUM',.055,mathn('POWER',t,.63));fold=mul(.84 if rho else .96,sub(1.,smooth(t)))
 v=mul(Q['y'],ws);eps=mathn('MAXIMUM',.000001,mul(mul(Q['width'],ws),.045));u=clamp(mul(mathn('DIVIDE',sub(Q['x'],Q['Lp']),Q['len']),4.5));lift=mul(mul(mathn('TANGENT',fold),smooth(u)),sub(mathn('SQRT',add(mul(v,v),mul(eps,eps))),eps))
 x0=add(mul(Q['Lp'],pt),mul(sub(Q['x'],Q['Lp']),t));z0=add(mul(Q['z'],depth),lift);ispet=mathn('GREATER_THAN',Q['petiole'],.5)
 x=sw('FLOAT',ispet,x0,mul(Q['x'],pt));y=sw('FLOAT',ispet,v,mul(Q['y'],ps));z=sw('FLOAT',ispet,z0,mul(Q['z'],ps))
 pos=vn('ADD',Q['piv'],vn('ADD',vn('SCALE',Q['X'],x),vn('ADD',vn('SCALE',Q['Y'],y),vn('SCALE',Q['Z'],z))))
 # Exactly stored real old native original positions at each individual
 # fully grown leaf endpoint, not accumulated numerical interpolation.
 orig=n.new('GeometryNodeInputPosition').outputs['Position'];p=sw('VECTOR',mathn('GREATER_THAN',local,.9999999),pos,orig)
 setp=n.new('GeometryNodeSetPosition');l.new(inp.outputs['Geometry'],setp.inputs['Geometry']);l.new(p,setp.inputs['Position'])
 m0=mathn('LESS_THAN',Q['member'],.5);m1=mathn('LESS_THAN',Q['member'],1.5);age=sw('FLOAT',m0,sw('FLOAT',m1,inp.outputs[fields[3]],inp.outputs[fields[2]]),inp.outputs[fields[1]])
 store=n.new('GeometryNodeStoreNamedAttribute');store.data_type='FLOAT';store.domain='POINT';store.inputs['Name'].default_value=AGE;l.new(setp.outputs['Geometry'],store.inputs['Geometry']);l.new(age,store.inputs['Value'])
 # Late independent leaves have no visible early surrogate petiole
 # or floating tiny shape. Exactly original complete topology at full.
 delete=n.new('GeometryNodeDeleteGeometry');delete.domain='FACE';delete.mode='ALL';l.new(store.outputs['Geometry'],delete.inputs['Geometry']);l.new(mathn('LESS_THAN',local,.00001),delete.inputs['Selection']);l.new(delete.outputs['Geometry'],out.inputs['Geometry'])
 return group,sids

def make_native_source_renewal(bpy,scene,cfg,axes,sites,slug):
 rho=slug.startswith('rho');pp=V258/('v258-true-fixed-evergreen-renewal-source-proof-'+slug+'.json');need(sha(pp)==PINS[slug],'exact complete fixed source geometry/clock proof missing')
 pr=json.loads(pp.read_text());org=pure_org();target={i:s for i,s in enumerate(sites)if not s.get('juvenile',False)and not s.get('interim',False)and s['phase']<.42};actual={int(o.name.split()[-1]):o for o in scene.objects if o.name.startswith('New flush ')}
 need(set(actual)==set(target)=={x['source_site_id']for x in pr['source_exact_every_real_existing_renewal_site_new_independent_leaf_clock']},'real exact original renewal source actors differ')
 group,sids=node_group(bpy,rho);donors={};old_mesh={};meshes=[];old_acts={};templates={};material_cache={};shader_groups={}
 for v in range(8):
  old=bpy.data.meshes[slug+' | replacement flush %d'%v];old_mesh[v]=old;M={x.name:i for i,x in enumerate(old.materials)};m,g,leaves=real_prior_leaf_seats(org,cfg,v,rho,M);q=pr['source_true_eight_variant_existing_renewal_donor_fixed_seats'][v]
  need(dig([g.v,g.f,g.mi])==q['source_exact_original_renewal_donor_geometry_sha256'] and len(old.vertices)==len(g.v)and len(old.polygons)==len(g.f),'old native original exact renewal mesh geometry source differs')
  err=max(math.dist(tuple(x.co),y)for x,y in zip(old.vertices,g.v));need(err<3e-7 and all(tuple(x.vertices)==f and x.material_index==mi for x,f,mi in zip(old.polygons,g.f,g.mi)),'actual old original native renewal float32 geometry mismatch')
  oldhash=mesh_digest(old);me=mesh_fields(bpy,old,g,leaves,v,rho);need(mesh_digest(me)==oldhash and mesh_digest(old)==oldhash,'new fields changed exact old mature geometry or original materials')
  age=bind_mesh_age(bpy,me,old,q['source_actual_existing_seat_and_physical_growth_proofs'],AGE,material_cache,shader_groups);need(mesh_digest(old)==oldhash and all(tuple(a.co)==tuple(b.co)for a,b in zip(me.vertices,old.vertices)),'actual original old source or new mature endpoint vertex changed');donors[v]=(me,leaves);meshes.append(dict(variant=v,old_geometry_sha256=oldhash,actual_old_native_original_source_float32_error_m=err,new_native_geometry_fields=True,actual_new_age_tissue_complete_shader_bindings=age))
 for i,s in sorted(target.items()):
  o=actual[i];v=s['variant'];me,leaves=donors[v];need(o.data==old_mesh[v] and o.parent==scene.objects['Evergreen leaf cohort %04d'%i].parent and not o.modifiers,'actual source native parent/material/old renewal modifier identity differs')
  w=scale_rows(renewal_rows(s,rho));oldact=o.animation_data.action;slotid=actual_slot(o);oldname=oldact.name
  for k in range(3):exact_keys(channel(o,'scale',k),w,'LINEAR')
  exact_keys(channel(o,'hide_render',0),visibility_rows(w),'CONSTANT')
  if oldname not in old_acts:old_acts[oldname]=dig([[(f.data_path,f.array_index),[(float(k.co.x),float(k.co.y),k.interpolation)for k in f.keyframe_points]]for f in oldact.fcurves]);oldact.use_fake_user=True
  q=[leaf_visibility_and_maturity(s,rho,v,j)for j in leaves];ages=[smooth_rows(x['source_future_material_maturation_factor_track'],step=3)for x in q];token=(oldname,tuple(ages))
  # Reuse exact action templates where actual clocks coincide, rather
  # than one expensive thousands-key action per real owner.
  o.data=me;mod=o.modifiers.new(MOD,'NODES');mod.node_group=group;mod[sids['Actual old growth fraction']]=w[0][1]
  klist=['First true leaf age','Second true leaf age','Third true leaf age']
  for k,z in zip(klist,ages):mod[sids[k]]=z[0][1]
  if token in templates:act,slot=templates[token];bind_action(o,act,slot)
  else:
   act=oldact.copy();act.name='V258 exact fixed-seat real renewal clock %04d'%len(templates);bind_action(o,act,slotid)
   for k in range(3):replace_keys(channel(o,'scale',k),[(1,1.),(720,1.)],o,'LINEAR')
   new_modifier_channel(o,mod,sids['Actual old growth fraction'],w)
   for k,z in zip(klist,ages):new_modifier_channel(o,mod,sids[k],z)
   templates[token]=(o.animation_data.action,actual_slot(o))
  o['v258_existing_source_renewal_site']=i;o['v258_actual_existing_old_action']=oldname;o['v258_exact_source_growth_socket']=sids['Actual old growth fraction'];o['v258_exact_material_age_sockets_json']=json.dumps([sids[k]for k in klist],separators=(',',':'))
 for oldname,d in old_acts.items():
  oldact=bpy.data.actions[oldname];need(dig([[(f.data_path,f.array_index),[(float(k.co.x),float(k.co.y),k.interpolation)for k in f.keyframe_points]]for f in oldact.fcurves])==d,'actual original native shared renewal action was modified')
 result=dict(species=slug,scope='Future native fixed-seat exact original donor geometry, independent source field and complete original young/mature shader age blend. Original material data remains untouched. Independent native evaluated geometry/age and art review still required.',source_exact_v258_proof_sha256=sha(pp),actual_existing_source_renewal_actor_count=len(actual),actual_existing_source_original_leaf_count=len(actual)*3,actual_old_source_action_digests_unchanged=old_acts,actual_old_native_source_mesh_and_new_fields=meshes,actual_native_growth_action_template_count=len(templates),actual_native_geometry_group=group.name,actual_native_maturity_attribute=AGE,actual_existing_old_nonrenewal_actor_mesh_and_animation_untouched=True)
 scene['v258_true_existing_renewal_fixed_seat_source']=True;scene['v258_real_original_renewal_actor_count']=len(actual);scene['v258_exact_native_fixed_renewal_source_contract_sha256']=dig(result);return result
