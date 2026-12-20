"""Read only the sealed R11 Blend SDNA Scene RenderData clock; no Blender load."""
import functools,hashlib,json,re,struct,subprocess,sys
from pathlib import Path
p=Path(sys.argv[1])
with p.open('rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()=='9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1'
z=subprocess.Popen(['zstd','-qdc','--',str(p)],stdout=subprocess.PIPE)
f=z.stdout
assert f.read(12)==b'BLENDER-v403'
H=struct.Struct('<4sIQII')
blocks={}
while q:=f.read(24):
    code,l,ptr,idx,n=H.unpack(q)
    if code in (b'SC\x00\x00',b'DNA1'):blocks.setdefault(code,[]).append((idx,n,f.read(l)))
    else:
        left=l
        while left:
            a=f.read(min(left,1048576));assert a;left-=len(a)
    if code==b'ENDB':break
assert z.wait()==0 and len(blocks.get(b'DNA1',[]))==1
data=blocks[b'DNA1'][0][-1]
c=0
def tag(s):
    global c; assert data[c:c+4]==s;c+=4
def u32():
    global c; n=struct.unpack_from('<I',data,c)[0];c+=4;return n
def u16():
    global c; n=struct.unpack_from('<H',data,c)[0];c+=2;return n
def strarr(n):
    global c
    a=[]
    for i in range(n):
        k=data.index(0,c);a.append(data[c:k].decode());c=k+1
    c=(c+3)&~3
    return a
tag(b'SDNA');tag(b'NAME');names=strarr(u32());tag(b'TYPE');types=strarr(u32())
tag(b'TLEN');sizes=[u16()for _ in types];c=(c+3)&~3
tag(b'STRC')
r=[]
for i in range(u32()):
    typeid=u16(); num=u16()
    row=[(u16(),u16())for _ in range(num)]
    r.append((typeid,row))
defs=dict(r)
def pointer(n):return '*' in n.split('[')[0]
def count(n):
    v=1
    for x in re.findall(r'\[(\d+)\]',n):v*=int(x)
    return v
@functools.cache
def layout(k):
    if k not in defs:return (min(sizes[k],8),sizes[k],{})
    off=0; aa=1;fields={}
    for ty,ni in defs[k]:
        raw=names[ni]; key=raw.lstrip('*').split('[')[0]
        align,base=(8,8) if pointer(raw) else layout(ty)[:2]
        align=max(1,align);slot=base*count(raw)
        off=(off+align-1)//align*align
        fields[key]=(off,ty,raw,slot)
        off+=slot;aa=max(aa,align)
    off=(off+aa-1)//aa*aa
    assert off==sizes[k],(types[k],off,sizes[k])
    return aa,off,fields
T={t:i for i,t in enumerate(types)}
all_scene={}
for idx,n,b in blocks[b'SC\x00\x00']:
    assert types[r[idx][0]]=='Scene' and n==1
    sf=layout(T['Scene'])[2]
    id_off=sf['id'][0]; name_off=layout(T['ID'])[2]['name'][0]
    name=b[id_off+name_off:].split(b'\0',1)[0][2:].decode()
    if name!='Maple | Between the Lobes':continue
    off,ty,_,_=sf['r'];assert types[ty]=='RenderData'
    rf=layout(ty)[2]
    j={}
    for k in ('cfra','frs_sec','frs_sec_base','framelen','framapto','framapfrom','xsch','ysch','size','xasp','yasp'):
        if k not in rf:continue
        x,t,key,w=rf[k]; fmt={'float':'f','short':'h','int':'i'}[types[t]]
        j[k]=struct.unpack_from('<'+fmt,b,off+x)[0]
    all_scene[name]=j
assert len(all_scene)==1
print(json.dumps(all_scene,indent=2,sort_keys=True))
