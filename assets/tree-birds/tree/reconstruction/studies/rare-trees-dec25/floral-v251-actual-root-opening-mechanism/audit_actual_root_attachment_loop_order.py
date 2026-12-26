"""Actual source root-collar parent opening / first and next true root
ring spatial order. Distinguish folded collar caused by physically
crossing existing loops from a mere zipper/texture issue. Read only
earlier actual accepted stored native source geometry, no native or edit.
"""
import sys,os,resource,json,math,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
for p in (ROOT/'floral-v250-actual-root-collar-anatomy',ROOT/'floral-v2502-welded-root-collar-shape-source'):sys.path.insert(0,str(p))
from audit_actual_root_collar_surfaces import MANIFEST,reader,graph,SealedSkinV246,sha
from root_collar_welded_transition_v2502 import plan,sub,dot,unit,norm,mean
def census(slug):
 name,dname,digest,size,rd,rhash,scope=MANIFEST[slug];reader.SPECS[slug]=(name,dname,digest,size)
 p=ROOT/slug/rd/'native-reopen-receipt.json';assert sha(p)==rhash
 rr=json.loads(p.read_text());native=reader.CambialKeys(slug);cfg,axes,sites=graph(slug);skin=SealedSkinV246(cfg,axes,slug);assert tuple(skin.faces)==native.faces and skin.proof==rr['whole_connected_skin']
 # Reuse exact root seam mapping only, no geometry candidate, no extra vertices
 # emitted. Source original current native root opening edges are identified.
 model=plan(skin,axes,[q.id for q in axes if q.kind=='root'],1,[]);coords=native.subset(model['needed_source_points']);frames=(1,35,85,180,365,720)
 result=[]
 for f in frames:
  if f not in coords:continue
  xyz=coords[f];rows=[]
  for aid,r in sorted(model['mixed_groups'].items()):
   parents=[mean(xyz[i]for i in q)for q in r['parent_anchors']];pall=[xyz[i]for i in {i for vs in r['parent_anchors']for i in vs}];q=[xyz[i]for i in r['child_ring']];q1=[xyz[i]for i in r['child_next_ring']]
   pc=mean(pall);qc=mean(q);qc1=mean(q1);line=unit(sub(qc1,qc));horizontal=unit((line[0],line[1],0.));p0=mean(parents)
   # Physically advancing root collar must pass from parent wall opening to
   # actual exposed root ring. Negative projected separation means matching
   # true old seam panel folds backwards along this actual root tangent.
   span=[dot(sub(x,y),line)for x,y in zip(q,parents)]
   hspan=[dot(sub(x,y),horizontal)for x,y in zip(q,parents)]
   pproj=[dot(v,line)for v in pall];qproj=[dot(v,line)for v in q];nproj=[dot(v,line)for v in q1]
   # Distinguish physical mean overlap from one local edge correspondence.
   rows.append(dict(root=aid,actual_original_parent_loop_center_m=pc,actual_true_first_root_ring_center_m=qc,actual_second_root_ring_center_m=qc1,actual_own_root_axis_tangent=line,actual_root_first_to_next_center_spacing_m=norm(sub(qc1,qc)),actual_parent_to_first_mean_signed_root_span_m=dot(sub(qc,pc),line),actual_all_corresponding_panel_spans_m=span,actual_corresponding_negative_root_span_count=sum(v<-.0005 for v in span),actual_min_corresponding_root_span_m=min(span),actual_min_horizontal_outward_span_m=min(hspan),actual_root_projected_intersect_m=max(0.,max(pproj)-min(qproj)),actual_parent_projected_minmax_m=[min(pproj),max(pproj)],actual_first_ring_projected_minmax_m=[min(qproj),max(qproj)],actual_next_ring_projected_minmax_m=[min(nproj),max(nproj)],actual_parent_and_child_plane_crosses_or_overlaps_in_root_direction=max(pproj)>min(qproj)+.0005))
  result.append(dict(frame=f,root_opening_measured_actual_native_loop_order=rows))
 return dict(species=slug,actual_native_source_sha256=digest,actual_full_stock_receipt_sha256=rhash,source_scope=scope,all_source_native_original_geometry_exact=True,source_root_frames=result)
if __name__=='__main__':
 assert len(os.sched_getaffinity(0))==1 and 'bpy'not in sys.modules
 resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(100,100));resource.setrlimit(resource.RLIMIT_CORE,(0,0));out=D/'actual-root-opening-first-ring-spatial-order-census.json';assert not out.exists()
 data={'scope':'Actual local root collar source spatial order of true parent openings / measured original child rings. Native-free read only, no optical/production or new source edits.','species':[census(s)for s in MANIFEST]}
 out.write_text(json.dumps(data,indent=2)+'\n')
 for d in data['species']:
  print(d['species'])
  for f in d['source_root_frames']:
   if f['frame']not in (180,365):continue
   print(f['frame'],[(q['root'],q['actual_corresponding_negative_root_span_count'],round(q['actual_min_corresponding_root_span_m'],4),round(q['actual_root_projected_intersect_m'],4),round(q['actual_parent_to_first_mean_signed_root_span_m'],4),round(q['actual_root_first_to_next_center_spacing_m'],4))for q in f['root_opening_measured_actual_native_loop_order']],flush=True)
