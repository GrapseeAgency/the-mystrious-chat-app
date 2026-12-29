"""Actual .516 living primary8 tip cap against sole two actual current
physical leaf bounds, exact source donor geometry; both strict diagonals."""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'paired-cambial-branch-emergence-v1'))
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid
from screen_ginkgo_dec29_actual_v7_0460_layered_crown_contacts import narrow
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh source exact cap leaf contacts')
 cap=pin(D/'Ginkgo-Dec29-Actual-V7-0516-Live-Primary-Terminal-Caps-Source.json','0b5b07e19dcf76894eb5019d5ef186bcf398c1c8ec82b52ae53fcdbbd21b2257');need(cap['actual_held_cap_axis_ids']==[8],'actual only one cap held');c=next(q for q in cap['actual_current_living_cap_rows']if q['source_axis']==8);need(c['actual_source_overlapping_leaf_bounds_held_ids']==[94,11511]and not any(q['actual_strict_self_hits'] or q['actual_strict_nonincident_original_wood_hits']for q in c['actual_local_wood_checks']),'actual original cap wood passed both diag')
 src=pin(D/'Ginkgo-Dec29-Actual-0516-V7-Living-Anatomical-Crown-Source.json','81d51cea6c25beb21747fb847a2bc1f3840295003da45b3cfbe188286a581c09');old=pin(D/'Ginkgo-Dec29-Actual-Age-0p516-Anatomical-Crown-Source.json','6afed270ddd65caf3c2b7535930b3b99570c867adf2267c73b94ba2e11acaa50')
 Wp=W/'Ginkgo-Dec29-Actual-V7-0516-Primary-Arch-Float-Material-Repair.f32le';need(sha(Wp)==src['actual_current_corrected_wood_key_sha256'],'actual living wood source');V=np.fromfile(Wp,'<f4').reshape(-1,3).astype(float);C=np.vstack((V[c['actual_source_unchanged_tip_ring_ids']],c['actual_source_cap_vertices_m']));need(dig(C)==c['actual_source_cap_patch_sha256'],'actual exact organic tip patch')
 r=W/'ginkgo-dec29-actual-0516-v7-living-anatomical-crown';s=W/'ginkgo-dec29-actual-age-0p516-anatomical-crown-source'
 def read(root,j,n,t):p=root/n;need(sha(p)==j['members'][n]['sha256'],'actual source member '+n);return np.fromfile(p,t)
 ids=read(r,src,'ActualId.i32le','<i4');H=read(r,src,'ActualMaterialHost.i32le','<i4');M=read(r,src,'ActualMaterialRest.f64le','<f8').reshape(-1,3,3);B=read(r,src,'ActualMaterialBodyBounds.f32le','<f4').reshape(-1,2,3);w=read(s,old,'OriginalWeight.f64le','<f8');var=read(s,old,'PhysicalDonorClass.i32le','<i4');need(np.array_equal(ids,read(s,old,'OriginalActorId.i32le','<i4')),'actual source actor roster')
 short=pin(D/'Ginkgo-Dec29-Actual-Short-Fan-Conforming-Vein-Relief-Source.json','a11c65784f7d9b1607d6dcab9fd08bb52dc7433bc7bda15ded0749860150ec90');long=pin(D/'Ginkgo-Dec29-Actual-Long-Fan-Conforming-Vein-Relief-V2-Source.json','cfea77b52672486d026da3e98d8a162683241548b7e17b45534f071f38917b2c');donors={q['actual_source_variant']+offset:q for offset,j in ((0,long),(4,short))for q in j['actual_material_donor_rows']};rows=[]
 for i in (94,11511):
  k=int(np.flatnonzero(ids==i)[0]);need(not any(q['source_id']==i for q in src['actual_transported_prior_actor_donor_overrides']),'actual ordinary current physical source donor');q=donors[var[k]];v=np.asarray(q['actual_new_vertices_m']);need(dig(v,'<f8')==q['actual_new_vertex_sha256'],'actual exact physical donor source');P=v*w[k]@M[k].T+V[H[k]];need(np.array_equal(np.asarray([P.min(0),P.max(0)],'<f4'),B[k]),'actual source leaf world bounds')
  for d in (0,1):
   _,F,T=valid(C,*triangulate(c['actual_candidate_faces_local'],range(len(c['actual_candidate_faces_local'])),d));_,F0,U=valid(P,*triangulate(q['actual_new_triangles'],range(len(q['actual_new_triangles'])),d));H0,_,N=narrow(T,U,F,F0);rows.append({'source_id':i,'diag':d,'actual_source_world_sha256':dig(P),'actual_narrow_pairs':N,'actual_held':sorted(H0)})
 out={'schema':'anuxeve.ginkgo.actual.0516.primary8.cap.leaf.source','actual_cap_source_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0516-Live-Primary-Terminal-Caps-Source.json'),'actual_leaf_contact_rows':rows,'actual_held_ids':sorted({q['source_id']for q in rows if q['actual_held']}),'scope':'Actual exact two current .516 physical leaf donor bounds overlap tested on both canonical diagonals; old wood/self source cap checks clear, no global or native/lifecycle acceptance.'}
 a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),out['actual_held_ids'])
if __name__=='__main__':main()
