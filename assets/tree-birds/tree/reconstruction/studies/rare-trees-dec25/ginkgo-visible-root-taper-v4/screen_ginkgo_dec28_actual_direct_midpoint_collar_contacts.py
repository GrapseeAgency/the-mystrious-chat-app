"""Actual directly evaluated transported source at .263 and .3175; targeted existing
root shoulder and direct primary collar/first-four shaft rings vs all
actual active wood, both diagonals. Old source residual pairs retained,
new candidate transverse crossings held. No general animation or native.
"""
import argparse,json,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;R=D.parent;sys.path.insert(0,str(R/'paired-cambial-branch-emergence-v1'))
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,idx,broad,hit_pairs
from derive_ginkgo_dec28_actual_young236_rounded_root_shoulder import sha,need,BASE
RECEIPT='4f4ad6e500484656005eb6d1469e23811809d998aad60114fa848430e92aa454'
GUARD='746cf10666d7d1352bf17354eeb64bbbe750d5efcb0a3cb3582cc2288ab660b1'
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','keys','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';pr=a.keys/'receipt.json';need(not a.out.exists() and sha(mf)==BASE and sha(pr)==RECEIPT and sha(a.keys/'guard.json')==GUARD,'actual direct evaluator material transport identity');j=json.loads(mf.read_bytes());stock=json.loads(pr.read_bytes());need(stock['actual_exact_regenerated_topology'] and not stock['actual_dormant_structure_held'],'actual direct evaluator dormant structural qualification')
 def read(n,t=None):
  pp=a.cache/n;need(sha(pp)==j['members'][n]['sha256'],'actual source member');return np.fromfile(pp,dtype=t)if t else json.loads(pp.read_bytes())
 o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');d=read('Dense-Vertex-Map.i32le','<i4');md=read('Source-Geometry-Metadata.json');axes=md['axes']
 def rings(i):
  q=axes[i];k=md['offset'][i];return d[k:k+q['rings']*q['sides']].reshape(q['rings'],q['sides'])
 def collars(i):
  q=axes[i];return [d[k:k+q['sides']]for k in md['collar_offsets'][i]]
 # Include all existing living original root collars and first-order
 # primary collar sites active at each actual age, not mature elsewhere.
 results=[]
 for age,tag in ((.263,'0p263'),(.3175,'0p3175')):
  rec=next(r for r in stock['actual_midpoint_rows']if r['age']==age);path=a.keys/rec['actual_corrected_key'];need(sha(path)==rec['actual_corrected_key_sha256'],'actual corrected candidate key')
  oldkey=a.keys/rec['actual_original_key'];need(sha(oldkey)==rec['actual_original_key_sha256'],'actual direct exact original midpoint');V=np.fromfile(oldkey,'<f4').reshape(-1,3);W=np.fromfile(path,'<f4').reshape(-1,3);tids=set();axes_checked=[]
  for i,q in enumerate(axes):
   if q['order']==0:
    ii=rings(i)[:5].ravel()
   elif q['order'] in (-1,1) and q['start']<age:
    ii=np.r_[rings(i)[:5].ravel(),*collars(i)]
   else:continue
   tids.update(int(x)for x in ii if x>=0);axes_checked.append(i)
  target=np.maximum.reduceat(np.isin(f,list(tids)),o[:-1]);lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);nl=np.minimum.reduceat(W[f],o[:-1],axis=0);nh=np.maximum.reduceat(W[f],o[:-1],axis=0);active=(np.sum(hi-lo>1e-9,axis=1)>=2)|(np.sum(nh-nl>1e-9,axis=1)>=2);ids=np.flatnonzero(active);need(len(ids)<40000,'bounded targeted young actual wood')
  faces=[f[o[i]:o[i+1]]for i in ids];checks=[]
  for diag in (0,1):
   S,F=triangulate(faces,ids,diag);sets=[]
   for X in (V,W):
    S0,F0,T=valid(X,S,F);ii=np.flatnonzero(target[F0]);P=broad(T[ii],T,idx(T));u,v=ii[P[:,0]],P[:,1];keep=(u!=v)&(F0[u]!=F0[v])&~np.any(S0[u,:,None]==S0[v,None,:],axis=(1,2));pp=np.unique(np.sort(np.column_stack((u[keep],v[keep])),axis=1),axis=0);hh,_=hit_pairs(T,T,pp,faceA=F0,faceB=F0)
    sets.append(({tuple(sorted(q))for q in hh},len(ii),len(pp),len(T)))
   x,y=sets;checks.append({'diag':diag,'actual_original_target_triangles':x[1],'actual_corrected_target_triangles':y[1],'actual_original_narrow_pairs':x[2],'actual_corrected_narrow_pairs':y[2],'actual_original_crossing_pairs':sorted(x[0]),'actual_corrected_crossing_pairs':sorted(y[0]),'actual_new_crossing_pairs':sorted(y[0]-x[0]),'actual_removed_crossing_pairs':sorted(x[0]-y[0])})
  results.append({'age':age,'actual_target_axes':axes_checked,'actual_target_material_vertex_count':len(tids),'actual_potential_active_wood_faces':len(ids),'checks':checks})
 held=any(c['actual_new_crossing_pairs']for r in results for c in r['checks'])
 out={'schema':'anuxeve.ginkgo.dec28.actual_direct_midpoint_transport_collar_contact_screen','actual_direct_midpoint_receipt_sha256':RECEIPT,'actual_direct_midpoint_guard_sha256':GUARD,'actual_older_key_rows':results,'actual_held_new_crossings':held,'scope':'Actual original and corrected later root shoulder and active first-primary collar/first-five shaft rings vs all active wood, both source triangulations. Strict transverse crossings only, no full source root/whole wood/leaf clearance or continuous/native claim.'}
 with a.out.open('x')as fp:json.dump(out,fp,indent=2,sort_keys=True);fp.write('\n')
 print(sha(a.out),held,[(r['age'],[(len(c['actual_original_crossing_pairs']),len(c['actual_corrected_crossing_pairs']),len(c['actual_new_crossing_pairs']))for c in r['checks']])for r in results],flush=True)
if __name__=='__main__':main()
