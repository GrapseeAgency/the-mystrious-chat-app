"""Bounded pure source anatomy audit against independently verified actual
V244.1 stock source and actual earlier rejected Camellia V2.2 f365 pixels.
No bpy, Blender launch, scene write or binary transfer. Source-surface
metrics are not photographic or new native render evidence.
"""
import argparse,bisect,collections,hashlib,json,math,struct,sys
from pathlib import Path
R=Path(__file__).resolve().parent.parent;E=R/'floral-pair-engine-v2.3-root-ribs';P=R/'floral-v244-apical-evaluated-skin-source';A=R/'floral-v2421-apical-runtime-source'
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
PINS={'floral-pair-engine-v2.3-root-ribs/plant_graph.py':'9a022a41639ca4fc48871733633434bb4b4b14f56fdd2ad83e577b1bfabb788e','floral-pair-engine-v2.3-root-ribs/vascular_skin_final.py':'3f539ce04fe99716c49f1dd931ace09976474eb46dfc14d510c8d858544beea3','floral-pair-engine-v2.3-root-ribs/root_refinement.py':'17ad7b95a7eebeb0ecc6fb231287a208777d96d3a1200523b27abb7eb57d976f','floral-pair-engine-v2.3-root-ribs/surface_floor.py':'0af1f25cb147b66ae833d272f965ae4890dd5e579c232b6971c08c137933aae6','floral-pair-engine-v2.3-root-ribs/graph_text_codec.py':'b9d15c3f33d4b5e5794023c1b51928971722b50e47f4ad6207431681f3e7c641','floral-pair-engine-v2.3-root-ribs/bark_refinement.py':'e03ba44cfcd10277b99ab9914904f71996dd87ad970bfea25a31f27f6057c476','floral-v244-apical-evaluated-skin-source/limit_apical_seats.py':'6b515c8100ad5a06a1b05732e472cfad66317b98a71af7f350f1675b7410d874','floral-v244-apical-evaluated-skin-source/subdivided_apical_seats.py':'10fcf3913315bb4418601ba72f3cffe61d4aa29a8d46dc2630fad3e5ebfc5c23'}
assert all(sha(R/k)==v for k,v in PINS.items())
for q in (E,P,A):sys.path.insert(0,str(q))
# Pin actual full 81-file verified source closure without importing bpy.
sys.path.insert(0,str(R/'floral-v2441-local-preserve-reopen-prep'))
import ast
g=R/'floral-v2441-local-preserve-reopen-prep/guard_v2441_exact_local_reopen.py';assert sha(g)=='4707f46ded46770060eade20af693a2e2ce2f51228544a2e1488bcb34c035c90'
allpins=next(ast.literal_eval(x.value)for x in ast.parse(g.read_text()).body if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='PINS'for t in x.targets));assert len(allpins)==81 and all(sha(g.parent/k)==v for k,v in allpins.items())
from plant_graph import graph,ArcPath,add,sub,mul,cross,dot,norm,unit
from vascular_skin_final import Skin
from root_refinement import RootTerrain
from surface_floor import MeshGrade
from graph_text_codec import encode_graph
from limit_apical_seats import LimitSubdivision
from subdivided_apical_seats import point
F=365
MODELS={'camellia-japonica':('d766dabef9e8b4c14e3895c58c64d9acec03bbad85ec55b0158463015f076fe1','ad8001168de181f2e68ed6227d50794c405507fcbe7731b4107169d3f517e6ee'),'rhododendron-arboreum':('e144b2393243b2eeb969f1c085da29b211709bff2c6aea33d3489af148ce88d5','3077b198f732429fc1384a2e3819d81f65d1a3b7ecac8bd5f9282edf3a399bae')}
def f32(v):return struct.unpack('f',struct.pack('f',v))[0]
def rangeof(v):return (min(v),max(v)) if v else None
def angle(a,b):return math.degrees(math.acos(max(-1.,min(1.,dot(a,b)))))
def median(q):
 x=sorted(q);return x[len(x)//2] if x else None
def percentile(q,f):
 x=sorted(q);return x[round(f*(len(x)-1))]if x else None
def bbox(p):return [rangeof([v[j]for v in p]) for j in range(3)]
def peak(v):return max(v) if v else None
def root_audit(skin,axes,cfg,shape,subdiv,grade,native):
 desc={x:i for i,x in enumerate(skin.descriptors)}
 out=[]
 for a in axes:
  if a.kind!='root':continue
  i=a.id;p=skin.plans[i];rows=[];old=native[str(i)];cage_ext=[];cage_upper=[]
  for k,u in enumerate(p['us']):
   ids=[desc[i,k,j]for j in range(p['n'])];cage=[shape[x]for x in ids]
   actual=[point(subdiv.limit_vertex(v),shape)for v in ids]
   for v,w in zip(ids,ids[1:]+ids[:1]):actual.append(point(subdiv.limit_edge(v,w),shape))
   def clear(q):
    lo,hi=grade.pair(q[0],q[1]);return q[2]-hi,q[2]-lo
   cage_clear=[clear(q)for q in cage];cage_upper.append((max(x for x,y in cage_clear),max(y for x,y in cage_clear)))
   cage_ext += [math.hypot(q[0],q[1])for q,(_,hi)in zip(cage,cage_clear)if hi>.004]
   cuts=[clear(q)for q in actual];above=[q for q,(lo,hi)in zip(actual,cuts)if lo>.004]
   t=skin.paths[i].at(u)[1];crossh=unit((-t[1],t[0],0.));w=rangeof([dot(q,crossh)for q in actual]);h=rangeof([q[2]for q in actual])
   wr=w[1]-w[0];hr=h[1]-h[0];assert min(wr,hr)>0
   above_range=rangeof([dot(q,crossh)for q in above]);above_width=(above_range[1]-above_range[0])if above_range else 0.
   crest=max(lo for lo,_ in cuts)
   rows.append(dict(u=u,limit_sample_count=len(actual),full_horizontal_cross_section_m=wr,full_vertical_cross_section_m=hr,full_width_to_height=wr/hr,definitely_exposed_crest_m=crest,upper_possible_crest_m=max(hi for _,hi in cuts),definitely_exposed_samples=len(above),exposed_cross_section_width_m=above_width,exposed_crest_to_width=(crest/above_width if above_width>0 else None),maximum_definitely_exposed_radial_distance_m=max((math.hypot(q[0],q[1])for q in above),default=0)))
  # Actual stock native source cage values must lie inside continuous dual
  # legitimate source-ground triangulation ranges (float32 original actual).
  tail=cage_upper[-1];dist=[v for u,v in zip(p['us'],cage_upper)if u>=.75];d=(max(v[0]for v in dist),max(v[1]for v in dist));e=3e-6
  assert tail[0]-e<=old['terminal_ring_clearance_m']<=tail[1]+e and d[0]-e<=old['distal_ring_max_clearance_m']<=d[1]+e
  lower_n=sum(x>.004 for x,y in cage_upper);upper_n=sum(y>.004 for x,y in cage_upper);assert lower_n<=old['above_ground_ring_count']<=upper_n
  definite=[q for q in rows if q['definitely_exposed_samples']]
  distal=[q for q in rows if q['u']>=.75];assert max(q['upper_possible_crest_m']for q in distal)<0
  exposed_wide=[q for q in definite if q['exposed_cross_section_width_m']>.002]
  # Record narrow crest-on-soil geometry, not automatically a fault: actual
  # biological shallow buttress ribs can be low and wide at soil contact.
  out.append(dict(root_id=i,root_source_path_length_m=skin.paths[i].length,root_source_base_radius_m=a.radii[0],actual_stock_source_cage=old,cage_terminal_source_clearance_bounds_m=tail,cage_distal_source_clearance_bounds_m=d,actual_stock_cage_visible_ring_count_within_source_bounds=[lower_n,upper_n],smooth_limit_definite_exposed_ring_count=len(definite),smooth_limit_definite_exposed_station_range=rangeof([q['u']for q in definite]),max_limit_definite_exposed_radial_distance_m=max(q['maximum_definitely_exposed_radial_distance_m']for q in rows),max_limit_exposed_crest_m=peak([q['definitely_exposed_crest_m']for q in definite]),max_limit_exposed_cross_section_width_m=peak([q['exposed_cross_section_width_m']for q in definite]),limit_exposed_full_width_to_height_range=rangeof([q['full_width_to_height']for q in definite]),exposed_crest_to_width_range=rangeof([q['exposed_crest_to_width']for q in exposed_wide]),distal_limit_upper_clearance_m=max(q['upper_possible_crest_m']for q in distal),limit_ring_source_rows=rows))
 return out
def local_junction_audit(skin,axes,shape,subdiv):
 species_prim=sorted((a for a in axes if a.order==1 and a.id in skin.holes),key=lambda a:(a.station,a.id))
 selected=[a.id for a in species_prim]+[a.id for a in axes if a.kind=='root']
 # Existing compact mesh descriptor identities reveal real parent-child
 # welded patches, not a hypothetical curve intersection.
 face_ids=collections.defaultdict(list)
 for fi,f in enumerate(skin.faces):
  n={skin.descriptors[i][0]for i in f}
  if len(n)==2:
   for i in n:
    if i in selected and skin.holes[i][0] in n:face_ids[i].append(fi)
 out=[]
 for aid in selected:
  a=axes[aid];parent,h=skin.holes[aid];mixed=face_ids[aid];assert mixed
  # All mixed source faces + their true one-face neighborhood. Smooth-limit
  # source topological edge adjacency of their native one-level subquads.
  near=sorted({j for i in mixed for v in skin.faces[i]for j in subdiv.incident[v]});edges=collections.defaultdict(list);aspects=[];area=[];tri_count=0
  for fi in near:
   f=skin.faces[fi];q=subdiv.patch(fi);is_mixed=fi in mixed
   if is_mixed and len(f)==3:tri_count+=1
   for k,st in enumerate(q):
    coords=[point(v,shape)for v in st]
    # Each output corner is an actual shared refined vertex of this source
    # topology. New subfaces need not be assigned arbitrary welded normals.
    v=f[k];before=f[k-1];after=f[(k+1)%len(f)]
    keys=[('v',v),('e',*sorted((v,after))),('f',fi),('e',*sorted((before,v)))]
    e0=sub(coords[1],coords[0]);e1=sub(coords[2],coords[0]);e2=sub(coords[3],coords[0]);n=add(cross(e0,e1),cross(e1,e2));ar=norm(n)*.5
    if is_mixed:
     L=[norm(sub(x,y))for x,y in zip(coords,coords[1:]+coords[:1])]
     area.append(ar);aspects.append(max(L)/min(L) if min(L)>1e-12 else float('inf'))
    if ar<=1e-14:continue
    un=unit(n)
    for x,y in zip(keys,keys[1:]+keys[:1]):edges[tuple(sorted((x,y)))].append((un,is_mixed))
  turns=[angle(v[0][0],v[1][0])for v in edges.values() if len(v)==2 and (v[0][1]or v[1][1])]
  pr=skin.paths[parent].at(a.station)[2];cr=a.radii[0];assert turns
  pt=skin.paths[parent].at(a.station)[1];ct=skin.paths[aid].at(0.)[1]
  out.append(dict(child_axis_id=aid,parent_axis_id=parent,kind=a.kind,order=a.order,station=a.station,source_child_base_radius_m=cr,source_parent_seat_radius_m=pr,child_parent_radius_ratio=cr/pr,source_parent_child_centerline_turn_deg=angle(unit(pt),unit(ct)),actual_source_mixed_welded_face_count=len(mixed),source_mixed_tri_count=tri_count,source_limit_mixed_subquad_count=len(area),source_limit_mixed_subquad_min_area_m2=min(area),source_limit_mixed_subquad_aspect_ratio_median=median(aspects),source_limit_mixed_subquad_aspect_ratio_max=max(aspects),source_limit_seam_adjacent_subquad_normal_turn_degrees_p95=percentile(turns,.95),source_limit_seam_adjacent_subquad_normal_turn_degrees_max=max(turns),source_limit_seam_normal_turns_over_90deg=sum(x>90 for x in turns),source_limit_seam_normal_turns_total=len(turns)))
 return dict(lowest_primary_axis=species_prim[0].id,rows=out)
def distal_audit(skin,axes):
 group=[a for a in axes if a.id not in skin.plans and a.parent in skin.plans];w=[]
 for a in group:
  q,_,r=skin.paths[a.parent].at(a.station);a0=ArcPath(a.points,a.radii);seat_err=math.dist(a.points[0],q)
  w.append((a.id,seat_err,a.radii[0]/r,a0.length,r))
 return dict(direct_visible_minor_curve_axes_on_welded_parent_count=len(w),maximum_actual_source_centerline_seat_error_m=max(x[1]for x in w),actual_source_child_parent_radius_range=rangeof([x[2]for x in w]),source_visible_minor_total=len(axes)-len(skin.plans),note='Distal source curve objects have shared seat centerline but are separate native surfaces, not a welded manifold; stock source verified their native points/radii/timing. True optical junction smoothness of these separate tiny twig surfaces still needs close local imagery.')
def audit(slug):
 r=R/slug/'native-v2441-limit-surface-clean-reopen/native-reopen-receipt.json';stocksha,clean=MODELS[slug];assert sha(r)==stocksha
 stock=json.loads(r.read_text());assert stock['sha256']==clean and stock['editor_native'] and stock['v244_actual_limit_surface_support_verification']
 cfg,axes,sites=graph(slug);document,proof=encode_graph(cfg,axes,sites);del document
 assert proof==stock['complete_stored_graph_proof']
 skin=Skin(cfg,axes,slug);assert skin.proof==stock['whole_connected_skin']
 shape=[tuple(f32(x)for x in p)for p in skin.positions(F)];assert len(shape)==stock['native_shape_state_evidence']['365']['vertex_count']
 terrain=RootTerrain(cfg,axes);grid=terrain.grid();gx=[f32(x)for x in grid];g=MeshGrade(gx,[(f32(x),f32(y),f32(terrain.height(x,y)))for x in grid for y in grid])
 subdiv=LimitSubdivision(skin.faces,[])
 roots=root_audit(skin,axes,cfg,shape,subdiv,g,stock['v22_actual_root_terrain_contact'])
 junctions=local_junction_audit(skin,axes,shape,subdiv)
 return dict(species=slug,actual_clean_master_sha256=clean,actual_native_stock_sha256=stocksha,actual_native_complete_graph_source_proof_verified=True,actual_native_control_topology_source_proof_verified=True,actual_f365_native_source_key_max_error_m=stock['native_shape_state_evidence']['365']['max_native_shape_vertex_error_m'],actual_native_evaluated_connected_skin=stock['native_evaluated_welded_skin'],actual_native_root_bark_material_state=stock['v22_native_bark_evidence']['rho_bark'if slug.startswith('rho')else'cam_bark'],actual_native_local_bark_material=stock['v243_native_local_material_ground_proof']['native_exact_metric_tissue_material_nodes'],source_base_radius_m=cfg['base_radius'],source_based_limit_estimate_method='Exact stock-sourced f365 control topology/positions float32 and one-level Catmull-Clark limit stencils; both legitimate source terrain triangle diagonals bounded, not direct native evaluated root pixels.',root_geometry=roots,source_limit_welded_junctions=junctions,direct_distal_native_curve_source=distal_audit(skin,axes))
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert a.output.resolve()==Path(__file__).with_name('actual-source-mature-root-fork-evidence.json') and not a.output.exists()
 assert 'bpy'not in sys.modules
 camold=R/'camellia-japonica/native-v22-root-contact-scout/frame-0365.png';oldr=camold.with_name('complete.json')
 assert sha(camold)=='8d965b6d1258bcc8301224fed656207a0a65a8a108a78683f06d9d61ca180925' and sha(oldr)=='9ef3e8d6fefc10b7ab0f81e0151b528b1f63b7b65d51a774fd4f2c76439cde5d'
 rr=dict(scope='Verified actual stock source-bound pure metric interpretation, not a new native render, no final aesthetic acceptance.',actual_previous_rejected_camellia_v22_image_sha256=sha(camold),actual_previous_root_receipt_sha256=sha(oldr),old_visual_review='Actual previously rendered Camellia V2.2 f365 has pale, uniformly similar blunt toe-like roots and an almost featureless gray cylinder. This is old V2.2, not a current V244.1 visual result.',source_pins=PINS,actual_full_source_closure_verified=len(allpins),native_launch=False,actual_new_pixels=False,binary_transfer=False,species=[audit(s)for s in MODELS])
 with a.output.open('x')as f:json.dump(rr,f,indent=2);f.write('\n')
 print('MATURE_SOURCE_ONLY_MEASURES',a.output.name,sha(a.output),a.output.stat().st_size)
if __name__=='__main__':main()
