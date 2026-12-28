"""Actual source changes at four juvenile Ginkgo primary attachment throats only.
Prior all27 qualified leaf geometry remains byte identical; check every actual
unchanged fan against changed wood faces for both source diagonals."""
import argparse,json,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;R=D.parent;FAN=R/'ginkgo-tagged-shoot-anatomy-v1'
sys.path.insert(0,str(FAN));sys.path.insert(0,str(R/'paired-cambial-branch-emergence-v1'))
from screen_ginkgo_dec28_actual_young236_all_fan_crown_source import leafgeom,sha,need,BASE,KEY,STOCK
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,euler
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import wood_contacts
NEW='69282be666e1978d0d4c32a3fba516b07be902ec6f7f266aebcd468df970dde3'
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','old','new','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(not a.out.exists()and sha(mf)==BASE and sha(a.old)==KEY and sha(a.new)==NEW,'exact source pair');j=json.loads(mf.read_bytes())
 def read(n,t=None):
  pp=a.cache/n;need(sha(pp)==j['members'][n]['sha256'],'exact cache member');return np.fromfile(pp,dtype=t)if t else json.loads(pp.read_bytes())
 def proof(p,h):
  need(sha(p)==h,'exact source receipt');return json.loads(p.read_bytes())
 oldhold=proof(FAN/'Ginkgo-Dec28-Actual-Young236-All-Fan-Crown-Physical-Source-Screen.json','f1ba79c2de1e84b759e169e273d0d5c0a23ad99abdcd3c53c940c30c87dafdf3')
 approved=proof(FAN/'Ginkgo-Dec28-Actual-Young236-Targeted-Fan-Radial-Rest-Source-Candidate.json','39a688a6353b2ad2b45c09949ef6a283e4d36ac712bd8ab8bba7ed33febb0a72')
 local=proof(D/'Ginkgo-Dec28-Actual-Young236-Primary-Subordinate-Taper-Local-Clearance.json','8d6cf6dc44d1568209c3e73e6a7a5660ac9f4c52dfad264bd3033f47f267a501')
 need(not approved['held'] and approved['actual_all27_static_source_qualified'] and not local['held_new_crossings'],'actual prior leaf and current local wood source qualification')
 V=np.fromfile(a.old,'<f4').reshape(-1,3);W=np.fromfile(a.new,'<f4').reshape(-1,3);o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');L,_=read('Original-Organ-Rows.json')
 delta=np.any(V!=W,axis=1);allhosts=np.asarray(sorted({r['host']for r in L}),np.int32);need(not delta[allhosts].any(),'actual old source leaf sites unchanged')
 changed=np.maximum.reduceat(delta[f],o[:-1]);ids=np.flatnonzero(changed);faces={i:f[o[i]:o[i+1]] for i in ids}
 rows={r['index']:r for r in oldhold['actual_source_visible_actor_rows']};need(len(rows)==27,'actual all prior27 actors')
 patch={int(k):v for k,v in oldhold['actual_source_candidate_angle_patch'].items()};selected={r['id']:r['actual_selected_matrix']for r in approved['actual_rows']}
 need(sha(STOCK/'botanical_geometry.py')=='28a00283b473f557006f3e994c641035f9fd81fb9d8f79e711765611333d0dc4','actual donor')
 sys.path.insert(0,str(STOCK));from botanical_geometry import lamina
 checks=[]
 for diag in (0,1):
  S,F=triangulate([faces[i]for i in ids],ids,diag);S,F,T=valid(W,S,F);hold={};exempt=0
  for i,r in rows.items():
   M=np.asarray(selected[i]) if i in selected else euler(*patch.get(i,[r['tilt'],r['roll'],r['spin']]))
   a0=leafgeom(r,V,r['display_weight'],M,lamina,diag);a1=leafgeom(r,W,r['display_weight'],M,lamina,diag);need(np.array_equal(a0['t'],a1['t']),'actual unchanged prior source leaf triangles and peers')
   l=a1['t'].min((0,1));h=a1['t'].max((0,1));mask=np.all((T.min(1)<=h+1e-9)&(T.max(1)>=l-1e-9),axis=1)
   ids0,e=wood_contacts(a1,T[mask],F[mask],faces) if mask.any()else(set(),0);exempt+=e
   if ids0:hold[i]=sorted(ids0)
  checks.append({'diag':diag,'actual_changed_wood_triangles':len(T),'actual_unchanged27_leaf_actor_ids':sorted(rows),'actual_held_leaf_wood_pairs':hold,'actual_own_proximal_exempt_pairs':exempt})
 r={'schema':'anuxeve.ginkgo.dec28.actual_young236_primary_taper_all27_leaf_clearance','actual_changed_wood_key_sha256':NEW,'actual_prior_wood_key_sha256':KEY,'actual_prior_leaf_qualification_sha256':'39a688a6353b2ad2b45c09949ef6a283e4d36ac712bd8ab8bba7ed33febb0a72','actual_local_taper_clearance_sha256':'8d6cf6dc44d1568209c3e73e6a7a5660ac9f4c52dfad264bd3033f47f267a501','actual_changed_source_vertices':int(delta.sum()),'actual_changed_wood_faces':len(ids),'rows':checks,'held':any(x['actual_held_leaf_wood_pairs']for x in checks),'scope':'Actual all27 prior qualified fan geometry/peer contacts unchanged; each checked against actual changed primary wood across both diagonals. No native or continuous/optic acceptance.'}
 with a.out.open('x')as f0:json.dump(r,f0,indent=2,sort_keys=True);f0.write('\n')
 print(sha(a.out),r['held'],flush=True)
if __name__=='__main__':main()
