"""Read-only metadata neutrality witness for actual Japanese Maple V9.1.
Existing authored native master is already relative. No derivative/save, native
launch, external transfer or original file change.
"""
import sys,hashlib,json,math,re,struct,runpy
from pathlib import Path
def H(x):return hashlib.sha256(x).hexdigest()
def verify(src,helper,receipt):
    src=Path(src);helper=Path(helper);receipt=Path(receipt)
    assert src.is_file()and not src.is_symlink()and H(src.read_bytes())=='0ca302fbc07001b29cf9b79d590fc1f35a3ce3f60b786b23040e6da0874f8823'and src.stat().st_size==21710677
    assert H(helper.read_bytes())=='b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d'
    assert H(receipt.read_bytes())=='8763711789731cad6f980dd87813103972f0a30c6067abbba02869eab4fbe7a0'
    pr=json.loads(receipt.read_bytes());assert pr['independent_reopen'] and pr['native_sha256']==H(src.read_bytes()) and pr['native_bytes']==src.stat().st_size
    p=runpy.run_path(str(helper),run_name='maple_v91_readonly_parser');raw=p['decode'](src);assert len(raw)==49465778 and H(raw)=='f89b554f00d580bc7558c268fdb2a2cfd7bcaed517314685ccb0193ac71f7580'
    B=list(p['blocks'](raw));d=next(q for q in B if q[0]==b'DNA1');N,T,S,SS=p['sdna'](raw[d[-2]:d[-1]])
    def field(i,n,typ):
        cur=0;ret=None
        for a,b in SS[i][1]:
            nm=N[b];size=math.prod(int(x)for x in re.findall(r'\[(\d+)\]',nm))*(8 if '*'in nm else S[a])
            if nm==n:assert T[a]==typ and ret is None;ret=(cur,size,a)
            cur+=size
        assert cur==S[SS[i][0]]and ret
        return ret
    q=[q for q in B if T[SS[q[3]][0]]=='FileSelectParams'];assert len(q)==1
    code,k,_,ti,c,lo,hi=q[0];assert code==b'DATA'and k==2088 and c==1
    i,n,_=field(ti,'dir[1090]','char');assert (i,n)==(96,1090)and lo+i==171816
    a=raw[lo+i:lo+i+n];assert a==b'//'.ljust(n,b'\0')and H(a)=='69863f92c97b81c25611418b62f7acf019f2624aa06189ffa6f12b54591f7850'
    sc=[q for q in B if q[0]==b'SC\0\0'and T[SS[q[3]][0]]=='Scene'];assert len(sc)==1
    q=sc[0];i,n,j=field(q[3],'r','RenderData');ri=next(z for z,v in enumerate(SS)if v[0]==j);k,n0,_=field(ri,'pic[1024]','char');off=q[-2]+i+k;assert off==232148 and n0==1024
    a0=raw[off:off+n0];assert a0[:3]==b'//\0' and [i for i,v in enumerate(a0)if v and i>2]==[3,4] and H(a0)=='02ee581fd5f345a3ccc391bf977d0dd02f5b93ce265eba01b2717f615fa72193'
    forbidden=(b'/workspace/',b'/home/agent/',b'/root/',b'/usr/share/',b'/Users/',b'file:///',b'/tmp/')
    assert all(x not in raw for x in forbidden)
    return dict(scope='Read-only actual V9.1 native metadata neutrality. Original is exact already-relative author master; no copy/recompression/derivative required.',native_file=src.name,native_bytes=21710677,native_sha256=pr['native_sha256'],native_decoded_bytes=len(raw),native_decoded_sha256=H(raw),actual_independent_native_reopen_sha256=H(receipt.read_bytes()),file_select_params=dict(field='dir[1090]',struct='FileSelectParams',struct_bytes=2088,byte_offset_within_struct=96,decoded_file_byte_offset=171816,field_bytes=1090,relative_value='//',field_sha256=H(a)),scene_render_path=dict(field='Scene.r.pic[1024]',relative_value='//',decoded_file_byte_offset=232148,field_sha256=H(a0),post_nul_nonzero_bytes=2,post_nul_nonzero_offsets=[3,4],no_recognized_private_path_marker=True),recognized_private_path_markers_remaining=0,original_native_already_neutral=True,original_source_bytes_unchanged=True,actual_same_neutral_native_independent_reopen_verified=True,no_derivative_needed=True)
if __name__=='__main__':
    assert len(sys.argv)==4
    print(json.dumps(verify(*sys.argv[1:]),indent=2,sort_keys=True))
