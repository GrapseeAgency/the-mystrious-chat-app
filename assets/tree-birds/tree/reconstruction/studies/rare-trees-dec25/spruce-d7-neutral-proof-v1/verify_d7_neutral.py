"""Exact native D7 local seekable-frame read-only metadata proof.
The previously neutral D6 source was preserved as relative UI field; no
compressed bytes are altered, no copy or native execution, no transfer.
Each decompressed frame is individually capped at 2 MiB.
"""
import bisect,hashlib,json,math,re,struct,sys
from pathlib import Path
import zstandard as z
H=lambda q:hashlib.sha256(q).hexdigest()
ORIG='4c822d0acfe5e0c898023b991cdb7cf75991fd0dc034c4e75ca678f3f58884e3'
RAW='401860fa40d8dfc92a6e6c0dfc93259162f2587512731493d34efc67e76ee9c2'
FIELD='69863f92c97b81c25611418b62f7acf019f2624aa06189ffa6f12b54591f7850'
SOURCE_N=23869062;RAW_N=290275125;FRAME_N=152;TABLE=23867829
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
def proof(path,baseproof,juvenile,continuity):
    assert z.__version__=='0.25.0'and z.ZSTD_VERSION==(1,5,7)
    assert path.is_file()and not path.is_symlink()and path.stat().st_size==SOURCE_N
    assert H(baseproof.read_bytes())=='6962724a56d040441783ed50845c2de19738130fd0348a9e11ee299210cd4926'
    assert H(juvenile.read_bytes())=='317940917662bd5f8ae1e7e82c546147e90454d019ffe65eec1a95120cbe866c'
    assert H(continuity.read_bytes())=='5e0483dbd28dd993cfc0c119ace96287c16ebb9ce22d72bfd0780ea9349c16f4'
    b,j,c=[json.loads(p.read_bytes())for p in (baseproof,juvenile,continuity)]
    assert b['verified']and j['verified']and b['sha256']==j['native_sha256']==c['D7_native_sha256']==ORIG
    assert c['D6_all_original_nonroot_receipt_fields_exact']and c['D6_entire_juvenile_receipt_exact_except_native_identity']and c['D6_mature_root_tip_and_radius_receipts_exact']
    payload=path.read_bytes();s=Seek(payload,ORIG);assert s.digest()==RAW
    marks=s.marker_stats();assert all(not marks[x]for x in MARKERS[:-1])and marks[b'/tmp/']==[231956]
    oldrow=scene=dna=None
    for b in s.blocks():
        code,n,ptr,t,c,lo,hi=b
        if lo<=FIELD_OFF<hi:assert oldrow is None;oldrow=b
        if lo<=231956<hi:assert scene is None;scene=b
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
    x=s.range(FIELD_OFF,FIELD_LEN);assert H(x)==FIELD and x==b'//'.ljust(FIELD_LEN,b'\0')
    code,n,_,t,c,lo,hi=scene;assert code==b'SC\0\0'and c==1 and T[SS[t][0]]=='Scene'and n==S[SS[t][0]]
    o,k,rt=field(t,'r','RenderData');ri=next(i for i,x in enumerate(SS)if x[0]==rt);o2,k2,_=field(ri,'pic[1024]','char')
    assert lo+o+o2==231956 and k2==1024 and s.range(231956,k2)==b'/tmp/'.ljust(k2,b'\0')
    assert H(path.read_bytes())==ORIG
    return dict(scope='Exact already-neutral D7 original local native master, read-only metadata/seekable-frame proof, no derivative or transfer; original independent stock readbacks already passed.',native_file=path.name,native_sha256=ORIG,native_bytes=SOURCE_N,decoded_sha256=RAW,decoded_bytes=RAW_N,compressed_frame_count=FRAME_N,seek_table_offset=TABLE,actual_max_raw_frame_bytes=max(x[1]for x in s.rows),maximum_admitted_per_frame_bytes=FRAME_MAX,recognized_private_path_markers_remaining=0,unchanged_generic_scene_factory_render_path=True,generic_scene_factory_render_field_offset=231956,metadata_relative_already=True,native_bytes_unchanged=True,derivative_required=False,sdna_verified=dict(struct='FileSelectParams',struct_bytes=2088,field='dir[1090]',offset_within_struct=96,decoded_file_byte_offset=FIELD_OFF,field_bytes=FIELD_LEN,exact_relative_field_sha256=FIELD),actual_prior_independent_base_sha256=H(baseproof.read_bytes()),actual_prior_independent_juvenile_sha256=H(juvenile.read_bytes()),actual_prior_continuity_sha256=H(continuity.read_bytes()))
if __name__=='__main__':
    assert len(sys.argv)==5
    print(json.dumps(proof(*map(Path,sys.argv[1:])),indent=2,sort_keys=True))
