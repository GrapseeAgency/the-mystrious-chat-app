import runpy,struct,math,re,hashlib,json,collections
from pathlib import Path
import sys
assert len(sys.argv)==2;b=Path(sys.argv[1]);helper=b/'maple-metadata-proof/clean_native_fileselect_metadata.py';assert hashlib.sha256(helper.read_bytes()).hexdigest()=='b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d';M=runpy.run_path(str(helper),run_name='e6_transform_readonly')
P=[b/'rainbow-eucalyptus/native-author-e5-neutral/Rainbow-Eucalyptus-Native-E5.blend',b/'rainbow-eucalyptus/native-author-guarded-e6-cache-legacy-v1/Rainbow-Eucalyptus-Native-E6.blend'];hashes=['0c6daa5bc3f60a8eff2957e05973f47450bc8a6f7a797afb308f475381e63f7e','98c7c5ba537bc327183b8c3a075ce9b50cf2c94168c73083fe80e94f58d9fe3d']
H=lambda p:hashlib.sha256(p).hexdigest()
def transform(path,sha):
 assert H(path.read_bytes())==sha
 raw=M['decode'](path);B=list(M['blocks'](raw));dna=next(q for q in B if q[0]==b'DNA1');N,T,S,SS=M['sdna'](raw[dna[-2]:dna[-1]])
 a=[(i,q)for i,q in enumerate(SS)if T[q[0]]=='Object'];assert len(a)==1
 i,(t,F)=a[0];off=0;D={}
 for x,k in F:
    nm=N[k];n=math.prod(int(y)for y in re.findall(r'\[(\d+)\]',nm))*(8 if '*'in nm else S[x]);D[nm]=(off,n,T[x]);off+=n
 assert off==1160
 fields=['loc[3]','dloc[3]','size[3]','dsize[3]','dscale[3]','rot[3]','drot[3]','quat[4]','dquat[4]','rotAxis[3]','drotAxis[3]','rotAngle','drotAngle','parentinv[4][4]','constinv[4][4]','rotmode','partype','par1','par2','par3','parsubstr[64]','transflag','protectflag','trackflag','upflag','type','restrictflag']
 assert all(x in D for x in fields) and 'matrix_local'not in D
 O=[q for q in B if q[0]==b'OB\0\0'];assert len(O)==6416 and all(q[3]==i and q[1]==1160 for q in O)
 names={q[2]:raw[q[-2]+40:q[-2]+106].split(b'\0',1)[0].decode()for q in O};assert len(names)==6416
 rows={}
 for q in O:
    pos=q[-2];r={k:raw[pos+D[k][0]:pos+D[k][0]+D[k][1]].hex()for k in fields}
    for k in ('*parent','*track','*proxy','*proxy_group','*proxy_from'):
        ptr=struct.unpack_from('<Q',raw,pos+D[k][0])[0];r[k]=names[ptr]if ptr else None
    for k in fields[:15]:
        v=struct.unpack('<'+'f'*(D[k][1]//4),bytes.fromhex(r[k]));assert all(math.isfinite(x)for x in v)
    rows[names[q[2]]]=r
 return rows,D,dict(raw_bytes=len(raw),raw_sha256=H(raw),object_count=len(O))
a,af,ap=transform(P[0],hashes[0]);z,zf,zp=transform(P[1],hashes[1])
assert af==zf and set(a)==set(z)
diff=[(k,[x for x in a[k]if a[k][x]!=z[k][x]])for k in a if a[k]!=z[k]]
assert not diff and ap['raw_bytes']==97615982 and ap['raw_sha256']=='5fb69d4e6f8414bbf47f0fd98324312547ff8490940a4dbe8b1d8641db3d9bc9'and zp['raw_bytes']==104665620 and zp['raw_sha256']=='404c38441135f55ee855cd59096dec8b5a8e53bbc56bfb7459ae696907886795'
ledger=H(json.dumps(a,sort_keys=True,separators=(',',':')).encode());assert ledger==H(json.dumps(z,sort_keys=True,separators=(',',':')).encode())=='2ce21bd8d61ad53e12af5210b20a8c4da8d30f924646d68761418e60498fc65a'
q=dict(scope='Exact saved Object SDNA source transform proof, not native evaluation acceptance; no source write.',old_E5_clean_sha256=hashes[0],existing_E6_authored_sha256=hashes[1],old_E5_decoded=ap,existing_E6_decoded=zp,actual_all_6416_saved_Object_persistent_transform_records_exact=True,actual_all_saved_transform_floats_finite=True,actual_saved_transform_differences=0,actual_saved_transform_identical_ledger_sha256=ledger,actual_SDna_Object_struct_size=1160,matrix_local_is_not_persisted_SDna_Object_field=True,actual_field_offsets={k:v for k,v in af.items()if k in next(iter(a.values()))})
print(json.dumps(q,sort_keys=True,indent=2))
