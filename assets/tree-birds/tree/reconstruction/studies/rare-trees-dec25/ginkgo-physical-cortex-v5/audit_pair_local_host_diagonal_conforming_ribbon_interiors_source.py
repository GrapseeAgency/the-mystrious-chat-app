"""Strict actual connected physical longitudinal cortex ribbon geometry
source on Ginkgo V47 and Sweetgum V231. Both original wood/ribbon quad
diagonals and real full swept original source wood AABB selection,
all20 exact keys+19 midpoint states. Actual strict transverse contacts
fail closed; physical material/native optics remain separate."""
import argparse,json,sys
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(R/'paired-native-source-reconstruction-basal-roots-v1'))
from audit_exact_local_root_lifecycle import segtri
from ginkgo_physical_cortex_v51_prebirth import sha,digest,need
def tris(f,d):
 if len(f)==4 and d:return ((f[0],f[1],f[3]),(f[1],f[2],f[3]))
 return tuple((f[0],f[i],f[i+1])for i in range(1,len(f)-1))
def cross(A,B):
 al=A.min(1);ah=A.max(1);bl=B.min(1);bh=B.max(1);i,j=np.nonzero(np.all((al[:,None,:]<=bh[None,:,:]+1e-9)&(ah[:,None,:]>=bl[None,:,:]-1e-9),axis=2))
 if not len(i):return 0,0
 a=A[i];b=B[j];hit=np.zeros(len(i),bool)
 for k in range(3):hit|=segtri(a[:,k],a[:,(k+1)%3],b)|segtri(b[:,k],b[:,(k+1)%3],a)
 return len(i),int(hit.sum())
def main():
 p=argparse.ArgumentParser();p.add_argument('--species',choices=('ginkgo','sweetgum'),required=True)
 for n in ('cache','root-proof','plan','point-proof','out','progress'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('plan-sha','point-proof-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args();need(not a.out.exists()and not a.progress.exists()and sha(a.plan)==a.plan_sha and sha(a.point_proof)==a.point_proof_sha,'actual exact physical connected source candidate')
 if a.species=='ginkgo':
  from ginkgo_v572_conforming_local_host_diagonal_ribbons_source import point,V47 as ROOT,CACHE
  sys.path.insert(0,str(R/'ginkgo-visible-root-taper-v4'));from ginkgo_root_taper_v41_monotone import setup,transform;from ginkgo_v46_rounded_root_shoulder_source import correct,domains;from ginkgo_v47_gradual_root_grade_recession_source import recess
  key='source_v47_full_sha256';schema='anuxeve.ginkgo.v572-connected-physical-cortex-local-host-diagonal-conforming-strict-interiors-source'
 else:
  sys.path.insert(0,str(R/'sweetgum-trunk-physical-cork-geometry-v3'));from sweetgum_v372_connected_narrow_nonpeeling_cork_local_diagonal_conforming_source import point,V231 as ROOT,CACHE
  sys.path.insert(0,str(R/'sweetgum-visible-root-taper-v2'));from root_taper_source import setup,transform;from sweetgum_v22_rounded_root_shoulder_source import correct,domains;from sweetgum_v231_gradual_root_grade_recession_source_after_v34 import recess
  key='source_v23_full_sha256';schema='anuxeve.sweetgum.v372-connected-narrow-physical-cork-local-host-diagonal-conforming-strict-interiors-source'
 cp=json.loads(a.point_proof.read_text());doc=json.loads(a.plan.read_text());need(sha(a.root_proof)==ROOT and cp['actual_plan_sha256']==a.plan_sha and cp['actual_root_source_proof_sha256']==ROOT,'actual source root and connected ridge source point proof');rp=json.loads(a.root_proof.read_text());need(not rp['held_new_root_crossings_or_floating'],'actual root source already passed')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE,'actual immutable original source geometry');off=np.fromfile(a.cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(a.cache/'Face-Indices.i32le',dtype='<i4');roots,ages,keys,used,*_=setup(a.cache);tr,trids,_=domains(a.cache,roots,used);ribbons=doc['actual_source_ribbons'];verts=doc['actual_source_vertices'];F=doc['actual_faces'];hosts=np.asarray(doc['actual_host_vertex_ids'],np.int32);wood=[];skin=[]
 for i,(age,V) in enumerate(zip(ages,keys)):
  W=recess(correct(transform(V,age,roots),age,roots,tr,trids),age,roots);need(digest(W)==rp['source_key_rows'][i][key]and digest(W[hosts])==doc['actual_source_key_rows'][i]['source_host_vertices_sha256'],'actual exact current rooted mother geometry and physical source hosts');Q=np.asarray([point(W,r,age)[0]for r in verts],np.float32);need(digest(Q)==doc['actual_source_key_rows'][i]['actual_physical_ribbon_source_positions_sha256'],'actual exact previously derived connected physical source ribbon key');wood.append(W);skin.append(Q)
 # Conserve every original source wood face whose swept source AABB can
 # touch the actual connected skin over its visible lifetime. Include
 # all host faces automatically, not a handpicked restricted wood tube.
 stack=np.concatenate([Q for age,Q in zip(ages,skin)if age>.30]);L=stack.min(0)-.025;H=stack.max(0)+.025;take=np.zeros(len(off)-1,bool)
 for i in range(len(ages)-1):
  if ages[i+1]<=.30:continue
  a0=wood[i][flat];a1=wood[i+1][flat];lo=np.minimum.reduceat(np.minimum(a0,a1),off[:-1],axis=0);hi=np.maximum.reduceat(np.maximum(a0,a1),off[:-1],axis=0);take|=np.all((lo<=H)&(hi>=L),axis=1)
 # Entire true host source domain also included even at collapse boundaries.
 s=np.zeros(len(wood[0]),bool);s[hosts]=True;take|=np.maximum.reduceat(s[flat],off[:-1]);ids=np.flatnonzero(take);wf=[flat[off[i]:off[i+1]].tolist()for i in ids];wt=[np.asarray([t for f in wf for t in tris(f,d)],np.int32)for d in (0,1)]
 parts=[];ptr=0
 for r in ribbons:
  off0=r['actual_source_vertex_start'];n=r['actual_source_vertex_count'];nf=r['actual_source_face_count'];need(ptr==r['actual_source_face_start']and r['actual_explicit_local_host_diagonal_triangles'],'actual new explicit local source triangle face range');fs=[[x-off0 for x in q]for q in F[ptr:ptr+nf]];ptr+=nf;need(all(len(f)==3 and all(0<=x<n for x in f)for f in fs),'actual explicit physical skin triangle native diagonal immutable');parts.append([np.asarray(fs,np.int32)])
 need(ptr==len(F),'actual exact full physical source ribbon face roster')
 out=[];holds=[]
 def checkpoint():
  # True partial negative retained at every actual completed source age.
  # The final exact proof remains distinct and is written only at end.
  j={'schema':'anuxeve.'+a.species+'.connected-physical-cortex-strict-incomplete-progress','actual_source_plan_sha256':a.plan_sha,'actual_source_point_proof_sha256':a.point_proof_sha,'actual_root_proof_sha256':ROOT,'actual_complete_source_age_count':len(out),'actual_source_samples_completed':out,'actual_strict_crossing_holds':holds,'actual_full_strict_result_written':False}
  tmp=a.progress.with_name(a.progress.name+'.tmp');tmp.write_text(json.dumps(j,sort_keys=True,indent=2)+'\n');tmp.replace(a.progress)
 def check(age,W,Q):
  if age<=.30:
   out.append({'age':age,'actual_native_source_alpha_zero':True,'broad_pairs':0,'strict_ribbon_wood_crossings':0,'strict_ribbon_pair_crossings':0});checkpoint();return
  V=[W[t].astype(float)for t in wt];lo=[v.min(1)for v in V];hi=[v.max(1)for v in V];partsQ=[Q[r['actual_source_vertex_start']:r['actual_source_vertex_start']+r['actual_source_vertex_count']].astype(float)for r in ribbons];lb=np.asarray([v.min(0)for v in partsQ]);ub=np.asarray([v.max(0)for v in partsQ]);broad=woodhits=pairhits=0
  for i,v in enumerate(partsQ):
   for d in (0,1):
    near=np.all((lo[d]<=ub[i]+1e-9)&(hi[d]>=lb[i]-1e-9),axis=1)
    if not near.any():continue
    for dt in (0,):
     n,h=cross(v[parts[i][dt]],V[d][near]);broad+=n;woodhits+=h
     if h:holds.append({'age':age,'physical_ribbon':i,'wood_diagonal':d,'ribbon_diagonal':dt,'strict_ribbon_wood_crossings':h})
   around=np.flatnonzero(np.all((lb[i+1:]<=ub[i]+1e-9)&(ub[i+1:]>=lb[i]-1e-9),axis=1))+i+1
   for j in around:
    for d in (0,):
     for dt in (0,):
      n,h=cross(v[parts[i][d]],partsQ[j][parts[j][dt]]);broad+=n;pairhits+=h
      if h:holds.append({'age':age,'physical_ribbon':i,'other_physical_ribbon':int(j),'diagonal_a':d,'diagonal_b':dt,'strict_ribbon_pair_crossings':h})
  out.append({'age':age,'broad_pairs':broad,'strict_ribbon_wood_crossings':woodhits,'strict_ribbon_pair_crossings':pairhits});checkpoint();print(age,broad,woodhits,pairhits,flush=True)
 for i,(age,W,Q)in enumerate(zip(ages,wood,skin)):
  check(age,W,Q)
  if i+1<len(ages):check(.5*(age+ages[i+1]),.5*(W+wood[i+1]),.5*(Q+skin[i+1]))
 j={'schema':schema,'actual_source_connected_ribbon_plan_sha256':a.plan_sha,'actual_source_point_proof_sha256':a.point_proof_sha,'actual_original_recessed_root_proof_sha256':ROOT,'actual_complete_swept_source_wood_faces':len(wf),'actual_physical_ribbons':len(ribbons),'actual_physical_ribbon_faces':len(F),'actual_explicit_skin_triangles_have_no_alternate_diagonal':True,'actual_39_source_samples':out,'actual_strict_crossing_holds':holds,'scope':'Exact full physical connected original quad-supported cortical ribbons vs all actual swept nearby original source wood, both true original wood topology diagonals and actual explicit physical skin triangles (no alternate skin diagonal exists), all actual source visible key/midpoint states. Strict source transverse contact fail closed. Actual shader material, native wind/stock and optical artistry separate.'};a.out.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(holds),flush=True);need(not holds,'actual source connected physical cortex strict interior hold')
if __name__=='__main__':main()
