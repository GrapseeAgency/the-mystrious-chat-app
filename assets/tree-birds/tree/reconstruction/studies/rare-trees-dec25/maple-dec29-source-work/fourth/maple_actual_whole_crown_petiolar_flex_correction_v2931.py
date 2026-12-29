"""Actual V271 whole architecture current physical leaf contacts V273/V274.
Biological correction, not deletion: preserve literal basal root ring, real
petiole segment lengths and rigid original lamina tissue, flex living petiole
progressively to clear wood/peer. Candidate must be physically clear against
all old/new leaf bodies and actual full wood on both original fans. Prior
held source retained. No native or continuous lifecycle claim."""
import argparse,functools,hashlib,json,math,sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root),str(root/'third')]
from maple_actual_decusssate_nodes_v196 import mesh,query,around,tri
from spruce_actual_linked_needle_surface_r577 import tri_hits
from maple_actual_full_mature_leaf_wood_contact_v274 import bins
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/np.linalg.norm(v)
def main(payload,original,wood,leafsource,peer,woodcontact,out):
 p=(payload/'maple-coherent-mature-payload-v260-proof.json').read_bytes();assert H(p)=='2a2e8f9acdd39327196e4007f3d924dd267d58e77a87cad8fcc307016052deaa';P=json.loads(p)
 def ar(k,t):b=(payload/k).read_bytes();assert H(b)==P['source_files'][k]['sha256'];return np.frombuffer(b,t)
 d=(original/'source-geometry-plan.json').read_bytes();assert H(d)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';AX=json.loads(d)['axis_records'];b=wood.read_bytes();assert H(b)=='c0e64afdeaea76d0c7edbd146cce3714373eaaad3fdcf266096d33fc8bc10c65';V=np.frombuffer(b,'<f8').reshape(-1,3);L=ar('wood-loops.i32','<i4');S=ar('wood-polygon-start.i32','<i4');M=ar('wood-polygon-total.i32','<i4');owner=ar('wood-owner.i32','<i4');F=[tuple(L[j:j+n].tolist())for j,n in zip(S,M)];b=(leafsource/'maple-v271-leaf.f64').read_bytes();assert H(b)=='ebcc978dce41bd118a3bb913c83aeb679c544142665dcfa9e25969e72928602f';W=np.frombuffer(b,'<f8').reshape(-1,3).copy();rec=json.loads((leafsource/'maple-v271-leaf-actor-records.json').read_bytes());L=ar('leaf-loops.i32','<i4');S=ar('leaf-polygon-start.i32','<i4');M=ar('leaf-polygon-total.i32','<i4');leaf=[];start=0
 for q in rec:
  i=q['first_vertex'];f=[tuple(int(k)-i for k in L[j:j+m])for j,m in zip(S[start:start+q['faces']],M[start:start+q['faces']])];leaf.append(f);start+=q['faces']
 priorpeer=json.loads((peer/'prior-actual-full-leaf-peer-contact.json').read_bytes());newpeer=json.loads((peer/'new-actual-full-leaf-peer-contact.json').read_bytes());a={(r['actor_i'],r['actor_j'])for r in priorpeer['actual_held_rows']};B={(r['actor_i'],r['actor_j'])for r in newpeer['actual_held_rows']};newpairs=B-a;assert len(newpairs)==208;oldwood=set();newwood=set()
 for fan in (0,1):
  p0=json.loads((woodcontact/f'prior-fan{fan}-actual-leaf-wood-contact.json').read_bytes());p1=json.loads((woodcontact/f'new-fan{fan}-actual-leaf-wood-contact.json').read_bytes());oldwood.update((r['leaf_actor'],fan)for r in p0['actual_held_rows']);newwood.update((r['leaf_actor'],fan)for r in p1['actual_held_rows'])
 newwood-=oldwood;assert len(newwood)==184;target=sorted({i for i,d in newwood}|{i for a,b in newpairs for i in(a,b)},key=lambda i:(-int(any(j==i for j,d in newwood)),-sum(i in q for q in newpairs),i))
 # Physical actor bounds and exact wood spatial candidate index.
 def body(i):
  q=rec[i];return W[q['first_vertex']:q['first_vertex']+q['vertices']]
 lo=np.asarray([body(i).min(0)for i in range(len(rec))]);hi=np.asarray([body(i).max(0)for i in range(len(rec))]);data=[]
 for d in (0,1):
  I,f=tri(F,d);T=V[I];data.append((I,T,bins(T)))
 cache={};tests=0
 renewal=(Path(__file__).parent/'v200-proof/maple-actual-terminal-renewal-v200-source.json').read_bytes();assert H(renewal)=='7f5cec3508f6de63779852621b783a698dfc95fb4b63cf7963292c0eb5baa3ec';RN={q['host']:np.asarray(q['actual_new_global_vertex_ids']).reshape(-1,8).tolist()for q in json.loads(renewal)['actual_new_terminal_source']}
 def woodcheck(m,host):
  nonlocal tests
  hh=[]
  for d,(I,T,(l,h,c,r,groups))in enumerate(data):
   A=m['Q'][d]['T'];A0=A.min(1);A1=A.max(1);ac=(A0+A1)*.5;ar0=((A1-A0)*.5).max(1);center=(m['lo']+m['hi'])*.5;rad=float(((m['hi']-m['lo'])*.5).max());j0=[]
   for js,tree,upper in groups:
    ids=tree.query_ball_point(center,rad+upper+2e-10,p=np.inf);k=js[np.asarray(ids,'i4')];ok=np.all(h[k]>=m['lo']-1e-10,axis=1)&np.all(m['hi']>=l[k]-1e-10,axis=1);j0.extend(k[ok].tolist())
   if not j0:continue
   j=np.asarray(j0,'i4');tree=cKDTree(c[j]);P0=tree.query_ball_point(ac,ar0+float(r[j].max())+2e-10,p=np.inf);n=np.fromiter(map(len,P0),int,len(P0))
   if not n.sum():continue
   a=np.repeat(np.arange(len(A)),n);k=j[np.concatenate(P0).astype('i4')];ok=np.all(A1[a]>=l[k]-1e-10,axis=1)&np.all(h[k]>=A0[a]-1e-10,axis=1);a=a[ok];k=k[ok];tests+=len(a)
   if len(a):
    z=tri_hits(A[a],T[k]);a=a[z];k=k[z];own=np.any(owner[I[k]]==host,axis=1)&np.isin(m['Q'][d]['face'][a],list(range(12))+[36,38,40,42]);n=int(np.count_nonzero(~own))
    if n:hh.append([d,n])
  return hh
 def peercheck(m,id):
  nonlocal tests
  hh=[]
  for j in np.flatnonzero(np.all(hi>=m['lo']-1e-10,axis=1)&np.all(lo<=m['hi']+1e-10,axis=1)):
   j=int(j)
   if j==id:continue
   if j not in cache:cache[j]=mesh(body(j),leaf[j])
   n=cache[j];r=[]
   for d in (0,1):
    x=m['Q'][d];y=n['Q'][d];a,b=query(x,y);tests+=len(a)
    if len(a):
     z=tri_hits(x['T'][a],y['T'][b])
     if np.any(z):r.append([d,int(z.sum())])
   if r:hh.append([j,r])
  return hh
 def physical_bend(src,u,lat,yaw,pitch):
  A=src.copy();P=A[:24].reshape(4,6,3);C=P.mean(1);seg=np.diff(C,axis=0);c=C[0].copy();N=P.copy();rotations=[]
  for j in range(1,4):
   t=j/3;mid=(j-.5)/3;a=t*t*(3-2*t);b=mid*mid*(3-2*mid);R=around(lat,math.radians(pitch*a))@around(u,math.radians(yaw*a));T=around(lat,math.radians(pitch*b))@around(u,math.radians(yaw*b));c=c+T@seg[j-1];N[j]=c+(P[j]-C[j])@R.T;rotations.append(R)
  A[:24]=N.reshape(24,3);A[24:]=c+(src[24:]-C[-1])@rotations[-1].T;assert np.array_equal(A[:6],src[:6]);arc=float(np.max(np.abs(np.linalg.norm(np.diff(N.mean(1),axis=0),axis=1)-np.linalg.norm(seg,axis=1))));assert arc<1e-12;err=float(np.max(np.abs(np.linalg.norm(A[24:]-c,axis=1)-np.linalg.norm(src[24:]-C[-1],axis=1))));assert err<1e-12;return A,arc,err
 def ringframe(host,seat):
  if host<315:
   rings=AX[host]['mesh_rings'];rings=rings if any(seat in r for r in rings) else RN[host];assert any(seat in r for r in rings);R=[V[r]for r in rings]
  else:
   idx=np.flatnonzero(owner==host);assert len(idx)%8==0;rings=idx.reshape(-1,8).tolist();R=V[idx].reshape(-1,8,3)
  j=next(i for i,r in enumerate(rings)if seat in r);C=np.asarray([np.asarray(r).mean(0)for r in R]);u=unit(C[min(len(C)-1,j+1)]-C[max(0,j-1)]);rad=unit(V[seat]-C[j]);lat=unit(np.cross(u,rad));return u,lat,rad
 out.mkdir(exist_ok=False);fixed=[];held=[];already=[];ck=out/'actual-complete-flex-correction-checkpoint.jsonl';hk=out/'actual-held-flex-correction-checkpoint.jsonl'
 old=Path(__file__).parent/'v293-proof';fb=(old/ck.name).read_bytes();hb=(old/hk.name).read_bytes();assert H(fb)=='96893c2046cc37cfb1a108fa97f870a655b75aeed20b8dc74f83f9209f172033' and H(hb)=='aa0d0187c5bd477812ff276d55f9a9c901eb5fa570b749aa5916dc18d27078f6';fixed=[json.loads(l)for l in fb.splitlines()];held=[json.loads(l)for l in hb.splitlines()];assert len(fixed)==42 and len(held)==33;ck.write_bytes(fb);hk.write_bytes(hb)
 for q in fixed:
  id=q['id'];r=rec[id];src=body(id).copy();assert H(src.astype('<f8').tobytes())==q['actual_previous_source_sha256'];u,lat,rad=ringframe(r['actual_host_axis'],r['actual_host_vertex']);z,e0,e1=physical_bend(src,u,lat,q['actual_yaw_deg'],q['actual_pitch_deg']);assert H(z.astype('<f8').tobytes())==q['actual_corrected_source_sha256'] and H(z.astype('<f4').tobytes())==q['actual_corrected_source_f32_sha256'];i,n=r['first_vertex'],r['vertices'];W[i:i+n]=z;lo[id]=z.min(0);hi[id]=z.max(0);cache[id]=mesh(z,leaf[id])
 prior_undocumented=[i for i in target[:232]if i not in {q['id']for q in fixed+held}];print('Exact rehydrated correction',len(fixed),'held',len(held),'prior unlogged',len(prior_undocumented),'resume actor',target[232],flush=True)
 for count,id in enumerate(target[232:],232):
  r=rec[id];host=r['actual_host_axis'];seat=r['actual_host_vertex'];src=body(id).copy();m0=cache.get(id)or mesh(src,leaf[id]);w0=woodcheck(m0,host);p0=peercheck(m0,id);introduced=any((id,d)not in oldwood for d,n in w0)or any(tuple(sorted((id,j)))not in a for j,x in p0)
  if not introduced:already.append(id);(out/'actual-already-resolved-new-checkpoint.jsonl').open('ab').write(raw(dict(id=id)));continue
  u,lat,rad=ringframe(host,seat);loc=np.flatnonzero(np.all(hi>=lo[id]-.04,axis=1)&np.all(lo<=hi[id]+.04,axis=1));loc=loc[loc!=id];rank=[]
  for yaw,pitch in ((0,10),(0,-10),(10,0),(-10,0),(20,0),(-20,0),(0,20),(0,-20),(20,15),(20,-15),(-20,15),(-20,-15),(30,0),(-30,0),(0,30),(0,-30),(30,20),(-30,20),(30,-20),(-30,-20)):
   z,e0,e1=physical_bend(src,u,lat,yaw,pitch);l=z.min(0);h=z.max(0);over=np.maximum(0,np.minimum(hi[loc],h)-np.maximum(lo[loc],l));score=float(np.prod(over,axis=1).sum());rank.append((score,abs(yaw)+abs(pitch),yaw,pitch,z,e0,e1))
  rank.sort(key=lambda z:z[:4]);attempt=[];found=None
  for score,cost,yaw,pitch,z,e0,e1 in rank[:5]:
   m=mesh(z,leaf[id]);w0=woodcheck(m,host);p0=peercheck(m,id)if not w0 else [];attempt.append([yaw,pitch,w0,p0])
   if w0 or p0:continue
   i,n=r['first_vertex'],r['vertices'];W[i:i+n]=z;lo[id]=z.min(0);hi[id]=z.max(0);cache[id]=m;found=dict(id=id,actual_source_host_axis=host,actual_original_root_vertex=seat,actual_yaw_deg=yaw,actual_pitch_deg=pitch,actual_basal_ring_exact=True,actual_arc_error_m=e0,actual_rigid_lamina_error_m=e1,actual_previous_source_sha256=H(src.astype('<f8').tobytes()),actual_corrected_source_sha256=H(z.astype('<f8').tobytes()),actual_corrected_source_f32_sha256=H(z.astype('<f4').tobytes()));fixed.append(found);ck.open('ab').write(raw(found));break
  if found is None:z=dict(id=id,actual_attempts=attempt);held.append(z);hk.open('ab').write(raw(z))
  if count%20==0:print('actual whole crown petiole flex',count,'of',len(target),'fixed',len(fixed),'already',len(already),'held',len(held),'narrow',tests,flush=True)
  if tests>12_000_000:raise RuntimeError('actual local whole crown flex source budget held; partial proof only')
 b=W.astype('<f8').tobytes();(out/'maple-v2931-leaf.f64').write_bytes(b);q=dict(scope='Actual V271 whole mature physical leaf contact correction with true basal ring fixed, petiole arc length and rigid lamina body retained. Accepted changed leaves physically clear current entire wood and actual current local leaf peers both fans. Full recheck and native remain separate; prior original holds preserved.',actual_prior_V271_leaf_sha256='ebcc978dce41bd118a3bb913c83aeb679c544142665dcfa9e25969e72928602f',actual_target_actor_count=len(target),actual_fixed_leaves=len(fixed),actual_already_resolved_count=len(already),actual_held_leaves=len(held),actual_full_current_new_leaf_sha256=H(b),actual_narrow_candidates=tests,actual_accepted_rows=fixed,actual_already_resolved_ids=already,actual_prior_unlogged_target_ids=prior_undocumented,actual_prior_exact_42_rehydrated=True,prior_global_hold_preserved=True);(out/'maple-v2931-whole-crown-petiole-flex-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k not in ('actual_accepted_rows','actual_already_resolved_ids')},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('payload','original','wood','leafsource','peer','woodcontact','out')];a=p.parse_args();main(a.payload,a.original,a.wood,a.leafsource,a.peer,a.woodcontact,a.out)
