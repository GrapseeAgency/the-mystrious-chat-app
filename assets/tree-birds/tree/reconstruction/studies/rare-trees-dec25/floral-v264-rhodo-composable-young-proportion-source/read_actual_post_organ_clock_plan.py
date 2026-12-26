"""Exact future raw actual post-all319 native current source common-clock
planning. Same original targeted native semantic reader, only additionally
calculate exact dense V263 source key counts on actual read raw curves.
No Blender/native execution or scene writes. Source proof only."""
import struct,hashlib
from pathlib import Path
from audit_actual_legacy_action_roster import CambialKeys,dna,need,sha,integer,pointer,name
from audit_fast_actual_action_semantics import semantic_digest_named_curves,curve_rows,same_flat
from fast_exact_fcurve_clock_v264 import F,A,subdivisions_fast,key_rows_fast
def actual_post_organs_clock_plan(path,expected_sha):
 p=Path(path);need(p.is_absolute()and p.is_file()and not p.is_symlink()and 1_000_000<p.stat().st_size<96*1024**2 and sha(p)==expected_sha,'actual explicitly pinned local native input required');q=CambialKeys.__new__(CambialKeys);q.path=p;raw,sdna=dna(q);act={};cur={};keys={};paths={}
 def collect(c,n,p,t,k,b):
  if t==31:need(k==1 and n==352 and c==b'AC\0\0' and (integer(b,216),integer(b,232),integer(b,248))==(0,0,0)and pointer(b,256),'actual saved native source action not exact supported legacy')
  elif t==54:need(k==1 and n==120 and c==b'DATA','actual saved native source FCurve block differs')
  else:need(t==150 and n==k*72 and k>0 and c==b'DATA','actual source keyframe array differs')
  table={31:act,54:cur,150:keys}[t];need(p not in table,'duplicate actual saved action block');table[p]=b
 q.walk(lambda c,n,p,t,k:t in (31,54,150),collect)
 need(0<len(act)<3000 and 0<len(cur)==len(keys)<20000,'actual root scoped native action data bound')
 ptrs={pointer(b,88)for b in cur.values()};need(0 not in ptrs,'actual native FCurve RNA path pointer absent')
 def paths_get(c,n,p,t,k,b):
  need(p not in paths and 0<n<4096 and b'\0'in b,'actual saved native RNA path allocation differs');paths[p]=b.split(b'\0',1)[0].decode('utf8','strict')
 q.walk(lambda c,n,p,t,k:p in ptrs,paths_get);need(set(paths)==ptrs,'actual native path roster incomplete')
 used=set();uk=set();out={}
 for action_ptr,h in sorted(act.items(),key=lambda z:name(z[1],40,66)):
  an=name(h,40,66);need(an.startswith('AC')and an[2:]not in out,'actual unique old/native action names differ');an=an[2:];rows=[];ptr=pointer(h,256);prev=0
  while ptr:
   need(ptr in cur and ptr not in used,'actual original native linked FCurve roster differs');f=cur[ptr];used.add(ptr);need(pointer(f,8)==prev and not any(pointer(f,i)for i in (24,32,40,56))and struct.unpack_from('<h',f,78)[0]==0,'actual saved unsupported driver/modifier/native extrapolation/sampled path');kp=pointer(f,48);need(kp in keys and kp not in uk,'actual saved native ordinary key data chain differs');uk.add(kp);src=curve_rows(keys[kp]);need(len(src)==integer(f,64)and all(x['co'][0]<y['co'][0]for x,y in zip(src,src[1:])),'actual saved native curve key data source ordering differs');rows.append((paths[pointer(f,88)],integer(f,84),src));prev=ptr;ptr=pointer(f,0)
  need(prev==pointer(h,264)and len({(a,b)for a,b,c in rows})==len(rows)>0,'actual saved native source FCurve linked list or duplicate path/index mismatch')
  dense=[];changed=0;oldkeys=sum(len(r[2])for r in rows)
  for path0,idx,src in rows:
   if len(src)==1 or src[0]['co'][0]>=365 or same_flat(src):t=src
   else:_,__,t=key_rows_fast(src);changed+=1
   dense.append((path0,idx,t))
  out[an]=dict(actual_source_semantic_sha256=semantic_digest_named_curves(rows),curves=len(rows),original_keys=oldkeys,expected_dense_source_key_count=sum(len(r[2])for r in dense),actual_pure_source_changed_curve_count=changed,actual_pure_source_future_dense_float32_semantic_sha256=semantic_digest_named_curves(dense),path_index=[(a,b)for a,b,c in sorted(rows,key=lambda a:(a[0],a[1]))])
 need(len(used)==len(cur)and len(uk)==len(keys)and sha(p)==expected_sha,'actual full saved native source action data/custody differs')
 return out,dict(actual_source_sha256=expected_sha,actual_source_sdna_sha256=sdna,actual_source_decoded_bytes=raw,actual_source_action_count=len(act),actual_source_native_curve_count=len(cur))
