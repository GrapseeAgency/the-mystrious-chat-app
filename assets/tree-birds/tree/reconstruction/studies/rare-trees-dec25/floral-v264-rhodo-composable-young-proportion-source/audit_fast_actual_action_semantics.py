"""Pure exact accepted raw native original action semantics, not native
execution. Every actual old curve's key coordinate/path/interpolation
identity is retained as a compact digest. Faster identical dense V263
clock tested against original formula, exact full key construction on
stratified actual source curves (all Beziers), and every actual changed
curve's same-age physical samples. No predicted native proof or binary."""
import sys,json,struct,hashlib,collections,math
from pathlib import Path
from audit_actual_legacy_action_roster import dna,CambialKeys,P,PIN,PY,need,sha,integer,pointer,name,CLOCK
D=Path(__file__).resolve().parent
from fast_exact_fcurve_clock_v264 import old_age,new_frame,key_rows_fast,evaluator
from exact_fcurve_reparameterization import key_rows,segment_value_at
from juvenile_establishment_clock import old_age as old_age_reference,new_frame as new_frame_reference
MODES=('CONSTANT','LINEAR','BEZIER');ENUM={s:i for i,s in enumerate(MODES)}
def semantic_digest_named_curves(curves):
 h=hashlib.sha256()
 for path,idx,rows in sorted(curves,key=lambda a:(a[0],a[1])):
  p=path.encode('utf8');h.update(struct.pack('<I',len(p)));h.update(p);h.update(struct.pack('<iI',idx,len(rows)))
  for r in rows:h.update(struct.pack('<6fB',*r['co'],*r['left'],*r['right'],ENUM[r['interpolation']]))
 return h.hexdigest()
def curve_rows(b):
 out=[]
 for i in range(0,len(b),72):
  w=struct.unpack_from('<9f',b,i);m=b[i+48];need(m in (0,1,2),'actual unsupported native interpolation');out.append(dict(co=tuple(w[3:5]),left=tuple(w[:2]),right=tuple(w[6:8]),interpolation=MODES[m]))
 return out
def same_flat(rows):
 return all(r['co'][1]==rows[0]['co'][1]and(r['interpolation']!='BEZIER'or r['left'][1]==rows[0]['co'][1]==r['right'][1])for r in rows)
def main():
 need(sha(Path(sys.executable))==PY and sha(P)==PIN,'exact official pure source interpreter or native source changed');q=CambialKeys.__new__(CambialKeys);q.path=P;raw,sdna=dna(q);actions={};curves={};keys={};paths={}
 def get(c,n,p,t,k,b):
  table={31:actions,54:curves,150:keys}[t];need(p not in table,'duplicate actual raw source record');table[p]=b
 q.walk(lambda c,n,p,t,k:t in (31,54,150),get);need(len(actions)==1900 and len(curves)==len(keys)==13040,'actual prior source action roster count differs');names={pointer(b,88)for b in curves.values()};need(0 not in names,'actual old RNA path has empty pointer')
 def put(c,n,p,t,k,b):
  need(p not in paths and 0<n<4096 and b'\0'in b,'actual source RNA path allocation differs');paths[p]=b.split(b'\0',1)[0].decode('utf8','strict')
 q.walk(lambda c,n,p,t,k:p in names,put);need(set(paths)==names,'actual complete old named native RNA path roster differs')
 count=collections.Counter();old_x=set();new_x=set();sample_hash=hashlib.sha256();out=[];used=set();supported_error=0.;native_hold=[]
 fixed=(1.,20.5,58.25,85.,110.5,140.,180.,205.,220.5,263.,300.,335.,365.,407.,533.,720.)
 for p,h in sorted(actions.items(),key=lambda z:name(z[1],40,66)):
  an=name(h,40,66)[2:];ptr=pointer(h,256);before=[];after=[];M=collections.Counter();vis=[]
  while ptr:
   need(ptr not in used,'actual unique source action owner chain changed');used.add(ptr);f=curves[ptr];path=paths[pointer(f,88)];idx=integer(f,84);src=curve_rows(keys[pointer(f,48)]);need(len(src)==integer(f,64)and all(a['co'][0]<b['co'][0]for a,b in zip(src,src[1:])),'actual raw old native curve key geometry invalid');ptr=pointer(f,0);count['raw_curves']+=1;count['raw_keys']+=len(src);M['curves']+=1;M['old_keys']+=len(src);before.append((path,idx,src));old_x.update(r['co'][0]for r in src)
   if len(src)==1 or src[0]['co'][0]>=365 or same_flat(src):M['untouched_curves']+=1;after.append((path,idx,src));M['expected_new_keys']+=len(src);continue
   old,new,t=key_rows_fast(src);M['changed_curves']+=1;M['expected_new_keys']+=len(t);count['changed_curves']+=1;new_x.update(q['co'][0]for q in t)
   need(len(t)>=len(src),'original actual old source key anchors disappeared');oe=evaluator(old,src);ne=evaluator(new,t)
   samples=set(fixed)
   if all(r['interpolation']=='CONSTANT'for r in src):
    M['actual_discrete_curve_count']+=1
    for r in src:
     x=new_frame(r['co'][0]);samples.update(i for i in (math.floor(x)-1,math.floor(x),math.ceil(x),math.ceil(x)+1)if 1<=i<=720)
     # Native key times store float32. Record actual source integer-event
     # consistency requirement and any boundary risk; no hidden guess.
     y=struct.unpack('<f',struct.pack('<f',x))[0]
     if math.floor(x)!=math.floor(y)or math.ceil(x)!=math.ceil(y):native_hold.append((an,path,idx,r['co'][0],x,y))
   for q0 in sorted(samples):
    o=old_age(q0);a=oe(o);b=ne(q0);e=abs(a-b);supported_error=max(e,supported_error);need(e<=max(1e-10,1e-10*abs(a)),'actual same physical source-age curve pure exactness changed');count['same_age_source_witnesses']+=1
   # Full original slower exact segment rows on every actual Bezier and
   # deterministic stratified actual native source changed curve.
   if M['changed_curves']==1 and count['changed_curves']%3==0 or count['changed_curves']%43==0 or any(r['interpolation']=='BEZIER'for r in src):
    ro,rn,rt=key_rows(src);need((ro,rn,rt)==(old,new,t),'full original slow source segment and key math differs');count['full_slow_sample_actual_curves']+=1
    if any(r['interpolation']=='BEZIER'for r in src):count['full_slow_sample_actual_bezier_curves']+=1
    for q0 in fixed:
     need(oe(old_age(q0))==segment_value_at(ro,src,old_age_reference(q0))and ne(q0)==segment_value_at(rn,rt,q0),'actual fast binary segment search differs original reference evaluator')
    sample_hash.update(json.dumps([an,path,idx,t],separators=(',',':'),sort_keys=True).encode())
   after.append((path,idx,t))
  need(len({(a,b)for a,b,c in before})==len(before),'actual native action path/index identities must remain unique')
  out.append(dict(action=an,actual_old_native_source_semantic_sha256=semantic_digest_named_curves(before),actual_source_calculated_new_float32_semantic_sha256=semantic_digest_named_curves(after),**dict(M)))
 # Every actual old key time and every generated new key time, plus warp
 # interval interiors, match original clock scalar arithmetic exactly.
 old_x.update(o for f,o in CLOCK);new_x.update(f for f,o in CLOCK)
 for (f,o),(g,v)in zip(CLOCK,CLOCK[1:]):old_x.update((o+(v-o)*.17,o+(v-o)*.73));new_x.update((f+(g-f)*.17,f+(g-f)*.73))
 need(all(new_frame(x)==new_frame_reference(x)for x in old_x)and all(old_age(x)==old_age_reference(x)for x in new_x),'actual exact original dense biological age scalar arithmetic changed')
 need(len(used)==13040 and count['raw_keys']==323827 and len(out)==1900 and sha(P)==PIN,'actual exact old native source/curve roster/custody differs')
 rec=dict(scope='Actual old raw native named action semantics and pure fast identical original dense V263 source computation only. No native author, no predicted actual Blender post-save receipt, no sparse clock substitution. All original curve/value witnesses. Original actual wrap cases recorded, guard future actual native integer visibility checks remain required.',actual_original_native_sha256=PIN,actual_bundled_pure_python_sha256=PY,actual_original_source_sdna_sha256=sdna,actual_original_native_action_count=1900,source_pure_actual_native_curve_counts=dict(count),actual_old_source_time_scalar_equality_samples=len(old_x),actual_new_source_time_scalar_equality_samples=len(new_x),actual_fast_same_age_max_pure_error=supported_error,actual_full_slow_reference_curve_sample_sha256=sample_hash.hexdigest(),actual_source_calculated_native_discrete_integer_float32_boundary_risks=native_hold,actual_dense_source_clock_knot_count=len(CLOCK),actual_native_original_exact_action_semantic_ledger=out,actual_future_root_native_receipts_required=True)
 q=D/'v264-fast-exact-native-action-semantics-proof.json';need(not q.exists(),'fresh immutable actual source semantic proof only');q.write_text(json.dumps(rec,indent=2,sort_keys=True)+'\n');print(json.dumps(dict(path=q.name,bytes=q.stat().st_size,sha256=sha(q),counts=dict(count),old_scalar_times=len(old_x),new_scalar_times=len(new_x),exact_max_error=supported_error,integer_float32_boundary_risks=len(native_hold)),indent=2))
if __name__=='__main__':main()
