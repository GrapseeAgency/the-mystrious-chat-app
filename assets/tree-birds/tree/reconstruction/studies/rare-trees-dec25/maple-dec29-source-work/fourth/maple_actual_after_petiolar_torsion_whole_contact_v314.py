"""Independent complete current source contact result by exact unchanged-body
carryover and all pairs involving physically changed actual V310 actors.
No repeated unchanged triangles; same broad/narrow predicates, both fans,
and original own-root-only convention. No native/full seasonal claim."""
import argparse,hashlib,json,sys,functools
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root),str(root/'third')]
from maple_actual_decusssate_nodes_v196 import tri
from spruce_actual_linked_needle_surface_r577 import tri_hits
from maple_actual_full_mature_leaf_wood_contact_v274 import bins
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def load(path,h):b=path.read_bytes();assert H(b)==h;return json.loads(b)
def main(payload,prior,actual,arch,out):
 p=load(payload/'maple-coherent-mature-payload-v260-proof.json','2a2e8f9acdd39327196e4007f3d924dd267d58e77a87cad8fcc307016052deaa')
 def ar(k,t):b=(payload/k).read_bytes();assert H(b)==p['source_files'][k]['sha256'];return np.frombuffer(b,t)
 q=json.loads((actual/'maple-v310-whole-crown-petiole-torsion-proof.json').read_bytes());B=(prior/'maple-v2931-leaf.f64').read_bytes();assert H(B)=='194f6e31a918b1aa9a6939b58602802d3dbab20fb43d59b74fdfdbb4edd7540a';O=np.frombuffer(B,'<f8').reshape(-1,3);B0=(actual/'maple-v310-leaf.f64').read_bytes();assert H(B0)==q['actual_full_current_new_leaf_sha256'];V=np.frombuffer(B0,'<f8').reshape(-1,3);assert O.shape==V.shape
 rec=json.loads((payload/'leaf-actor-records.json').read_bytes());changed=set();F=[];L=ar('leaf-loops.i32','<i4');S=ar('leaf-polygon-start.i32','<i4');M=ar('leaf-polygon-total.i32','<i4');start=0
 for r in rec:
  j,n=r['first_vertex'],r['vertices'];a=O[j:j+n];b=V[j:j+n];id=r['id'];assert np.array_equal(a[:6],b[:6]);
  if not np.array_equal(a,b):changed.add(id)
  f=[tuple(int(k)-j for k in L[i:i+m])for i,m in zip(S[start:start+r['faces']],M[start:start+r['faces']])];F.append([tri(f,d)for d in (0,1)]);start+=r['faces']
 assert changed=={z['id']for z in q['actual_accepted_rows']};assert len(changed)==q['actual_fixed_leaves'];out.mkdir(exist_ok=False)
 P=dict(actual_held_rows=load(Path(__file__).parent/'v301-proof/actual-full-current-peer-holds.json','78e4525130d99cba37c211d591379d1a194aa6748b6e6ffc488c87a98c7ca5fb'))
 oldpairs={(r['actor_i'],r['actor_j'])for r in P['actual_held_rows']};carry=[r for r in P['actual_held_rows']if r['actor_i']not in changed and r['actor_j']not in changed]
 lo=np.asarray([V[r['first_vertex']:r['first_vertex']+r['vertices']].min(0)for r in rec]);hi=np.asarray([V[r['first_vertex']:r['first_vertex']+r['vertices']].max(0)for r in rec]);c=(lo+hi)*.5;rad=((hi-lo)*.5).max(1);pair=cKDTree(c).query_pairs(2*rad.max()+2e-10,p=np.inf,output_type='ndarray');m=np.all(lo[pair[:,0]]<=hi[pair[:,1]]+1e-10,axis=1)&np.all(lo[pair[:,1]]<=hi[pair[:,0]]+1e-10,axis=1);pair=pair[m];pair=pair[np.lexsort((pair[:,1],pair[:,0]))];mask=np.isin(pair[:,0],list(changed))|np.isin(pair[:,1],list(changed));pair=pair[mask]
 @functools.lru_cache(maxsize=180)
 def get(i,d):
  r=rec[i];v=V[r['first_vertex']:r['first_vertex']+r['vertices']];T=v[F[i][d][0]];l=T.min(1);h=T.max(1);C=(l+h)*.5;R=((h-l)*.5).max(1);return T,l,h,C,R,cKDTree(C)
 narrow=0;rows=[]
 for i,j in pair:
  i=int(i);j=int(j);hits=[]
  for d in (0,1):
   A,al,ah,ac,ar0,at=get(i,d);B,bl,bh,bc,br,bt=get(j,d);P0=bt.query_ball_point(ac,ar0+float(br.max())+2e-10,p=np.inf);n=np.fromiter(map(len,P0),int,len(P0))
   if not n.sum():continue
   a=np.repeat(np.arange(len(A)),n);b=np.concatenate(P0).astype(int);m=np.all(ah[a]>=bl[b]-1e-10,axis=1)&np.all(bh[b]>=al[a]-1e-10,axis=1);a=a[m];b=b[m];narrow+=len(a)
   if len(a):
    z=tri_hits(A[a],B[b]);
    if np.any(z):hits.append(dict(fan=d,actual_pairs=int(z.sum()),actual_triangle_rows=np.stack((a[z],b[z]),axis=1).tolist()))
  if hits:rows.append(dict(actor_i=i,actor_j=j,hits=hits))
  if narrow>15_000_000:raise RuntimeError('actual peer contact cap held')
 merged=sorted(carry+rows,key=lambda r:(r['actor_i'],r['actor_j']));newpairs={(r['actor_i'],r['actor_j'])for r in merged};(out/'actual-full-current-peer-holds.json').write_bytes(raw(merged));get.cache_clear();print('V314 exact complete peer holds',len(merged),'recomputed',len(rows),'candidate',narrow,flush=True)
 b=(arch/'maple-v269-wood.f64').read_bytes();assert H(b)=='c0e64afdeaea76d0c7edbd146cce3714373eaaad3fdcf266096d33fc8bc10c65';W=np.frombuffer(b,'<f8').reshape(-1,3);L=ar('wood-loops.i32','<i4');S=ar('wood-polygon-start.i32','<i4');M=ar('wood-polygon-total.i32','<i4');owner=ar('wood-owner.i32','<i4');faces=[tuple(L[j:j+n].tolist())for j,n in zip(S,M)];oldwood=set();newwood=set();woodrows=[];wn=[]
 for d,h0 in enumerate(('f9f230a8b7c412a5b75e78279e0fada643dae24f65abbc37c8390e0d5c7b920a','334b1a2d306a62c4ea891e04d60585135c06257343d521c823cf5f5466fd579b')):
  prior0=dict(actual_held_rows=load(Path(__file__).parent/f'v301-proof/actual-full-current-wood-fan{d}-holds.json',h0));oldwood.update((d,r['leaf_actor'])for r in prior0['actual_held_rows']);carry=[r for r in prior0['actual_held_rows']if r['leaf_actor']not in changed];I,_=tri(faces,d);T=W[I];l,h,c,r,group=bins(T);nn=0;rows=[]
  for id in sorted(changed):
   a0=rec[id];j=a0['first_vertex'];A=V[j:j+a0['vertices']];tt,face=F[id][d];U=A[tt];al=U.min(1);ah=U.max(1);ac=(al+ah)*.5;ar0=((ah-al)*.5).max(1);amin=A.min(0);amax=A.max(0);center=(amin+amax)*.5;rad=float(((amax-amin)*.5).max());j0=[]
   for js,tree,upper in group:
    ids=tree.query_ball_point(center,rad+upper+2e-10,p=np.inf);k=js[np.asarray(ids,'i4')];keep=np.all(h[k]>=amin-1e-10,axis=1)&np.all(amax>=l[k]-1e-10,axis=1);j0.extend(k[keep].tolist())
   if not j0:continue
   j=np.asarray(j0,'i4');tree=cKDTree(c[j]);P0=tree.query_ball_point(ac,ar0+float(r[j].max())+2e-10,p=np.inf);n=np.fromiter(map(len,P0),int,len(P0))
   if not n.sum():continue
   a=np.repeat(np.arange(len(U)),n);k=j[np.concatenate(P0).astype('i4')];ok=np.all(ah[a]>=l[k]-1e-10,axis=1)&np.all(h[k]>=al[a]-1e-10,axis=1);a=a[ok];k=k[ok];nn+=len(a)
   if len(a):
    z=tri_hits(U[a],T[k]);a=a[z];k=k[z];own=np.any(owner[I[k]]==a0['actual_host_axis'],axis=1)&np.isin(face[a],list(range(12))+[36,38,40,42]);a=a[~own];k=k[~own]
    if len(a):rows.append(dict(leaf_actor=id,actual_host=a0['actual_host_axis'],actual_nonseat_triangle_pairs=len(a),actual_leaf_and_wood_triangle_rows=np.stack((a,k),axis=1).tolist()))
   if nn>15_000_000:raise RuntimeError('actual wood contact cap held')
  merged=sorted(carry+rows,key=lambda r:r['leaf_actor']);newwood.update((d,r['leaf_actor'])for r in merged);woodrows.append(merged);wn.append(nn);(out/f'actual-full-current-wood-fan{d}-holds.json').write_bytes(raw(merged));print('V314 full current wood fan',d,'holds',len(merged),'recomputed',len(rows),'narrow',nn,flush=True)
 # Compare exact same old V260 records, not only immediate prior architecture.
 pp=json.loads((Path(__file__).parent/'v273-proof/prior-actual-full-leaf-peer-contact.json').read_bytes());po={(r['actor_i'],r['actor_j'])for r in pp['actual_held_rows']};wo={(d,r['leaf_actor'])for d in (0,1)for r in json.loads((Path(__file__).parent/f'v274-proof/prior-fan{d}-actual-leaf-wood-contact.json').read_bytes())['actual_held_rows']}
 z=dict(scope='Actual fully merged current source peer and wood contact exact unchanged-pair carryover; independent all changed pairs checked under old strict predicates. No native or full seasonal qualification.',actual_V310_source_sha256=H(B0),actual_changed_actors=len(changed),actual_peer_narrow=narrow,actual_wood_narrow=wn,actual_current_peer_holds=len(newpairs),actual_current_wood_fan_holds=len(newwood),actual_V2931_peer_resolved=len(oldpairs-newpairs),actual_V2931_wood_fan_resolved=len(oldwood-newwood),actual_V2931_peer_introduced=len(newpairs-oldpairs),actual_V2931_wood_fan_introduced=len(newwood-oldwood),actual_V260_peer_introduced=len(newpairs-po),actual_V260_wood_fan_introduced=len(newwood-wo),actual_peer_holds_sha256=H((out/'actual-full-current-peer-holds.json').read_bytes()),actual_wood_holds_sha256=[H((out/f'actual-full-current-wood-fan{d}-holds.json').read_bytes())for d in (0,1)],prior_global_hold_preserved=True)
 (out/'maple-v314-full-corrected-architecture-contact-proof.json').write_bytes(raw(z));print(z)
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('payload','prior','actual','arch','out')];a=p.parse_args();main(a.payload,a.prior,a.actual,a.arch,a.out)
