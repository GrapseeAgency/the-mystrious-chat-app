"""Independent V3 batch donor-local physical contact gate for the exact shared
leaf pinna root candidate. Actual native original mesh and relative
shape-key data only, literal group translations. All original polygons
and both triangulation fans, changed and unchanged component contacts.
Intended real proximal pinna/rachis unions allowed, new unrelated
surface contacts retained as failures. No native author/render.
"""
from pathlib import Path
import json,hashlib,sys,ast,math,collections
import numpy as np
assert len(sys.argv)==3
base=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
root=base/'structural-realism';folder=root/'actual-mature-organ-wood-seat-study'
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def read(p):return json.loads(p.read_text())
plan=folder/'actual-native-leaf-pinna-selective-seat-v3-attempt2'/(slug+'-actual-leaf-pinna-seat-candidate.json')
assert sha(plan)=={'jac':'d85ed5fafe56c34bfa23d1854f4414ec8cd330ca8ef8e7e6e725151ee052c7df','silk':'ff3053915bf8321f041b0faec70c125d88f453cf61fb8f19980b89d86184f0cc'}[slug]
q=read(plan);assert len(q['actual_source_donor_root_seat_rows'])==5
src=folder/'audit_actual_mature_terminal_organ_donor_support.py';assert sha(src)=='34b2aa50453a53210cc66eaa9400acb99dacab5cf87ce3ad6fe10a4453efcab3'
text=src.read_text();mark='dates=np.array(';assert text.count(mark)==1
S={};argv=sys.argv[:];sys.argv=[str(src),str(base),slug];exec(compile(text.split(mark)[0],src.name,'exec'),S);sys.argv=argv
G=S['G'];raw=S['raw'];by=S['by'];val=S['val'];iv=S['iv'];seq=S['seq'];txt=S['txt'];objs=S['objs'];O,ME,ID,CD,CL,KEY,KB=(S[k]for k in('O','ME','ID','CD','CL','KEY','KB'))
assert G['M']==q['source_master_sha256']and G['A']==q['source_author_sha256']
ker=root/'native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py';assert sha(ker)=='17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8'
K={};exec(compile(ker.read_bytes(),ker.name,'exec'),K)
ac=root/'actual-source-proof-exact-acceleration/exact_source_proof_acceleration_v1.py';assert sha(ac)=='605fa3a96c219adc1ce983877b62ac6f8c652a13690befd65dad9484a2b56e77'
E={};exec(compile(ac.read_bytes(),ac.name,'exec'),E);E['install'](K)
inter=root/'persian-v42-bare-union-source-audit/verify_primary_cap_seating_all_integer_interstage.py'
assert sha(inter)=='a1bcb8e3fe46d4b68d0173d394e721c84129c621606580acedf65bb67611f4f8'
ns={'np':np,'math':math};fn=[n for n in ast.parse(inter.read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='batch_distance'];assert len(fn)==1;exec(compile(ast.Module(body=fn,type_ignores=[]),inter.name,'exec'),ns);dist=ns['batch_distance']
def layer(m,dom,n,typ,dt,count):
 off=ME['fields'][dom]['offset'];b=by[val(m,CD,'*layers',shift=off)];a=[]
 for j in range(iv(m,CD,'totlayer',off)):
  k=j*CL['sdna_size']
  if txt(b,CL,'name[68]',k)==n:
   assert iv(b,CL,'type',k)==typ;t=by[val(b,CL,'*data',shift=k)];assert t['length']==(count*np.dtype(dt).itemsize+3)//4*4
   a.append(np.frombuffer(raw,dtype=dt,count=count,offset=t['off']))
 assert len(a)==1;return a[0]
def check_variant(variant):
 mode='full';name='Native twice-divided compound leaf • %02d'%variant;P=next(r for r in q['actual_source_donor_root_seat_rows']if r['donor']==name)
 o=objs['Leaf morphology template %02d'%variant];m=by[val(o,O,'*data')];assert txt(m,ID,'name[66]')[2:]==name
 nv,nf,nl=[iv(m,ME,k)for k in('totvert','totpoly','totloop')]
 v=layer(m,'vdata','position',48,'<f4',nv*3).reshape(-1,3);loop=layer(m,'ldata','.corner_vert',11,'<i4',nl);b=by[val(m,ME,'*poly_offset_indices')];assert b['length']==(nf+1)*4;off=np.frombuffer(raw,dtype='<i4',count=nf+1,offset=b['off'])
 assert nv==P['actual_native_vertex_count']and nf==P['actual_native_face_count']and hd(v)==P['actual_original_position_float32_sha256']
 rows=P['actual_root_seat_rows'];assert rows and len(rows)%2==0;stride=rows[0]['actual_source_pinna_subtree_vertex_count'];N=(stride-12)//14;assert stride==12+14*N;fs=10+12*N
 assert nv==20+stride*len(rows)and nf==17+fs*len(rows)
 delta={};groups=[(0,20,0,17)]
 for i,row in enumerate(rows):
  start=row['actual_source_pinna_vertex_start'];assert start==20+i*stride and row['actual_source_pinna_subtree_vertex_count']==stride
  groups.append((start,start+stride,17+i*fs,17+(i+1)*fs))
  d=np.asarray(row['actual_exact_candidate_first_pinna_ring_center_xyz_shift_m'],dtype='f8')
  if np.any(d):delta[i+1]=d
 assert len(delta)==P['actual_detached_original_pinna_root_count']
 def transformed(x):
  y=x.copy()
  for i,d in delta.items():
   a,b,*_=groups[i];y[a:a+4]=(x[a:a+4].astype('f8')+d).astype('f4');assert np.array_equal(y[a+4:b],x[a+4:b])
  return y
 y=transformed(v);assert hd(y)==P['actual_exact_candidate_position_float32_sha256']and np.array_equal(y[:20],v[:20])
 old=[v.astype('f8')];new=[y.astype('f8')];kp=val(m,ME,'*key')
 if kp:
  key=by[kp];keys=list(seq(val(key,KEY,'block'),KB));assert len(keys)==2 and len(P['actual_existing_native_shape_key_target_payloads'])==2
  for i,(k,z)in enumerate(zip(keys,P['actual_existing_native_shape_key_target_payloads'])):
   b=by[val(k,KB,'*data')];assert b['length']==nv*12
   x=np.frombuffer(raw,dtype='<f4',count=nv*3,offset=b['off']).reshape(-1,3);y0=transformed(x)
   assert hd(x)==z['original_position_float32_sha256']and hd(y0)==z['candidate_position_float32_sha256']
   if i==0:assert np.array_equal(x,v)and np.array_equal(y0,y)
   else:old.append(x.astype('f8'));new.append(y0.astype('f8'))
 # Each real native polygon triangle lies in one original source
 # group. Remap exact native loop indices, never infer contact from
 # a fresh generated mesh.
 allidx=[[],[]]
 for fan in(0,1):
  for a,b,c,d in groups:
   tri=[]
   for j in range(c,d):
    p=tuple((loop[off[j]:off[j+1]]-a).tolist());assert min(p)>=0 and max(p)<b-a
    f=p if fan==0 else p[1:]+p[:1]
    tri.extend((f[0],f[k],f[k+1])for k in range(1,len(f)-1))
   allidx[fan].append(np.asarray(tri,dtype='i4'))
 weights=(0.,1.)if mode=='focal'and len(old)==2 else ((0.,.35,.70,.82,1.)if len(old)==2 else(0.,))
 out=[];fail=[]
 for w in weights:
  x=old[0]if len(old)==1 else old[0]+w*(old[1]-old[0])
  y=new[0]if len(new)==1 else new[0]+w*(new[1]-new[0])
  assert np.array_equal(x[:20],y[:20]);checks=0;npossible=0;nroot=0;nconceal=0
  for fan in(0,1):
   M=[]
   for i,(a,b,*_)in enumerate(groups):
    aa=x[a:b];bb=y[a:b];M.append(K['Mesh'](aa,bb,allidx[fan][i],np.any(aa!=bb,axis=1)))
   for i,A in enumerate(M):
    for j in range(i,len(M)):
     B=M[j]
     if not K['changed_broad'](A,B):continue
     r,n=K['new_pairs'](A,B,same=i==j);checks+=1;npossible+=n
     for ii,jj in r:
      # Physical attachment intentionally created: exact child root cap
      # / first tube segment to the true existing rachis only.
      if i==0 and j in delta and int(np.max(B.top[jj]))<8:nroot+=1;continue
      if i!=j and i>0 and j>0 and int(np.max(A.top[ii]))<8 and int(np.max(B.top[jj]))<8:
       point=K['contact_points'](A.tri[ii],B.tri[jj])
       if len(point):
        a0=dist(point,M[0].new[allidx[0][0]]);a1=dist(point,M[0].new[allidx[1][0]])
        if np.max(np.maximum(a0,a1))<-.0001:nconceal+=1;continue
      fail.append(dict(weight=w,fan=fan,actual_component_pair=[i,j],actual_triangle_pair=[int(ii),int(jj)],reason='new possible unrelated or self donor surface contact'))
  out.append(dict(actual_source_shape_key_weight=w,actual_native_pair_fan_checks=checks,actual_candidate_touched_possible_old_new_triangle_contacts=npossible,actual_intended_proximal_rachis_attachment_pairs=nroot,actual_root_contained_sibling_pairs=nconceal))
 result=dict(scope='Actual native donor-local relative shape source contact check in both existing polygon fans. Real newly intended rachis/proximal pinna attachments are not unrelated intersections. Any other new possible source contact retained as failure. Original donor source/native actor untouched; no visual or native acceptance, source shape interpolation only.',source_master_sha256=q['source_master_sha256'],exact_candidate_source_plan_sha256=sha(plan),actual_native_leaf_donor=name,actual_candidate_moved_pinna_groups=len(delta),actual_shape_contact_mode=mode,actual_shape_key_weight_contact_rows=out,actual_failure_count=len(fail),actual_failure_rows=fail,actual_all_tested_source_donor_contact_gates_passed=not fail)
 return result
results=[check_variant(k)for k in range(2,7)]
assert len(results)==5 and all(x['exact_candidate_source_plan_sha256']==sha(plan)for x in results)
out=dict(scope='Actual independent full set of five shared adult donor-local source contacts, all old mesh polygons and both native fans, all existing basis and representative actual fold range interpolants. New intended true proximal root junction is separated from all unrelated possible contacts. Native author and actual close visual acceptance pending.',source_master_sha256=q['source_master_sha256'],exact_candidate_source_plan_sha256=sha(plan),actual_species_slug=slug,actual_native_adult_donor_count=len(results),actual_source_donor_full_contact_results=results,actual_total_failure_count=sum(r['actual_failure_count']for r in results),actual_all_donor_source_contact_gates_passed=all(r['actual_all_tested_source_donor_contact_gates_passed']for r in results))
print(json.dumps(out,ensure_ascii=False,indent=2))
