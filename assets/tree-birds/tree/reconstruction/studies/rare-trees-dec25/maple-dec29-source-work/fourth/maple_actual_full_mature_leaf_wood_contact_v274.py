"""Actual all mature old/new leaf vs true whole wood, both fans. Same original
first-petiole own-host seat convention, all other physical contacts retained.
Exact source geometry; both current actual canopy candidates. No native or
continuous seasonal authority."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root),str(root/'third')]
from maple_actual_decusssate_nodes_v196 import tri
from spruce_actual_linked_needle_surface_r577 import tri_hits
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def bins(T):
 lo=T.min(1);hi=T.max(1);c=(lo+hi)*.5;r=((hi-lo)*.5).max(1);g=np.floor(np.log2(np.maximum(r,1e-13))).astype(int);groups=[]
 for k in sorted(set(g)):
  js=np.flatnonzero(g==k);groups.append((js,cKDTree(c[js]),float(r[js].max())))
 return lo,hi,c,r,groups
def main(payload,old,arch,leafproof,out):
 p=(payload/'maple-coherent-mature-payload-v260-proof.json').read_bytes();assert H(p)=='2a2e8f9acdd39327196e4007f3d924dd267d58e77a87cad8fcc307016052deaa';P=json.loads(p)
 def ar(k,t):b=(payload/k).read_bytes();assert H(b)==P['source_files'][k]['sha256'];return np.frombuffer(b,t)
 b=old.read_bytes();assert H(b)=='a94aff463dd6deccfc6bc7d934d48d59915ba62aa227e189606fbea0ec3e5ca8';V=np.frombuffer(b,'<f8').reshape(-1,3);b=(arch/'maple-v269-wood.f64').read_bytes();assert H(b)=='c0e64afdeaea76d0c7edbd146cce3714373eaaad3fdcf266096d33fc8bc10c65';W=np.frombuffer(b,'<f8').reshape(-1,3);L=ar('wood-loops.i32','<i4');S=ar('wood-polygon-start.i32','<i4');M=ar('wood-polygon-total.i32','<i4');owner=ar('wood-owner.i32','<i4');F=[tuple(L[j:j+n].tolist())for j,n in zip(S,M)];rec=json.loads((payload/'leaf-actor-records.json').read_bytes());O=ar('leaf-vertices.f32','<f4').reshape(-1,3).astype('f8');b=(leafproof/'maple-v271-leaf.f64').read_bytes();assert H(b)=='ebcc978dce41bd118a3bb913c83aeb679c544142665dcfa9e25969e72928602f';Z=np.frombuffer(b,'<f8').reshape(-1,3);L=ar('leaf-loops.i32','<i4');S=ar('leaf-polygon-start.i32','<i4');M=ar('leaf-polygon-total.i32','<i4');leaf=[];start=0
 for q in rec:
  i=q['first_vertex'];f=[tuple(int(k)-i for k in L[j:j+m])for j,m in zip(S[start:start+q['faces']],M[start:start+q['faces']])];leaf.append([tri(f,d)for d in (0,1)]);start+=q['faces']
 assert len(rec)==4446;out.mkdir(exist_ok=False);rr=[]
 for stage,WW,X in (('prior',V,O),('new',W,Z)):
  fan=[]
  for d in (0,1):
   I,fi=tri(F,d);T=WW[I];lo,hi,c,r,group=bins(T);narrow=seatn=0;rows=[]
   for idx,q in enumerate(rec):
    i=q['first_vertex'];A=X[i:i+q['vertices']];tri0,leaf_face=leaf[idx][d];B=A[tri0];al=B.min(1);ah=B.max(1);ac=(al+ah)*.5;ar0=((ah-al)*.5).max(1);amin=A.min(0);amax=A.max(0);center=(amin+amax)*.5;rad=float(((amax-amin)*.5).max());j0=[]
    for js,tree,upper in group:
     ids=tree.query_ball_point(center,rad+upper+2e-10,p=np.inf);k=js[np.asarray(ids,'i4')];keep=np.all(hi[k]>=amin-1e-10,axis=1)&np.all(amax>=lo[k]-1e-10,axis=1);j0.extend(k[keep].tolist())
    if not j0:continue
    j=np.asarray(j0,'i4');tree=cKDTree(c[j]);P0=tree.query_ball_point(ac,ar0+float(r[j].max())+2e-10,p=np.inf);n=np.fromiter(map(len,P0),int,len(P0))
    if not n.sum():continue
    a=np.repeat(np.arange(len(B)),n);k=j[np.concatenate(P0).astype('i4')];keep=np.all(ah[a]>=lo[k]-1e-10,axis=1)&np.all(hi[k]>=al[a]-1e-10,axis=1);a=a[keep];k=k[keep];narrow+=len(a)
    if len(a):
     z=tri_hits(B[a],T[k]);a=a[z];k=k[z]
     # Exact original root-petiole face scope and same literal own host.
     # Shared original host vertices at welded collar are still original
     # host. No nonroot or foreign body is exempt.
     own=np.any(owner[I[k]]==q['actual_host_axis'],axis=1)&np.isin(leaf_face[a],list(range(12))+[36,38,40,42]);seatn+=int(own.sum());a=a[~own];k=k[~own]
     if len(a):rows.append(dict(leaf_actor=q['id'],actual_host=q['actual_host_axis'],actual_nonseat_triangle_pairs=len(a),actual_leaf_and_wood_triangle_rows=np.stack((a,k),axis=1).tolist()))
    if idx%800==0:print(stage,'fan',d,'actual actor',idx,'held',len(rows),'narrow',narrow,flush=True)
    if narrow>15_000_000:raise RuntimeError('actual full leaf-wood contact budget held; no complete receipt')
   z=dict(stage=stage,fan=d,actual_leaf_actor_count=len(rec),actual_narrow=narrow,actual_original_root_own_contact_rows=seatn,actual_nonseat_held_actor_count=len(rows),actual_held_rows=rows);(out/f'{stage}-fan{d}-actual-leaf-wood-contact.json').write_bytes(raw(z));fan.append(z)
  rr.append(fan)
 a={(z['fan'],x['leaf_actor'])for z in rr[0]for x in z['actual_held_rows']};b0={(z['fan'],x['leaf_actor'])for z in rr[1]for x in z['actual_held_rows']};q=dict(scope='Actual entire mature current leaf-wood both original fans old/new physical contact, original root convention and all other actual holds retained. No native/continuous acceptance.',actual_prior_payload_sha256=H(p),actual_new_wood_sha256=H(W.astype('<f8').tobytes()),actual_new_leaf_sha256=H(b),actual_old_nonseat_actor_fan_count=len(a),actual_new_nonseat_actor_fan_count=len(b0),actual_retained_actor_fan_count=len(a&b0),actual_new_introduced_actor_fan_count=len(b0-a),actual_resolved_actor_fan_count=len(a-b0),actual_new_only_actor_fans=sorted(b0-a),actual_reports_sha256=[H(raw(z))for y in rr for z in y],prior_global_hold_preserved=True);(out/'maple-v274-full-leaf-wood-contact-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_new_only_actor_fans'},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('payload','old','arch','leafproof','out')];a=p.parse_args();main(a.payload,a.old,a.arch,a.leafproof,a.out)
