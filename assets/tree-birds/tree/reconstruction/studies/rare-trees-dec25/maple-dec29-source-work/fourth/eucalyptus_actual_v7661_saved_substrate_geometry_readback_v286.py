"""Read only immutable V7661 Blender SDNA/CustomData bytes, exact saved two
physical paper position+face geometry checked against independent V7661 stock
geometry hash (no native launch or file edit). No guessed coordinate cast."""
import argparse,hashlib,json,struct,sys
from pathlib import Path
import numpy as np,zstandard
R=Path('/workspace/shared/rare-trees-dec25/eucalyptus-github-reconstruction-r1');sys.path.insert(0,str(R));from audit_v68_actual_juvenile_leaf_attachment_and_branch_architecture import check_dna
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(master,seal,receipt,out):
 assert sha(master)=='57841b82c19636740ed5c4361b2b13790b08fe34fd3ee0ecfb0b6bfba49e7055' and sha(seal)=='7233f6d846651b9176c33f024a66a8a5e6849f40ee22380fb979af856bebdea5';s=json.loads(seal.read_bytes());assert s['actual_independent_stock_pass'] and sha(receipt)==s['stock_receipt_sha256'];q=json.loads(receipt.read_bytes());assert q['actual_master_sha256']==sha(master) and q['actual_new_paper_count']==2 and q['mode']=='stock';wanted={'MEV7661 actual visible-front broad older cortex ribbon '+str(i):i for i in (3004000,3004001)};target={};layers={};data={};dna=None
 with master.open('rb')as f:
  r=zstandard.ZstdDecompressor().stream_reader(f,read_across_frames=True);assert r.read(12)==b'BLENDER-v403'
  while(h:=r.read(24)):
   code,n,a,s,num=struct.unpack('<4siQii',h)
   if code==b'ENDB':break
   if code==b'DNA1'or s in (328,160)or a in data:
    b=r.read(n);assert len(b)==n
    if code==b'DNA1':dna=b
    elif s==328:
     name=b[40:106].split(bytes([0]))[0].decode()
     if name in wanted:
      v,e,f,l=struct.unpack_from('<iiii',b,240);assert v==550 and f==1096 and l==3288;i=wanted[name];off=struct.unpack_from('<Q',b,256)[0];vl=struct.unpack_from('<Q',b,264)[0];ll=struct.unpack_from('<Q',b,1008)[0];target[i]=dict(v=v,f=f,l=l,off=off,vl=vl,ll=ll);layers[vl]=(i,'position');layers[ll]=(i,'.corner_vert');data[off]=None
    elif s==160 and a in layers:
     i,name=layers[a];found=[]
     for k in range(num):
      y=b[k*120:(k+1)*120];nm=y[32:100].split(bytes([0]))[0].decode()
      if nm==name:
       ptr=struct.unpack_from('<Q',y,104)[0];assert ptr not in data;data[ptr]=None;target[i][name]=ptr;found.append(ptr)
     assert len(found)==1,(i,name,[(b[k*120+32:k*120+100].split(bytes([0]))[0])for k in range(num)])
    elif a in data:assert data[a]is None;data[a]=b
   else:
    while n:k=min(n,2**20);assert len(r.read(k))==k;n-=k
 assert dna is not None and len(target)==2 and all(x is not None for x in data.values());check_dna(dna);out.mkdir(exist_ok=False);records=[]
 for i,r in sorted(target.items()):
  V=np.frombuffer(data[r['position']],'<f4').reshape(550,3);off=np.frombuffer(data[r['off']],'<i4');corner=np.frombuffer(data[r['.corner_vert']],'<i4');assert len(off)==1097 and len(corner)==3288 and off[0]==0 and off[-1]==3288 and np.array_equal(np.diff(off),np.full(1096,3,'i4'));F=[tuple(corner[a:b].tolist())for a,b in zip(off,off[1:])];fact=next(x for x in q['actual_new_paper_stock']if x['actual_paper_id']==i);assert H(V.tobytes()+raw(F))==fact['new_paper_geometry_sha256'] and len(V)==fact['actual_native_vertex_count'] and len(F)==fact['actual_native_face_count'];b=V.astype('<f8').tobytes();f=raw(F);(out/f'paper{i}.f64').write_bytes(b);(out/f'paper{i}-faces.json').write_bytes(f);records.append(dict(actual_paper_id=i,actual_saved_f32_vertex_sha256=H(V.tobytes()),actual_saved_f64_vertex_sha256=H(b),actual_native_stock_combined_geometry_sha256=fact['new_paper_geometry_sha256'],actual_source_faces_sha256=H(f),actual_matched_stock_geometry=True))
 p=dict(scope='Actual immutable V7661 saved raw mesh positions and triangle topology independently match exact actual native V7661 stock world geometry for both named no-modifier identity-transform physical substrates; no native launch.',actual_master_sha256=sha(master),actual_independent_stock_seal_sha256=sha(seal),actual_stock_receipt_sha256=sha(receipt),actual_rows=records);(out/'actual-v7661-saved-substrate-readback-proof.json').write_bytes(raw(p));print(json.dumps(p,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('master','seal','receipt','out')];a=p.parse_args();main(a.master,a.seal,a.receipt,a.out)
