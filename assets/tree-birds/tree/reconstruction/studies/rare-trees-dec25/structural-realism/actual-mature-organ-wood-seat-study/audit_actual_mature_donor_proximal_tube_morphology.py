"""Read-only exact native leaf rachis and flower peduncle tube profile.
Prior donor-root support census verified all 11 actual native shared
mesh donor basal rings. Recover exact first connected tubular component,
all immutable ring coordinates and true secondary tube attachment
stations, including seasonal shape-key basal tube preservation. No
native author/render and no invented anatomy.
"""
from pathlib import Path
import hashlib,json,sys,collections
import numpy as np
assert len(sys.argv)==3
base=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
root=base/'structural-realism';folder=root/'actual-mature-organ-wood-seat-study';prior=folder/'actual-mature-terminal-donor-support-attempt1'/(slug+'-actual-mature-terminal-donor-support.json')
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
assert sha(prior)=={'jac':'06e88f39bb830304204b28778dec1de08453fbe81107af5e4150bc7c574439b5','silk':'4a8ec2ae027e58acad26c3f85a34dd024f7e57ddb077d7d35ba78745a1bcbf60'}[slug]
q=json.loads(prior.read_text());src=folder/'audit_actual_mature_terminal_organ_donor_support.py';assert sha(src)=='34b2aa50453a53210cc66eaa9400acb99dacab5cf87ce3ad6fe10a4453efcab3'
# Exact source prefix includes same native path/identity/stock pins and raw
# file parser. The heavy full actor census is not re-run for this donor job.
text=src.read_text();mark='dates=np.array(';assert text.count(mark)==1
ns={};argv=sys.argv[:];sys.argv=[str(src),str(base),slug];exec(compile(text.split(mark)[0],src.name,'exec'),ns);sys.argv=argv
G=ns['G'];raw=ns['raw'];by=ns['by'];val=ns['val'];iv=ns['iv'];seq=ns['seq'];txt=ns['txt'];objs=ns['objs'];O,ME,ID,CD,CL,KEY,KB=(ns[k]for k in('O','ME','ID','CD','CL','KEY','KB'))
assert G['M']==q['source_master_sha256']and G['A']==q['source_author_sha256']
def layer(m,dom,name,kind,dt,n):
 off=ME['fields'][dom]['offset'];b=by[val(m,CD,'*layers',shift=off)];r=[]
 for j in range(iv(m,CD,'totlayer',off)):
  k=j*CL['sdna_size']
  if txt(b,CL,'name[68]',k)!=name:continue
  assert iv(b,CL,'type',k)==kind;t=by[val(b,CL,'*data',shift=k)];assert t['length']==(n*np.dtype(dt).itemsize+3)//4*4
  r.append(np.frombuffer(raw,dtype=dt,count=n,offset=t['off']))
 assert len(r)==1;return r[0]
def tube(F,fs,start):
 first=F[fs]
 if len(first)!=4 or first[0]!=start or first[1]!=start+1 or first[2]!=first[3]+1 or first[3]-start<3:return None
 k=first[3]-start;n=1;j=fs
 while True:
  rng=[(start+(n-1)*k+i,start+(n-1)*k+(i+1)%k,start+n*k+(i+1)%k,start+n*k+i)for i in range(k)]
  if F[j:j+k]!=rng:break
  n+=1;j+=k
 if n<2:return None
 if F[j:j+2]!=[tuple(start+i for i in range(k-1,-1,-1)),tuple(start+(n-1)*k+i for i in range(k))]:return None
 return n,k,j+2,start+n*k
def nearest(centre,P):
 a=P[:-1];d=P[1:]-a;norm=np.sum(d*d,axis=1);assert min(norm)>0.
 u=np.clip(np.sum((centre-a)*d,axis=1)/norm,0.,1.);v=a+u[:,None]*d;r=np.linalg.norm(v-centre,axis=1);j=int(np.argmin(r))
 return j,float(u[j]),float(r[j])
rows=[]
for name,priorrow in q['actual_native_rooted_leaf_flower_donor_rows'].items():
 m=next(by[val(o,O,'*data')]for o in objs.values()if val(o,O,'*data')and val(o,O,'*data')in by and by[val(o,O,'*data')]['index']==ME['index']and txt(by[val(o,O,'*data')],ID,'name[66]')[2:]==name)
 nv,nf,nl,ne=[iv(m,ME,k)for k in('totvert','totpoly','totloop','totedge')]
 v=layer(m,'vdata','position',48,'<f4',nv*3).reshape(-1,3);e=layer(m,'edata','.edge_verts',46,'<i4',ne*2).reshape(-1,2);l=layer(m,'ldata','.corner_vert',11,'<i4',nl);b=by[val(m,ME,'*poly_offset_indices')];assert b['length']==(nf+1)*4
 off=np.frombuffer(raw,dtype='<i4',count=nf+1,offset=b['off']);F=[tuple(l[off[j]:off[j+1]].tolist())for j in range(nf)]
 assert hd(v)==priorrow['actual_mesh_vertex_sha256']
 R,K,fs,num=tube(F,0,0);assert K==priorrow['actual_native_root_ring_vertices']and hd(v[:K])==priorrow['actual_root_ring_sha256'];x=v[:num].reshape(R,K,3).astype('f8');c=x.mean(1);rv=np.linalg.norm(x-c[:,None,:],axis=2);assert np.all(rv>0.)
 # Actual root/tube ring coordinates must not be in independent
 # animated folded shape geometry; if they move, a static collar edit
 # would be invalid. Determine this from every real native key block.
 kp=val(m,ME,'*key');shape_rows=[]
 if kp:
  key=by[kp]
  for kb in seq(val(key,KEY,'block'),KB):
   b=by[val(kb,KB,'*data')];assert b['length']==nv*12
   r=np.frombuffer(raw,dtype='<f4',count=num*3,offset=b['off']).reshape(-1,3)
   shape_rows.append(dict(name=txt(kb,KB,'name[64]'),actual_first_tube_positions_sha256=hd(r),exact_same_first_tube_positions=bool(np.array_equal(r,v[:num]))))
 # Connected components across actual donor edges. Each observed
 # secondary tube candidate must be a real independent component and
 # actual first ring center meets central tube axis. No guessed nodes.
 parent=np.arange(nv,dtype='i4')
 def find(i):
  while parent[i]!=i:
   parent[i]=parent[parent[i]];i=int(parent[i])
  return i
 for aa,bb in e:
  aa=find(int(aa));bb=find(int(bb))
  if aa!=bb:parent[bb]=aa
 groups=collections.defaultdict(list)
 for i in range(nv):groups[find(i)].append(i)
 assert groups[find(0)]==list(range(num))
 ffirst={}
 for j,f in enumerate(F):ffirst.setdefault(find(f[0]),j);assert all(find(k)==find(f[0])for k in f)
 direct=[]
 for id,vertices in groups.items():
  if 0 in vertices:continue
  start=vertices[0];j0=ffirst.get(id)
  if j0 is None:continue
  t=tube(F,j0,start)
  if t is None:continue
  rr,kk,_,last=t
  if vertices!=list(range(start,last)):continue
  z=v[start:start+kk].astype('f8');centre=z.mean(0);sr=np.linalg.norm(z-centre,axis=1).max();j,u,gap=nearest(centre,c)
  if gap<2.e-6:
   direct.append(dict(actual_child_tube_vertex_start=start,actual_root_ring_count=kk,actual_parent_segment=j,actual_parent_segment_fraction=u,actual_basal_ring_radius_m=float(sr),actual_centerline_attachment_error_m=gap))
 direct.sort(key=lambda r:(r['actual_parent_segment'],r['actual_parent_segment_fraction'],r['actual_child_tube_vertex_start']))
 preserve=sorted({k for d in direct for k in (d['actual_parent_segment'],d['actual_parent_segment']+1)})
 rows.append(dict(donor=name,actual_species_slug=slug,actual_exact_native_positions_sha256=hd(v),actual_exact_native_edges_sha256=hd(e),actual_exact_native_loops_sha256=hd(l),actual_exact_native_offsets_sha256=hd(off),actual_main_tube_rings=R,actual_main_tube_sides=K,actual_main_tube_source_vertex_count=num,actual_main_tube_centerline_m=c.tolist(),actual_main_tube_radius_min_max_m=np.column_stack((rv.min(1),rv.max(1))).tolist(),actual_main_tube_ring_xyz_float32_m=x.astype('f4').tolist(),actual_main_tube_native_shape_key_witnesses=shape_rows,actual_all_main_tube_source_keys_same=all(z['exact_same_first_tube_positions']for z in shape_rows),actual_direct_child_tube_source_rows=direct,actual_original_child_attachment_ring_brackets_to_preserve=preserve,actual_unoccupied_proximal_ring_ids=[j for j in range(R)if j not in preserve]))
assert len(rows)==len(q['actual_native_rooted_leaf_flower_donor_rows'])
out=dict(scope='Actual native donor main stem tube and true secondary tube root-center attachment topology. Supports a future bounded donor stem/rachis taper without touching leaflet, blossom or other tube vertices. Not proof of full organ support, species dimensions or visual acceptance.',source_master_sha256=q['source_master_sha256'],source_author_sha256=q['source_author_sha256'],source_actual_native_donor_wood_support_census_sha256=sha(prior),actual_native_donor_count=len(rows),actual_donor_main_tube_rows=rows)
print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
