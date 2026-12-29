"""Recompose exact later Ginkgo actor source changes; accepted existing actor
corrections preserve donor, scale, site clock and original identity. All
remaining known source holds retained, no full later canopy acceptance."""
import argparse,hashlib,json,shutil,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'paired-cambial-branch-emergence-v1'))
from screen_ginkgo_dec29_actual_v7_0460_layered_crown_contacts import narrow
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(a,t='<f4'):return hashlib.sha256(np.ascontiguousarray(a,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--receipt',action='append',required=True);p.add_argument('--outdir',type=Path,required=True);a=p.parse_args();need(not a.out.exists()and not a.outdir.exists(),'fresh source lineage');W=a.workspace
 bank=pin(D/'Ginkgo-Dec29-Actual-V7-0460-Native-Fan-Donor-Bank-Source.json','deee991f6057308ffc443c291cf34e973e9e0e0e1a18d74d0a2f2792551635c2');src=pin(D/'Ginkgo-Dec29-Actual-V7-0460-Layered-Native-Source.json','5b4045f05d2d751da4797bd67cb73db66680ea48f8f20f2168b97e2af5b4add2');rec=pin(D/'Ginkgo-Dec29-Actual-V7-0460-Layered-Crown-Contacts-P0-D0.json','7fff9f569b9c122e1ad3c2af077667a72c9fbeef595418ddb410dd65161877e6');rec1=pin(D/'Ginkgo-Dec29-Actual-V7-0460-Layered-Crown-Contacts-P0-D1.json','073b132591db0cdbce57158fb4ff2703759bc90fcc7efd482fa1bafa35702d5a');need(rec['wood_held']==rec1['wood_held']and rec['peer_held']==rec1['peer_held'],'actual exact both diag known holds')
 r=W/'ginkgo-dec29-actual-v7-0460-layered-native-source';b=W/'ginkgo-dec29-actual-v7-0460-native-fan-donor-bank';v0=r/'WoodVertices.f32le';need(sha(v0)==src['members'][v0.name]['sha256'],'actual original packed wood');V=np.fromfile(v0,'<f4').reshape(-1,3)
 donors={};donorRows={q['source_donor_key']:q for q in bank['actual_donor_rows']};donorFaces={};actorWorld={};actorDonor={};newBanks={};mergeProof=[];actors={q['source_id']:q for q in bank['actual_current_actor_rows']};changed={};receipts=[];held=[]
 for q in bank['actual_donor_rows']:
  p0=b/q['source_donor_key']/'Vertices.f64le';need(sha(p0)==q['members'][p0.name]['sha256'],'actual unchanged material donor source');donors[q['source_donor_key']]=np.fromfile(p0,'<f8').reshape(-1,3);root=b/q['source_donor_key'];o0=root/'Offsets.i32le';f0=root/'Faces.i32le';need(sha(o0)==q['members'][o0.name]['sha256']and sha(f0)==q['members'][f0.name]['sha256'],'exact all donor face topology');oo=np.fromfile(o0,'<i4');ff=np.fromfile(f0,'<i4');donorFaces[q['source_donor_key']]=[ff[oo[i]:oo[i+1]]for i in range(len(oo)-1)]
 for i,q in actors.items():
  P=donors[q['actual_source_donor_key']]*q['actual_source_weight']@np.asarray(q['actual_source_rest_matrix']).T+V[q['actual_source_host']];need(dig(P)==q['actual_source_world_sha256'],'actual original source world exact');actorWorld[i]=P;actorDonor[i]=q['actual_source_donor_key']
 for x in a.receipt:
  n,h=x.split('=',1);p0=D/n;z=pin(p0,h);need(z['actual_source_bank_sha256']==sha(D/'Ginkgo-Dec29-Actual-V7-0460-Native-Fan-Donor-Bank-Source.json'),'actual current source receipt');known=set(z['actual_prior_correction_sha256s']);need(known<=set(receipts),'actual prior source dependency pinned')
  if z['actual_held']:held.append(z['actual_target_id'])
  for q in z['actual_accepted_source_rows']:
   i=q['source_id'];need(i not in changed,'actual prior actor immutability');o=actors[i];v=donors[o['actual_source_donor_key']];need(dig(v,'<f8')==q['actual_donor_source_sha256']and o['actual_source_host']==q['actual_old_host']and o['actual_source_weight']==q['actual_unchanged_weight']and o['actual_source_original_birth']==q['actual_original_birth']and o['actual_source_original_phase']==q['actual_original_phase'],'actual original identity clock/mass exact');newKey=o['actual_source_donor_key']
   if q.get('actual_new_curved_donor_file'):
    curves=pin(D/'Ginkgo-Dec29-Actual-Short-Fan-Petiolar-Curve-Donors-V2-Source.json','178272a864e5a9ef199f60761351c6d6a3746404e397c84a0f59b5fea41f03fc');cp=W/'ginkgo-dec29-actual-short-fan-petiolar-curve-donors-v2'/q['actual_new_curved_donor_file'];need(sha(cp)==q['actual_new_curved_donor_sha256'] and any(c['actual_curved_vertex_sha256']==sha(cp)and c['actual_original_source_vertex_sha256']==dig(v,'<f8') for c in curves['actual_donor_rows']),'actual independently qualified curved donor source')
    cv=np.fromfile(cp,'<f8').reshape(-1,3);need(len(cv)==len(v),'actual unchanged curved donor topology');matrec=donorRows[newKey]['source_visual_material'];ck=hashlib.sha256((dig(cv,'<f8')+json.dumps(matrec,sort_keys=True,separators=(',',':'))).encode()).hexdigest()
    if ck not in donorRows:
     row=dict(donorRows[newKey]);row['source_donor_key']=ck;row['actual_source_geometry_sha256']=dig(cv,'<f8');row['members']=dict(row['members']);row['members']['Vertices.f64le']={'sha256':sha(cp),'bytes':cp.stat().st_size};newBanks[ck]=(newKey,cp);donorRows[ck]=row;donorFaces[ck]=donorFaces[newKey];donors[ck]=cv
    else:need(np.array_equal(donors[ck],cv),'actual existing curved bank exact')
    newKey=ck;v=cv
   P=v*q['actual_unchanged_weight']@np.asarray(q['actual_new_rest']).T+V[q['actual_new_host']];need(dig(P)==q['actual_new_source_world_sha256'],'exact new source world')
   final=z['actual_candidate_attempts'][-1];need(all(not r['actual_wood_held'] and not r['actual_peer_held']for r in final['actual_results']),'actual accepted both diag all source contacts')
   B=np.asarray(q['actual_new_source_world_bounds_m']);need(np.array_equal(B,np.asarray([P.min(0),P.max(0)],float)),'actual exact corrected bounds')
   # Independent accepted sources (prior list lacked a changed actor) can
   # merge only by exact disjoint corrected world geometry bound proof.
   for k,t in changed.items():
    if t['receipt'] not in known:
     C=np.asarray(t['source_change']['actual_new_source_world_bounds_m'])
     if np.any(np.maximum(B[0],C[0])-np.minimum(B[1],C[1])>1e-8):mergeProof.append({'a':i,'b':k,'actual_disjoint_bounds':True})
     else:
      Z=actorWorld[k];ff=donorFaces[newKey];gg=donorFaces[actorDonor[k]]
      for diag in (0,1):
       _,F,T=valid(P,*triangulate(ff,range(len(ff)),diag));_,G,U=valid(Z,*triangulate(gg,range(len(gg)),diag));H,_,n=narrow(T,U,F,G);mergeProof.append({'a':i,'b':k,'diag':diag,'actual_narrow_pairs':n,'actual_held':sorted(H)});need(not H,'independent corrected actor pair strict contacts; otherwise hold')
   changed[i]={'receipt':h,'source_change':q};actorWorld[i]=P;actorDonor[i]=newKey;actors[i]=dict(o,actual_source_donor_key=newKey,actual_source_host=q['actual_new_host'],actual_source_rest_matrix=q['actual_new_rest'],actual_source_world_sha256=q['actual_new_source_world_sha256'],actual_current_contact_status='all current peers and wood clear at sampled date after radial material correction')
  receipts.append(h)
 remainingW=[i for i in rec['wood_held']if i not in changed];remainingP=[p for p in rec['peer_held']if not any(i in changed for i in p)]
 out={'schema':'anuxeve.ginkgo.actual.0460.curved_material_contact_current_lineage','actual_original_bank_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0460-Native-Fan-Donor-Bank-Source.json'),'actual_new_donor_bank_count':len(donorRows),'actual_donor_rows':list(donorRows.values()),'actual_independent_changed_actor_merge_proofs':mergeProof,'actual_receipt_sha256s':receipts,'actual_original_all_actor_count':len(actors),'actual_changed_actor_ids':sorted(changed),'actual_current_actor_rows':list(actors.values()),'actual_known_remaining_wood_held_ids':remainingW,'actual_known_remaining_peer_held_pairs':remainingP,'actual_tried_held_ids':held,'actual_original_wood_hold_count':len(rec['wood_held']),'actual_original_peer_hold_count':len(rec['peer_held']),'scope':'Original all747 source actors exact, same biological source weights/donors/birth/phase. Changed source actors individually exact full peers/wood both strict diagonals and dependency chain or disjoint actual world bounds preserves merge. Remaining uncorrected original P0 known pairs explicit; other 700 actors not independently fully screened, native/visual/lifecycle acceptance held.'}
 a.outdir.mkdir()
 for k,q in donorRows.items():
  root=a.outdir/k;root.mkdir();oldkey,pcurve=newBanks.get(k,(k,None));oldroot=b/oldkey
  for n,rec0 in q['members'].items():
   src0=pcurve if n=='Vertices.f64le'and pcurve is not None else oldroot/n;need(sha(src0)==rec0['sha256'],'exact current physical donor bank member');shutil.copyfile(src0,root/n);need(sha(root/n)==rec0['sha256'],'exact copied source bank member')
 a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(changed),len(remainingW),len(remainingP),flush=True)
if __name__=='__main__':main()
