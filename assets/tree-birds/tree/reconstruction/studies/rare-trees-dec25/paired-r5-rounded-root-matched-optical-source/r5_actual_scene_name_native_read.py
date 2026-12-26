"""Read exact original author saved Scene ID.name directly, no native launch."""
import hashlib,json,struct,sys
from pathlib import Path
P=Path(__file__).resolve().parent;B=P.parent
sys.path.insert(0,str(B/"paired-fine-root-garden-r3-source-study"))
from selective_native_key_read import Source,parse_sdna
def dig(b):return hashlib.sha256(b).hexdigest()
M=B/"paired-r5-rounded-buttress-source-study"/"source-manifest.json"
C={"ginkgo":("autumn-gold-ginkgo-v52r5-rounded-root-bodies-native-author-first",72115862,"543a057960a4078ffee219d9c6519d8b7e45383f19030f349b004380f896c8aa","a5ed38417dfcc02cee7b24705b41d5bc4b754b4e19c978a8faf1251eb4ba22bd"),"sweetgum":("american-sweetgum-v41r5-rounded-root-bodies-native-author-first",47818500,"625a90e9f5204d446470f1beeaa9828cdb56123c033b730a6e5c0e1d67b46cdd","696f525d61f66b6a6cb2c9baa41b3600b552493e19cc6be62251b0ccb9c224cf")}
def scan(k):
 mb=M.read_bytes();assert dig(mb)=="78a30579702b1cfab14cb0d644932ec25f7814949229d637bf80aff6148813bf"
 m=json.loads(mb)["actual_parents"][k];d,n,h,ar=C[k];f=B/d/m["future_name"];b=f.read_bytes();assert f.name==m["future_name"] and len(b)==n and dig(b)==h
 ra=f.with_suffix(".author.json");assert ra.is_file() and dig(ra.read_bytes())==ar
 num,desc,magic=struct.unpack_from("<IBI",b,len(b)-9);t=len(b)-17-8*num
 assert desc==0 and magic==0x8f92eab1 and struct.unpack_from("<II",b,t)==(0x184d2a5e,9+8*num)
 rs=[struct.unpack_from("<II",b,t+8+8*j)for j in range(num)]
 s=Source(b,{"encoded_bytes":n,"encoded_sha":h,"decoded_bytes":sum(q[1]for q in rs),"frames":num})
 pos=12;blocks=[];dna=None
 assert s.take(0,12)==b"BLENDER-v403"
 while pos<s.raw[-1]:
  code,n,ptr,sd,items=struct.unpack("<4sIQII",s.take(pos,24));pos+=24;assert n<225000000 and pos+n<=s.raw[-1];blocks.append((code,n,ptr,sd,items,pos))
  if code==b"DNA1":dna=parse_sdna(s.take(pos,n))
  pos+=n
  if code==b"ENDB":break
 assert dna and pos==s.raw[-1]
 idn=next(x for x in dna if x[0]=="ID");scn=next(x for x in dna if x[0]=="Scene");idfield=next(x for x in scn[2] if x[1]=="id");nm=next(x for x in idn[2] if x[1]=="name[66]");out=[]
 for code,n,ptr,sd,items,pos in blocks:
  if code!=b"SC\0\0" or dna[sd][0]!="Scene":continue
  assert items==1 and n==scn[1]
  at=pos+idfield[2]+nm[2];q=s.take(at,nm[3]);assert q[:2]==b"SC";label=q[2:].split(b"\0",1)[0].decode("utf-8")
  out.append({"sdna_type":"Scene.ID.name[66]","decoded_field_offset":at,"field_sha256":dig(q),"actual_name":label,"actual_name_bytes":len(label.encode()),"exact_null_terminated":q.startswith(b"SC"+label.encode()+b"\0")})
 assert len(out)==1 and out[0]["exact_null_terminated"] and out[0]["actual_name"]==m["future_title"].encode()[:63].decode()
 return {"species":k,"master_sha256":h,"actual_master_filename":f.name,"exact_author_receipt_sha256":ar,"requested_scene_title":m["future_title"],"requested_title_bytes":len(m["future_title"].encode()),"actual_saved_scene_id":out[0],"decoded_native_frames":len(s.decoded),"scope":"Direct exact native Scene and actual author source, no Blender or geometry claim. The 63-byte name payload is truncated by Blender before original save."}
if __name__=="__main__":
 j={k:scan(k)for k in C};q=P/"R5-Actual-Scene-ID-Readback.json";x=json.dumps(j,sort_keys=True,indent=2);print(x)
 with q.open("x") as f:f.write(x)
 print(q.name,dig(q.read_bytes()))
