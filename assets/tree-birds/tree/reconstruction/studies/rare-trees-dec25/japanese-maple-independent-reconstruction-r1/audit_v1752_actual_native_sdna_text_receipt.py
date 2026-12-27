"""Read-only exact saved actual compressed Blender V1752 Text receipt.
The actual Text ID name is truncated by ID.name[66]; verify BHEAD links to
one exact TextLine and its payload, without launching or editing Blender.
Requires ordinary Python zstandard in the pure source environment."""
from pathlib import Path
import argparse,hashlib,json,struct
import zstandard
def H(x):return hashlib.sha256(x).hexdigest()
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def blocks(path):
    with path.open('rb')as f:
        r=zstandard.ZstdDecompressor().stream_reader(f,read_across_frames=True);assert r.read(12)==b'BLENDER-v403'
        while True:
            h=r.read(24)
            if not h:break
            assert len(h)==24;code,n,addr,sdna,num=struct.unpack('<4siQii',h);assert n>=0
            if code==b'ENDB':break
            if code in (b'DNA1',b'DATA')and n<=300000 or code[:2]==b'TX':
                x=r.read(n);assert len(x)==n;yield code,addr,sdna,num,x
            else:
                while n:k=min(n,2**20);assert len(r.read(k))==k;n-=k
def sdna(d):
    i=0
    def take(s):
        nonlocal i
        assert d[i:i+len(s)]==s;i+=len(s)
    def U():
        nonlocal i
        q=struct.unpack_from('<I',d,i)[0];i+=4;return q
    def strings(n):
        nonlocal i
        r=[]
        for _ in range(n):j=d.index(b'\0',i);r.append(d[i:j].decode());i=j+1
        i=(i+3)//4*4;return r
    take(b'SDNA');take(b'NAME');N=strings(U());take(b'TYPE');T=strings(U());take(b'TLEN');L=struct.unpack_from('<'+'H'*len(T),d,i);i+=len(T)*2;i=(i+3)//4*4;take(b'STRC');S=[]
    for _ in range(U()):
        t,n=struct.unpack_from('<HH',d,i);i+=4;F=[]
        for _ in range(n):a,b=struct.unpack_from('<HH',d,i);i+=4;F.append((T[a],N[b],L[a]))
        S.append((T[t],F,L[t]))
    assert S[829][0]=='Text'and S[829][2]==280 and S[828][0]=='TextLine'and S[828][2]==40 and ('char','name[66]',1)in S[16][1]
    assert S[829][1][0]==('ID','id',208)and ('ListBase','lines',16)in S[829][1]and ('char','*line',1)in S[828][1]
    return S
def main(master,oldstock,out):
    assert not out.exists()and sha(master)=='bc78c6a11e570484d96579e93e829c3fad9cd5678916bb0a58e7ff0e6d39e3ef'
    tx=dna=None;lineaddr=None;lines={};data={}
    for code,addr,s,num,x in blocks(master):
        if code==b'DNA1':dna=x
        if code[:2]==b'TX' and x[40:106].split(b'\0')[0]==b'TXV1752 literal native lineage and physical artistic source recei':
            assert tx is None and s==829 and num==1;tx=x;lineaddr=struct.unpack_from('<Q',x,232)[0];assert struct.unpack_from('<Q',x,240)[0]==lineaddr
        if code==b'DATA' and s==828 and len(x)==40:lines[addr]=x
        if code==b'DATA' and b'actual_old_native560_shape_source_key_hashes' in x and b'actual_previous_native_master_sha256' in x:data[addr]=x
    assert tx is not None and dna is not None and lineaddr in lines;sdna(dna);line=lines[lineaddr];assert struct.unpack_from('<Q',line,0)[0]==struct.unpack_from('<Q',line,8)[0]==0;addr=struct.unpack_from('<Q',line,16)[0];ln=struct.unpack_from('<i',line,32)[0];raw=data[addr];assert raw[ln]==0
    content=raw[:ln];assert ln==39149 and H(content)=='7e084287006393e7882567adabd584860c8e462c9c26a5ace891a42fe1c475ed'
    p=json.loads(content);o=json.load(open(oldstock));assert p['actual_old_native560_shape_source_key_hashes']==o['actual_native_shape_key_hashes']+o['actual_native_v173_sparse_key_hashes'] and len(p['actual_old_native560_shape_source_key_hashes'])==560 and p['actual_previous_native_master_sha256']=='cd3a56e50acc7ab2526b0f21afb18f0a6bc2caa529dfe47d0d6f68a62da09d7e'
    out.write_bytes(content);print(H(content),H(tx),H(line),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('master','oldstock','out')];q=a.parse_args();main(q.master,q.oldstock,q.out)
