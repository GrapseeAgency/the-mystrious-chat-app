"""Read-only actual V7703 saved native SDNA name bound. V775 failure log
does not print actual postassign snapshot; discover definite metadata capacity
mismatch without running native or treating it as actual geometry verdict."""
import ast,hashlib,json,struct,sys
from pathlib import Path
import zstandard
def H(b):return hashlib.sha256(b).hexdigest()
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(out):
 here=Path(__file__).parent;root=here.parent.parent;parent=root/'euc-dec29-v7703-visible-broad-layer-v1/Eucalyptus-V7703-Actual-Broad-Visible-Weathered-Layers-F423.blend';held=root/'euc-dec29-v775-current-edge-material-74-v1/author.log';assert sha(parent)=='5446cd8caff6fa56157216a68ea50082fbec9581878de8b8bea8831564a50f95' and sha(held)=='9689db7280196a7509a817de508e34853658ac1f33d3be5a64951a5f7af55ed4';assert not (held.parent/'author-seal.json').exists()
 with parent.open('rb')as f:
  r=zstandard.ZstdDecompressor().stream_reader(f,read_across_frames=True);assert r.read(12)==b'BLENDER-v403';dna=None
  while h:=r.read(24):
   code,n,a,s,num=struct.unpack('<4siQii',h)
   if code==b'ENDB':break
   if code==b'DNA1':dna=r.read(n);assert len(dna)==n;break
   while n:k=min(n,2**20);assert len(r.read(k))==k;n-=k
 assert dna is not None;i=8
 def U():
  nonlocal i;t=struct.unpack_from('<I',dna,i)[0];i+=4;return t
 def strings(n):
  nonlocal i;z=[]
  for _ in range(n):j=dna.index(b'\0',i);z.append(dna[i:j].decode());i=j+1
  i=(i+3)//4*4;return z
 N=strings(U());assert dna[i:i+4]==b'TYPE';i+=4;T=strings(U());assert dna[i:i+4]==b'TLEN';i+=4;L=struct.unpack_from('<'+'H'*len(T),dna,i);i+=len(T)*2;i=(i+3)//4*4;assert dna[i:i+4]==b'STRC';i+=4;S=[]
 for _ in range(U()):
  t,n=struct.unpack_from('<HH',dna,i);i+=4;F=[]
  for _ in range(n):a,b=struct.unpack_from('<HH',dna,i);i+=4;F.append((T[a],N[b],L[a]))
  S.append((T[t],L[t],F))
 ids=next(x for x in S if x[0]=='ID');mat=next(x for x in S if x[0]=='Material');field=next(x for x in ids[2]if x[1].startswith('name['));assert field==('char','name[66]',1)and mat[2][0][0:2]==('ID','id');old=ast.parse((here/'native_eucalyptus_v773_actual_edge_material.py').read_text());name=next(ast.literal_eval(n.value)for n in old.body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id=='NEW');assert len(name.encode('ascii'))==83;new='V776 natural layered age cortex and edge microrelief';assert len(new.encode('ascii'))<=63
 q=dict(scope='Actual V7703 immutable Blender v403 SDNA ID.name 66-byte field shared by Material, two-byte ID prefix and NUL imply max63 user-name bytes. V775 requested83 ASCII bytes, which cannot fit this schema; failure log did not print actual postassign fingerprint, so this is definite name bound incompatibility, not proof it was the sole mismatch. V776 uses distinct 51-byte explicit name/readback before assignment and same entire exact snapshot check plus failure diff. No native launch or tolerance changes.',actual_master_sha256=sha(parent),actual_v775_hold_log_sha256=sha(held),actual_sdna_sha256=H(dna),actual_ID_name_field=field,actual_Material_first_field=mat[2][0],actual_old_name=name,actual_old_name_bytes=len(name.encode()),actual_native_max_name_bytes=63,actual_new_name=new,actual_new_name_bytes=len(new.encode()),actual_native_postassign_geometry_unobserved=True)
 out.write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print(H(out.read_bytes()),q['actual_new_name_bytes'])
if __name__=='__main__':main(Path(sys.argv[1]))
