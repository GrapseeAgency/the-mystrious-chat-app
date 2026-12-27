"""Source-only strict transverse triangle screen for actual cork plate
interiors against host/nearby original source wood and one another.
Both source/plate quad triangulations, 20 keys plus19 exact midpoints.
"""
import argparse,hashlib,json,sys,time
from pathlib import Path
import numpy as np
from ginkgo_physical_cortex_v51_prebirth import CACHE,ROOT_AUDIT,sha,digest,need,geometry,root_setup,root_transform,ground
D=Path(__file__).resolve().parent.parent/'paired-native-source-reconstruction-basal-roots-v1';sys.path.insert(0,str(D))
from audit_exact_local_root_lifecycle import segtri
PARENT='41e4964b8d30f0438ec993fe329e85b854607976234d89339440f92d1d73c9d5'
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'ginkgo-visible-root-taper-v4'))
from ginkgo_v46_rounded_root_shoulder_source import correct,domains
from ginkgo_root_taper_v41_monotone import setup
from ginkgo_v47_gradual_root_grade_recession_source import recess
V47='2dd6f05ac4e61fd26e6ffd3fcc4d89e7913cc16d88c358c42f94ab7e82df073f'
def tris(f,diag):
 if len(f)==4 and diag: return [[f[0],f[1],f[3]],[f[1],f[2],f[3]]]
 return [[f[0],f[j],f[j+1]]for j in range(1,len(f)-1)]
def overlaps(A,B):
 la=A.min(1);ha=A.max(1);lb=B.min(1);hb=B.max(1);ok=np.ones((len(A),len(B)),bool)
 for j in range(3):ok&=(la[:,j,None]<hb[None,:,j]+1e-9)&(ha[:,j,None]>lb[None,:,j]-1e-9)
 ai,bi=np.nonzero(ok)
 if not len(ai):return 0,0
 a=A[ai];b=B[bi];cross=np.zeros(len(ai),bool)
 for k in range(3):cross|=segtri(a[:,k],a[:,(k+1)%3],b)|segtri(b[:,k],b[:,(k+1)%3],a)
 return len(ai),int(cross.sum())
def main():
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--plan',type=Path,required=True);p.add_argument('--root-audit',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--plan-sha',required=True);a=p.parse_args();PLAN=a.plan_sha;need(not a.out.exists()and sha(a.plan)==PLAN,'exact fresh cork source')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE,'exact native stocked source cache');j=json.loads(cm.read_text());md=json.loads((a.cache/'Source-Geometry-Metadata.json').read_text());doc=json.loads(a.plan.read_text());need(doc['exact_parent_plan_sha256']==PARENT and doc['prospective_root_source_audit_sha256']==V47,'actual exact rederived previous plate plan and V47 recessed root');nv,nf,*_=j['expected_source_counts'];dense=np.fromfile(a.cache/'Dense-Vertex-Map.i32le',dtype='<i4');off=np.fromfile(a.cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(a.cache/'Face-Indices.i32le',dtype='<i4')
 # Original physical lower trunk and all root/collar source vertices. Include
 # every source face touching this set, plus any source face touching actual
 # plate host vertices. The rest of source crown is outside this domain.
 sel=np.zeros(nv,bool);rootids=dense[:22*42];sel[rootids[rootids>=0]]=True
 for root in md['axes'][1:8]:
  o=md['offset'][root['id']];ids=dense[o:o+root['rings']*root['sides']];sel[ids[ids>=0]]=True
  for o in md['collar_offsets'][root['id']]:
   ids=dense[o:o+root['sides']];sel[ids[ids>=0]]=True
 sel[np.asarray(doc['host_vertices_sorted'])]=True;woodfaces=[]
 for i in range(nf):
  f=flat[off[i]:off[i+1]]
  if np.any(sel[f]):woodfaces.append(f.tolist())
 wt=[np.asarray([t for f in woodfaces for t in tris(f,d)],np.int32)for d in (0,1)]
 plates=doc['source_plates'];faceparts=[];ptr=0
 for r in plates:
  n=len(r['normalized_uv']);local=[]
  for f in doc['actual_faces'][ptr:ptr+20]:local.append([x-(ptr//20)*n for x in f])
  ptr+=20;need(all(0<=v<n for f in local for v in f),'exact local plate faces')
  faceparts.append([np.asarray([t for f in local for t in tris(f,d)],np.int32)for d in (0,1)])
 need(sha(a.root_audit)==V47,'exact V47 recessed root source');rproof=json.loads(a.root_audit.read_text());roots,_,_,used,*_=setup(a.cache);tr,trids,_=domains(a.cache,roots,used)
 ages=j['keyages'];keys=[];platekeys=[]
 for t,source in zip(ages,doc['source_key_positions']):
  n='Wood-Age-'+format(t,'.3f').replace('.','p')+'.f32le';need(sha(a.cache/n)==j['members'][n]['sha256'],'exact original native raw key');V=np.memmap(a.cache/n,dtype='<f4',mode='r',shape=(nv,3));V=root_transform(V,t,roots);V=recess(correct(V,t,roots,tr,trids),t,roots);need(digest(V)==rproof['source_key_rows'][len(keys)]['source_v47_full_sha256'],'exact transformed V47 recessed root source shape');keys.append(V)
  q=np.asarray([geometry(V[np.asarray(r['host_vertices'])].astype(float),r['normalized_uv'],r['mature_height_m'],t,r['local_birth_age'])for r in plates]);need(digest(q.reshape(-1,3))==source['physical_plate_positions_sha256'],'exact physical source plate key');platekeys.append(q)
 out=[];fails=[];t0=time.monotonic();sample=[]
 for i,t in enumerate(ages):
  sample.append((t,keys[i],platekeys[i]))
  if i+1<len(ages):sample.append(((t+ages[i+1])/2,.5*(keys[i]+keys[i+1]),.5*(platekeys[i]+platekeys[i+1])))
 for t,V,q in sample:
  if t<=.30:
   out.append({'age':t,'both_actual_native_plate_age_alpha_zero':True,'actual_broad_triangle_pairs':0,'strict_plate_vs_wood_crossings':0,'strict_plate_vs_other_plate_crossings':0});continue
  # Compare actual plate faces against both possible actual source quad
  # tessellations; strict transverse intersections only, coplanar excluded.
  wp=[V[w].astype(float)for w in wt];pmin=q.min(1);pmax=q.max(1);broadcount=0;hitcount=0;crossplate=0
  for d in (0,1):
   w=wp[d];lo=w.min(1);hi=w.max(1)
   for j,r in enumerate(plates):
    match=np.all((pmax[j]>=lo-1e-9)&(pmin[j]<=hi+1e-9),axis=1)
    if not match.any():continue
    for dt in (0,1):
     pp=q[j][faceparts[j][dt]].astype(float);b,h=overlaps(pp,w[match]);broadcount+=b;hitcount+=h
     if h:fails.append({'age':t,'plate':j,'original_source_face':r['original_source_face'],'wood_diagonal':d,'plate_diagonal':dt,'strict_crossings':h})
  for j in range(len(plates)):
   m=np.flatnonzero(np.all((pmax[j]>=pmin[j+1:]-1e-9)&(pmin[j]<=pmax[j+1:]+1e-9),axis=1))+j+1
   for k in m:
    for d0 in (0,1):
     for d1 in (0,1):
      b,h=overlaps(q[j][faceparts[j][d0]].astype(float),q[k][faceparts[k][d1]].astype(float));broadcount+=b;crossplate+=h
      if h:fails.append({'age':t,'plate':j,'other_plate':int(k),'strict_crossings':h})
  out.append({'age':t,'actual_broad_triangle_pairs':broadcount,'strict_plate_vs_wood_crossings':hitcount,'strict_plate_vs_other_plate_crossings':crossplate});print(t,broadcount,hitcount,crossplate,flush=True)
 proof={'schema':'anuxeve.ginkgo.physical-cortex-v551-recessed-root-strict-interiors-source','actual_source_plan_sha256':PLAN,'actual_source_cache_sha256':CACHE,'original_local_wood_faces':len(woodfaces),'original_local_wood_triangles_each_diagonal':[len(x)for x in wt],'actual_source_plate_count':len(plates),'samples':out,'failures':fails,'scope':'Strict transverse plate-vs-original local wood and plate-vs-other-plate triangle crossing checks, both triangulations of source and plate faces, all actually visible source key/midpoint meshes; invisible prebirth shapes explicitly excluded. Coplanar/tangency and arbitrary time not certified; native/optics separate.','elapsed_s':round(time.monotonic()-t0,3)}
 a.out.write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(fails),flush=True)
 if fails:sys.exit(3)
if __name__=='__main__':main()
