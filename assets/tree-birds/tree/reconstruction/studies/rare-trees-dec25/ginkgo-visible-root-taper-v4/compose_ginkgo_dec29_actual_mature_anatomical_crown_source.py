"""Actual full mature and mid-age Ginkgo source anatomy: species long- vs
short-shoot donor shapes, all stable original source actors and clocks.
Material seat/radial rest candidate on actual own ring, no arbitrary foliage
or shrink. Candidate contact/artistic acceptance explicitly held."""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
from scipy.optimize import linear_sum_assignment
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'paired-cambial-branch-emergence-v1'))
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import rotate_between,unit
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact '+p.name);return json.loads(p.read_bytes())
def s3(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--outdir',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--age',choices=('0p516','0p635','1p000'),required=True);a=p.parse_args();need(not a.out.exists()and not a.outdir.exists(),'fresh actual anatomical stage source');W=a.workspace
 prior=pin(D/'Ginkgo-Dec28-Actual-Whole-Mature-Growth-Annual-Point-Source.json','38d87d036bd7e10a52e738de7618f729d644fbeceab4dfb176532424f68cd6ca');lineage=pin(D/'Ginkgo-Dec29-Actual-V7-0460-Radial-Current-Lineage-8-Source.json','26cd9476fa0bb9fcfacb3c09d51c65d57dd7487d256318e8611cd69d31af86d9')
 r=W/'ginkgo-dec28-actual-whole-mature-growth-annual-v2'
 def read(n,t):p=r/n;need(sha(p)==prior['actual_source_member_files'][n]['sha256'],'actual original point source '+n);return np.fromfile(p,t)
 ids=read('ids.i32le','<i4');host=read('host.i32le','<i4');br=read('branch.i32le','<i4');variant=read('variant.i32le','<i4');spur=read('spur.i32le','<i4');source_ring=read('source_ring.i32le','<i4');birth=read('birth.f64le','<f8');phase=read('phase.f64le','<f8');bud=read('bud.f64le','<f8');drop=read('release.f64le','<f8');land=read('landing.f64le','<f8');autumn=read('autumn.f64le','<f8');finish=read('colour_finish.f64le','<f8');rest=read('rest.f64le','<f8').reshape(-1,3,3);pos=read(a.age+'-source-hosts.f32le','<f4').reshape(-1,3);physical=read(a.age+'-physical-size.f64le','<f8');weight=physical*s3((.5-bud)/.068);active=weight>.018;age=float(a.age.replace('p','.'));stage=next(x for x in prior['actual_whole_mother_rows']if x['age']==age);season=next(x for x in stage['actual_local_annual_source_phases']if x['season']==.5)
 need(len(ids)==82424 and int(active.sum())==season['attached_visible_count'] and dig(weight,'<f8')==season['actual_source_size_sha256'] and dig(ids[active],'<i4')==season['actual_attached_source_identity_sha256']and dig(pos[active])==season['actual_attached_source_world_seat_sha256'],'actual original all source current visible identities/physical weights/hosts exact')
 key=W/'ginkgo-dec28-mature-material-candidate'/f'Ginkgo-Dec28-Actual-Adult-Source-Transport-Age-{a.age}.f32le';need(sha(key)==stage['actual_geometry_sha256'],'actual stage original corrected wood');V=np.fromfile(key,'<f4').reshape(-1,3);need(np.array_equal(V[host],pos),'actual original whole source host seats exact')
 g=W/'ginkgo-dec28-v3-cache-cold';j=pin(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a');m=pin(g/'Source-Geometry-Metadata.json',j['members']['Source-Geometry-Metadata.json']['sha256']);d0=g/'Dense-Vertex-Map.i32le';need(sha(d0)==j['members'][d0.name]['sha256'],'actual original material ring topology');DD=np.fromfile(d0,'<i4')
 # All stable true source leaf actor donors remain linked, with physically
 # closed differentiated preformed short-shoot and dissected long shoots.
 short=pin(D/'Ginkgo-Dec29-Actual-Short-Fan-Conforming-Vein-Relief-Source.json','a11c65784f7d9b1607d6dcab9fd08bb52dc7433bc7bda15ded0749860150ec90');long=pin(D/'Ginkgo-Dec29-Actual-Long-Fan-Conforming-Vein-Relief-V2-Source.json','cfea77b52672486d026da3e98d8a162683241548b7e17b45534f071f38917b2c')
 donors={};idx0=np.flatnonzero(active);classid=variant[idx0]+np.where(spur[idx0]>0,4,0);need(set(np.unique(classid))<=set(range(7)),'actual valid species short/long donor variants')
 for name,M0,offset in [('long',long,0),('short',short,4)]:
  for q in M0['actual_material_donor_rows']:
   v=np.asarray(q['actual_new_vertices_m'],float);need(dig(v,'<f8')==q['actual_new_vertex_sha256'],'actual original physical donor geometry');hull=ConvexHull(v);points=v[np.sort(hull.vertices)];donors[q['actual_source_variant']+offset]=(v,points,q,name)
 # Distinct source material ring organization, exact original actor IDs.
 H=host[idx0].copy();M=rest[idx0].copy();P=pos[idx0];B=br[idx0];Ring=source_ring[idx0];ID=ids[idx0];s=weight[idx0];order=np.argsort(B,kind='stable');cut=np.searchsorted(B[order],np.arange(len(m['axes'])+1));newH=H.copy();newM=M.copy();radial=np.full(len(ID),np.nan);oldRadial=np.full(len(ID),np.nan);mapped=np.zeros(len(ID),bool);capacity=[];moved=0;restchanged=0;preserved=set(q['source_id']for q in lineage['actual_current_actor_rows']if q['source_id'] in lineage['actual_changed_actor_ids'])
 # At later age we don't overwrite earlier source correction history. This
 # is a distinct proposed current-stage rest; prior eight IDs retained but
 # current adult geometry contact not assumed inherited. No density invented.
 for b,q in enumerate(m['axes']):
  rows=order[cut[b]:cut[b+1]]
  if not len(rows):continue
  R=DD[m['offset'][b]:m['offset'][b]+q['rings']*q['sides']].reshape(q['rings'],q['sides']);valid=R>=0;VV=V[np.maximum(0,R)].astype(float);C=np.sum(VV*valid[...,None],axis=1)/np.maximum(1,valid.sum(1))[:,None]
  for ki in np.unique(Ring[rows]):
   sel=rows[Ring[rows]==ki]
   if ki<0:continue
   rr=R[ki];legal=rr[rr>=0]
   if len(legal)<3:continue
   axis=C[min(ki+1,len(C)-1)]-C[max(ki-1,0)];norm=np.linalg.norm(axis)
   if norm<1e-8:continue
   axis/=norm
   rays=V[legal].astype(float)-C[ki];rays-=np.sum(rays*axis,axis=1)[:,None]*axis;rn=np.linalg.norm(rays,axis=1);keep=rn>1e-8;legal=legal[keep];rays=rays[keep]/rn[keep,None]
   if not len(legal):continue
   # Reserve source direct/new and already corrected original actors only;
   # later ordinary roster material candidate uses per-physical-ring unique
   # assignment weighted to minimal displacement and actual current rest.
   lookup={int(h):l for l,h in enumerate(legal)}
   validSel=np.array([s0 for s0 in sel if int(H[s0]) in lookup],np.int32)
   if not len(validSel):continue
   orig=np.asarray([lookup[int(H[s0])]for s0 in validSel]);oldRadial[validSel]=np.sum(M[validSel,:,1]*rays[orig],axis=1);mapped[validSel]=True
   # Do not make physically impossible unique material seats by hiding
   # organs. Keep whole overcrowded rosette original and mark explicit hold.
   if len(validSel)>len(legal):
    capacity.append({'source_axis':b,'source_ring':int(ki),'actual_actor_ids':ID[validSel].tolist(),'actual_real_material_seat_capacity':len(legal)});radial[validSel]=oldRadial[validSel];continue
   fixed=[int(k)for k in validSel if int(ID[k])in preserved or int(ID[k])>=82400];reserved={int(H[k])for k in fixed};free=[i for i,h in enumerate(legal)if int(h)not in reserved];mutable=[int(k)for k in validSel if int(k)not in fixed]
   if len(reserved)!=len(fixed)or len(free)<len(mutable):
    capacity.append({'source_axis':b,'source_ring':int(ki),'actual_actor_ids':ID[validSel].tolist(),'actual_real_material_seat_capacity':len(legal),'actual_fixed_material_conflict':True});radial[validSel]=oldRadial[validSel];continue
   for k in fixed:radial[k]=oldRadial[k]
   if not mutable:continue
   ix=np.asarray(mutable);free=np.asarray(free);D0=np.linalg.norm(V[legal[free]].astype(float)[None,:,:]-P[ix,None,:],axis=2);align=M[ix,:,1]@rays[free].T;cost=D0+np.maximum(0.,.15-align)*.006;ri,ci=linear_sum_assignment(cost)
   for m0,ss in zip(ix[ri],free[ci]):
    h=int(legal[ss]);ra=rays[ss];newH[m0]=h;moved+=int(h!=H[m0]);dot=float(np.dot(M[m0,:,1],ra))
    if dot<.18:
     # True outward root direction; preserve original axial inclination
     # and blade roll by shortest rigid material rotation, no scale change.
     slope=float(np.clip(np.dot(M[m0,:,1],axis),-.55,.55));t=unit(ra+slope*axis);newM[m0]=rotate_between(M[m0,:,1],t)@M[m0];restchanged+=1
    radial[m0]=float(np.dot(newM[m0,:,1],ra))
 need(np.max(np.abs(np.linalg.det(newM)-1))<1e-8,'actual proper material leaf rest')
 # Exact donor convex hull extremes: linear transform extrema on actual
 # donor convex hull equals original closed donor vertices, not proxy.
 originalBounds=np.zeros((len(ID),2,3),'<f4');newBounds=np.zeros_like(originalBounds);anatomy=[]
 for k,(v,hull,q,name) in donors.items():
  xx=np.flatnonzero(classid==k)
  if not len(xx):continue
  for a0 in range(0,len(xx),256):
   ii=xx[a0:a0+256];X=np.einsum('vj,bij->bvi',hull,M[ii])*s[ii,None,None]+P[ii,None,:];Y=np.einsum('vj,bij->bvi',hull,newM[ii])*s[ii,None,None]+V[newH[ii],None,:];originalBounds[ii]=np.stack((X.min(1),X.max(1)),axis=1);newBounds[ii]=np.stack((Y.min(1),Y.max(1)),axis=1)
  # Independently verify exact hull extrema against full actual donor at
  # deterministic original actor samples; output numerical discrepancy.
  sample=xx[np.unique(np.linspace(0,len(xx)-1,min(16,len(xx))).astype(int))];Y=np.einsum('vj,bij->bvi',v,newM[sample])*s[sample,None,None]+V[newH[sample],None,:];bb=np.stack((Y.min(1),Y.max(1)),axis=1).astype('<f4');need(np.array_equal(bb,newBounds[sample]),'actual donor hull exact full geometry source sampled extremes')
  anatomy.append({'source_donor_id':int(k),'source_shoot_type':name,'actual_original_physical_donor_sha256':q['actual_new_vertex_sha256'],'actual_original_physical_vertices':len(v),'actual_exact_hull_vertices':len(hull),'actual_actor_count':len(xx),'actual_source_body_extent_scaled_quantile':np.quantile(s[xx],[0,.1,.5,.9,1]).tolist(),'actual_full_body_checked_sample_count':len(sample)})
 need(np.isfinite(newBounds).all(),'actual all source bounds')
 a.outdir.mkdir();members={}
 for n,X,t in [('OriginalActorId.i32le',ID,'<i4'),('OriginalBranchId.i32le',B,'<i4'),('OriginalHost.i32le',H,'<i4'),('OriginalRest.f64le',M,'<f8'),('PhysicalDonorClass.i32le',classid,'<i4'),('OriginalWeight.f64le',s,'<f8'),('OriginalBirth.f64le',birth[idx0],'<f8'),('OriginalPhase.f64le',phase[idx0],'<f8'),('OriginalBud.f64le',bud[idx0],'<f8'),('OriginalRelease.f64le',drop[idx0],'<f8'),('OriginalLanding.f64le',land[idx0],'<f8'),('OriginalAutumn.f64le',autumn[idx0],'<f8'),('OriginalColourFinish.f64le',finish[idx0],'<f8'),('OriginalBodyBounds.f32le',originalBounds,'<f4'),('CandidateHost.i32le',newH,'<i4'),('CandidateRest.f64le',newM,'<f8'),('CandidateBodyBounds.f32le',newBounds,'<f4'),('OriginalRadial.f64le',oldRadial,'<f8'),('CandidateRadial.f64le',radial,'<f8')]:
  p=a.outdir/n;np.ascontiguousarray(X,dtype=t).tofile(p);members[n]={'bytes':p.stat().st_size,'sha256':sha(p)}
 out={'schema':'anuxeve.ginkgo.dec29.actual_mature_anatomical_crown_source','actual_prior_whole_source_sha256':sha(D/'Ginkgo-Dec28-Actual-Whole-Mature-Growth-Annual-Point-Source.json'),'actual_prior_0460_correction_lineage_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0460-Radial-Current-Lineage-8-Source.json'),'actual_source_wood_sha256':sha(key),'actual_source_age':age,'actual_original_source_visible_count':len(ID),'actual_original_direct_or_earlier_corrected_actor_ids_preserved':[int(i)for i in ID if int(i)in preserved],'actual_original_radial_mapped_count':int(mapped.sum()),'actual_original_inward_or_tangent_count':int(np.sum(mapped&(oldRadial<.18))),'actual_candidate_inward_or_tangent_count':int(np.sum(mapped&(radial<.18))),'actual_candidate_moved_material_seat_count':moved,'actual_candidate_rest_reoriented_count':restchanged,'actual_candidate_capacity_holds':capacity,'actual_original_and_candidate_donor_anatomy':anatomy,'actual_candidate_source_crown_bounds_m':[newBounds[:,0].min(0).tolist(),newBounds[:,1].max(0).tolist()],'members':members,'scope':'Actual full source original age-stage and stable original growth/annual clock. Physical long vs short shoot donor anatomy and exact convex hull extrema of actual bodies, not flags. Material seat and radial rest are explicit proposed source changes only, no accepted physical host/peer collision or native visual/lifecycle claim; prior .460 qualified source and current candidate independently preserved. All capacity-conflicted actors retained, not hidden.'}
 a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(ID),moved,restchanged,len(capacity),flush=True)
if __name__=='__main__':main()
