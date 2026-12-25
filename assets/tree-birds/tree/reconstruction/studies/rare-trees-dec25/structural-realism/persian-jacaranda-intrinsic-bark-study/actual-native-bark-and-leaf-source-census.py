from pathlib import Path
import ast,hashlib,json,struct,math,re,sys,resource,collections
import zstandard as z
import numpy as np
resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3))
base=Path(sys.argv[1]);slug=sys.argv[2]
pins={
 'persian-silk-tree':('v42-supported-emergence-clean-native-source','persian-silk-tree-native-v42-supported-emergence.blend','032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57','191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8',576),
 'cerrado-jacaranda-study':('v31-supported-emergence-clean-native-source','cerrado-jacaranda-native-v31-supported-emergence.blend','1bcf2534e417d1e4ac2075964548362deed63402fd801a970e63cfb85b8d91eb','f3db85a35eed432a3cafd66c814d1d17f86523b0de605353dc1c795f77b42e8e',802)}
folder,name,M,A,n=pins[slug];p=base/slug/folder/name;ap=p.with_suffix('.author.json');helper=base/'neutral_factory_ui.py'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(p)==M and sha(ap)==A and sha(helper)=='61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d'
author=json.loads(ap.read_text());W=author['stable_axis_history'];assert len(W)==n
ns={'blocks','dnabytes','sdna','seek_unpack'};sel=[x for x in ast.parse(helper.read_text()).body if isinstance(x,ast.FunctionDef)and x.name in ns];assert len(sel)==4
exec(compile(ast.Module(body=sel,type_ignores=[]),'pinned-pure-sdna','exec'))
raw,_=seek_unpack(p.read_bytes());bs=blocks(raw);T={t['type']:t for t in sdna(dnabytes(raw,bs))};by={b['addr']:b for b in bs if b['addr']}
def val(b,t,k,fmt='<Q',shift=0):return struct.unpack_from(fmt,raw,b['off']+shift+t['fields'][k]['offset'])[0]
def txt(b,t,k,shift=0):
 f=t['fields'][k];o=b['off']+shift+f['offset'];return raw[o:o+f['bytes']].split(b'\0',1)[0].decode('utf-8')
def intfield(b,t,k,shift=0):
 tp=t['fields'][k]['ctype'];return val(b,t,k,{'int':'<i','short':'<h','char':'<b','unsigned int':'<I','ushort':'<H'}[tp],shift)
def seq(first,t,nextkey='*next'):
 s=set()
 while first:
  assert first not in s;s.add(first);b=by[first];yield b;first=val(b,t,nextkey)
ID,OB,ME,MA,AD,AC,FC,CD,CL,NT,ND,SO,NL=(T[k]for k in ('ID','Object','Mesh','Material','AnimData','bAction','FCurve','CustomData','CustomDataLayer','bNodeTree','bNode','bNodeSocket','bNodeLink'))
objs={txt(b,ID,'name[66]')[2:]:b for b in bs if b['index']==OB['index']and b['code']==b'OB\0\0'}
mt={};counts=collections.Counter();color_layout=collections.defaultdict(collections.Counter);vattrs=collections.defaultdict(collections.Counter);roots={};depth={}
for i,w in enumerate(W):
 depth[i]=0 if i==0 else depth[w['parent']]+1
 o=objs[w['native_object']];m=by[val(o,OB,'*data')];cols=intfield(m,ME,'totcol');assert cols==1,(i,cols)
 ptr=val(m,ME,'**mat');mb=by[ptr];assert mb['length']>=8
 matptr=struct.unpack_from('<Q',raw,mb['off'])[0]
 bits=val(o,OB,'*matbits')
 if bits:
  x=by[bits]
  if raw[x['off']]:
   q=by[val(o,OB,'**mat')];matptr=struct.unpack_from('<Q',raw,q['off'])[0]
 mat=by[matptr];mn=txt(mat,ID,'name[66]')[2:];mt[mn]=mat;counts[mn]+=1
 act=by[val(by[val(o,OB,'*adt')],AD,'*action')];channels={}
 for fc in seq(val(act,AC,'curves'),FC):
  x=by[val(fc,FC,'*rna_path')];path=raw[x['off']:x['off']+x['length']].split(b'\0',1)[0]
  if path==b'color':channels[intfield(fc,FC,'array_index')]=intfield(fc,FC,'totvert')
 color_layout[mn][','.join(str(k)+':'+str(v)for k,v in sorted(channels.items()))or 'no_color_fcurves']+=1
 voff=ME['fields']['vdata']['offset'];nr=intfield(m,CD,'totlayer',voff);la=val(m,CD,'*layers',shift=voff);an=[]
 if nr:
  lb=by[la];assert lb['length']>=nr*CL['sdna_size']
  for j in range(nr):an.append(txt(lb,CL,'name[68]',j*CL['sdna_size']))
 vattrs[mn][tuple(an)]+=1
 if i==0 or 'root toe'in w['native_object']:roots[str(i)]=mn
def sockets(node,key):
 return list(seq(val(node,ND,key),SO))
def nodegraph(m):
 tree=by[val(m,MA,'*nodetree')];rows=[];nodes={};sockets_by={}
 for node in seq(val(tree,NT,'nodes'),ND):
  idname=txt(node,ND,'idname[64]');name=txt(node,ND,'name[64]');nodes[node['addr']]=name;ins=[];seen=collections.Counter()
  for k in ('inputs','outputs'):
   for sock in sockets(node,k):
    sn=txt(sock,SO,'name[64]');si=txt(sock,SO,'idname[64]');sockets_by[sock['addr']]=(name,sn)
    if k!='inputs':continue
    seen[sn]+=1;d=val(sock,SO,'*default_value')
    target='bNodeSocketValueFloat'if si.startswith('NodeSocketFloat')else('bNodeSocketValueVector'if si.startswith('NodeSocketVector')else None)
    if target and d and sn in ('Strength','Distance','Scale','Detail','Roughness','Vector','Factor','Fac'):
     dt=T[target];db=by[d]
     if target.endswith('Float'):v=val(db,dt,'value','<f')
     else:
      field=dt['fields']['value[3]'];v=list(struct.unpack_from('<3f',raw,db['off']+field['offset']))
     ins.append([sn,seen[sn],v])
  rows.append(dict(name=name,idname=idname,selected_native_input_defaults=ins))
 links=[]
 for l in seq(val(tree,NT,'links'),NL):
  fr=val(l,NL,'*fromsock');to=val(l,NL,'*tosock')
  links.append([*sockets_by[fr],*sockets_by[to]])
 return dict(node_rows=rows,actual_native_links=links)
# Actual parent-aware native local-scale census; scale is proxy, not leaf area.
BZ=T['BezTriple'];assert BZ['sdna_size']==72 and BZ['fields']['vec[3][3]']['offset']==0 and BZ['fields']['ipo']['offset']==48
F=np.arange(1,841,dtype='f8')
def action_curves(o):
 ad=by[val(o,OB,'*adt')];act=by[val(ad,AD,'*action')]
 out={}
 for fc in seq(val(act,AC,'curves'),FC):
  x=by[val(fc,FC,'*rna_path')];path=raw[x['off']:x['off']+x['length']].split(b'\0',1)[0].decode()
  if path not in ('scale','hide_render','hide_viewport'):continue
  n=intfield(fc,FC,'totvert');b=by[val(fc,FC,'*bezt')];assert b['length']==n*72
  ks=np.array([(*struct.unpack_from('<ff',raw,b['off']+j*72+12),int(raw[b['off']+j*72+48]))for j in range(n)],dtype='f8')
  out[path,intfield(fc,FC,'array_index')]=ks
 return out
def cv(c):
 if np.all(c[:,2]==0):return c[np.clip(np.searchsorted(c[:,0],F,side='right')-1,0,len(c)-1),1]
 assert np.all(c[:,2]==1)
 return np.interp(F,c[:,0],c[:,1])
def vis(c):
 h=cv(c['hide_render',0])<.5;assert np.array_equal(h,cv(c['hide_viewport',0])<.5);return h
parent={}
for i,w in enumerate(W):
 c=action_curves(objs[w['native_object']]);a=cv(c['scale',0])if ('scale',0)in c else np.ones(len(F))
 if ('scale',0)in c:assert all(np.array_equal(a,cv(c['scale',j]))for j in (1,2))
 parent[i]=(a,vis(c))
agg=np.zeros(len(F));counts0=np.zeros(len(F),dtype='i4');leafs=author['leaf_anchor_witnesses']
for w in leafs:
 o=objs[w['name']];c=action_curves(o);v=vis(c);g,vg=parent[w['axis']]
 local=np.max(np.column_stack([cv(c['scale',j])for j in range(3)]),axis=1)
 world=np.where(v&vg,local*g,0.);assert np.isfinite(world).all()and np.min(world)>=0.
 agg+=world;counts0+=world>.06
assert len(leafs)==author['summary']['real_compound_leaf_count']
def decline(window,start,end):
 rows=[]
 for f in range(start,end-window+1):
  a,b=float(agg[f-1]),float(agg[f+window-1])
  rows.append((a-b,f,f+window,a,b))
 top=max(rows)
 drop,f,e,a,b=top
 return dict(source_start=f,source_end=e,absolute_aggregate_drop=drop,initial_mass=a,final_mass=b,relative_drop=drop/a if a else 0.)
def graph_compact(m):
 g=nodegraph(m)
 return {'node_names':[(r['name'],r['idname'])for r in g['node_rows']],
 'coarse_noise_bump_defaults':[r for r in g['node_rows']if r['idname']in ('ShaderNodeTexNoise','ShaderNodeBump','ShaderNodeVectorMath')],
 'native_links':g['actual_native_links']}
dates=[390,426,451,462,474,486,498,510,534,558,594,630,666,702,714,726,738,750,762,774,786,798,822,840]
out=dict(scope='Actual pure source SDNA active wood materials and source-native parent-aware leaf scale/gate proxy. No Blender execution, rendered leaf area, visual or actual detachment claim.',species=slug,source_master_sha256=M,source_author_sha256=A,wood_count=n,actual_wood_material_assignments=counts,actual_root_materials=roots,active_wood_material_color_curve_layout={k:dict(v)for k,v in color_layout.items()},active_wood_material_vertex_attributes={k:[dict(attributes=list(a),axes=c)for a,c in v.items()]for k,v in vattrs.items()},active_wood_material_node_graphs={k:graph_compact(v)for k,v in mt.items()},actual_leaf_proxy_scope='Sum of actual max native leaf local-scale component multiplied by actual uniform owner growth; zero for actual leaf or owner hidden source gates. Not projected leaf area, no simulation or physical detachment.',actual_leaf_actors=len(leafs),actual_selected_dates=[[f,round(float(agg[f-1]),6),int(counts0[f-1])]for f in dates],actual_largest_first_window_declines=[decline(w,451,550)for w in (1,12,24)],actual_largest_second_window_declines=[decline(w,666,798)for w in (1,12,24)])
print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
