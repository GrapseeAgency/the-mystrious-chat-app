"""Actual current .516 material source lineage using exact original stage
wood, transport of 15 earlier actors, and later physical correction receipts.
No source body removed and no proof carried to distinct V7 wood candidate."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--outdir',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists()and not a.outdir.exists(),'fresh exact .516 source lineage')
 tr=pin(D/'Ginkgo-Dec29-Actual-0516-Material-Lineage-Transport-Source.json','a5974ffd0178c1956ac3eefdff1c0c0081ad98ff451256d8b1c5ea04d1baee25');src=pin(D/'Ginkgo-Dec29-Actual-Age-0p516-Anatomical-Crown-Source.json','6afed270ddd65caf3c2b7535930b3b99570c867adf2267c73b94ba2e11acaa50');bank=pin(D/'Ginkgo-Dec29-Actual-V7-0460-Curved-Material-Current-Lineage-15-Source.json','2bebda8f8877f6576fba177928f8b7d8900454afb79327bdc4826fc6aa3f54c9')
 prior=[pin(D/f'Ginkgo-Dec29-Actual-0516-Material-Lineage-Contacts-G{i}.json',h)for i,h in enumerate(['7554bc5729d466de6e291d6f5902b06010cbd802610c013198ff514ce91e394b','e6d5c7db46912ff26afe0bf87c615c26ca44e339b8a9fcc217527489241cdf92','9682cf3ac91b5ce6d6c6ac42b1d8a0566f5b0939b32a314afbc8aca519f0dd6a'])]
 r=W/'ginkgo-dec29-actual-0516-material-lineage-transport';s=W/'ginkgo-dec29-actual-age-0p516-anatomical-crown-source'
 def read(root,j,n,t):p=root/n;need(sha(p)==j['members'][n]['sha256'],'actual source '+n);return np.fromfile(p,t)
 ids=read(r,tr,'OriginalId.i32le','<i4');H=read(r,tr,'ActualMaterialHost.i32le','<i4');M=read(r,tr,'ActualMaterialRest.f64le','<f8').reshape(-1,3,3);B=read(r,tr,'ActualMaterialBounds.f32le','<f4').reshape(-1,2,3);w=read(s,src,'OriginalWeight.f64le','<f8');var=read(s,src,'PhysicalDonorClass.i32le','<i4');need(len(ids)==1628 and np.array_equal(ids,read(s,src,'OriginalActorId.i32le','<i4')),'actual all original current source actors')
 Vp=W/'ginkgo-dec28-mature-material-candidate/Ginkgo-Dec28-Actual-Adult-Source-Transport-Age-0p516.f32le';need(sha(Vp)==tr['actual_later_0516_wood_sha256'],'actual original later wood source');V=np.fromfile(Vp,'<f4').reshape(-1,3);ind={int(x):i for i,x in enumerate(ids)};fix={q['source_id']:q for q in tr['actual_all_corrected_0460_later_source_rows']}
 donors={};root=W/'ginkgo-dec29-actual-v7-0460-curved-material-donor-bank'
 for q in bank['actual_donor_rows']:
  vv=read(root/q['source_donor_key'],q,'Vertices.f64le','<f8').reshape(-1,3);donors[q['source_donor_key']]=vv
 short=pin(D/'Ginkgo-Dec29-Actual-Short-Fan-Conforming-Vein-Relief-Source.json','a11c65784f7d9b1607d6dcab9fd08bb52dc7433bc7bda15ded0749860150ec90');long=pin(D/'Ginkgo-Dec29-Actual-Long-Fan-Conforming-Vein-Relief-V2-Source.json','cfea77b52672486d026da3e98d8a162683241548b7e17b45534f071f38917b2c')
 for off,q in ((0,long),(4,short)):
  for row in q['actual_material_donor_rows']:
   vv=np.asarray(row['actual_new_vertices_m']);need(dig(vv,'<f8')==row['actual_new_vertex_sha256'],'actual physical source donor exact');donors[str(row['actual_source_variant']+off)]=vv
 donorID=[fix[int(i)]['actual_previous_native_ready_donor_key']if int(i)in fix else str(var[k])for k,i in enumerate(ids)]
 # Explicit original held reports then actual correction order.
 receipts=[
 ('Ginkgo-Dec29-Actual-0516-Material-Lineage-Radial-Contact-48-Source.json','6e5d150a103d834df94b9f5d2800ae66093451224a24b4cdc88737c572b3715b'),
 ('Ginkgo-Dec29-Actual-0516-Material-Lineage-Peer-Contact-16-Source.json','4d78fd38348935994828eb8032936a214e1b47a217eb957ecc65e53b3e52521b'),
 ('Ginkgo-Dec29-Actual-0516-Material-Lineage-Peer-Contact-29-Source.json','8be4991015013b4b62337edbf9afa1279617081b0eb45b91df3f54cb3a57d35c'),
 ('Ginkgo-Dec29-Actual-0516-Material-Lineage-Peer-Contact-30-Source.json','a872249fcf3c2fbae8c702158e54e2995ff96f01210426af81d158bf0045b414'),
 ('Ginkgo-Dec29-Actual-0516-Material-Lineage-Peer-Contact-32-Source.json','8d52a7b0e07e90ab1da4d7c2c80fb404049787aca233ba7f83253f6ad7217856'),
 ('Ginkgo-Dec29-Actual-0516-Material-Lineage-Peer-Contact-33-Source.json','30b2fbee9e405bf89483d91678d919aced446ed8222b68c8bef40079e9c75a50'),
 ('Ginkgo-Dec29-Actual-0516-Material-Lineage-Peer-Contact-37-Source.json','cee64456d1b7b573293b5c1b03a6ac590bfc04815cc6f742591d61d5efe81d14'),
 ('Ginkgo-Dec29-Actual-0516-Material-Lineage-Peer-Contact-43-Source.json','af41cc06956ba84f148db7e8c89b41b0005204790e01cd0c64dee70fb5d3f897'),
 ('Ginkgo-Dec29-Actual-0516-Material-Lineage-Peer31-Correction-Source.json','a7deb1d24c4f579ddd182476956652f0c9e0ff59252896047bea62121690ee8f')]
 seen=[];changes=[]
 for n,h in receipts:
  j=pin(D/n,h);need(j['actual_material_transport_sha256']==sha(D/'Ginkgo-Dec29-Actual-0516-Material-Lineage-Transport-Source.json')and j.get('actual_prior_correction_sha256s',[])==seen,'actual exact chronological source correction dependencies')
  for q in j['actual_accepted_source_rows']:
   i=q['source_id'];k=ind[i];v=donors[donorID[k]];need(H[k]==q['actual_prior_0516_host']and w[k]==q['actual_unchanged_current_weight']and dig(v,'<f8')==q['actual_donor_source_sha256'],'actual unchanged original source donor and scale');latest=j['actual_attempt_rows'][-1];need(all(not z['actual_wood_held']and not z['actual_peer_held']for z in latest['actual_current_checks']),'actual both strict current physical correction checks')
   H[k]=q['actual_new_0516_host'];M[k]=np.asarray(q['actual_new_0516_rest']);P=v*w[k]@M[k].T+V[H[k]];need(dig(P)==q['actual_new_world_sha256'],'actual corrected source world exact');B[k]=np.asarray([P.min(0),P.max(0)],'<f4');changes.append(dict(q,source_receipt_sha256=h))
  seen.append(h)
 rows=[r for p in prior for r in p['actual_physical_contact_rows']];oldW={q['source_id']for q in rows if q['actual_wood_held']};oldP={tuple(sorted((q['source_id'],int(i))))for q in rows for i in q['actual_peer_held']};changed={q['source_id']for q in changes};remainingW=sorted(oldW-changed);remainingP=sorted(p for p in oldP if not changed.intersection(p));need(remainingW==[17] and not remainingP,'actual reported remaining later known holds')
 a.outdir.mkdir();members={}
 for n,X,t in [('MaterialHost.i32le',H,'<i4'),('MaterialRest.f64le',M,'<f8'),('MaterialBounds.f32le',B,'<f4'),('ActorId.i32le',ids,'<i4')]:
  p=a.outdir/n;np.ascontiguousarray(X,dtype=t).tofile(p);members[n]={'sha256':sha(p),'bytes':p.stat().st_size}
 out={'schema':'anuxeve.ginkgo.actual.0516.material.current.lineage','actual_prior_source_transport_sha256':sha(D/'Ginkgo-Dec29-Actual-0516-Material-Lineage-Transport-Source.json'),'actual_exact_source_wood_sha256':sha(Vp),'actual_original_actor_count':len(ids),'actual_prior_transferred_scope_ids':sorted(fix),'actual_current_source_changes':changes,'actual_current_14_prior_actors_clear_ids':sorted(set(fix)-set(remainingW)),'actual_current_peer_only_external_actor31_qualified':31 in changed,'actual_current_known_remaining_wood_hold_ids':remainingW,'actual_current_known_remaining_peer_hold_pairs':remainingP,'actual_exact_receipt_sha256s':seen,'members':members,'scope':'Actual original later .516 wood candidate stage (not distinct new V7 shortened/curved wood). All 15 transferred prior actors rechecked, 14 now exact scoped current physical clearance; one residual actor17 wood hold, all original scoped peer pairs resolved, external peer31 now physically qualified. Original donor anatomy/weights/clock identities stable. Global later contacts and native/artistic acceptance held.'}
 a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(changes),remainingW,remainingP)
if __name__=='__main__':main()
