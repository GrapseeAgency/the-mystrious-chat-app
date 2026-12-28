"""Actual .345 Ginkgo 14 same full-sized senescing source fans vs actual original current wood and all 99 source actor peers, both actual source triangulations. Prior native-ready shrinking candidate unchanged; no native/whole age acceptance."""
import argparse,json,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
from compose_ginkgo_dec28_actual_0345_larger_native_source import compose,manifest,exact,sha,need,KEY
from screen_ginkgo_dec28_actual_young236_all_fan_crown_source import leafgeom
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import wood_contacts,peer_contacts
RET='3f7d1740869053cc329fed38a2fb27183c1c29ce7f0937804ae8483cb9691731';COMP='279de7185bea3748117a7a25cb40fc5c18e71809e1357ac0e43ad5bd7c414a70'
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','key','bark','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'distinct source receipt');x=compose(a.cache,a.key,a.bark);need(manifest(*x)==exact(D/'Ginkgo-Dec28-Actual-0345-Larger-Native-Source-Composition.json',COMP),'actual previous exact 99 actors')
 V,off,flat,roles,bfields,bm,grass,leaves=x;ret=exact(D/'Ginkgo-Dec28-Actual-Main-Cohort-Age-Retirement-Source.json',RET);T={r['source_id']:r for r in ret['actual_individual_source_rows']};need(len(T)==14,'actual fourteen target rows');A={r['index']:(r,w,M,v,ff,rm)for r,w,M,v,ff,rm,t in leaves};need(set(T)<=set(A)and len(A)==99,'actual source roster');B=A.copy()
 for i,r in T.items():
  row=next(q for q in r['actual_age_source_samples']if q['age']==.345);rr,w,M,v,ff,rm=A[i];need(row['source_state']=='age_senescing'and rr['host']==r['source_host']and np.array_equal(M,np.asarray(r['actual_original_stable_rest'])),'actual same mature source body/rest/host');B[i]=(rr,row['source_same_full_physical_size'],M,v,ff,rm)
 lo=np.minimum.reduceat(V[flat],off[:-1],axis=0);hi=np.maximum.reduceat(V[flat],off[:-1],axis=0);ids=np.flatnonzero(np.sum(hi-lo>1e-9,axis=1)>=2);need(len(ids)<40000,'actual original 40k scoped geometry face limit');faces={i:flat[off[i]:off[i+1]]for i in ids};checks=[]
 for diag in (0,1):
  SS,FF=triangulate([faces[i]for i in ids],ids,diag);_,FF,W=valid(V,SS,FF);wlo=W.min(1);whi=W.max(1);q=[]
  for name,C in (('original_shrink',A),('actual_fullsize',B)):
   actors={}
   for i,(r,w,M,v,ff,rm)in C.items():
    def custom(kind,var):return v.tolist(),ff,rm
    actors[i]=leafgeom(r,V,w,M,custom,diag)
   H={};P={};tested=set();contacts=0
   for i in sorted(T):
    z=actors[i];l=z['t'].min((0,1));h=z['t'].max((0,1));mask=np.all((wlo<=h+1e-9)&(whi>=l-1e-9),axis=1);held,ex=wood_contacts(z,W[mask],FF[mask],faces)if mask.any()else(set(),0);contacts+=ex
    if held:H[i]=sorted(held)
    for k,y in actors.items():
     if i==k:continue
     pair=tuple(sorted((i,k)))
     if pair in tested:continue
     tested.add(pair);p0=peer_contacts(z,y)
     if p0:P[str(pair)]=sorted(p0)
   q.append({'state':name,'actual_target_wood_held':H,'actual_target_peer_held':P,'actual_intentional_proximal_hits':contacts,'actual_target_peer_pair_count':len(tested)})
  checks.append({'diag':diag,'actual_source_wood_triangles':len(W),'comparisons':q})
 held=any(c['actual_target_wood_held']or c['actual_target_peer_held']for q in checks for c in q['comparisons']if c['state']=='actual_fullsize')
 r={'schema':'anuxeve.ginkgo.dec28.actual_0345_main_fullsize_retirement_source','actual_prior_native_ready_source_sha256':COMP,'actual_age_retirement_source_sha256':RET,'actual_geometry_sha256':KEY,'actual_source_face_count':len(ids),'actual_target_ids':sorted(T),'actual_total_current_peers':len(A),'actual_fullsize_held':held,'actual_source_checks':checks,'scope':'Actual only target 14 same-source full-sized .345 senescing main fans vs original current source wood/all99 visible actor peers. Prior 43-target shrinking-source composition remains immutable. No native, wider contact, later age or artistic qualification.'}
 a.out.open('x').write(json.dumps(r,indent=2,sort_keys=True)+'\n');print(sha(a.out),held,flush=True)
if __name__=='__main__':main()
