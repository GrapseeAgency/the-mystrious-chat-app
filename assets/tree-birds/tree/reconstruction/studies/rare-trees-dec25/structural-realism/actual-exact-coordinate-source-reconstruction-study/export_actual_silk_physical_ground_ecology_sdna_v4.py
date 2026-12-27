"""Read-only actual physical Silk master ecology mesh/material inventory and
raw existing grass/pebble donor geometry keys. Exact authorized local native
source, no Blender launch/edit. Source new understory and soil material
must preserve these actual old geometry/clock records."""
from pathlib import Path
import sys,struct,ast,hashlib,json,collections,math,re,zstandard as z
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def main(base,out):
 assert not out.exists();P=D/'actual-silk-root-upper-diagnostic-native-v1/Persian-Silk-Rebuilt-Root-Upper-Diagnostic-v1.blend';assert sha(P)=='137f43a3983e083cdc1ebeed0465a2080de483329039561142a3e2048b80f43a'
 S=D/'actual-silk-root-upper-diagnostic-native-stock-v4/actual-root-upper-diagnostic-native-stock-receipt.json';assert sha(S)=='57375fc3b5254c006a4105d821c152f6dd9e3206d060af33f52eff36b4f90283'
 helper=base/'neutral_factory_ui.py';assert sha(helper)=='61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d'
 wanted={'blocks','dnabytes','sdna','seek_unpack'};sel=[n for n in ast.parse(helper.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in wanted];H=dict(struct=struct,z=z,collections=collections,math=math,re=re);exec(compile(ast.Module(body=sel,type_ignores=[]),str(helper),'exec'),H)
 data,_=H['seek_unpack'](P.read_bytes());bs=H['blocks'](data);T={t['type']:t for t in H['sdna'](H['dnabytes'](data,bs))};by={b['addr']:b for b in bs if b['addr']}
 def val(b,t,k,fmt='<Q',shift=0):return struct.unpack_from(fmt,data,b['off']+shift+t['fields'][k]['offset'])[0]
 def txt(b,t,k,shift=0):
  f=t['fields'][k];o=b['off']+shift+f['offset'];return data[o:o+f['bytes']].split(b'\0',1)[0].decode('utf-8')
 def iv(b,t,k,shift=0):return val(b,t,k,{'int':'<i','short':'<h','char':'<b','unsigned int':'<I','ushort':'<H','uchar':'<B'}[t['fields'][k]['ctype']],shift)
 def seq(first,t):
  seen=set()
  while first:
   assert first not in seen;seen.add(first);b=by[first];yield b;first=val(b,t,'*next')
 ID,O,ME,CD,CL,KEY,KB,AD,AC,FC=(T[k]for k in ('ID','Object','Mesh','CustomData','CustomDataLayer','Key','KeyBlock','AnimData','bAction','FCurve'))
 objs={txt(b,ID,'name[66]')[2:]:b for b in bs if b['index']==O['index']and b['code']==b'OB\0\0'}
 def layer(m,dom,name,kind,dt,n):
  shift=ME['fields'][dom]['offset'];q=by[val(m,CD,'*layers',shift=shift)];rows=[]
  for i in range(iv(m,CD,'totlayer',shift)):
   k=i*CL['sdna_size']
   if txt(q,CL,'name[68]',k)!=name:continue
   assert iv(q,CL,'type',k)==kind;b=by[val(q,CL,'*data',shift=k)];nr=n*np.dtype(dt).itemsize;assert b['length']==(nr+3)//4*4;rows.append(np.frombuffer(data,dtype=dt,count=n,offset=b['off']))
  assert len(rows)==1,(dom,name,len(rows));return rows[0]
 names=[x for x in objs if any(k in x.lower()for k in ('soil','planted bed','grass','pebble','ground','understory','litter'))]
 print('ground actor names',names,flush=True);rows=[];arr={}
 for j,n in enumerate(names):
  o=objs[n];mp=val(o,O,'*data')
  if not mp or by[mp]['index']!=ME['index']:continue
  m=by[mp];nv,ne,nf,nl=[iv(m,ME,k)for k in ('totvert','totedge','totpoly','totloop')];p=layer(m,'vdata','position',48,'<f4',nv*3).reshape(nv,3)
  c=layer(m,'ldata','.corner_vert',11,'<i4',nl);b=by[val(m,ME,'*poly_offset_indices')];assert b['length']==(nf+1)*4;off=np.frombuffer(data,dtype='<i4',count=nf+1,offset=b['off'])
  mats=[];mi=None
  if iv(m,ME,'totcol'):
   ptr=by[val(m,ME,'**mat')];mats=[txt(by[struct.unpack_from('<Q',data,ptr['off']+8*k)[0]],ID,'name[66]')[2:]for k in range(iv(m,ME,'totcol'))]
   # Single-slot ground may omit per-face material index attribute.
   if len(mats)>1:mi=layer(m,'pdata','material_index',11,'<i4',nf)
  tag=f'actor_{j:02d}';arr[tag+'_positions']=p;arr[tag+'_corners']=c;arr[tag+'_offsets']=off
  if mi is not None:arr[tag+'_material_index']=mi
  kp=val(m,ME,'*key');keys=[];curves=[]
  if kp:
   kb=by[kp]
   for k,h in enumerate(seq(val(kb,KEY,'block'),KB)):
    b=by[val(h,KB,'*data')];assert b['length']==nv*12 and iv(h,KB,'totelem')==nv;x=np.frombuffer(data,dtype='<f4',count=nv*3,offset=b['off']).reshape(nv,3);a=tag+f'_key_{k:02d}';arr[a]=x;keys.append(dict(name=txt(h,KB,'name[64]'),archive=a,sha256=hd(x)))
   ad=val(kb,KEY,'*adt')
   if ad:
    act=by[val(by[ad],AD,'*action')]
    for k,f in enumerate(seq(val(act,AC,'curves'),FC)):
     b=by[val(f,FC,'*rna_path')];path=data[b['off']:b['off']+b['length']].split(b'\0',1)[0].decode();nv0=iv(f,FC,'totvert');b=by[val(f,FC,'*bezt')];assert b['length']==nv0*72;co=np.ndarray((nv0,2),dtype='<f4',buffer=data,offset=b['off']+12,strides=(72,4)).copy();ipo=np.ndarray((nv0,),dtype='u1',buffer=data,offset=b['off']+48,strides=(72,)).copy();at=tag+f'_curve_{k:02d}';arr[at]=co;arr[at+'_interpolation']=ipo;controls=np.ndarray((nv0,3,3),dtype='<f4',buffer=data,offset=b['off'],strides=(72,12,4)).copy();assert np.array_equal(controls[:,1,:2],co);arr[at+'_bezier_controls']=controls;curves.append(dict(path=path,array=at,sha256=hd(co),actual_interpolation_sha256=hd(ipo),actual_bezier_controls_sha256=hd(controls),actual_bezier_controls_array=at+'_bezier_controls',actual_keys=nv0))
  def vec(field,count):
   f=O['fields'][field];return list(struct.unpack_from('<'+'f'*count,data,o['off']+f['offset']))
  loc=vec('loc[3]',3);scale=vec('size[3]',3);rot=vec('rot[3]',3)
  parent=val(o,O,'*parent');assert parent==0 and loc==[0.,0.,0.]and scale==[1.,1.,1.]and rot==[0.,0.,0.],(n,loc,scale,rot,parent)
  rows.append(dict(actor=n,actual_native_local_location=loc,actual_native_local_scale=scale,actual_native_local_euler=rot,actual_native_parent_none=True,mesh=txt(m,ID,'name[66]')[2:],archive_tag=tag,actual_vertices=nv,actual_faces=nf,actual_positions_sha256=hd(p),actual_corners_sha256=hd(c),actual_offsets_sha256=hd(off),actual_material_names=mats,actual_material_index_sha256=hd(mi)if mi is not None else None,actual_shape_keys=keys,actual_shape_action_curves=curves))
 out.mkdir();a=out/'actual-silk-ground-ecology-numeric-v4.npz';np.savez_compressed(a,**arr);r=out/'actual-silk-ground-ecology-source-receipt-v4.json';r.write_text(json.dumps(dict(scope='Actual current physical Silk local master existing ground/grass/pebble material slots, exact raw geometry/shape keys and action coordinate source. New ecological soil/ground details can preserve and avoid actual old geometry; native source edit held.',actual_master_sha256=sha(P),actual_stock_sha256=sha(S),actual_ecology_actor_count=len(rows),actual_numeric_archive_sha256=sha(a),actual_numeric_archive_bytes=a.stat().st_size,rows=rows),ensure_ascii=False,indent=2)+'\n');print(sha(r))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
