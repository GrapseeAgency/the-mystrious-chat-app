"""Exact native source provenance for living33/239 Camellia. Previous28
source fields reproduced exactly, then actual new parent72 material rims
and five living branch sections assigned original clocks and actual
physical stations. Current ring normal follows actual organic bend;
collar field extends geodesically only over measured new material.
No Blender invocation."""
import sys,json,hashlib,heapq,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'ap3-integrated-engine-source'))
import numpy as np
from plant_graph import ArcPath,reach_frame,smooth,graph
from floral_ap3_camellia_typed_crown140_compact_exact_dec29 import rooted as base_root,load,phash,fhash
from floral_ap3_camellia_typed_crown_native_fields_dec29 import fields as previous_fields
from floral_ap3_rhodo_axis2779_contact_deflection_dec29 import source_ring_plan
from floral_ap3_camellia_rooted33_239_compact_v2_dec29 import source
from floral_ap3_camellia_typed_lossless_source_pack_dec29 import raw64
D=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x.tobytes()).hexdigest()
def unit(v):return v/np.linalg.norm(v)
def fields(V,F,meta,notes):
 C,H,groups,p,base=base_root();assert np.array_equal(V[:len(C)],C);cfg,axes,sites,skin,old,detail=previous_fields(C,H,base)
 baseline=load('floral-ap3-camellia-typed-crown-native-fields-dec29-proof.json','77abf0aac37379296f7be3040199e2f224dfbc08736ddebc552af61bb3cfea55');assert detail==baseline['actual_detail'] and all(sha(v)==baseline['actual_fields'][n]['sha256']for n,v in old.items());B=len(C);own=list(map(int,old['source_axis_id']));station=list(map(float,old['original_material_station']));phys=list(map(float,old['actual_physical_station']));birth=list(map(float,old['living_tissue_birth']));tan=list(map(tuple,old['cam_bark_axis_tangent']));collar=list(map(float,old['cam_collar_tissue']));em=list(map(float,old['juvenile_emerging_collar']));eb=list(map(float,old['juvenile_branch_birth']));dist=list(map(float,old['juvenile_distal_tissue']))
 idx=np.flatnonzero(old['source_axis_id']==72);assert (len(idx)-1)%16==0;parent_rings=idx[:-1].reshape(-1,16);parent_us=[station[r[0]]for r in parent_rings];assert parent_us[-1]==1.0
 def append(a,u,physical,t,e,b,d):
  own.append(a);station.append(float(u));phys.append(float(physical));birth.append(float(reach_frame(axes[a],u)));tan.append(tuple(t));collar.append(0.);em.append(float(e));eb.append(float(b));dist.append(float(d))
 def ps(y):
  k=math.floor(y);t=y-k;assert 0<=k<len(parent_us)-1;return (1-t)*parent_us[k]+t*parent_us[k+1]
 seeds=[];rows=[];offset=B
 for m in meta:
  a=m['original_axis'];assert a in (73,74,75,76,77)and m['actual_parent']==72;uu=source_ring_plan(axes,m);n=len(uu);parent=ArcPath(axes[72].points,axes[72].radii);start=offset+16;cap=start+16*n;R=V[start:cap].reshape(n,16,3);centres=R.mean(1)
  for x in m['actual_neck_sector_witnesses']:
   s=ps(float(x['actual_material_q'][1]));append(72,s,s,parent.at(s)[1],.55,float(axes[a].birth),0.)
  physical=uu.copy()
  if a==75:
   t=notes['axis75'];assert t['actual_original_stations']==uu[:len(t['actual_physical_stations'])];physical[:len(t['actual_physical_stations'])]=t['actual_physical_stations']
  normals=[]
  for k,s in enumerate(uu):
   cross=np.sum(np.cross(R[k]-centres[k],np.roll(R[k]-centres[k],-1,axis=0)),axis=0);normal=unit(cross);direction=centres[min(k+1,n-1)]-centres[max(k-1,0)]
   if normal@direction<0:normal=-normal
   normals.append(normal);u0=uu[0];reach=min(.22,max(.06,(1-u0)*.23));e=1-smooth((s-u0)/reach);d=.28+.72*smooth((s-u0)/max(.02,1-u0))
   for j in range(16):append(a,s,physical[k],normal,e,float(axes[a].birth),d)
  assert np.linalg.norm(V[cap]-centres[-1])<1e-12;append(a,uu[-1],physical[-1],normals[-1],0.,float(axes[a].birth),1.);seeds.append((a,list(range(offset,offset+32))));rows.append(dict(axis=a,actual_rim_and_first_ring_ids=list(range(offset,offset+32)),actual_current_sections=n,actual_original_clock=m['original_clock'],actual_original_stations=uu,actual_physical_stations=physical,actual_material_tangent_norms=[float(np.linalg.norm(v))for v in normals]));offset=cap+1
 assert len(own)==len(V)==offset
 adjacency=[set()for _ in own]
 for f in F:
  for a,b in zip(f,f[1:]+f[:1]):
   if axes[own[a]].kind=='root'or axes[own[b]].kind=='root':continue
   adjacency[a].add(b);adjacency[b].add(a)
 for a,ids in seeds:
  reach=max(.003,min(.045,axes[a].radii[0]*2.1));allowed={a,72};q=[(0.,x)for x in ids];heapq.heapify(q);ds={x:0. for x in ids}
  while q:
   d,x=heapq.heappop(q)
   if d!=ds[x]:continue
   collar[x]=max(collar[x],1-smooth(d/reach))
   for y in adjacency[x]:
    if own[y]not in allowed:continue
    dd=d+float(np.linalg.norm(V[x]-V[y]))
    if dd<reach and dd<ds.get(y,math.inf):ds[y]=dd;heapq.heappush(q,(dd,y))
 out=dict(source_axis_id=np.asarray(own,dtype='<i4'),original_material_station=np.asarray(station,dtype='<f8'),actual_physical_station=np.asarray(phys,dtype='<f8'),living_tissue_birth=np.asarray(birth,dtype='<f8'),cam_bark_axis_tangent=np.asarray(tan,dtype='<f8'),cam_collar_tissue=np.asarray(collar,dtype='<f8'),juvenile_emerging_collar=np.asarray(em,dtype='<f8'),juvenile_branch_birth=np.asarray(eb,dtype='<f8'),juvenile_distal_tissue=np.asarray(dist,dtype='<f8'))
 changed=np.flatnonzero(out['cam_collar_tissue'][:B]!=old['cam_collar_tissue']);assert all(own[int(i)]==72 for i in changed);assert all(np.array_equal(out[n][:B],x)for n,x in old.items()if n!='cam_collar_tissue') and np.all(out['cam_collar_tissue'][:B]>=old['cam_collar_tissue'])
 detail=dict(actual_old_wood_vertices=B,actual_all_vertices=len(V),actual_additional_axes=rows,actual_old_parent72_collar_strengthened_ids=changed.tolist(),actual_old_other_fields_byte_exact=True,actual_old_fields_sha256={n:sha(x)for n,x in old.items()},actual_no_root_collar=all(collar[k]==0 for k,i in enumerate(own)if axes[i].kind=='root'));assert detail['actual_no_root_collar']
 return out,detail
if __name__=='__main__':
 from floral_ap3_camellia_immutable_graph_replay_dec29 import install
 cache,mods=install();V,F,A,held,meta,notes=source();att,d=fields(V,F,meta,notes);p=dict(scope='Exact actual living33 branch native tissue field source only; old28 source reproduced and new organic parent72 collar support. No native or visual claim.',world_sha256=phash(V),faces_sha256=fhash(F),actual_wood_world_float64_sha256=raw64(V),actual_fields={n:dict(shape=list(x.shape),dtype=x.dtype.str,sha256=sha(x))for n,x in att.items()},actual_detail=d,native_acceptance=False);o=D/'floral-ap3-camellia-rooted33-native-fields-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),len(V),len(d['actual_old_parent72_collar_strengthened_ids']))
