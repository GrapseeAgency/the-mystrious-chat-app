"""Exact pure source native SDNA read of actual Jac original V1 verified
master, all original leaf/flower/fruit actor action coordinate/interpolation
signatures, donor identities, raw donor topology and material slots. Native
wood-only author may not alter any of this material. No bpy or source edit."""
from pathlib import Path
import sys,json,hashlib,struct,ast,collections,math,re,zstandard as z
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def hs(a):return hashlib.sha256(json.dumps(a,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main(base,out):
 assert not out.exists();P=D/'actual-original-source-reauthor-jac-v1/Cerrado-Jacaranda-Reconstructed-Original-Source-v1.blend';S=D/'actual-original-source-reauthor-jac-native-stock-v2/actual-native-reconstructed-original-stock-receipt.json';assert sha(P)=='1f76cca8f3135f53ac4943bdfdc5a6fc942122ae5a01e5ccbf10ebee80706970'and sha(S)=='776902c818f5121b0b9a4faac0dd2c9459d5048084929930bcb7b4e870854259'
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
 ID,O,ME,CD,CL,AD,AC,FC=(T[k]for k in ('ID','Object','Mesh','CustomData','CustomDataLayer','AnimData','bAction','FCurve'))
 objs={txt(b,ID,'name[66]')[2:]:b for b in bs if b['index']==O['index']and b['code']==b'OB\0\0'}
 meshes={txt(b,ID,'name[66]')[2:]:b for b in bs if b['index']==ME['index']and b['code']==b'ME\0\0'}
 def layer(m,dom,name,kind,dt,n):
  shift=ME['fields'][dom]['offset'];q=by[val(m,CD,'*layers',shift=shift)];rows=[]
  for i in range(iv(m,CD,'totlayer',shift)):
   k=i*CL['sdna_size']
   if txt(q,CL,'name[68]',k)!=name:continue
   assert iv(q,CL,'type',k)==kind;b=by[val(q,CL,'*data',shift=k)];nr=n*np.dtype(dt).itemsize;assert b['length']==(nr+3)//4*4;rows.append(np.frombuffer(data,dtype=dt,count=n,offset=b['off']))
  assert len(rows)==1;return rows[0]
 def donor(name):
  m=meshes[name];nv,ne,nf,nl=[iv(m,ME,k)for k in ('totvert','totedge','totpoly','totloop')]
  v=layer(m,'vdata','position',48,'<f4',nv*3);e=layer(m,'edata','.edge_verts',46,'<i4',ne*2);c=layer(m,'ldata','.corner_vert',11,'<i4',nl);b=by[val(m,ME,'*poly_offset_indices')];assert b['length']==(nf+1)*4;off=np.frombuffer(data,dtype='<i4',count=nf+1,offset=b['off']);mi=layer(m,'pdata','material_index',11,'<i4',nf)
  ptr=by[val(m,ME,'**mat')];mats=[txt(by[struct.unpack_from('<Q',data,ptr['off']+8*j)[0]],ID,'name[66]')[2:]for j in range(iv(m,ME,'totcol'))];assert not val(m,ME,'*key')
  return dict(name=name,actual_vertices=nv,actual_faces=nf,positions=hd(v),edges=hd(e),corners=hd(c),offsets=hd(off),materials=hd(mi),material_names=mats)
 a=json.load(P.with_suffix('.author.json').open());rows=[];names=set()
 for kind,key in [('leaf','leaf_anchor_witnesses'),('flower','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]:
  for w in a[key]:
   o=objs[w['name']];m=txt(by[val(o,O,'*data')],ID,'name[66]')[2:];names.add(m);parent=val(o,O,'*parent');pn=None if not parent else txt(by[parent],ID,'name[66]')[2:]
   ac=by[val(by[val(o,O,'*adt')],AD,'*action')];parts=[]
   for f in seq(val(ac,AC,'curves'),FC):
    b=by[val(f,FC,'*rna_path')];path=data[b['off']:b['off']+b['length']].split(b'\0',1)[0].decode();j=iv(f,FC,'array_index');nv=iv(f,FC,'totvert');b=by[val(f,FC,'*bezt')];assert b['length']==nv*72
    q=np.ndarray((nv,2),dtype='<f4',buffer=data,offset=b['off']+12,strides=(72,4));ipo=np.ndarray((nv,),dtype='u1',buffer=data,offset=b['off']+48,strides=(72,));parts.append([path,j,nv,hd(q),hd(ipo)])
   rows.append(dict(kind=kind,actor=w['name'],axis=w['axis'],native_donor=m,parent=pn,actual_complete_curve_coordinate_and_interpolation_sha256=hs(sorted(parts)),actual_native_action_channels=len(parts)))
 r=dict(scope='Pure local actual original Jac native donor and all original organ actor action signatures, exact original master and stock. Wood-stage untouched original leaf/reproductive organs can be independently reopened and compared.',actual_original_master_sha256=sha(P),actual_original_stock_sha256=sha(S),actual_original_actor_count=len(rows),actual_original_native_donors=[donor(n)for n in sorted(names)],rows=rows)
 out.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(len(rows),len(names),sha(out))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
