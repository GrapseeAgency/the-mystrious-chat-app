"""Root-only f188 source provenance for actual typed Cam rooted28/114.
No native invocation. Original raw point owner and biological fields,
actual new branch ring and aperture material provenance from preserved
ordinary source metadata. No inferred nearest-branch ownership."""
import sys,json,hashlib,math,heapq
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
from plant_graph import graph,ArcPath,reach_frame,smooth
from vascular_skin_final import Skin
from camellia_wood_surface import camellia_collar_fields
from juvenile_emergence_surface import emergence_fields
from floral_ap3_camellia_typed_rooted_crown_dec29 import source
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
from floral_ap3_camellia_typed_lossless_source_pack_dec29 import raw64
def get(n):return json.load(open(D/n))
def fields(V,F,base):
 cfg,axes,sites=graph('camellia-japonica');skin=Skin(cfg,axes,'camellia-japonica');B=len(skin.descriptors);assert B==len(base)
 own=[];station=[];phys=[];role=[];birth=[];tan=[];collar,oldtan,_=camellia_collar_fields(skin);em,eb,dist,_=emergence_fields(skin);collar=list(collar);em=list(em);eb=list(eb);dist=list(dist)
 for i,k,c in skin.descriptors:
  u=skin.plans[i]['us'][k];own.append(i);station.append(u);phys.append(u);role.append('original_raw');birth.append(float(reach_frame(axes[i],u)));tan.append(oldtan[len(own)-1])
 def append(i,u,physical,kind,*,e=0.,b=0.,d=0.):
  own.append(i);station.append(float(u));phys.append(float(physical));role.append(kind);birth.append(float(reach_frame(axes[i],u)));tan.append(tuple(ArcPath(axes[i].points,axes[i].radii).at(u)[1]));collar.append(0.);em.append(e);eb.append(b);dist.append(d)
 def chart_station(parent,q):
  y=float(q[1]);k=math.floor(y);s=y-k;us=skin.plans[parent]['us'];assert 0<=k<len(us)-1;return (1-s)*us[k]+s*us[k+1]
 new_seeds=[];ring_max_err=0.
 def branches(rows,adjust):
  nonlocal ring_max_err
  for m in rows:
   i=m['original_axis'];parent=m['actual_parent'];a=axes[i];path=ArcPath(a.points,a.radii);distance=max(x[0]for x in m['actual_ray_exits_m']);_,_,r=path.at(distance/path.length);u=(distance+1.5*r*m['actual_depth'])/path.length;arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.asarray(a.points),axis=0),axis=1))];front=m.get('actual_current_growth_front',1.)
   if 'actual_current_growth_front' in m:uu=[u]+[float(x/path.length)for x in arc if u<x/path.length<front-1e-10]+[front]
   else:uu=[u]+[float(x/path.length)for x in arc if u<x/path.length<=1+1e-10]
   assert abs(uu[-1]-front)<1e-9;begin=len(own)
   witnesses=m['actual_neck_sector_witnesses'];assert len(witnesses)==16
   for w in witnesses:
    s=chart_station(parent,w['actual_material_q']);append(parent,s,s,'actual_material_rim',e=.55,b=float(a.birth))
   for k,s in enumerate(uu):
    ps=adjust.get(i,{}).get(k,s);center=V[len(own):len(own)+16].mean(0);err=float(np.linalg.norm(center-np.asarray(path.at(ps)[0])));ring_max_err=max(ring_max_err,err);assert err<1e-10,(i,k,err)
    reach=min(.22,max(.06,(1-u)*.23));e=1-smooth((s-u)/reach);dd=.28+.72*smooth((s-u)/max(.02,1-u))
    for j in range(16):append(i,s,ps,'actual_legacy_free_ring',e=e,b=float(a.birth),d=dd)
   assert np.linalg.norm(V[len(own)]-np.asarray(path.at(front)[0]))<1e-10;append(i,front,front,'actual_current_terminal_cap',e=0.,b=float(a.birth),d=1.)
   new_seeds.append((i,parent,list(range(begin,begin+32))))
 p10=get('floral-ap3-camellia-parent10-five-legacy-crown-f188-dec29-proof.json');p40=get('floral-ap3-camellia-parent40-coherent-crown-v2-f188-dec29-proof.json');p70=get('floral-ap3-camellia-rooted-crown-parent70-v2-f188-dec29-proof.json');p100=get('floral-ap3-camellia-parent100-crown-v5-f188-dec29-proof.json');p163=get('floral-ap3-camellia-parent163-crown-v1-f188-dec29-proof.json');p193=get('floral-ap3-camellia-parent193-crown-v1-f188-dec29-proof.json')
 branches(p10['actual_axes'],{});d41=p40['actual_axis41_clearance'];branches(p40['actual_new_axes'],{41:{0:d41['clearance_first_free_station_u']}})
 # Exact root recovery source append sequence before parent70 group.
 rm=get('floral-ap3-camellia-root23-temporal-material-v2-f188-dec29-proof.json')['actual_developmental_material'];m2=get('floral-ap3-camellia-root2-developmental-material-f85-dec29-proof.json')['meta'];m3=get('floral-ap3-camellia-root23-basal-meridian-sleeve-f85-dec29-proof.json')['root3'];relative=B
 for i,m in ((2,m2),(3,m3)):
  ids={d:j for j,d in enumerate(skin.descriptors)};h=next(q for q in skin.plans[0]['holes']if q['child']==i)
  for k in range(h['r0'],h['r1']):
   for c in range(h['j0'],h['j0']+h['w']):
    for r,j in ((k,c),(k,c+1),(k+1,c+1),(k+1,c)):
     key=(0,r,j%48)
     if key not in ids:
      ids[key]=relative;relative+=1;u=skin.plans[0]['us'][r];append(0,u,u,'actual_recovered_parent_material')
  row=next(x for x in rm['actual_root_clocks']if x['axis']==i);assert relative==row['material_rim_ids'][0]
  for q in m['actual_original_root_section_sector_witnesses']:
   u=chart_station(0,q['actual_chart']);append(0,u,u,'actual_root_aperture_rim');relative+=1
  assert relative==row['material_rim_ids'][-1]+1
  # Genuine current material station for original active root ring IDs.
  actual={0:row['actual_first_living_station'],**{x['original_ring']:x['actual_station']for x in row['rings']}}
  for j,(a,k,c)in enumerate(skin.descriptors):
   if a==i:
    # Original biological clock stays attached to the source tissue,
    # while physical station identifies the transported active ring.
    phys[j]=actual[k]
  if i==3:
   for _ in range(16):append(3,row['actual_first_living_station'],row['actual_first_living_station'],'actual_basal_material_sleeve')
 branches(p70['actual_source']['new_branch_meta'],{});adj123={x['original_ring']:x['physical_clearance_station']for x in p100['actual_axis123_correction']['actual_rows']};branches(p100['actual_new_axes'],{123:adj123});branches(p163['actual_new_axes'],{});branches(p193['actual_new_axes'],{})
 assert len(own)==len(V),'actual source ownership coverage mismatch'
 # Actual new welded wood junction collar weights: retain old proven
 # original field, extend physical graph distance only from real
 # material rims and first child sections, never fake nearest-axis labels.
 adjacency=[set()for _ in own]
 for f in F:
  for a,b in zip(f,f[1:]+f[:1]):
   if axes[own[a]].kind=='root' or axes[own[b]].kind=='root':continue
   adjacency[a].add(b);adjacency[b].add(a)
 for i,p,ids in new_seeds:
  reach=max(.003,min(.045,axes[i].radii[0]*2.1));allowed={i,p};q=[(0.,x)for x in ids];heapq.heapify(q);ds={x:0. for x in ids}
  while q:
   d,x=heapq.heappop(q)
   if d!=ds[x]:continue
   collar[x]=max(collar[x],1-smooth(d/reach))
   for y in adjacency[x]:
    if own[y] not in allowed:continue
    dd=d+float(np.linalg.norm(V[x]-V[y]))
    if dd<reach and dd<ds.get(y,math.inf):ds[y]=dd;heapq.heappush(q,(dd,y))
 assert all(0<=x<=1 for x in collar)and all(collar[k]==0 for k,i in enumerate(own)if axes[i].kind=='root')
 fields=dict(source_axis_id=np.asarray(own,dtype='<i4'),original_material_station=np.asarray(station,dtype='<f8'),actual_physical_station=np.asarray(phys,dtype='<f8'),living_tissue_birth=np.asarray(birth,dtype='<f8'),cam_bark_axis_tangent=np.asarray(tan,dtype='<f8'),cam_collar_tissue=np.asarray(collar,dtype='<f8'),juvenile_emerging_collar=np.asarray(em,dtype='<f8'),juvenile_branch_birth=np.asarray(eb,dtype='<f8'),juvenile_distal_tissue=np.asarray(dist,dtype='<f8'))
 return cfg,axes,sites,skin,fields,dict(actual_original_raw_vertices=B,actual_all_owned_vertices=len(own),actual_legacy_branch_rims=len(new_seeds),actual_max_ring_center_error_m=ring_max_err,actual_role_counts={x:role.count(x)for x in sorted(set(role))})
if __name__=='__main__':
 V,F,groups,meta,base=source();cfg,axes,sites,skin,fields,detail=fields(V,F,base);p=dict(scope='Actual f188 source native attribute provenance. No material or Blender invocation.',world_sha256=phash(V),world_float64_sha256=raw64(V),faces_sha256=fhash(F),actual_fields={n:dict(shape=list(x.shape),dtype=x.dtype.str,sha256=hashlib.sha256(x.tobytes()).hexdigest())for n,x in fields.items()},actual_detail=detail,native_acceptance=False);o=D/'floral-ap3-camellia-typed-crown-native-fields-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),detail,flush=True)
