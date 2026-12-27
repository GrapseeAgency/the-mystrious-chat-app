"""Read-only exact current physical native wood materials and existing color
FCurve inventory from official raw reconstructed local .blend. Source
material diagnosis and cortical artist replacement preflight; no native
launch/save or source mutation."""
from pathlib import Path
import sys,struct,ast,hashlib,json,collections,math,re,zstandard as z
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def main(base,out):
 assert not out.exists();P=D/'actual-silk-root-upper-diagnostic-native-v1/Persian-Silk-Rebuilt-Root-Upper-Diagnostic-v1.blend';assert sha(P)=='137f43a3983e083cdc1ebeed0465a2080de483329039561142a3e2048b80f43a'
 helper=base/'neutral_factory_ui.py';assert sha(helper)=='61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d'
 wanted={'blocks','dnabytes','sdna','seek_unpack'};sel=[n for n in ast.parse(helper.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in wanted];H=dict(struct=struct,z=z,collections=collections,math=math,re=re);exec(compile(ast.Module(body=sel,type_ignores=[]),str(helper),'exec'),H)
 data,_=H['seek_unpack'](P.read_bytes());bs=H['blocks'](data);T={t['type']:t for t in H['sdna'](H['dnabytes'](data,bs))};by={b['addr']:b for b in bs if b['addr']}
 def val(b,t,k,fmt='<Q'):return struct.unpack_from(fmt,data,b['off']+t['fields'][k]['offset'])[0]
 def txt(b,t,k):
  f=t['fields'][k];o=b['off']+f['offset'];return data[o:o+f['bytes']].split(b'\0',1)[0].decode('utf-8')
 def iv(b,t,k):return val(b,t,k,{'int':'<i','short':'<h','char':'<b','unsigned int':'<I','ushort':'<H','uchar':'<B'}[t['fields'][k]['ctype']])
 def seq(f,t):
  seen=set()
  while f:
   assert f not in seen;seen.add(f);b=by[f];yield b;f=val(b,t,'*next')
 ID,O,ME,AD,AC,FC=(T[k]for k in ('ID','Object','Mesh','AnimData','bAction','FCurve'));objs={txt(b,ID,'name[66]')[2:]:b for b in bs if b['index']==O['index']and b['code']==b'OB\0\0'}
 a=json.load(P.with_suffix('.author.json').open());rows=[]
 for w in a['stable_axis_history']:
  o=objs[w['native_object']];m=by[val(o,O,'*data')];mat=by[val(m,ME,'**mat')];name=txt(by[struct.unpack_from('<Q',data,mat['off'])[0]],ID,'name[66]')[2:];parts={};other=[]
  ad=val(o,O,'*adt')
  if ad:
   ac=by[val(by[ad],AD,'*action')]
   for f in seq(val(ac,AC,'curves'),FC):
    b=by[val(f,FC,'*rna_path')];path=data[b['off']:b['off']+b['length']].split(b'\0',1)[0].decode();j=iv(f,FC,'array_index');n=iv(f,FC,'totvert');b=by[val(f,FC,'*bezt')];assert b['length']==n*72
    xy=np.ndarray((n,2),dtype='<f4',buffer=data,offset=b['off']+12,strides=(72,4));ipo=np.ndarray((n,),dtype='u1',buffer=data,offset=b['off']+48,strides=(72,));row=[path,j,n,hd(xy),hd(ipo)]
    if path=='color':parts[str(j)]=dict(actual_raw_curve_sha256=hd(xy),actual_interpolation_sha256=hd(ipo),actual_keys=n,actual_curve_knots=xy.tolist(),actual_native_linear=bool(np.all(ipo==1)))
    else:other.append(row)
  rows.append(dict(axis=w['id'],actor=w['native_object'],native_mesh=txt(m,ID,'name[66]')[2:],actual_native_material=name,actual_existing_color_channels=parts,actual_existing_noncolor_action_co_and_interpolation_sha256=hashlib.sha256(json.dumps(sorted(other),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()))
 r=dict(scope='Exact physical Silk parent actual wood source material slots and historical FCurve color/noncolor inventory, no native edit or launch.',actual_master_sha256=sha(P),actual_wood_axes=len(rows),actual_bark_source_material_counts=dict(collections.Counter(x['actual_native_material']for x in rows)),actual_existing_red_color_axes=sum('0'in x['actual_existing_color_channels']for x in rows),actual_existing_color_channels=sum(len(x['actual_existing_color_channels'])for x in rows),rows=rows)
 out.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items()if k!='rows'}));print(sha(out))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
