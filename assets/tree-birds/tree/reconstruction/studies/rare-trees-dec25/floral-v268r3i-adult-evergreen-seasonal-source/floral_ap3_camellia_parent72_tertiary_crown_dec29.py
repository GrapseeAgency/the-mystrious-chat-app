"""Actual five original tertiary living branches73..77 from previously
welded actual parent72 (not raw Skin approximation), exact root234.
Original path/section/clocks; actual parent open material chart,
genuinely welded collar patches with original terminal evergreen sprays.
Prior source stays immutable; no native or full crown acceptance."""
import ast,hashlib,json,math,collections
from pathlib import Path
import numpy as np
from plant_graph import ArcPath
from animation_plan import branch_rows,evaluated_scalar_rows
from floral_ap3_camellia_parent193_crown_source_dec29 import ray_hits,unit,annulus
from floral_ap3_camellia_rooted28_234_compact_dec29 import source as rooted
from floral_ap3_camellia_typed_crown_native_fields_dec29 import fields
from floral_ap3_camellia_typed_crown140_compact_exact_dec29 import load,donor,phash,fhash
from floral_ap3_camellia_terminal_woody_neck_dec28 import taper_existing_tube
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
P=D/'floral_ap3_camellia_parent193_crown_source_dec29.py';assert sha(P)=='f757970f76baab2eb7206beeb33ba16dbfd97576d816cac04876b4239bfb1429'
# Existing reviewed same anatomical material algorithm; only parent
# identity replaced, actual live ring chart comes from exact root225.
NODE=next(x for x in ast.parse(P.read_text()).body if isinstance(x,ast.FunctionDef)and x.name=='attach')
text=ast.unparse(NODE).replace('a.parent == 193','a.parent == 72').replace('actual_parent=193','actual_parent=72')
assert 'a.parent == 72' in text and 'actual_parent=72' in text
exec(compile(text,'<exact developmental annulus template parent72>','exec'),globals())
def source():
 C,H,groups,held,ctx,base=rooted();cfg,axes,sites,skin,M,org,rotation=ctx;_,_,_,_,att,detail=fields(C,H,base);own=att['source_axis_id'];station=att['original_material_station'];idx=np.flatnonzero(own==72);assert len(idx)>32 and (len(idx)-1)%16==0 and np.all(idx>=len(skin.descriptors));rings=idx[:-1].reshape((-1,16));u=[float(station[r[0]])for r in rings];assert all(np.all(station[row]==s)for row,s in zip(rings,u))and station[idx[-1]]==u[-1]==1. and all(y>x for x,y in zip(u,u[1:]))
 path=ArcPath(axes[72].points,axes[72].radii);assert max(np.linalg.norm(C[row].mean(0)-np.asarray(path.at(s)[0]))for row,s in zip(rings,u))<1e-10
 A=(73,74,75,76,77);size=len(C);parts=[C];G=[];removed=set();meta=[];tags=[];ringmap={}
 for aid in A:
  Z,J,R,m=attach(C,H,axes,aid,rings,u,188);assert not R&removed and np.array_equal(C,Z[:len(C)]),('actual new tertiary overlaps another',aid)
  shift=size-len(C);parts.append(Z[len(C):]);G.extend(tuple(i if i<len(C)else i+shift for i in f)for f in J);size+=len(Z)-len(C);removed|=R;meta.append(m)
  path=ArcPath(axes[aid].points,axes[aid].radii);distance=max(x[0]for x in m['actual_ray_exits_m']);_,_,r=path.at(distance/path.length);u0=(distance+1.5*r*m['actual_depth'])/path.length;arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.asarray(axes[aid].points),axis=0),axis=1))];front=m['actual_current_growth_front'];uu=[u0]+[float(x/path.length)for x in arc if u0<x/path.length<front-1e-10]+[front];n=len(uu);start=len(C)+16;ringmap[aid]=(uu,Z[start:start+16*n].reshape((-1,16,3)));ann=m['actual_exact_boundary_edges'];assert len(J)==ann+16+16*(n-1)+16;tags.extend([72]*ann+[aid]*(len(J)-ann))
 V=np.concatenate(parts);F=[f for j,f in enumerate(H)if j not in removed]+G;hosts=[set(map(int,own[list(f)]))for j,f in enumerate(H)if j not in removed]+[{i}for i in tags];assert len(hosts)==len(F) and np.array_equal(C,V[:len(C)])
 census=load('floral-ap3-camellia-typed-remaining-actors-dec29-proof.json','072ed4f6d7f879b2800f59ea84f1ae48960df1c8e12318bd44fe0e29e345e1fe');old={};new={};mounts={}
 for x in census['actors']:
  if x.get('axis') not in A:continue
  i=x['site'];s=sites[i];n=x['name'];g,L,k,w=donor(org,cfg,sites,M,i,188,rotation);P=L+np.asarray(s['point']);assert k=='foliage' and s['station']==1. and phash(P)==x['original_world_sha256']==x['candidate_world_sha256']and fhash(g.f)==x['faces_sha256'];old[n]=dict(points=P,faces=g.f);uu,R=ringmap[s['axis']];assert uu[-1]==1.;center=R[-1].mean(0);T=unit(center-R[-2].mean(0));r=float(np.linalg.norm(R[-1]-center,axis=1).max());Q,factor=taper_existing_tube(P,r);pivot=Q[:8].mean(0);sr=float(np.linalg.norm(Q[:8]-pivot,axis=1).max());delta=center-T*min(.00065,.35*r,.75*sr)-pivot;Q+=delta;new[n]=dict(points=Q,faces=g.f,neck_roles=list(range(32)));mounts[n]=dict(original_site=i,original_axis=s['axis'],original_station=s['station'],original_birth=s['birth'],original_scale=w,actual_parent_cap_radius_m=r,actual_neck_factor=factor,actual_rigid_translation_m=delta.tolist())
 assert len(new)==5
 prior={n:x for g in groups.values()for n,x in g['actors'].items()};assert len(prior)==234;assert set(prior).isdisjoint(held);prior.update(held)
 return C,H,V,F,G,removed,hosts,old,new,mounts,meta,prior
