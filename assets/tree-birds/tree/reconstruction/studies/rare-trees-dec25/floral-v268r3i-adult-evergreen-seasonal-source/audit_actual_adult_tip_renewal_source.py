"""Actual existing host raw face ray and source growth clearance gates for
new persistent spring branch extension. No native evaluation claimed."""
import argparse,sys,json,math
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--engine',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args();sys.path.insert(0,str(a.engine))
from plant_graph import graph,ArcPath,length_fraction,depth_fraction,unit,cross,sub,norm
from seasonal_tip_renewal import renewal_branch_plan,leaf_scale_rows,leaf_seat_rows
from vascular_skin_final import Skin
from animation_plan import scale_rows
def ray(tv,o,d):
 vv=tv[:,0];e1=tv[:,1]-vv;e2=tv[:,2]-vv;h=np.cross(d,e2);den=np.einsum('ij,ij->i',e1,h);good=np.abs(den)>1e-13;safe=np.where(good,den,1.);ss=o-vv;u=np.einsum('ij,ij->i',ss,h)/safe;q=np.cross(ss,e1);v=q@d/safe;t=np.einsum('ij,ij->i',e2,q)/safe
 keep=good&(u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8)&(t>1e-8)&(t<.030)
 return float(t[keep].min()) if np.any(keep) else None
results=[]
for slug in ('rhododendron-arboreum','camellia-japonica'):
 c,axes,sites=graph(slug);rho=slug.startswith('rho');plan=renewal_branch_plan(axes,sites,rho);skin=Skin(c,axes,slug);ids={b.parent for b,_ in plan};roots={a.id for a in axes if a.kind=='root'}
 idx=[i for i,x in enumerate(skin.descriptors) if x[0] in ids];mp={x:i for i,x in enumerate(idx)}
 fs={i:[] for i in ids}
 for face,i in zip(skin.faces,skin.face_axis):
  if i in ids and all(x in mp for x in face):fs[i].append([mp[x]for x in face])
 skin.plans={i:p for i,p in skin.plans.items()if i in ids|roots|{0}};skin.descriptors=[skin.descriptors[i]for i in idx]
 cache={f:np.array(skin.positions(f)) for f in (365,430,465,500,720)}
 branches=[]
 for branch,members in plan:
  host=axes[branch.parent];path=ArcPath(branch.points,branch.radii);q=np.array(branch.points[0]);hp=ArcPath(host.points,host.radii);_,t,_=hp.at(branch.station)
  d=np.array(unit(cross(t,(0,0,1))))
  bounds=[]
  for f,verts in cache.items():
   for diag in (0,1):
    tri=[]
    for face in fs[host.id]:
     if diag and len(face)==4:tri.extend(((face[0],face[1],face[3]),(face[1],face[2],face[3])))
     else:tri.extend((face[0],face[j],face[j+1])for j in range(1,len(face)-1))
    for sign in (1,-1):
     v=ray(verts[np.array(tri)],q,d*sign);assert v is not None and v>.0001,(slug,host.id,f,diag,sign,v);bounds.append(v)
  old=[s for s in sites if s['axis']==host.id and s.get('individual_upper')]
  before=sum(s['fade_end']>=members[0]['birth'] for s in old);assert before>=1
  rows=[]
  for m in members:
   track=leaf_seat_rows(branch,m);active=[]
   for f,v in track:
    scale=float(np.interp(f,*zip(*scale_rows(leaf_scale_rows(m)))))
    if scale<.18:continue
    assert length_fraction(branch,f)>m['station'] and v>0.
    # For an 8-sided bevel the minimum polygon radial fraction cos(pi/8)
    # exceeds the .82 real radial seat dose by .1038; positive inner seating.
    margin=v*(math.cos(math.pi/8)/.82-1)
    active.append(margin)
   assert active and min(active)>0.
   rows.append(dict(station=m['station'],birth=m['birth'],minimum_inside_bevel_polygon_margin_m=min(active),active_source_samples=len(active)))
  branches.append(dict(host=host.id,actual_branch=branch.id,old_host_raw_surface_radius_min_m=min(bounds),old_host_raw_surface_radius_max_m=max(bounds),new_branch_root_radius_m=branch.radii[0],new_branch_length_m=path.length,actual_new_leaf_stations=rows,existing_live_old_leaves_when_first_new_leaf_born=before,source_old_leaves_f720=sum(s['fade_end']>=720 for s in old),source_new_live_leaves_f720=len(rows)))
 results.append(dict(species=slug,original_graph_axis_count=len(axes),original_graph_site_count=len(sites),actual_new_branch_count=len(branches),actual_new_individual_leaves=sum(len(b['actual_new_leaf_stations'])for b in branches),branches=branches))
 print(slug,[(b['host'],round(b['old_host_raw_surface_radius_min_m']*1000,2),b['existing_live_old_leaves_when_first_new_leaf_born'])for b in branches],flush=True)
a.output.write_text(json.dumps(dict(scope='Actual old host raw two-diagonal ray, source bevel margin and overlap. Native curve evaluation pending; no art acceptance.',species=results),indent=2,sort_keys=True)+'\n')
