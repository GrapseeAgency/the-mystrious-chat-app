"""Narrow forensic replay of exact negative V57 actual source wood/ribbon
transverse hits. Reads only one/two real age keys per witnessed hold,
identifies original wood face IDs and whether actual primary/secondary
quad or another real branch/root/collar source caused the failure. No
changed geometry, no native launch, no optimistic rerun."""
import argparse,json,sys
from pathlib import Path
import numpy as np
from audit_pair_connected_physical_cortex_ribbon_interiors_source import tris
from ginkgo_physical_cortex_v51_prebirth import sha,digest,need
from ginkgo_v57_connected_longitudinal_physical_cortex_ribbons_source import point,V47,CACHE
R=Path(__file__).resolve().parent.parent;sys.path.insert(0,str(R/'ginkgo-visible-root-taper-v4'))
from ginkgo_root_taper_v41_monotone import transform
from ginkgo_v46_rounded_root_shoulder_source import correct,domains
from ginkgo_v47_gradual_root_grade_recession_source import recess
from audit_exact_local_root_lifecycle import segtri
def main():
 p=argparse.ArgumentParser()
 for t in ('cache','root-proof','root-layout','plan','strict-negative','out'):p.add_argument('--'+t,type=Path,required=True)
 for t in ('plan-sha','strict-negative-sha','root-layout-sha'):p.add_argument('--'+t,required=True)
 a=p.parse_args();cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(not a.out.exists()and sha(cm)==CACHE and sha(a.root_proof)==V47 and sha(a.root_layout)==a.root_layout_sha and sha(a.plan)==a.plan_sha and sha(a.strict_negative)==a.strict_negative_sha,'actual exact source partial negative and original geometry identities');m=json.loads(cm.read_text());rp=json.loads(a.root_proof.read_text());layout=json.loads(a.root_layout.read_text());doc=json.loads(a.plan.read_text());hold=json.loads(a.strict_negative.read_text());need(hold['actual_source_plan_sha256']==a.plan_sha and hold['actual_process_exit_code']==6 and not hold['actual_strict_full_proof_file_exists'],'same actual partial negative with safety hold');observed=[r for r in hold['actual_observed_visible_stdout_rows']if r['strict_ribbon_wood_crossings']];need(observed,'actual witnessed source wood transverse failures');rows=[dict(age=x['age'],physical_ribbon=i,wood_diagonal=d,ribbon_diagonal=z)for x in observed for i in range(len(doc['actual_source_ribbons'])) for d in (0,1)for z in (0,1)];n=m['expected_source_counts'][0];off=np.fromfile(a.cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(a.cache/'Face-Indices.i32le',dtype='<i4');roles=np.fromfile(a.cache/'Face-Material-Roles.i32le',dtype='<i4');roots=layout['root_plan'];meta=json.loads((a.cache/'Source-Geometry-Metadata.json').read_text());dense=np.fromfile(a.cache/'Dense-Vertex-Map.i32le',dtype='<i4');tr=meta['axes'][0];ti=dense[:tr['rings']*tr['sides']].reshape(tr['rings'],tr['sides'])[:8];ri=np.unique(np.concatenate([np.asarray(r['ring']).ravel()for r in roots]+[np.asarray(r['collars']).ravel()for r in roots]));used=np.unique(np.r_[ti[ti>=0],ri]);tr,trids,_=domains(a.cache,roots,used);ages=np.asarray([r['age']for r in rp['source_key_rows']]);V=doc['actual_source_vertices'];F=doc['actual_faces'];rib=doc['actual_source_ribbons'];ptr=np.r_[0,np.cumsum([(r['actual_cross_section_count']-1)*4 for r in rib])];result=[]
 def key(i):
  age=float(ages[i]);name=f'Wood-Age-{age:.3f}'.replace('.','p')+'.f32le';f=a.cache/name;need(f.name in m['members']and sha(f)==m['members'][f.name]['sha256'],'actual exact held original raw source key');v=np.memmap(f,dtype='<f4',mode='r',shape=(n,3));w=recess(correct(transform(v,age,roots),age,roots,tr,trids),age,roots);need(digest(w)==rp['source_key_rows'][i]['source_v47_full_sha256'],'actual exact held root/mother wood key');return w
 for age in sorted(set(x['age']for x in rows)):
  ii=np.flatnonzero(np.abs(ages-age)<1e-9)
  if len(ii):i=j=int(ii[0]);W0=key(i);W1=W0;W=W0
  else:
   j=int(np.searchsorted(ages,age));i=j-1;need(abs(.5*(ages[i]+ages[j])-age)<1e-9,'exact full original midpoint source');W0=key(i);W1=key(j);W=.5*(W0+W1)
  # Full actual original source face AABBs, narrow exact witness ribbon
  # bounds per failed age; reuse one source wood triangle list per witness.
  X=W[flat];lo=np.minimum.reduceat(X,off[:-1],axis=0);hi=np.maximum.reduceat(X,off[:-1],axis=0);del X
  total=0; prev=-1; Q=None
  for x in (r for r in rows if r['age']==age):
   k=x['physical_ribbon'];r=rib[k];o=r['actual_source_vertex_start'];nn=r['actual_source_vertex_count'];vr=V[o:o+nn];
   if k!=prev:
    Q0=np.asarray([point(W0,z,float(ages[i]))[0]for z in vr],np.float32);Q1=Q0 if i==j else np.asarray([point(W1,z,float(ages[j]))[0]for z in vr],np.float32);Q=Q0 if i==j else .5*(Q0+Q1);lb=Q.min(0);ub=Q.max(0);fi=np.flatnonzero(np.all((lo<=ub+1e-9)&(hi>=lb-1e-9),axis=1));prev=k
   wd=x['wood_diagonal'];rd=x['ribbon_diagonal'];wood=[];fid=[]
   for f in fi:
    for z in tris(flat[off[f]:off[f+1]].tolist(),wd):wood.append(z);fid.append(int(f))
   if not wood:continue
   ft=F[ptr[k]:ptr[k+1]];T=np.asarray([t for f in ft for t in tris([v-o for v in f],rd)],np.int32);A=Q[T].astype(float);B=W[np.asarray(wood)].astype(float);al=A.min(1);ah=A.max(1);bl=B.min(1);bh=B.max(1);u,v=np.nonzero(np.all((al[:,None,:]<=bh[None,:,:]+1e-9)&(ah[:,None,:]>=bl[None,:,:]-1e-9),axis=2));aa=A[u];bb=B[v];hit=np.zeros(len(u),bool)
   for z in range(3):hit|=segtri(aa[:,z],aa[:,(z+1)%3],bb)|segtri(bb[:,z],bb[:,(z+1)%3],aa)
   hits=[];primary={z['source_face']for z in vr};secondary={z['secondary_source_face']for z in vr if z['secondary_source_face']is not None}
   for a0,b0 in zip(u[hit],v[hit]):
    f=fid[b0];loc=T[a0];hits.append({'actual_wood_source_face_id':f,'actual_wood_material_role':int(roles[f]),'actual_wood_triangle_vertex_ids':wood[b0],'actual_ribbon_triangle_local_vertex_ids':loc.tolist(),'actual_ribbon_triangle_source_quad_roles':[[vr[z]['source_face'],vr[z]['secondary_source_face']]for z in loc],'actual_wood_is_ribbon_primary_host':f in primary,'actual_wood_is_ribbon_secondary_shared_host':f in secondary})
   if hits:
    total+=len(hits);x['strict_ribbon_wood_crossings']=len(hits);result.append({'actual_strict_original_hold':x,'actual_intersecting_wood_and_ribbon_triangle_witnesses':hits});print(age,k,len(hits),flush=True)
  expected=next(x['strict_ribbon_wood_crossings']for x in observed if x['age']==age);need(total==expected,'exact full AABB narrow forensic actual source negative count matches earlier observed strict stdout');print('actual exact held-date total',age,total,flush=True)
 j={'schema':'anuxeve.ginkgo.v57-actual-connected-cortex-source-negative-wood-face-forensics','actual_partial_negative_strict_receipt_sha256':a.strict_negative_sha,'actual_source_plan_sha256':a.plan_sha,'actual_original_root_source_sha256':V47,'actual_wood_hit_rows':result,'scope':'Forensic actual original negative only. True source wood face IDs, source triangle indices and host relationships; no positive correction claim.'};a.out.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out),flush=True)
if __name__=='__main__':main()
