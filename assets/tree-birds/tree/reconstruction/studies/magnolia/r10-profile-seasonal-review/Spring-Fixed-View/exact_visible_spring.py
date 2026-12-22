"""Select actual visible source triangles for exactly two fixed rasters; require RGBA byte parity."""
import gzip,json,struct,hashlib,sys
from pathlib import Path
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parent
fresh=P/'Spring-Exact-Viewed'
assert not fresh.exists()
z=(P/'exact-f9615-software-only.meshbin.gz').read_bytes()
r=json.loads((P/'exact-f9615-software-only.meshbin.receipt.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(z)==r['gzip_sha256']=='d1c49de782e926d0f115f4a0e2889559dad9eb82ec6bd516371e144e2112830d'
b=gzip.decompress(z);assert sha(b)==r['geometry_sha256']=='382bbdd6ddef55b30e2e6e7fcc1914bdd1c34ff92351cbda2278de3bad5146d5'
n,k=struct.unpack_from('<II',b,8);m=json.loads(b[16:16+n]);gpu=memoryview(b)[16+n:]
assert len(gpu)==k and m['triangle_instances']==40419037
s=(P.parent/'raster_exact_pair.py').read_text().split('\ntry:\n winter=render',1)[0]
s=s.replace('W,H=170,336','W,H=1,1')
s=s.replace("ba=a['batch_tables'];cam=a['fixed_view']","ba=a.get('batch_tables');cam=a['fixed_view']")
s=s.replace("ba['palette_offset']))):","ba['palette_offset'])) if ba else ()):")
s=s.replace("cam['height_css']*2==H","H in (168,336)")
s=s.replace("void main(){mat4 world=instance;","uniform bool pick; uniform highp uint pickBase; uniform highp uint pickCount; flat out highp uint pickID;\nvoid main(){pickID=0u; if(pick) pickID=pickBase+uint(gl_InstanceID)*pickCount+uint(gl_VertexID/3);mat4 world=instance;")
s=s.replace("void main(){vec3 rgb=material;","uniform bool pick; flat in highp uint pickID;\nvoid main(){if(pick){pixel=vec4(float(pickID&255u),float((pickID>>8)&255u),float((pickID>>16)&255u),float((pickID>>24)&255u))/255.0; return;} vec3 rgb=material;")
s=s.replace('def render(path,frame,gz,hsh,tri,draws,byte,actors):','def render(blob,frame,tri,draws,byte,actors,W,H,pick=False):')
a=s.index(' z=path.read_bytes()');c=s.index(' j,n=struct.unpack',a)
s=s[:a]+' p=blob\n'+s[c:]
s=s.replace(" if frame==9721:need(cam['max_dpr']==2 and a['source']['presentation_lod']['source_leaf_instances']==29570,'summer source optical/placement scope')\n else:need(not a['source'].get('presentation_lod'),'winter exact')"," need(frame==9615,'spring only')")
s=s.replace("S=e('CreatePbufferSurface',P,P,P,P)(D,c,at(0x3057,W,0x3056,H,0x3038))","S=e('CreatePbufferSurface',P,P,P,P)(D,c,at(0x3057,170,0x3056,336,0x3038))")
s=s.replace(" need(err()==0,'prepare GLES')"," if pick:g('Disable',None,U)(0x0bd0)\n else:g('Enable',None,U)(0x0bd0)\n g('Uniform1i',None,I,I)(loc('pick'),pick)\n need(err()==0,'prepare GLES')")
a=s.index("  buf(0,0x8892,rng(m['v']")
c=s.index("g('Uniform3fv'",a)
s=s[:a]+'''  if pick:
   assert not bat
   v=np.frombuffer(rng(m['v'],m['n']*24),dtype=np.uint8).reshape(-1,24)
   ii=np.frombuffer(rng(m['i'],m['k']*m['width']),dtype={2:'<u2',4:'<u4'}[m['width']])
   iv=np.ascontiguousarray(v[ii[d['first']:d['first']+d['k']]])
   buf(0,0x8892,iv.tobytes());attr(0,3,24,0,0);attr(1,3,24,12,0)
   g('Uniform1ui',None,I,U)(loc('pickBase'),total+1);g('Uniform1ui',None,I,U)(loc('pickCount'),d['k']//3)
  else:
   buf(0,0x8892,rng(m['v'],m['n']*stride));attr(0,3,stride,0,0);attr(1,3,stride,12,0)
   buf(1,0x8893,rng(m['i'],m['k']*m['width']))
  '''+s[c:]
s=s.replace("  g('DrawElementsInstanced'", "  if pick:g('DrawArraysInstanced',None,U,I,I,I)(4,0,d['k'],d['n'])\n  else:g('DrawElementsInstanced'")
s=s.replace(" mask=im.getchannel('A'); n=sum(mask.histogram()[1:]);need(n>100 and n<W*H,'nonempty depth composite')"," if pick: return pixels.raw\n mask=im.getchannel('A'); n=sum(mask.histogram()[1:]);need(n>100 and n<W*H,'nonempty depth composite')")
shared={'np':np};exec(compile(s,'spring-fixed-visibility-gles','exec'),shared)
render=shared['render']
ref={};ids=[];samples=[]
for w,h in [(85,168),(170,336)]:
 ref[w]=render(b,9615,40419037,len(m['draws']),len(gpu),36386,w,h)
 pick=render(b,9615,40419037,len(m['draws']),len(gpu),36386,w,h,True)
 mask=np.frombuffer(pick,dtype='<u4').reshape(h,w)[::-1]
 i=mask[mask>0];assert len(i)==sum(ref[w].getchannel('A').histogram()[1:]) and i.max()<=40419037
 ids.extend(np.unique(i).tolist());samples.append({'raster':[w,h],'identified_visible_pixels':len(i),'visible_triangles':len(np.unique(i))})
 print('exact visible IDs',samples[-1],flush=True)
ids=np.array(sorted(set(ids)),dtype=np.int64);assert 0<len(ids)<25000
buf=bytearray();mats=bytearray();pal=bytearray();mat_index={};pal_index={};vertices=bytearray();i0=0;base=1
for d in m['draws']:
 tri=d['k']//3; stop=base+d['n']*tri; i1=np.searchsorted(ids,stop)
 if i1>i0:
  mesh=m['meshes'][d['m']];v=np.frombuffer(gpu[mesh['v']:mesh['v']+mesh['n']*24],dtype=np.uint8).reshape(-1,24)
  ii=np.frombuffer(gpu[mesh['i']:mesh['i']+mesh['k']*mesh['width']],dtype={2:'<u2',4:'<u4'}[mesh['width']])
  p=struct.pack('<4f',*d['rgb'],1.)
  if p not in pal_index:pal_index[p]=len(pal)//16;pal.extend(p)
  for i in ids[i0:i1]-base:
   actor,t=divmod(int(i),tri);pos=d['t']+actor*64; mat=bytes(gpu[pos:pos+64]);assert len(mat)==64
   if mat not in mat_index:mat_index[mat]=len(mats)//64;mats.extend(mat)
   tag=struct.pack('<II',mat_index[mat],pal_index[p]);j=d['first']+3*t
   for q in ii[j:j+3]:vertices.extend(v[q].tobytes()+tag)
 i0=i1;base=stop
assert i0==len(ids) and base==40419038 and len(vertices)==96*len(ids)
cnt=3*len(ids);idx=np.arange(cnt,dtype='<u4').tobytes()
pmeta=dict(m,meshes=[dict(n=cnt,k=cnt,v=0,i=len(vertices),width=4,stride=32)],
 draws=[dict(m=0,first=0,k=cnt,n=1,rgb=[0,0,0],batched=True)],
 triangle_instances=len(ids),batch_tables=dict(matrix_offset=len(vertices)+len(idx),matrix_rows=len(mat_index),
 palette_offset=len(vertices)+len(idx)+len(mats),palette_rows=len(pal_index)),
 source=dict(m['source'],presentation_lod=dict(mode='exact-visible-triangle-union-two-fixed-rasters-only',
 canonical_archive_sha256=r['source_archive_sha256'],allowed_rasters=[[85,168],[170,336]],fit_height_max_css_px=168,
 device_pixel_ratios_allowed=[1,2],requires_exact_source_projection_and_rotation=True,not_orbitable=True,
 no_intermediate_or_bigger_raster=True,source_original_triangles=40419037)))
gpu2=vertices+idx+mats+pal;hdr=json.dumps(pmeta,sort_keys=True,separators=(',',':')).encode()
b2=b'ANXMGPU1'+struct.pack('<II',len(hdr),len(gpu2))+hdr+gpu2
for q in samples:
 w,h=q['raster'];image=render(b2,9615,len(ids),1,len(gpu2),36386,w,h)
 A=np.asarray(image);B=np.asarray(ref[w]);changed=int(np.any(A!=B,axis=-1).sum())
 print('pixel parity',w,h,changed,flush=True);assert changed==0
 q['changed_rgba_pixels']=changed
packed=gzip.compress(b2,compresslevel=8,mtime=0);assert gzip.decompress(packed)==b2 and len(packed)<16000000
fresh.mkdir(mode=0o700)
(fresh/'f9615-exact-visible-two-rasters.meshbin.gz').write_bytes(packed)
(fresh/'f9615-exact-visible-source-ids.u32').write_bytes(ids.astype('<u4').tobytes())
report=dict(samples=samples,union_triangles=len(ids),draws=1,packed_bytes=len(packed),packed_sha256=sha(packed),
 geometry_sha256=sha(b2),gpu_bytes=len(gpu2),retained_distinct_matrices=len(mat_index),retained_neutral_swatches=len(pal_index),
 source_triangles=40419037,source_actor_population=36386,source_asset_sha256=r['source_archive_sha256'],
 original_camera=m['fixed_view']['clip'],scope='Exact checked only at 85×168 or 170×336 original fixed camera; no orbit/zoom, no other raster, native shader or phone guarantee. Hidden triangles not copied.')
(fresh/'receipt.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
