"""Pure read-only exact accepted Rhodo V24731 action/storage census.
No Blender import, native execution, opaque transfer or source edit.
Target only actual legacy bAction/FCurve/BezTriple SDNA data to estimate
genuinely bounded disjoint common biological-age clock author scopes.
No actual retimed master or native action verification claim."""
import sys,math,struct,hashlib,json,collections,bisect,re
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent;sys.path.insert(0,str(R/'floral-v245-young-branch-anatomy-source'));sys.path.insert(0,str(R/'floral-v263-rhododendron-living-juvenile-proportions-source'))
for x in (R/'floral-pair-engine-v2.3-root-ribs',R/'floral-pair-engine-v2.2-root-bark',R/'floral-pair-engine-v2.1-anatomy-codec'):
 if x.is_dir():sys.path.insert(0,str(x))
from read_current_v2441_cambial_keys import CambialKeys,integer,pointer,name,need,sha
from juvenile_establishment_clock import CLOCK
P=R/'rhododendron-arboreum/native-v24731-living-cambium-owner-clean/Rhododendron-Arboreum-Crimson-Corymb-v2.4.7.3.1-Living-Cambium-Owner-Continuity.blend';PIN='8915716d147a68f3860437f54f823e1d7f5904ecb45470811eb5743293695f4d';PY='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85'
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def dna(q):
 a=[];raw=q.walk(lambda c,n,p,t,k:c==b'DNA1',lambda c,n,p,t,k,b:a.append(b));need(len(a)==1,'exact SDNA native base source');d=a[0]
 def align(n):return(n+3)&~3
 def strings(p,tag):
  need(d[p:p+4]==tag,'source DNA tags changed');n=integer(d,p+4);p+=8;rs=[]
  for _ in range(n):end=d.index(b'\0',p);rs.append(d[p:end].decode('ascii'));p=end+1
  return rs,align(p)
 ns,p=strings(4,b'NAME');ts,p=strings(p,b'TYPE');need(d[p:p+4]==b'TLEN','source DNA types');p+=4;ls=struct.unpack_from('<'+'H'*len(ts),d,p);p=align(p+2*len(ts));need(d[p:p+4]==b'STRC','source SDNA structures');p+=4;count=integer(d,p);p+=4;w={}
 for i in range(count):
  t,nf=struct.unpack_from('<HH',d,p);p+=4;off=0;fs={}
  for _ in range(nf):
   ti,ni=struct.unpack_from('<HH',d,p);p+=4;n=ns[ni];s=(8 if '*' in n else ls[ti])*math.prod(int(k)for k in re.findall(r'\[(\d+)\]',n));fs[n]=(ts[ti],off,s);off+=s
  if ts[t] in ('ID','bAction','FCurve','BezTriple'):need(off==ls[t],'exact DNA struct padding unsafe');w[ts[t]]=(i,off,fs)
 expected={'ID':(16,208,{'name[66]':(40,66)}),'bAction':(31,352,{'id':(0,208),'layer_array_num':(216,4),'slot_array_num':(232,4),'strip_keyframe_data_array_num':(248,4),'curves':(256,16)}),'FCurve':(54,120,{'*next':(0,8),'*prev':(8,8),'*driver':(24,8),'modifiers':(32,16),'*bezt':(48,8),'*fpt':(56,8),'totvert':(64,4),'extend':(78,2),'array_index':(84,4),'*rna_path':(88,8)}),'BezTriple':(150,72,{'vec[3][3]':(0,36),'ipo':(48,1)})}
 for ty,(typ,n,fs)in expected.items():
  need(w[ty][:2]==(typ,n)and all(w[ty][2][f][1:]==v for f,v in fs.items()),'actual old supported legacy native SDNA fields changed')
 return raw,hashlib.sha256(d).hexdigest()
def reduced_clock():
 # Distinct future optional new exact same physical development warp;
 # minimum necessary old dense V263 affine knots. Preserve all source
 # milestone physical ages; remove only near-collinear intermediate points
 # with conservative <=0.20 old frames absolute error across entire
 # original piecewise linear source via its exact extrema at original knots.
 req={1,36,85,140,180,205,220,263,300,335,365,720};src={f:old for f,old in CLOCK};selected=set(req)
 def refine(a,b):
  c=[(abs(old-(src[a]+(src[b]-src[a])*(f-a)/(b-a))),f)for f,old in CLOCK if a<f<b]
  if not c:return
  e,k=max(c)
  if e>.20:selected.add(k);refine(a,k);refine(k,b)
 for a,b in zip(sorted(req),sorted(req)[1:]):refine(a,b)
 new=tuple((f,src[f])for f in sorted(selected))
 err=[]
 for f,o in CLOCK:
  j=max(0,min(len(new)-2,bisect.bisect_right([x[0]for x in new],f)-1));a,b=new[j];c,d=new[j+1];err.append(abs(o-(b+(d-b)*(f-a)/(c-a))))
 need(max(err)<=.2 and all(src[f]==o for f,o in new) and all(f in selected for f in req),'optional reduced biological clock changed source landmark/calibration')
 return new,max(err)
def main():
 need(sha(Path(sys.executable))==PY and P.is_file()and not P.is_symlink()and sha(P)==PIN,'exact accepted native source or official pure Python input differs')
 q=CambialKeys.__new__(CambialKeys);q.path=P;raw,dna_sha=dna(q);act={};cur={};keys={};extra={}
 # All actual previous raw source bAction, FCurve and BezTriple records.
 # Body/native geometry is not read, modified or materialized.
 def collect(c,n,p,t,k,b):
  if t==31:
   need(k==1 and n==352 and c==b'AC\0\0'and p not in act and (integer(b,216),integer(b,232),integer(b,248))==(0,0,0)and pointer(b,256),'actual old action not exact legacy list')
   act[p]=b
  elif t==54:
   need(k==1 and n==120 and p not in cur and c==b'DATA','actual old FCurve exact legacy block differs');cur[p]=b
  elif t==150:
   need(n==k*72 and k>0 and p not in keys and c==b'DATA','actual old source BezTriple native data block differs');keys[p]=b
  else:raise RuntimeError('unexpected source exact legacy block type')
 q.walk(lambda c,n,p,t,k:t in (31,54,150),collect);need(len(act)==1900 and len(cur)==len(keys)==13040,'actual exact native source legacy action/curve identity census differs')
 new,err=reduced_clock();dense=[o for f,o in CLOCK];sparse=[o for f,o in new];tot=collections.Counter();owned=set();used=set();rows=[];mode=collections.Counter();bad=[];badext=[];source_name=set()
 def crossing(a,b,ls):return bisect.bisect_left(ls,b)-bisect.bisect_right(ls,a)
 for p,h in sorted(act.items(),key=lambda z:name(z[1],40,66)):
  s=name(h,40,66);need(s.startswith('AC')and s[2:] not in source_name,'actual unique old action ID names differ');s=s[2:];source_name.add(s);ptr=pointer(h,256);prev=0;end=pointer(h,264);M=collections.Counter();hc=hashlib.sha256()
  while ptr:
   need(ptr in cur and ptr not in owned,'actual uniquely linked old FCurve chain invalid');fc=cur[ptr];owned.add(ptr);need(pointer(fc,8)==prev and not any(pointer(fc,x)for x in (24,32,40,56)) and struct.unpack_from('<h',fc,78)[0]==0,'actual unsupported old driver/modifier/sample/extrapolation');kp=pointer(fc,48);n=integer(fc,64);need(kp in keys and kp not in used and n*72==len(keys[kp]),'actual source native keyframe array differs');used.add(kp);b=keys[kp];rows0=[];hc.update(struct.pack('<i',integer(fc,84)));hc.update(b)
   for i in range(n):
    w=struct.unpack_from('<9f',b,i*72);ty=b[i*72+48];need(ty in (0,1,2),'actual unsupported old native interpolation code');mode[ty]+=1;rows0.append((w[3],w[4],w[0],w[1],w[6],w[7],ty))
   need(all(x[0]<y[0]for x,y in zip(rows0,rows0[1:])),'actual native source action knot order differs');M['curves']+=1;M['prior_keys']+=n;M['dense_keys']+=n;M['sparse_keys']+=n
   first=rows0[0];flat=all(x[1]==first[1]and (x[6]!=2 or x[3]==first[1]==x[5])for x in rows0)
   if n>1 and first[0]<365 and not flat:
    M['active_curves']+=1
    for a,z in zip(rows0,rows0[1:]):
     if a[6]==2:
      if not(a[0]-1e-10<=a[4]<=z[0]+1e-10 and a[0]-1e-10<=z[2]<=z[0]+1e-10):bad.append((s,integer(fc,84),a[0],z[0]))
      segmentflat=a[1]==z[1]==a[5]==z[3]
     else:segmentflat=a[6]==0 or a[1]==z[1]
     if not segmentflat:M['dense_keys']+=crossing(a[0],z[0],dense);M['sparse_keys']+=crossing(a[0],z[0],sparse)
   prev=ptr;ptr=pointer(fc,0)
  need(prev==end,'actual legacy exact old FCurve linked list end differs');tot.update(M);rows.append(dict(action=s,**dict(M),exact_original_raw_key_record_sha256=hc.hexdigest()))
 need(len(owned)==len(cur)and len(used)==len(keys)and sha(P)==PIN,'actual complete source roster/immutable file differs')
 # Disjoint genuine original action batches; actual native new leaf actions
 # not here and must later be assigned separately from actual new custody.
 # No scope claim of final globally synchronized timeline yet. Use measured
 # exact old source key and estimated new expansion as batching weight.
 cap=12000;batches=[];batch=[];count=0
 for r in rows:
  weight=max(r['dense_keys'],r['prior_keys'])+4*r['curves']
  if count+weight>cap and batch:batches.append(batch);batch=[];count=0
  batch.append(r);count+=weight
  need(weight<=cap,'one actual old native action requires separate physically atomic split design')
 if batch:batches.append(batch)
 need(len(rows)==sum(len(g)for g in batches),'complete distinct original action partitions differ')
 guards=[dict(batch=i,actions=len(g),prior_keys=sum(r['prior_keys']for r in g),estimated_exact_dense_new_keys=sum(r['dense_keys']for r in g),estimated_optional_sparse_new_keys=sum(r['sparse_keys']for r in g),original_action_names=[r['action']for r in g],original_action_names_sha256=digest([r['action']for r in g]))for i,g in enumerate(batches)]
 out=dict(scope='Actual exact read-only raw native legacy action inventory; no authored retime or native stock. All original unique legacy actions/FCurve and actual raw keyframe record hashes, proposed disjoint source batches with unchanged V263 dense biological clock. Optional new sparse approximation has new distinct clock only, not silently substituted.',source_native_sha256=PIN,actual_exact_pure_bundled_python_sha256=PY,source_decoded_bytes=raw,source_sdna_sha256=dna_sha,source_action_count=len(act),source_curve_count=len(cur),source_current_real_key_records=tot['prior_keys'],source_interpolation_key_codes=dict(mode),source_total_exact_dense_new_key_estimate=tot['dense_keys'],source_optional_sparse_new_key_estimate=tot['sparse_keys'],source_optional_sparse_original_clock_knots=len(CLOCK),source_optional_sparse_candidate_knots=len(new),source_optional_sparse_max_error_old_source_frames=err,source_optional_sparse_exact_new_clock=new,source_action_roster_and_raw_key_record_identity_sha256=digest(rows),source_actual_legacy_action_rows=rows,source_resulting_disjoint_original_native_action_scope_roster=guards,actual_source_unsupported_monotone_bezier_interval_examples=bad[:100],actual_source_unsupported_monotone_bezier_interval_count=len(bad),native_action_authorized=False,native_new_action_count_not_predicted=True)
 o=D/'v264-actual-original-native-action-roster-and-disjoint-budget.json';need(not o.exists(),'distinct immutable pure source proof exists');o.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(dict(path=o.name,bytes=o.stat().st_size,sha256=sha(o),actions=len(act),curves=len(cur),raw_keys=tot['prior_keys'],dense_estimated_new_keys=tot['dense_keys'],sparse_estimated_new_keys=tot['sparse_keys'],dense_clock_knots=len(CLOCK),sparse_clock_knots=len(new),sparse_max_error_oldframes=err,unsupported_bezier_intervals=len(bad),batches=len(guards)),indent=2))
if __name__=='__main__':main()
