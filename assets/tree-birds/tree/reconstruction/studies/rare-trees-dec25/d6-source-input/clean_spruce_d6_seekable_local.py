"""D6 exact local metadata-only seekable-zstd hygiene proposal.
Does NOT use the old full-decode helper or change any of its caps. Each raw
frame individually bounded to 2 MiB; one current frame cached. No networking
or native execution or transfer. Separate local derivative only after owner
root approves this exact source. Original remains untouched.
"""
import bisect,hashlib,json,math,re,struct,sys
from pathlib import Path
import zstandard as z
H=lambda q:hashlib.sha256(q).hexdigest()
ORIG='83985f82d1e06d9f5b0431c7dd8d0c5e991bbd4fe65f3cd0188a5dee384ffef6'
RAW='8321c734e098170b41b86f9e39e129930ec7b537d1c675bb32bec7154cf73d18'
FIELD='4e90a36523905df4409b7763b7f12750cb6ed6f7062648be6a786e178e44a7ba'
SOURCE_N=24273514;RAW_N=290233221;FRAME_N=152;TABLE=24272281
FIELD_OFF=171624;FIELD_LEN=1090;FRAME_MAX=2*1024**2;MAX_SOURCE=32*1024**2
MARKERS=(b'/workspace/',b'/home/agent/',b'/root/',b'/usr/share/',b'/Users/',b'file:///',b'/tmp/')
class Seek:
    def __init__(self,payload,expected=None):
        self.payload=payload;assert len(payload)<MAX_SOURCE
        n,d,magic=struct.unpack_from('<IBI',payload,len(payload)-9);assert n==FRAME_N and d==0 and magic==0x8f92eab1
        self.table=len(payload)-9-n*8-8
        if expected is not None:assert len(payload)==SOURCE_N and H(payload)==expected and self.table==TABLE
        m,k=struct.unpack_from('<II',payload,self.table);assert m==0x184d2a5e and k==8*n+9
        self.rows=[struct.unpack_from('<II',payload,self.table+8+i*8)for i in range(n)]
        self.c=[0];self.r=[0]
        for a,b in self.rows:
            assert 0<a<=MAX_SOURCE and 0<b<=FRAME_MAX
            self.c.append(self.c[-1]+a);self.r.append(self.r[-1]+b)
        assert self.c[-1]==self.table and self.r[-1]==RAW_N
        self.i=-1;self.cache=b''
    def compressed(self,i):return self.payload[self.c[i]:self.c[i+1]]
    def raw(self,i):
        if self.i!=i:
            c=self.compressed(i);p=z.get_frame_parameters(c)
            assert p.content_size==self.rows[i][1] or p.content_size==z.CONTENTSIZE_UNKNOWN
            assert p.window_size<=FRAME_MAX and p.dict_id==0
            d=z.ZstdDecompressor(max_window_size=FRAME_MAX).decompress(c,max_output_size=FRAME_MAX,allow_extra_data=False)
            assert len(d)==self.rows[i][1];self.i=i;self.cache=d
        return self.cache
    def range(self,a,n):
        assert 0<=a<=RAW_N and 0<=n<=FRAME_MAX and a+n<=RAW_N
        if not n:return b''
        i=bisect.bisect_right(self.r,a)-1;b=a+n;l=[]
        while a<b:
            k=min(b,self.r[i+1]);l.append(self.raw(i)[a-self.r[i]:k-self.r[i]]);a=k;i+=1
        return b''.join(l)
    def blocks(self):
        assert self.range(0,12)==b'BLENDER-v403';p=12
        while p+24<=RAW_N:
            code,n,ptr,t,c=struct.unpack('<4siQii',self.range(p,24));a=p+24;b=a+n;assert n>=0 and b<=RAW_N
            yield code,n,ptr,t,c,a,b
            if code==b'ENDB':
                assert n==0 and b==RAW_N;return
            p=b
        raise ValueError('Missing exact native ENDB')
    def marker_stats(self):
        sites={s:[]for s in MARKERS};tail=b'';overlap=max(map(len,MARKERS))-1
        for i in range(FRAME_N):
            raw=self.raw(i);buf=tail+raw;base=self.r[i]-len(tail)
            for s in MARKERS:
                pos=-1
                while True:
                    pos=buf.find(s,pos+1)
                    if pos<0:break
                    if pos+len(s)>len(tail):sites[s].append(base+pos)
            tail=buf[-overlap:]
        return sites
    def digest(self):
        h=hashlib.sha256()
        for i in range(FRAME_N):h.update(self.raw(i))
        return h.hexdigest()
def sdna(raw):
    assert raw[:8]==b'SDNANAME';p=8
    def count():
        nonlocal p
        n=struct.unpack_from('<I',raw,p)[0];p+=4;return n
    def strings(n):
        nonlocal p
        out=[]
        for i in range(n):q=raw.index(0,p);out.append(raw[p:q].decode('ascii'));p=q+1
        p=(p+3)&~3;return out
    def tag(s):
        nonlocal p
        assert raw[p:p+4]==s;p+=4
    N=strings(count());tag(b'TYPE');T=strings(count());tag(b'TLEN')
    S=struct.unpack_from('<'+'H'*len(T),raw,p);p=(p+2*len(T)+3)&~3;tag(b'STRC')
    SS=[]
    for _ in range(count()):
        t,n=struct.unpack_from('<HH',raw,p);p+=4;f=[struct.unpack_from('<HH',raw,p+4*j)for j in range(n)];p+=4*n;SS.append((t,f))
    return N,T,S,SS
def verify_fields(s):
    assert s.digest()==RAW
    marks=s.marker_stats();assert len(marks[b'/workspace/'])==1 and marks[b'/workspace/'][0]==FIELD_OFF
    assert all(not marks[x]for x in MARKERS[1:-1]) and len(marks[b'/tmp/'])==1
    oldrow=scene=dna=None;tmp=marks[b'/tmp/'][0]
    for b in s.blocks():
        code,n,ptr,t,c,lo,hi=b
        if lo<=FIELD_OFF<hi:assert oldrow is None;oldrow=b
        if lo<=tmp<hi:assert scene is None;scene=b
        if code==b'DNA1':assert dna is None and n<FRAME_MAX;dna=s.range(lo,n)
    assert oldrow and scene and dna
    N,T,S,SS=sdna(dna)
    def field(index,name,typ):
        t,f=SS[index];cur=0;q=None
        for a,b in f:
            nm=N[b];ln=math.prod(int(x)for x in re.findall(r'\[(\d+)\]',nm))*(8 if '*'in nm else S[a])
            if nm==name:assert q is None and T[a]==typ;q=(cur,ln,a)
            cur+=ln
        assert cur==S[t]and q
        return q
    code,n,_,t,c,lo,hi=oldrow;assert code==b'DATA'and n==2088 and c==1 and T[SS[t][0]]=='FileSelectParams'and S[SS[t][0]]==2088
    o,k,_=field(t,'dir[1090]','char');assert (o,k)==(96,1090)and lo+o==FIELD_OFF
    before=s.range(FIELD_OFF,FIELD_LEN);assert H(before)==FIELD and before.split(b'\0',1)[0].startswith(b'/workspace/')and before.split(b'\0',1)[0].endswith(b'/home')
    assert before==before.split(b'\0',1)[0].ljust(FIELD_LEN,b'\0')
    code,n,_,t,c,lo,hi=scene;assert code==b'SC\0\0'and c==1 and T[SS[t][0]]=='Scene'and n==S[SS[t][0]]
    o,k,rt=field(t,'r','RenderData');ri=next(i for i,x in enumerate(SS)if x[0]==rt);o2,k2,_=field(ri,'pic[1024]','char')
    assert lo+o+o2==tmp and k2==1024 and s.range(tmp,k2)==b'/tmp/'.ljust(k2,b'\0')
    i=bisect.bisect_right(s.r,FIELD_OFF)-1;assert i==3 and FIELD_OFF+FIELD_LEN<=s.r[i+1]and s.r[i]==12444 and s.c[i]==1686
    return i,FIELD_OFF-s.r[i],before,tmp
def neutral_plan(s):
    i,j,past,tmp=verify_fields(s);new=b'//'.ljust(FIELD_LEN,b'\0');h=hashlib.sha256()
    for k in range(FRAME_N):
        q=s.raw(k)
        if k==i:q=q[:j]+new+q[j+FIELD_LEN:]
        h.update(q)
    digest=h.hexdigest();assert digest=='3633cdeddabd8567c77b88141ff45920a6ab084a37e0386b9df92704717baf70'
    return i,j,new,tmp,digest
def clean(src,dst,receipt):
    assert z.__version__=='0.25.0'and z.ZSTD_VERSION==(1,5,7)
    assert src.is_file()and not src.is_symlink()and not dst.exists()and not receipt.exists()and dst.parent.is_dir()and src.parent.resolve()!=dst.parent.resolve()
    original=src.read_bytes();s=Seek(original,ORIG);i,j,new,tmp,digest=neutral_plan(s);o=s.raw(i);raw=o[:j]+new+o[j+FIELD_LEN:];assert len(raw)==len(o)
    assert raw[:j]==o[:j]and raw[j+FIELD_LEN:]==o[j+FIELD_LEN:]
    oldparam=z.get_frame_parameters(s.compressed(i));assert oldparam.dict_id==0
    codec=z.ZstdCompressor(level=5,threads=0,write_checksum=oldparam.has_checksum,write_content_size=oldparam.content_size!=z.CONTENTSIZE_UNKNOWN)
    # Every other compressed frame is byte-identical. Only table compressed
    # size of frame 3 changes, not any raw length or other recipe field.
    c=codec.compress(raw);rows=s.rows.copy();rows[i]=(len(c),len(raw))
    table=struct.pack('<II',0x184d2a5e,FRAME_N*8+9)+b''.join(struct.pack('<II',*q)for q in rows)+struct.pack('<IBI',FRAME_N,0,0x8f92eab1)
    payload=b''.join(c if k==i else s.compressed(k)for k in range(FRAME_N))+table
    check=Seek(payload)
    assert check.digest()==digest and check.range(FIELD_OFF,FIELD_LEN)==new
    for k in range(FRAME_N):
        a,b=s.raw(k),check.raw(k)
        if k!=i:assert a==b and s.compressed(k)==check.compressed(k)
        else:assert a[:j]==b[:j]and a[j+FIELD_LEN:]==b[j+FIELD_LEN:]and b[j:j+FIELD_LEN]==new
    marks=check.marker_stats();assert all(not marks[x]for x in MARKERS[:-1])and marks[b'/tmp/']==[tmp]
    assert H(src.read_bytes())==ORIG and len(payload)<MAX_SOURCE
    with dst.open('xb')as f:f.write(payload)
    assert dst.read_bytes()==payload and H(src.read_bytes())==ORIG
    q=dict(scope='Exact local metadata-only seekable frame derivative; no native reopen by this method; no transfer.',source_file=src.name,source_sha256=ORIG,source_bytes=SOURCE_N,source_decoded_sha256=RAW,source_decoded_bytes=RAW_N,target_file=dst.name,target_bytes=len(payload),target_sha256=H(payload),target_decoded_sha256=digest,target_decoded_bytes=RAW_N,source_max_admitted_frame_bytes=FRAME_MAX,all_other_decoded_bytes_equal=True,all_other_151_compressed_frames_equal=True,different_decoded_bytes=sum(a!=b for a,b in zip(o[j:j+FIELD_LEN],new)),recognized_private_path_markers_remaining=0,unchanged_generic_scene_factory_render_path=True,original_verified_unchanged=True,sdna_verified=dict(struct='FileSelectParams',struct_bytes=2088,field='dir[1090]',offset_within_struct=96,decoded_file_byte_offset=FIELD_OFF,field_bytes=FIELD_LEN),compression=dict(level=5,threads=0,frame_checksum=oldparam.has_checksum,content_size=oldparam.content_size!=z.CONTENTSIZE_UNKNOWN,zstd_version=list(z.ZSTD_VERSION)),native_reopen_required=True)
    with receipt.open('x')as f:json.dump(q,f,indent=2);f.write('\n')
if __name__=='__main__':
    # Explicitly root-run only after review; no automatic authoring, render or transfer.
    assert len(sys.argv)==4;clean(*map(Path,sys.argv[1:]))
