"""Read-only actual R54 saved SDNA exact modifier/group identity and all
157 owner first-modifier links; no native launch or file edit."""
import argparse,json,hashlib,struct
from pathlib import Path
import zstandard
def H(x):return hashlib.sha256(x).hexdigest()
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def sdna(d):
    i=0
    def take(s):
        nonlocal i
        assert d[i:i+len(s)]==s;i+=len(s)
    def U():
        nonlocal i
        t=struct.unpack_from('<I',d,i)[0];i+=4;return t
    def strings(n):
        nonlocal i
        a=[]
        for _ in range(n):j=d.index(b'\0',i);a.append(d[i:j].decode());i=j+1
        i=(i+3)//4*4;return a
    take(b'SDNA');take(b'NAME');N=strings(U());take(b'TYPE');T=strings(U());take(b'TLEN');L=struct.unpack_from('<'+'H'*len(T),d,i);i+=len(T)*2;i=(i+3)//4*4;take(b'STRC');S=[]
    for _ in range(U()):
        t,n=struct.unpack_from('<HH',d,i);i+=4;F=[]
        for _ in range(n):a,b=struct.unpack_from('<HH',d,i);i+=4;F.append((T[a],N[b],L[a]))
        S.append((T[t],F,L[t]))
    assert S[426][0]=='NodesModifierData'and S[426][2]==184 and S[426][1][:2]==[('ModifierData','modifier',120),('bNodeTree','*node_group',544)] and S[356][0]=='ModifierData'and ('char','name[64]',1)in S[356][1]
    assert S[479][0]=='bNodeTree'and S[479][2]==544 and S[16][0]=='ID'and ('char','name[66]',1)in S[16][1] and S[660][0]=='Object'and ('ListBase','modifiers',16)in S[660][1]
def main(master,source,log,out):
    assert not out.exists()and sha(master)=='52cc02874ba546351337dfc3567746f6701c71ff2915363e141987d3e1567465';assert 'AssertionError' in log.read_text() and 'actual_cambium_stock.py", line 28' in log.read_text()
    p=json.load(open(source));assert p['actual_candidate_ready']and p['actual_source_object_count']==157;axes=[x['axis']for x in p['actual_source_rows']];wanted={'OBWood continuous bole · shared annual rings'if i==-1 else f'OBWood seamless proximal support {i:04d}'for i in axes};assert len(wanted)==157
    mods={};groups={};obs={};dna=None
    with master.open('rb')as f:
        r=zstandard.ZstdDecompressor().stream_reader(f,read_across_frames=True);assert r.read(12)==b'BLENDER-v403'
        while True:
            h=r.read(24)
            if not h:break
            c,n,a,s,num=struct.unpack('<4siQii',h)
            if c==b'ENDB':break
            if c==b'DNA1'or s==426 or c[:2]in (b'NT',b'OB'):
                x=r.read(n);assert len(x)==n
                if c==b'DNA1':dna=x
                elif s==426 and b'R54 editable packed native cambial correction' in x:assert a not in mods and num==1;mods[a]=x
                elif c[:2]==b'NT'and b'R54 literal source wood age binary interpolation' in x:assert s==479 and num==1;groups[a]=x
                elif c[:2]==b'OB':
                    name=x[40:106].split(b'\0')[0].decode()
                    if name in wanted:assert s==660 and name not in obs;obs[name]=x
            else:
                while n:k=min(n,2**20);assert len(r.read(k))==k;n-=k
    assert dna and len(mods)==len(obs)==157 and len(groups)==1;sdna(dna)
    ga,g=next(iter(groups.items()));name=g[40:106].split(b'\0')[0];assert name==b'NTR54 literal source wood age binary interpolation \xc2\xb7 shared and '
    rows=[];seen=set()
    for owner,x in sorted(obs.items()):
        first,last=struct.unpack_from('<QQ',x,520);assert first in mods and first not in seen;seen.add(first);m=mods[first];assert m[40:104].split(b'\0')[0]==b'R54 editable packed native cambial correction before existing h' and struct.unpack_from('<Q',m,120)[0]==ga
        if owner!='OBWood continuous bole · shared annual rings':assert last==first
        else:assert last!=first
        rows.append({'actual_owner_name':owner[2:],'actual_native_first_modifier_linked':True,'actual_native_shared_node_group_linked':True,'actual_native_owner_last_modifier_is_same':last==first,'actual_native_modifier_raw_block_sha256':H(m)})
    assert seen==set(mods)
    result={'scope':'Actual compressed R54 native saved SDNA exact names and identity, all157 actual owner first modifiers point to actual shared group. Original native static failed because full authored names were truncated in saved Blender name buffers. No native load/save.','actual_master_sha256':sha(master),'actual_original_failed_static_log_sha256':sha(log),'actual_original_failed_static_exit17_root_confirmed':True,'actual_exact_modifier_name':'R54 editable packed native cambial correction before existing h','actual_exact_node_group_rna_name':name[2:].decode(),'actual_exact_group_raw_block_sha256':H(g),'actual_source_packed_proof_sha256':sha(source),'actual_all_157_owner_links_exact':True,'actual_same_single_group_pointer_count':157,'actual_first_bole_modifier_precedes_old_hooks':True,'actual_owner_rows':rows}
    out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(sha(out),len(rows),repr(result['actual_exact_node_group_rna_name']),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('master','source','log','out')];q=a.parse_args();main(q.master,q.source,q.log,q.out)
