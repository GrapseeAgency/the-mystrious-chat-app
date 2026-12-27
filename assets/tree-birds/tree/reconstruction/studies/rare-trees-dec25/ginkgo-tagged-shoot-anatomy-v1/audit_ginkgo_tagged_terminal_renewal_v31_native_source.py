"""Conservative source swept neighborhood + all active integer source frames
strict triangle screen for actual tagged annual extension vs original wood.
Both source/new quad diagonals; original cap replaced only after extension.
Actual source wind evaluated. No arbitrary continuous time certification."""
import argparse,json,time,sys,math
from pathlib import Path
import numpy as np
from ginkgo_tagged_terminal_annual_renewal_source_v3 import CACHE,CLOCK,TAG,sha,need,digest,prepare_geometry,keypos,layout,evaluate,wind,tip_repair,extension,faces,tri,segtri
PLAN='96ab967893f0970e37706e81e58b1b122a4f672c8874147f2ab6bd3b6d525bfc'
PROOF='97eb1e557973ca131d3fcb98f53fd8735076c33e94635a3513d02976baeed8cd'
def ftri(f,d):
 if len(f)==4 and d:return ((f[0],f[1],f[3]),(f[1],f[2],f[3]))
 return tuple((f[0],f[j],f[j+1])for j in range(1,len(f)-1))
def cross(A,B):
 a0=A.min(1);a1=A.max(1);b0=B.min(1);b1=B.max(1);ok=np.all((a0[:,None,:]<=b1[None,:,:]+1e-9)&(a1[:,None,:]>=b0[None,:,:]-1e-9),axis=2);i,j=np.nonzero(ok)
 if not len(i):return 0,0
 a=A[i];b=B[j];hit=np.zeros(len(i),bool)
 for k in range(3):hit|=segtri(a[:,k],a[:,(k+1)%3],b)|segtri(b[:,k],b[:,(k+1)%3],a)
 return len(i),int(hit.sum())
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','stage','clock','plan','proof','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.clock)==CLOCK and sha(a.plan)==PLAN and sha(a.proof)==PROOF,'exact actual tagged renewal source')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE,'exact original source');j=json.loads(cm.read_text());m=json.loads((a.cache/'Source-Geometry-Metadata.json').read_text());dense=np.fromfile(a.cache/'Dense-Vertex-Map.i32le',dtype='<i4');rings=dense[m['offset'][TAG]:m['offset'][TAG]+35].reshape(7,5);plan=json.loads(a.plan.read_text());proof=json.loads(a.proof.read_text());cap=plan['exact_original_terminal_cap_face_id']
 off=np.fromfile(a.cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(a.cache/'Face-Indices.i32le',dtype='<i4');ages,keys,_=prepare_geometry(a.cache,j)
 sys.path.insert(0,str(a.stage));from botanical_presets import SPEC
 spec=SPEC['ginkgo'];clock=json.loads(a.clock.read_text())['actual_native_growth_season_fcurves'];ag=layout(clock['["Growth age"]']['actual_native_key_rows']);yr=layout(clock['["Season clock"]']['actual_native_key_rows']);frames=np.arange(1,641);ga=evaluate(ag,frames,0);ys=evaluate(yr,frames,0)
 bound=np.asarray(proof['actual_new_source_bounds_m']);low=bound[0]-.065;high=bound[1]+.065
 # Using both adjacent source key positions for every original face gives a
 # conservative swept face AABB for all linear native source ages. Broad
 # margin .065m accounts for local smooth wind and neighboring wood faces.
 take=np.zeros(len(off)-1,bool)
 age0=float(ga[np.flatnonzero(ys>1.145)[0]])
 start=max(0,int(np.searchsorted(ages,age0,side='right')-1))
 for i in range(start,len(keys)-1):
  a0=np.asarray(keys[i][flat],np.float32);a1=np.asarray(keys[i+1][flat],np.float32)
  lo=np.minimum.reduceat(np.minimum(a0,a1),off[:-1],axis=0);hi=np.maximum.reduceat(np.maximum(a0,a1),off[:-1],axis=0)
  take|=np.all((lo<=high)&(hi>=low),axis=1)
 sel=np.flatnonzero(take);need(cap in sel,'original cap lies in true swept local source');sel=sel[sel!=cap]
 orig=[flat[off[i]:off[i+1]].tolist()for i in sel];oldtri=[np.asarray([t for f in orig for t in ftri(f,d)],np.int32)for d in (0,1)]
 vids=np.unique(np.concatenate([x.ravel()for x in oldtri]));local=[np.searchsorted(vids,x) for x in oldtri];need(np.all(np.isin(rings[-1],vids)),'actual mother attached terminal ring retained')
 subtip=np.searchsorted(vids,rings[-1]);newtri=[tri(faces(),d)for d in (0,1)]
 records=[];held=[];t0=time.monotonic()
 for f,g,y in zip(frames,ga,ys):
  if y<=1.145:continue
  q=tip_repair(keypos(keys,ages,np.full(35,g),rings.ravel()).reshape(7,5,3),g).astype(np.float32)
  V=keypos(keys,ages,np.full(len(vids),g),vids);V[subtip]=q[-1];W=wind(V,g,f/24,spec['height']).astype(float)
  oldW=[W[x]for x in local];sections=[]
  for annual in (1,2,3):
   R,C,gr=extension(q,annual,y)
   if gr==0:break
   q=R.astype(np.float32);N=wind(q.reshape(-1,3),g,f/24,spec['height']);src=plan['actual_640_frame_renewal_source'][f-1]['new_annual_sections'][annual-1];need(digest(N.reshape(q.shape))==src['actual_world_new_shoot_geometry_sha256'],'actual original source new geometry exactly replayed');sections.append(N.astype(float))
  n=0;h=0
  for i,sect in enumerate(sections):
   L=sect.min(0);H=sect.max(0)
   for d0 in (0,1):
    O=oldW[d0];near=np.all((O.min(1)<=H+1e-9)&(O.max(1)>=L-1e-9),axis=1)
    for d1 in (0,1):
     npairs,b=cross(sect[newtri[d1]],O[near]);n+=npairs;h+=b
     if b:held.append({'frame':int(f),'new_annual_section':i+1,'old_diagonal':d0,'new_diagonal':d1,'strict_crossings':b})
   for k in range(i):
    for d0 in (0,1):
     for d1 in (0,1):
      npairs,b=cross(sect[newtri[d0]],sections[k][newtri[d1]]);n+=npairs;h+=b
      if b:held.append({'frame':int(f),'new_annual_section':i+1,'other_new_annual_section':k+1,'strict_crossings':b})
  records.append({'frame':int(f),'actual_active_sections':len(sections),'actual_broad_triangle_pairs':n,'strict_crossings':h})
  if f%25==0:print(f,len(sections),n,h,flush=True)
 doc={'schema':'anuxeve.ginkgo.tagged-terminal-annual-renewal-v3-strict-source-collision','actual_plan_sha256':PLAN,'actual_point_source_proof_sha256':PROOF,'actual_source_shell_faces':len(orig),'actual_source_local_vertices':len(vids),'actual_swept_margin_m':.065,'actual_checked_active_source_frames':len(records),'actual_broad_triangle_pairs':sum(r['actual_broad_triangle_pairs']for r in records),'actual_source_crossings':held,'actual_frame_results':records,'scope':'Actual original mother wood/near other crown source strict triangle crossing, true source wind, both source/new diagonal choices, all active integer source frames. Original terminal cap excluded only after actual extension exists; welded shared ring preserved. Arbitrary continuous dates, native optical and eventual V24 combined mother stock not yet verified.','elapsed_s':round(time.monotonic()-t0,3)}
 a.out.write_text(json.dumps(doc,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(held),flush=True)
 if held:sys.exit(3)
if __name__=='__main__':main()
