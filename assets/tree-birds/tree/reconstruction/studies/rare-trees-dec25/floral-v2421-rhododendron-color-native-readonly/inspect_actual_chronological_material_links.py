"""Pure exact local read-only actual Blender material-node topology diagnostic.
No Blender/bpy processes, no source writes or native retry. Stream SDNA and
native Material/NodeTree/Node/Socket/Link blocks, emit only the actual
named apical shader material topology and measured stored RGBA default. No
private UI fields, opaque output or remote transfer.
"""
import hashlib,json,math,re,struct,zstandard as z
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
P=ROOT/'rhododendron-arboreum/native-v2421-apical-author/Rhododendron-Arboreum-Crimson-Corymb-v2.4.2.1-Apical-Emergence.blend'
PSHA='40da7e43706d271e32510cc177fe34fa5824022f676e3bf3f69848bf7d39c18b'
RECEIPT=P.parent/'native-source-receipt.json';MSHA='65f75277d4ca04e990db5b5d003467fb5f2a477e45cd7d69f3bea16a51156118'
FULL='Actual new leaf unfolds pale and matures to original dark source leaf'
TRUNC=FULL[:63]
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(f,n):
 b=bytearray()
 while len(b)<n:
  q=f.read(n-len(b));need(q,'truncated actual native data');b.extend(q)
 return bytes(b)
def skip(f,n):
 while n:
  b=f.read(min(n,1024*1024));need(b,'truncated native source block');n-=len(b)
def walk(select,consumer):
 with P.open('rb')as h,z.ZstdDecompressor().stream_reader(h)as f:
  need(read(f,12)==b'BLENDER-v403','actual native SDNA source header differs');total=12;blocks=0
  while True:
   c,n,a,t,k=struct.unpack('<4siQii',read(f,24));total+=24+n;blocks+=1;need(0<=n<=256*1024**2 and total<=256*1024**2 and blocks<2_000_000,'read-only scan bound')
   if select(c,n,a,t,k):consumer(c,n,a,t,k,read(f,n))
   else:skip(f,n)
   if c==b'ENDB':need(f.read(1)==b'','unexpected trailing source');break
 return total
need(P.stat().st_size==47895362 and sha(P)==PSHA and sha(RECEIPT)==MSHA,'exact actual local guarded original native source mismatch')
dna=[];raw_bytes=walk(lambda c,n,a,t,k:c==b'DNA1',lambda c,n,a,t,k,b:(need(n<=1024*1024,'SDNA bound'),dna.append(b)));need(len(dna)==1,'exact SDNA absent');d=dna[0]
def align4(n):return (n+3)&~3
def strings(pos,tag):
 need(d[pos:pos+4]==tag,'bad SDNA table');k=struct.unpack_from('<i',d,pos+4)[0];pos+=8;v=[]
 for _ in range(k):
  end=d.index(b'\0',pos);v.append(d[pos:end].decode('ascii'));pos=end+1
 return v,align4(pos)
ns,pos=strings(4,b'NAME');ts,pos=strings(pos,b'TYPE');need(d[pos:pos+4]==b'TLEN','bad TLEN');pos+=4;lens=struct.unpack_from('<'+'H'*len(ts),d,pos);pos=align4(pos+2*len(ts));need(d[pos:pos+4]==b'STRC','bad STRC');total=struct.unpack_from('<i',d,pos+4)[0];pos+=8
wanted=('ID','Material','bNodeTree','bNode','bNodeSocket','bNodeLink','bNodeSocketValueRGBA');defs={}
for i in range(total):
 t,nf=struct.unpack_from('<HH',d,pos);pos+=4;off=0;fields={}
 for _ in range(nf):
  ti,ni=struct.unpack_from('<HH',d,pos);pos+=4;name=ns[ni];size=(8 if '*'in name else lens[ti])*math.prod(int(x)for x in re.findall(r'\[(\d+)\]',name));fields[name]=(ts[ti],off,size);off+=size
 if ts[t]in wanted:need(off==lens[t],'known SDNA structure layout differs');defs[ts[t]]=(i,off,fields)
need(set(defs)==set(wanted),'actual material SDNA structure missing')
need(defs['bNode'][2]['label[64]']==('char',272,64)and defs['ID'][2]['name[66]']==('char',40,66),'exact actual label text storage schema mismatch')
types={defs[k][0]:k for k in wanted if k!='ID'};blocks={k:{}for k in wanted if k!='ID'}
def use(c,n,a,t,k,b):
 key=types[t];need(k==1 and n==defs[key][1] and a not in blocks[key],'unexpected actual native material node block layout')
 blocks[key][a]=b
walk(lambda c,n,a,t,k:t in types,use)
def num(k,b,f):return struct.unpack_from('<Q',b,defs[k][2][f][1])[0]
def pair(k,b,f):return struct.unpack_from('<QQ',b,defs[k][2][f][1])
def text(k,b,f):
 o,n=defs[k][2][f][1:];return b[o:o+n].split(b'\0',1)[0].decode('utf8','strict')
def idname(b):return b[40:106].split(b'\0',1)[0].decode('utf8','strict')
def chain(k,begin,end):
 ids=[];prev=0;t=begin
 while t:
  need(t in blocks[k]and t not in ids and len(ids)<100000,'native linked field topology broken')
  v=blocks[k][t];need(num(k,v,'*prev')==prev,'actual native list prev pointer mismatch');ids.append(t);prev=t;t=num(k,v,'*next')
 need(prev==end,'native linked list final pointer mismatch');return ids
def all_nodes(tree,key):
 t=blocks['bNodeTree'][tree];return chain(key,*pair('bNodeTree',t,'nodes'if key=='bNode'else'links'))
def sockets(n,direction):
 return chain('bNodeSocket',*pair('bNode',blocks['bNode'][n],direction))
def lab(n):return text('bNode',blocks['bNode'][n],'label[64]')
def typ(n):return text('bNode',blocks['bNode'][n],'idname[64]')
def sock(s):return text('bNodeSocket',blocks['bNodeSocket'][s],'name[64]')
def identifier(s):return text('bNodeSocket',blocks['bNodeSocket'][s],'identifier[64]')
def rgba(s):
 a=num('bNodeSocket',blocks['bNodeSocket'][s],'*default_value');need(a in blocks['bNodeSocketValueRGBA'],'actual native RGBA input missing')
 return struct.unpack_from('<ffff',blocks['bNodeSocketValueRGBA'][a],defs['bNodeSocketValueRGBA'][2]['value[4]'][1])
out=[]
for material,b in blocks['Material'].items():
 name=idname(b)
 if not name.startswith(('MAV24 juvenile aging | leaf_dark','MAV24 juvenile aging | leaf_green','MAV24 juvenile aging | leaf_deep')):continue
 tree=num('Material',b,'*nodetree');need(tree in blocks['bNodeTree'],'actual material shader tree missing');nodes=all_nodes(tree,'bNode');links=all_nodes(tree,'bNodeLink');grows=[n for n in nodes if lab(n)==TRUNC]
 if not grows:continue
 need(all(typ(n)=='ShaderNodeMixRGB'for n in grows),'actual named apical new tissue node type not real MixRGB')
 edges=[]
 for l in links:
  v=blocks['bNodeLink'][l];n1=num('bNodeLink',v,'*fromnode');n2=num('bNodeLink',v,'*tonode');s1=num('bNodeLink',v,'*fromsock');s2=num('bNodeLink',v,'*tosock')
  need(n1 in nodes and n2 in nodes and s1 in sockets(n1,'outputs') and s2 in sockets(n2,'inputs'),'actual links not bound to their own native input/output lists')
  edges.append((n1,s1,n2,s2))
 def input_edge(n,index):
  t=sockets(n,'inputs')[index];links=[(u,v)for u,v,q,z in edges if q==n and z==t];need(len(links)==1,'actual node input missing/ambiguous');return links[0]
 def output_targets(n,index):
  t=sockets(n,'outputs')[index];return [(u,v)for q,z,u,v in edges if q==n and z==t]
 growproof=[]
 for grow in grows:
  g=blocks['bNode'][grow];need(struct.unpack_from('<h',g,defs['bNode'][2]['custom1'][1])[0]==0,'actual material blend is not Mix mode')
  fac,ss=input_edge(grow,0);need(typ(fac)=='ShaderNodeSeparateColor'and sock(ss)=='Green','actual growth material factor not real Green age channel')
  oi,so=input_edge(fac,0);need(typ(oi)=='ShaderNodeObjectInfo'and lab(oi)=='Juvenile leaf chronological tissue age'and sock(so)=='Color','actual growth material not native object color')
  actual_young=rgba(sockets(grow,'inputs')[1]);sRGB=(0x6d,0x8b,0x3b);model=tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in (v/255 for v in sRGB))+(1.,)
  need(max(abs(a-b)for a,b in zip(actual_young,model))<3e-6,'actual native pale young RGB source differs')
  senior=output_targets(grow,0);need(len(senior)==1,'actual chronological layer lacks unique downstream senescence mix')
  sen,si=senior[0];need(typ(sen)=='ShaderNodeMixRGB'and lab(sen)=='Gradual low-shade evergreen leaf senescence'and si==sockets(sen,'inputs')[1],'actual growth not connected to pre-existing senescence color')
  r,rs=input_edge(sen,0);need(r==fac and sock(rs)=='Red','actual senescence does not use same native age color red factor')
  sink=output_targets(sen,0);need(len(sink)==1,'actual chronological layer not connected to native surface')
  outn,outs=sink[0];need((typ(outn),sock(outs))in(('ShaderNodeBsdfPrincipled','Base Color'),('ShaderNodeBsdfTranslucent','Color')),'actual chronological age color not connected to real native shading input')
  orig_inputs=[(typ(n),sock(s))for n,s,q,z in edges if q==grow and z==sockets(grow,'inputs')[2]]
  need(len(orig_inputs)<=1,'native original older tissue source ambiguous')
  growproof.append(dict(stored_actual_node_label=lab(grow),stored_native_idname=typ(grow),actual_blend_mode_enum=0,actual_native_green_channel_factor=True,actual_native_red_channel_senescence=True,actual_native_object_info_label=lab(oi),actual_native_pale_leaf_rgba=list(actual_young),original_older_tissue_color_input_mode=orig_inputs[0] if orig_inputs else 'native original color default',actual_output_node=typ(outn),actual_output_surface_color_socket=sock(outs),actual_native_layer_links_verified=True))
 out.append(dict(actual_native_material_name=name[2:],actual_target_growth_nodes=len(growproof),native_linked_chronological_layers=growproof))
need(len(out)==3 and all(x['actual_target_growth_nodes']>=1 for x in out),'actual three species leaf-tone chronological layers missing')
need(sha(P)==PSHA,'actual original source changed by read-only inspection')
result=dict(scope='Pure local independent actual native Material/NodeTree/Node/Socket/Link SDNA topology extraction. Same actual native source label truncation preflight before any Rhododendron V2421 independent native reopen. Prior Cam shared verifier failed this exact label; actual Rhododendron author accepted. No native Blender launch, no stock reopen success or binary transfer.',actual_guarded_original_native_master_sha256=PSHA,actual_native_author_receipt_sha256=MSHA,raw_scan_bytes=raw_bytes,source_label_literal=FULL,source_label_literal_characters=len(FULL),actual_SDND_label_field_char_bytes=64,actual_stored_native_label_exact=TRUNC,actual_label_truncation_bytes=6,actual_node_label_storage_truncation_confirmed=True,actual_chronological_native_material_count=len(out),actual_real_native_linked_materials=out,original_source_untouched=True)
print(json.dumps(result,indent=2))
