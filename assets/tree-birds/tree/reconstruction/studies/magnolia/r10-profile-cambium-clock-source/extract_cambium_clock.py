import struct as s,subprocess as sp,re,collections,hashlib
from pathlib import Path
import sys,json,math
from zipfile import ZipFile,ZIP_DEFLATED,ZipInfo
assert len(sys.argv)==4, 'usage: extract_cambium_clock.py PINNED_R10.blend PINNED_F3770.meshzip NEW.zip'
path=Path(sys.argv[1])
assert hashlib.file_digest(path.open('rb'),'sha256').hexdigest()=='9f25761bc645c631be460fcfbd079863273f24b2512f6dea591a36654ef557b7'
p=sp.Popen(['zstd','-dc',str(path)],stdout=sp.PIPE); raw=p.stdout.read(450*1024*1024); assert len(raw)<450*1024*1024 and p.wait()==0 and raw[:12]==b'BLENDER-v403'
B={}; blocks=collections.defaultdict(list);o=12
while o+24<=len(raw):
 c,n,addr,sd,num=s.unpack_from('<4siQii',raw,o);o+=24
 if c==b'ENDB':break
 b=memoryview(raw)[o:o+n];assert n>=0 and len(b)==n;o+=n
 B[addr]=(sd,num,b); blocks[c.rstrip(b'\0')].append((addr,sd,num,b))
d=blocks[b'DNA1'][0][3].tobytes(); assert d.startswith(b'SDNANAME')
o=8
def strs():
 global o
 n=s.unpack_from('<I',d,o)[0];o+=4
 ans=[]
 for _ in range(n):
  e=d.index(0,o);ans.append(d[o:e].decode());o=e+1
 o=(o+3)&-4
 return ans
names=strs();assert d[o:o+4]==b'TYPE';o+=4
typ=strs();assert d[o:o+4]==b'TLEN';o+=4
lens=s.unpack_from('<'+'H'*len(typ),d,o);o=(o+2*len(typ)+3)&-4
assert d[o:o+4]==b'STRC';o+=4; size=s.unpack_from('<I',d,o)[0];o+=4
S=[];fields={}; L={}
for i in range(size):
 t,n=s.unpack_from('<HH',d,o);o+=4; N=typ[t];S.append(N);f={}; off=0
 for _ in range(n):
  ti,na=s.unpack_from('<HH',d,o);o+=4;name=names[na]
  unit=8 if '*' in name else lens[ti]
  for q in re.findall(r'\[(\d+)\]',name):unit*=int(q)
  f[name]=(off,unit,typ[ti]);off+=unit
 assert off==lens[t],(N,off,lens[t])
 fields[N]=f;L[N]=off
def f(n,b,k):
 i,sz,_=fields[n][k];return b[i:i+sz]
def I(n,b,k,v='<i'):return s.unpack(v,f(n,b,k))[0]
def P(n,b,k):return I(n,b,k,'<Q')
def F(n,b,k):return I(n,b,k,'<f')
def T(b):return b.tobytes().split(b'\0')[0].decode('utf-8')
def N(n,b):return T(f('ID',f(n,b,'id'),'name[66]'))[2:]
def walk(v):
 k=s.unpack_from('<Q',v)[0];seen=set()
 while k:
  assert k not in seen;seen.add(k)
  ty,_,b=B[k]; n=S[ty];yield k,n,b;k=P(n,b,'*next') if '*next' in fields[n] else P('ModifierData',f(n,b,'modifier'),'*next')
def ref(p):
 ty,n,b=B[p];return S[ty],n,b
def arr(p,count):
 if not count:return []
 return [ref(q) for q in s.unpack_from('<'+'Q'*count,B[p][2])]
def mods(b):
 out=[]
 for _,n,v in walk(f('Object',b,'modifiers')):
  node=f(n,v,'modifier') if n!='ModifierData' else v
  out.append((n,T(f('ModifierData',node,'name[64]')),I('ModifierData',node,'mode')))
 return out
def driver(b):
 if not P('FCurve',b,'*driver'):return None
 n,_,v=ref(P('FCurve',b,'*driver'));return T(f(n,v,'expression[256]'))
def fc(b):
 n='FCurve';rp=P(n,b,'*rna_path')
 if not rp:return None
 path=T(B[rp][2]);out=[path,I(n,b,'array_index'),I(n,b,'extend','<h')]
 dr=driver(b)
 if dr:return out+['driver',dr]
 q=P(n,b,'*bezt')
 if not q:return out+['no-bezier']
 n2,num,w=ref(q);count=I(n,b,'totvert');assert n2=='BezTriple' and count==num
 out.append([list(s.unpack('<9f',f(n2,w[i*L[n2]:],'vec[3][3]')))[3:5] for i in range(count)])
 return out
def av(n,b):
 a=P(n,b,'*adt')
 if not a:return None
 n,_,v=ref(a);assert n=='AnimData';action=P(n,v,'*action');out={'slot':I(n,v,'slot_handle'),'driver':[fc(x) for _,_,x in walk(f(n,v,'drivers'))],'nla':bool(s.unpack_from('<Q',f(n,v,'nla_tracks'))[0]),'overrides':bool(s.unpack_from('<Q',f(n,v,'overrides'))[0]),'influence':F(n,v,'act_influence')}
 if action:
  an,_,ab=ref(action);out['action']=N(an,ab)
  out['action_fields']={k:I(an,ab,k) for k in ('layer_array_num','slot_array_num','strip_keyframe_data_array_num')}
  out['legacy']=[fc(x) for _,_,x in walk(f(an,ab,'curves'))]
  out['slot_data']=[(w,I(w,vv,'handle'),T(f(w,vv,'name[66]'))) for w,_,vv in arr(P(an,ab,'**slot_array'),I(an,ab,'slot_array_num'))]
  out['structs']=[(w,list(fields[w])) for w,_,vv in arr(P(an,ab,'**strip_keyframe_data_array'),I(an,ab,'strip_keyframe_data_array_num'))]
 return out
# Pinned stage read only: authentic same owner/role reference, not an animation sample.
archive=Path(sys.argv[2])
assert hashlib.file_digest(archive.open('rb'),'sha256').hexdigest()=='4ae3a0f15f1bf8cb93f76e0ce44aa0bb3905ac95624648f4fb4f56a624bac8b0'
with ZipFile(archive) as z:
 stage=json.loads(z.read('stage.json'))
 actor_raw=z.read('actors.ndjson')
 assert hashlib.sha256(actor_raw).hexdigest()==stage['rows']['sha256']
 ar=[json.loads(line) for line in actor_raw.splitlines()]
scene='04 • Anuxeve | Light-trained form'
assert (stage['scene'],stage['frame'],stage['source_sha256'])==(scene,3770,'9f25761bc645c631be460fcfbd079863273f24b2512f6dea591a36654ef557b7')
sc,= [b for _,_,_,b in blocks[b'SC'] if N('Scene',b)==scene]
rr=f('Scene',sc,'r')
assert (I('RenderData',rr,'frs_sec','<h'),F('RenderData',rr,'frs_sec_base'),I('RenderData',rr,'sfra'),I('RenderData',rr,'efra'))==(30,1.,1,9904)
M={}; digest=lambda b:hashlib.sha256(b).hexdigest()
def take(label,raw,size):
 assert label not in M and len(raw)>=size and len(raw)<=size+3
 M[label]=raw[:size].tobytes()
 return {'path':label,'bytes':size,'sha256':digest(M[label])}
def uuid(n,b,k):return f(n,b,k).hex()
def clock(n,b,allowed):
 adt,_,v=ref(P(n,b,'*adt')); assert adt=='AnimData'
 assert not any(f(adt,v,q).tobytes().strip(b'\0') for q in ('drivers','nla_tracks','overrides'))
 assert F(adt,v,'act_influence')==1. and I(adt,v,'slot_handle')==0
 ac,_,a=ref(P(adt,v,'*action')); assert ac=='bAction'
 assert all(I(ac,a,q)==0 for q in ('layer_array_num','slot_array_num','strip_keyframe_data_array_num'))
 curves={}
 for _,fc,b in walk(f(ac,a,'curves')):
  assert fc=='FCurve' and (P(fc,b,'*driver'),P(fc,b,'*fpt'),I(fc,b,'array_index'))==(0,0,0)
  assert not f(fc,b,'modifiers').tobytes().strip(b'\0')
  key=T(B[P(fc,b,'*rna_path')][2]); assert key in allowed and key not in curves
  bt,nk,w=ref(P(fc,b,'*bezt')); assert bt=='BezTriple' and nk==I(fc,b,'totvert')
  rows=[]
  for j in range(nk):
   p=w[j*L[bt]:(j+1)*L[bt]]
   rows.append({'vec3x3_f32le':uuid(bt,p,'vec[3][3]'),'interpolation':I(bt,p,'ipo','<B'),
    'handle_types':[I(bt,p,q,'<B') for q in ('h1','h2')],'easing':I(bt,p,'easing','<B'),'back_amplitude_period_f32le':[uuid(bt,p,q) for q in ('back','amplitude','period')]})
  coords=[s.unpack('<9f',bytes.fromhex(q['vec3x3_f32le']))[3:5] for q in rows]
  assert all(math.isfinite(pt) for row in coords for pt in row) and all(a[0]<b[0] for a,b in zip(coords,coords[1:]))
  curves[key]={'extend':I(fc,b,'extend','<h'),'flag':I(fc,b,'flag','<h'),'auto_smoothing':I(fc,b,'auto_smoothing','<B'),'keys':rows}
 assert set(curves)==set(allowed)
 return {'action':N(ac,a),'curves':curves}
def field(n,m,domain,key,typ):
 cd=f(n,m,domain)
 assert P('CustomData',cd,'*external')==0
 ln,nl,lb=ref(P('CustomData',cd,'*layers'));assert ln=='CustomDataLayer' and nl==I('CustomData',cd,'totlayer')
 items=[lb[i*L[ln]:(i+1)*L[ln]] for i in range(nl)]
 layer,=[b for b in items if T(f(ln,b,'name[68]'))==key]
 assert I(ln,layer,'type')==typ
 return B[P(ln,layer,'*data')][2]
def mods_out(o):
 out=[]
 for _,n,b in walk(f('Object',o,'modifiers')):
  v=f(n,b,'modifier') if n!='ModifierData' else b
  row={'type':n,'name':T(f('ModifierData',v,'name[64]')),'mode':I('ModifierData',v,'mode')}
  if n=='NodesModifierData':
   nd,_,g=ref(P(n,b,'*node_group')); assert nd=='bNodeTree'; row['node_group']=N(nd,g)
  if n=='SubsurfModifierData':
   row['levels']={k:int.from_bytes(f(n,b,k),'little',signed=True) for k in ('levels','renderLevels')}
  out.append(row)
 return out
cfg=[('main-stem','P / trunk','trunk • cambium.001','Key.1058',336,644,310,1288,'P / Magnolia • specimen origin','OBJECT','Imprint | Silver Skin • living bark'),
     ('first-bough','P / trunk-0','trunk-0 • cambium.001','Key.1068',144,272,130,544,'P / trunk','DATA','Silver Skin • living bark')]
records={}
seen=[]
for label,owner,mesh,kid,nv,ne,nf,nc,parent,link,material in cfg:
 o,=[b for _,_,_,b in blocks[b'OB'] if N('Object',b)==owner]
 ptype,_,par=ref(P('Object',o,'*parent'));assert ptype=='Object' and N(ptype,par)==parent
 mp=P('Object',o,'*data'); n,_,m=ref(mp); assert n=='Mesh' and N(n,m)==mesh
 assert tuple(I(n,m,q) for q in ('totvert','totedge','totpoly','totloop'))==(nv,ne,nf,nc)
 assert I(n,m,'totcol','<h')==1 and I('Object',o,'totcol')==1
 mm,_,ma=arr(P(n,m,'**mat'),1)[0];base_mat=N(mm,ma)
 bit=B[P('Object',o,'*matbits')][2][0]; assert bit==int(link=='OBJECT')
 active=P('Object',o,'**mat')
 if bit:
  om,_,ob=arr(active,1)[0]; assert N(om,ob)==material and base_mat=='Silver Skin • living bark'
 else:
  assert P('Object',o,'**mat') and s.unpack_from('<Q',B[active][2])[0]==0 and base_mat==material
 # One saved material slot; absent material_index layer means original implicit all-zero face indices.
 cd=f(n,m,'pdata'); ln,nl,lb=ref(P('CustomData',cd,'*layers'))
 assert all(T(f(ln,lb[i*L[ln]:],'name[68]'))!='material_index' for i in range(nl))
 rows=[a for a in ar if a['object']==[owner,None] and a['source_carrier'] is None]
 at,=rows
 assert at['profile_wood_id']==owner[4:] and at['effective_slots']==[[link,[material,None]]] and at['matrix_world']==stage['trunk_world_matrix']
 keys=take(label+'/saved-mesh-position-f32le',field(n,m,'vdata','position',48),nv*12)
 streams={}
 for name,raw,count in [('edge-vertices-u32le',field(n,m,'edata','.edge_verts',46),2*ne),
  ('polygon-start-u32le',B[P(n,m,'*poly_offset_indices')][2],nf+1),
  ('corner-vertex-u32le',field(n,m,'ldata','.corner_vert',11),nc),
  ('corner-edge-u32le',field(n,m,'ldata','.corner_edge',11),nc)]:
  streams[name]=take(label+'/'+name,raw,count*4)
 offs=s.unpack('<'+'I'*(nf+1),M[label+'/polygon-start-u32le']); assert offs[0]==0 and offs[-1]==nc and all(y-x>=3 for x,y in zip(offs,offs[1:]))
 ev=s.unpack('<'+'I'*(2*ne),M[label+'/edge-vertices-u32le']); cv=s.unpack('<'+'I'*nc,M[label+'/corner-vertex-u32le']); ce=s.unpack('<'+'I'*nc,M[label+'/corner-edge-u32le'])
 assert max(ev+cv)<nv and max(ce)<ne
 for a,b in zip(offs,offs[1:]):
  for j in range(a,b):assert {cv[j],cv[j+1 if j+1<b else a]}==set(ev[2*ce[j]:2*(ce[j]+1)])
 kn,_,kb=ref(P(n,m,'*key'));assert kn=='Key' and N(kn,kb)==kid and P(kn,kb,'*from')==mp and I(kn,kb,'type','<B')==0 and I(kn,kb,'elemsize')==12
 stored=[]; coords=bytearray()
 for i,(ka,kt,v) in enumerate(walk(f(kn,kb,'block'))):
  sample=B[P(kt,v,'*data')][2]
  assert len(sample)==nv*12 and I(kt,v,'totelem')==nv and I(kt,v,'uid')==i+1 and T(f(kt,v,'name[64]'))==f'Year {i+2:02d}'
  assert I(kt,v,'type','<h')==0 and not T(f(kt,v,'vgroup[64]'))
  if not i:assert P(kn,kb,'*refkey')==ka
  if not i:assert M[label+'/saved-mesh-position-f32le']!=sample.tobytes(), 'distinct original saved mesh and reference-key streams expected'
  stored.append({'name':T(f(kt,v,'name[64]')),'position_f32le':uuid(kt,v,'pos'),'interpolation_code':I(kt,v,'type','<h'),'uid':i+1,'offset':len(coords),'sha256':digest(sample)})
  coords.extend(sample)
 assert len(stored)==I(kn,kb,'totkey')==24
 pts=s.unpack('<'+'f'*(len(coords)//4),coords);assert all(math.isfinite(x) for x in pts)
 ac=clock(kn,kb,('eval_time',));c=ac['curves']['eval_time'];assert len(c['keys'])==72 and all(q['interpolation']==2 for q in c['keys'])
 curve_t={s.unpack('<9f',bytes.fromhex(q['vec3x3_f32le']))[3]:s.unpack('<9f',bytes.fromhex(q['vec3x3_f32le']))[4] for q in c['keys']}
 assert [curve_t[x] for x in (1144.,1145.,3430.,3516.)]==[230.,0.,50.,60.000003814697266]
 assert stored[5]['sha256']!=stored[6]['sha256']
 seen.append(c)
 records[label]={'owner':owner,'parent':parent,'mesh':mesh,'key':kid,'counts':{'vertices':nv,'edges':ne,'polygons':nf,'corners':nc},'key_mode':'absolute','stored_key_blocks':stored,
  'saved_mesh_position':keys,'absolute_key_xyz':take(label+'/absolute-keys-f32le',memoryview(coords),len(coords)),'topology':streams,
  'face_roles':{'all_polygon_slot':0,'material_index_layer':'absent implicit zero','mesh_slot_0':base_mat,'effective_slot_0':material,'link':link},
  'saved_object_fields_native_f32le':{q:uuid('Object',o,q) for q in ('loc[3]','size[3]','rot[3]','quat[4]','parentinv[4][4]')},
  'exact_f3770_reference_world_row_major':at['matrix_world'],'profile_wood_id':at['profile_wood_id'],'continuous_clock':ac,'visibility_clock':clock('Object',o,('hide_viewport','hide_render')),'operative_stack':mods_out(o)}
assert seen[0]==seen[1]
assert records['main-stem']['visibility_clock']==records['first-bough']['visibility_clock']
out=Path(sys.argv[3]);assert not out.exists()
doc={'schema':'magnolia-r10-profile-two-owner-absolute-cambium-source-v1','scene':scene,'clock':{'fps':30,'fps_base':1,'first_frame':1,'last_frame':9904},
 'archive_binding':{'master_sha256':stage['source_sha256'],'f3770_meshzip_sha256':'4ae3a0f15f1bf8cb93f76e0ce44aa0bb3905ac95624648f4fb4f56a624bac8b0','f3770_actor_rows_sha256':stage['rows']['sha256']},
 'coordinates':stage['coordinates'],'owners':records,'scope':'Saved absolute key input, topology, two authored clocks and effective material role IDs only. No evaluated stack, normals, live contact, render/pigment, mobile, or whole-tree continuity.'}
with ZipFile(out,'x',compression=ZIP_DEFLATED,compresslevel=9) as z:
 for q,v in sorted({'channel.json':(json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode(),**M}.items()):
  z.writestr(ZipInfo(q,date_time=(1980,1,1,0,0,0)),v,compress_type=ZIP_DEFLATED,compresslevel=9)
with ZipFile(out) as z: assert z.testzip() is None and all(z.read(k)==v for k,v in M.items())
print(out.stat().st_size,digest(out.read_bytes()))
